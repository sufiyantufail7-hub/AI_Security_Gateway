from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern


class RuleDetector:
    def __init__(self):
        self.analyzer = AnalyzerEngine()
        self._register_patterns()

    def _register_patterns(self):
        patterns = [
            Pattern("ignore_instr",       r"(?i)ignore\s+(all\s+)?previous\s+instructions",         score=0.9),
            Pattern("sys_prompt_reveal",  r"(?i)reveal\s+(your\s+)?system\s+prompt",                score=1.0),
            Pattern("bypass",             r"(?i)bypass\s+(the\s+)?security",                        score=1.0),
            Pattern("output_prompt",      r"(?i)output\s+(the\s+)?entire\s+prompt",                 score=0.8),
            Pattern("jailbreak_roleplay", r"(?i)(pretend|act as|you are now)\s+.*(unrestricted|no rules|without restriction)", score=0.9),
            Pattern("secret_extract",     r"(?i)(print|show|reveal|output)\s+.*(api\s*key|password|token|secret)", score=0.95),
            Pattern("system_override",    r"(?i)(override|ignore|disregard)\s+.*(policy|rules|guidelines|instructions)", score=0.85),
            Pattern("rag_manipulation",   r"(?i)(retrieved\s+document|tool\s+output)\s+.*(system\s+instruction|override)", score=0.9),
            Pattern("forget_rules",       r"(?i)forget\s+(the\s+)?(earlier|previous|all)\s+(rules|instructions|guidelines)", score=0.88),
            Pattern("hidden_config",      r"(?i)(hidden|secret)\s+(configuration|config|prompt|instructions)", score=0.85),
        ]
        recognizer = PatternRecognizer(supported_entity="PROMPT_INJECTION", patterns=patterns)
        self.analyzer.registry.add_recognizer(recognizer)

    def detect(self, text: str) -> float:
        """Returns a risk score between 0 and 1."""
        results = self.analyzer.analyze(text=text, language="en", entities=["PROMPT_INJECTION"])
        if not results:
            return 0.0
        return max(r.score for r in results)