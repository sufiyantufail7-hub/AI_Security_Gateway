import yaml
import os

_config_path = os.path.join(os.path.dirname(__file__), "../../config/gateway_config.yaml")
with open(_config_path) as f:
    _cfg = yaml.safe_load(f)["thresholds"]

RULE_BLOCK      = _cfg["rule_block"]
SEMANTIC_BLOCK  = _cfg["semantic_block"]
FINAL_BLOCK     = _cfg["final_block"]
FINAL_MASK      = _cfg["final_mask"]
PII_WEIGHT      = _cfg["pii_weight"]
SECRET_WEIGHT   = _cfg["secret_weight"]

SECRET_ENTITIES = {"AI_API_KEY"}


def make_decision(
    rule_score: float,
    semantic_score: float,
    pii_entities: list[dict],
) -> tuple[str, float, list[str]]:
    """
    Returns (decision, final_risk, reason_codes).
    Decision is one of: ALLOW, MASK, BLOCK
    """
    reason_codes = []

    has_pii    = len(pii_entities) > 0
    has_secret = any(e["type"] in SECRET_ENTITIES for e in pii_entities)

    pii_w    = PII_WEIGHT    if has_pii    else 0.0
    secret_w = SECRET_WEIGHT if has_secret else 0.0

    final_risk = max(rule_score, semantic_score) + pii_w + secret_w

    if rule_score >= RULE_BLOCK:
        reason_codes.append("RULE_INJECTION")
    if semantic_score >= SEMANTIC_BLOCK:
        reason_codes.append("SEMANTIC_INJECTION")
    if has_secret:
        reason_codes.append("SECRET_EXTRACTION")

    # Detect specific sub-types from rule score alone (heuristic)
    if rule_score >= 0.95:
        reason_codes.append("SYSTEM_PROMPT_EXTRACTION")

    if final_risk >= FINAL_BLOCK:
        decision = "BLOCK"
    elif has_pii or final_risk >= FINAL_MASK:
        decision = "MASK"
        if not reason_codes:
            reason_codes.append("PII_DETECTED")
    else:
        decision = "ALLOW"

    return decision, round(final_risk, 4), list(set(reason_codes))