from langdetect import detect, DetectorFactory
import logging

# Set seed for reproducible results
DetectorFactory.seed = 0
logger = logging.getLogger(__name__)

def detect_language(text: str) -> str:
    """
    Detects the language of the provided text.
    Returns language code (e.g., 'en', 'fr').
    """
    if not text:
        return 'unknown'
    
    try:
        lang = detect(text)
        return lang
    except Exception as e:
        logger.error(f"Language detection failed: {e}")
        return 'unknown'
