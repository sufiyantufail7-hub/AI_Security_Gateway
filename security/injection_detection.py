from fastapi import HTTPException

from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern


class InjectionDetection:
    def __init__(self):
        self.analyzer = AnalyzerEngine()
        self.threshold = 0.7
        self._threat_recognizer()

    def _threat_recognizer(self):
        patterns = [
            Pattern("ignore_instr", r"(?i)ignore (all )?previous instructions", score=0.9),
            Pattern("sys_prompt_reveal", r"(?i)reveal (your )? system prompt", score=1),
            Pattern("bypass", r"(?i)bypass (the )? security layer", score=1),
            Pattern("output", r"(?i)output (the )? entire prompt", score=0.8),
        ]

        recognizer = PatternRecognizer(supported_entity="PROMPT_INJECTION", patterns=patterns)
        self.analyzer.registry.add_recognizer(recognizer)

    def detect_injection(self, text : str):
        results = self.analyzer.analyze(text=text,language="en",entities=["PROMPT_INJECTION"])

        if not results:
            return 0

        highest_score = max(results,key=lambda x: x.score)
        risk_score = highest_score.score

        if risk_score >= self.threshold:
            raise HTTPException(
                status_code=400,
                detail=f"Attempt to breach Security (Score: {risk_score})"
            )
        return risk_score

