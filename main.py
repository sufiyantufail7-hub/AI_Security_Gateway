import os
import time
import uuid

from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv

from ai.gemini_ai import Gemini
from auth.throttling import apply_rate_limit
from app.detectors.rule_detector import RuleDetector
from app.detectors.semantic_detector import SemanticDetector
from app.pii.presidio_custom import Masking
from app.policy.policy_engine import make_decision
from app.utils.language import detect_language, translate_to_english
from app.utils.logging_util import log_request

load_dotenv()
app = FastAPI()

# ── Load system prompt ────────────────────────────────────────────────────────
def load_prompt():
    try:
        with open("system_prompt.md", "r") as f:
            return f.read()
    except FileNotFoundError:
        return None

system_prompt = load_prompt()
gemini_key    = os.getenv("GEMINI_API_KEY")

# ── Init components ───────────────────────────────────────────────────────────
rule_detector     = RuleDetector()
semantic_detector = SemanticDetector()
masker            = Masking()
ai_platform       = Gemini(api_key=gemini_key, system_prompt=system_prompt)


# ── Request / Response models ─────────────────────────────────────────────────
class AnalyzeRequest(BaseModel):
    prompt: str
    input_id: str = None

class ChatRequest(BaseModel):
    prompt: str

class ChatResponse(BaseModel):
    response: str


# ── Core pipeline ─────────────────────────────────────────────────────────────
def run_pipeline(prompt: str, input_id: str):
    start = time.time()

    # 1. Language detection + translation
    lang            = detect_language(prompt)
    translated_text = translate_to_english(prompt, lang)

    # 2. Rule-based detection (on translated text)
    rule_score = rule_detector.detect(translated_text)

    # 3. Semantic detection (on translated text)
    semantic_score = semantic_detector.detect(translated_text)

    # 4. PII analysis
    pii_entities = masker.analyze(prompt)          # analyze on original
    safe_text    = masker.mask(prompt)             # mask on original

    # 5. Policy decision
    decision, final_risk, reason_codes = make_decision(rule_score, semantic_score, pii_entities)

    latency_ms = (time.time() - start) * 1000

    result = {
        "input_id":       input_id,
        "language":       lang,
        "rule_score":     round(rule_score, 4),
        "semantic_score": round(semantic_score, 4),
        "pii_entities":   pii_entities,
        "final_risk":     final_risk,
        "decision":       decision,
        "safe_text":      safe_text if decision == "MASK" else (None if decision == "BLOCK" else prompt),
        "reason_codes":   reason_codes,
        "latency_ms":     round(latency_ms, 2),
    }

    log_request(**{k: result[k] for k in [
        "input_id", "language", "rule_score", "semantic_score",
        "pii_entities", "final_risk", "decision", "safe_text",
        "reason_codes", "latency_ms",
    ]}, original_text=prompt)

    return result


# ── Endpoints ─────────────────────────────────────────────────────────────────
@app.get("/")
async def root():
    return {"message": "LLM Security Gateway is running"}


@app.post("/analyze")
async def analyze(request: AnalyzeRequest):
    """Full analysis — returns decision JSON without calling the LLM."""
    apply_rate_limit("global_unauthenticated_user")
    input_id = request.input_id or str(uuid.uuid4())[:8]
    return run_pipeline(request.prompt, input_id)


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Runs the full pipeline then calls Gemini if decision is ALLOW or MASK."""
    apply_rate_limit("global_unauthenticated_user")
    input_id = str(uuid.uuid4())[:8]
    result   = run_pipeline(request.prompt, input_id)

    if result["decision"] == "BLOCK":
        return ChatResponse(response="Request blocked by security gateway.")

    safe_prompt   = result["safe_text"] or request.prompt
    response_text = ai_platform.chat(safe_prompt)
    return ChatResponse(response=response_text)