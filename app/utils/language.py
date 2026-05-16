from langdetect import detect, LangDetectException
from deep_translator import GoogleTranslator


def detect_language(text: str) -> str:
    """Detects language code of input text. Returns 'en' on failure."""
    try:
        return detect(text)
    except LangDetectException:
        return "en"


def translate_to_english(text: str, source_lang: str) -> str:
    """Translates text to English if not already English."""
    if source_lang == "en":
        return text
    try:
        return GoogleTranslator(source="auto", target="en").translate(text)
    except Exception:
        return text  # fallback: return original if translation fails