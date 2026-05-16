from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern, RecognizerResult
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig


# ── Context keywords that boost confidence ────────────────────────────────────
CNIC_CONTEXT        = ["cnic", "national", "identity", "id card", "nadra"]
REG_NO_CONTEXT      = ["student", "registration", "reg no", "roll", "id"]
API_KEY_CONTEXT     = ["api", "key", "token", "secret", "credential"]
EMAIL_CONTEXT       = ["email", "mail", "contact", "send to", "reach"]


class ContextBoostRecognizer(PatternRecognizer):
    """PatternRecognizer that boosts score when context keywords are nearby."""

    def __init__(self, supported_entity, patterns, context_words, boost=0.15, **kwargs):
        super().__init__(supported_entity=supported_entity, patterns=patterns, **kwargs)
        self.context_words = context_words
        self.boost = boost

    def analyze(self, text, entities, nlp_artifacts=None):
        results = super().analyze(text, entities, nlp_artifacts)
        text_lower = text.lower()
        if any(w in text_lower for w in self.context_words):
            boosted = []
            for r in results:
                new_score = min(1.0, r.score + self.boost)
                boosted.append(RecognizerResult(r.entity_type, r.start, r.end, new_score))
            return boosted
        return results


class Masking:
    # Per-entity minimum confidence thresholds (customization 4)
    ENTITY_THRESHOLDS = {
        "PERSON":        0.75,
        "EMAIL_ADDRESS": 0.6,
        "PK_CNIC":       0.7,
        "AI_API_KEY":    0.85,
        "REG_NO":        0.7,
        "PHONE_NUMBER":  0.65,
    }

    TARGET_ENTITIES = list(ENTITY_THRESHOLDS.keys())

    def __init__(self):
        self.analyzer  = AnalyzerEngine()
        self.anonymizer = AnonymizerEngine()
        self._register_recognizers()

    def _register_recognizers(self):
        # 1. CNIC  (customization 1 + context boost = customization 2)
        cnic = ContextBoostRecognizer(
            supported_entity="PK_CNIC",
            patterns=[Pattern("cnic", r"\d{5}-\d{7}-\d", score=0.8)],
            context_words=CNIC_CONTEXT,
        )

        # 2. Student registration number  (fixed regex: was [A-Z]2\d{2})
        reg_no = ContextBoostRecognizer(
            supported_entity="REG_NO",
            patterns=[Pattern("reg_no", r"[A-Z]{2}\d{2}-[A-Z]{3}-\d{3}", score=0.8)],
            context_words=REG_NO_CONTEXT,
        )

        # 3. AI / generic API keys  (customization 1 continued)
        api_key = ContextBoostRecognizer(
            supported_entity="AI_API_KEY",
            patterns=[Pattern(
                "api_key",
                r"(AIzaSy[a-zA-Z0-9_-]{33})|((sk-|key-|api-)[a-zA-Z0-9]{20,})",
                score=0.95,
            )],
            context_words=API_KEY_CONTEXT,
        )

        for rec in [cnic, reg_no, api_key]:
            self.analyzer.registry.add_recognizer(rec)

    def analyze(self, text: str) -> list[dict]:
        """Return detected PII entities above per-entity threshold."""
        results = self.analyzer.analyze(text=text, language="en", entities=self.TARGET_ENTITIES)
        filtered = [
            r for r in results
            if r.score >= self.ENTITY_THRESHOLDS.get(r.entity_type, 0.5)
        ]
        return [
            {"type": r.entity_type, "start": r.start, "end": r.end, "score": round(r.score, 3)}
            for r in filtered
        ]

    def mask(self, text: str) -> str:
        """Anonymize PII in text using clear placeholders."""
        results = self.analyzer.analyze(text=text, language="en", entities=self.TARGET_ENTITIES)
        results = [
            r for r in results
            if r.score >= self.ENTITY_THRESHOLDS.get(r.entity_type, 0.5)
        ]
        if not results:
            return text

        operators = {
            "PERSON":        OperatorConfig("replace", {"new_value": "<PERSON>"}),
            "EMAIL_ADDRESS": OperatorConfig("replace", {"new_value": "<EMAIL>"}),
            "PK_CNIC":       OperatorConfig("replace", {"new_value": "<CNIC>"}),
            "AI_API_KEY":    OperatorConfig("replace", {"new_value": "<API_KEY>"}),
            "REG_NO":        OperatorConfig("replace", {"new_value": "<STUDENT_ID>"}),
            "PHONE_NUMBER":  OperatorConfig("replace", {"new_value": "<PHONE>"}),
        }
        return self.anonymizer.anonymize(text=text, analyzer_results=results, operators=operators).text