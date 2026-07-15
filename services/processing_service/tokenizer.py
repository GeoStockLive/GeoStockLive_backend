import spacy
import logging
from .config import config

logger = logging.getLogger(__name__)

class Tokenizer:
    def __init__(self):
        import os
        low_mem = os.getenv("LOW_MEMORY_MODE", "true").lower() == "true"
        if low_mem:
            self.nlp = None
            logger.info("Tokenizer: Running in Low Memory Mode. Spacy model loading skipped.")
            return

        try:
            self.nlp = spacy.load(config.SPACY_MODEL)
            logger.info(f"Loaded Spacy model: {config.SPACY_MODEL}")
        except Exception as e:
            logger.error(f"Failed to load Spacy model {config.SPACY_MODEL}: {e}")
            # Fallback to a simple split tokenizer if spacy fails
            self.nlp = None

    def tokenize(self, text: str) -> list:
        """
        Tokenizes text into a list of words.
        """
        if not text:
            return []
        
        if self.nlp:
            try:
                doc = self.nlp(text)
                return [token.text for token in doc if not token.is_punct and not token.is_space]
            except Exception as e:
                logger.error(f"Spacy tokenization failed: {e}")
        
        # Simple fallback
        return text.split()

tokenizer = Tokenizer()
