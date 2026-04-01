from deep_translator import GoogleTranslator
import logging

logger = logging.getLogger(__name__)

class ContentTranslator:
    def __init__(self):
        # deep-translator doesn't need an instance with state like googletrans
        pass

    def translate_to_english(self, text: str, src_lang: str) -> str:
        """
        Translates text to English if needed.
        """
        if not text or src_lang == 'en' or src_lang == 'unknown':
            return text
        
        try:
            translated = GoogleTranslator(source=src_lang, target='en').translate(text)
            return translated
        except Exception as e:
            logger.error(f"Translation failed: {e}")
            return text # Fallback to original text

translator = ContentTranslator()

