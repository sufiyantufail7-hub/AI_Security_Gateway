import json
import logging
import os
from datetime import datetime

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    filename="logs/audit.jsonl",
    level=logging.INFO,
    format="%(message)s",
)

logger = logging.getLogger("audit")


def log_request(
    input_id: str,
    original_text: str,
    language: str,
    rule_score: float,
    semantic_score: float,
    pii_entities: list,
    final_risk: float,
    decision: str,
    safe_text: str | None,
    reason_codes: list[str],
    latency_ms: float,
):
    record = {
        "timestamp": datetime.utcnow().isoformat(),
        "input_id": input_id,
        "language": language,
        "rule_score": round(rule_score, 4),
        "semantic_score": round(semantic_score, 4),
        "pii_entities": pii_entities,
        "final_risk": round(final_risk, 4),
        "decision": decision,
        "safe_text": safe_text,
        "reason_codes": reason_codes,
        "latency_ms": round(latency_ms, 2),
    }
    logger.info(json.dumps(record))
    return record