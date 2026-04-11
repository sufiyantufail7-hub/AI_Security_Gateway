from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern
from presidio_anonymizer import AnonymizerEngine


class Masking:
    def __init__(self):
        self.analyzer = AnalyzerEngine()
        self.anonymizer = AnonymizerEngine()

        self._custom_recognizers()

    def _custom_recognizers(self):
        cnic_pattern = Pattern(name="cnic_pattern", regex=r"\d{5}-\d{7}-\d", score=0.8)
        cnic_recognizer = PatternRecognizer(supported_entity="PK_CNIC", patterns=[cnic_pattern])

        reg_no_pattern = Pattern(name="reg_no_pattern", regex=r"[A-Z]2\d{2}-[A-Z]{3}-\d{3}", score=0.8)
        reg_no_recognizer = PatternRecognizer(supported_entity="REG_NO", patterns=[reg_no_pattern])

        api_key_pattern = Pattern(name="api_key_pattern",
                                  regex=r"(AIzaSy[a-zA-Z0-9_-]{33})|((sk-|key-|api-)[a-zA-Z0-9]{20,})", score=0.95
                                  )
        api_key_recognizer = PatternRecognizer(supported_entity="AI_API_KEY", patterns=[api_key_pattern])

        self.analyzer.registry.add_recognizer(cnic_recognizer)
        self.analyzer.registry.add_recognizer(reg_no_recognizer)
        self.analyzer.registry.add_recognizer(api_key_recognizer)

    def mask(self, text: str) -> str:
        target_entities = ["PERSON", "EMAIL_ADDRESS", "PK_CNIC", "AI_API_KEY", "REG_NO"]
        results = self.analyzer.analyze(text=text, language='en', entities=target_entities)

        anonymized_result = self.anonymizer.anonymize(
            text=text,
            analyzer_results=results
        )
        return anonymized_result.text
