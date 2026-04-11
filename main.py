from fastapi import FastAPI
from pydantic import BaseModel
import os
from ai.gemini_ai import Gemini
from dotenv import load_dotenv
from auth.throttling import *
from security.pii_masker import Masking
from security.injection_detection import InjectionDetection
app = FastAPI()


def load_prompt():
    try:
        with open("system_prompt.md","r") as f:
            return f.read()
    except FileNotFoundError:
        return None


load_dotenv()

system_prompt = load_prompt()
gemini_key = os.getenv("GEMINI_API_KEY")

masker = Masking()
detector = InjectionDetection()

ai_platform = Gemini(api_key=gemini_key,system_prompt=system_prompt)
class ChatRequest(BaseModel):
    prompt: str

class ChatResponse(BaseModel):
    response: str

@app.get("/")
async def root():
    return {"message": "API is Running"}

@app.post("/chat", response_model=ChatResponse)
async def chat(request:ChatRequest):
    #Layer 1 Rate Limiting
    apply_rate_limit("global_unauthenticated_user")
    #Layer 2 Detection
    detector.detect_injection(request.prompt)
    #Layer 3 Masking
    safe_prompt = masker.mask(request.prompt)
    print(f"Original prompt: {request.prompt}")
    print(f"Masked prompt: {safe_prompt}")
    #Layer 4 AI call
    response_text = ai_platform.chat(safe_prompt)
    return ChatResponse(response=response_text)
