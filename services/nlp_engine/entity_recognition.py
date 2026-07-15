import spacy
import logging
import os
from services.country_standardization import standardize_country_name

logger = logging.getLogger(__name__)

class EntityRecognizer:
    def __init__(self, model="en_core_web_sm"):
        # If LOW_MEMORY_MODE is enabled, skip spacy loading to save RAM
        low_mem = os.getenv("LOW_MEMORY_MODE", "true").lower() == "true"
        if low_mem:
            self.nlp = None
            logger.info("NLP Engine: Running in Low Memory Mode. Spacy model loading skipped.")
            return

        try:
            self.nlp = spacy.load(model)
            logger.info(f"NLP Engine: Loaded model {model}")
        except Exception as e:
            logger.error(f"NLP Engine: Failed to load Spacy model {model}: {e}")
            self.nlp = None

    def extract_entities(self, article_data: dict) -> dict:
        """
        Extracts entities from article text.
        """
        text = article_data.get('clean_text') or article_data.get('content', '')
        if not text:
            return {"countries": [], "leaders": [], "commodities": []}

        if self.nlp:
            try:
                doc = self.nlp(text)
                entities = {"countries": [], "leaders": [], "commodities": []}
                
                for ent in doc.ents:
                    if ent.label_ == "GPE":  # Geopolitical entities
                        standardized_country = standardize_country_name(ent.text)
                        entities["countries"].append(standardized_country)
                    elif ent.label_ == "PERSON" or ent.label_ == "ORG":
                        # For simplicity, we treat ORG/PERSON as potential leaders/interest groups
                        entities["leaders"].append(ent.text)
                
                # Deduplicate and return
                entities["countries"] = list(set(entities["countries"]))
                entities["leaders"] = list(set(entities["leaders"]))
                return entities
            except Exception as e:
                logger.error(f"Entity extraction failed: {e}")

        # Fallback keyword-based entity extraction to run in low-memory environments
        from services.country_standardization import COUNTRY_ALIASES
        import re
        entities = {"countries": [], "leaders": [], "commodities": []}
        text_lower = text.lower()
        
        # 1. Match countries/regions
        for alias, standardized in COUNTRY_ALIASES.items():
            pattern = r'\b' + re.escape(alias) + r'\b'
            if re.search(pattern, text_lower):
                entities["countries"].append(standardized)
        
        # 2. Extract leaders or organizations if present in text
        leaders_keywords = ["biden", "putin", "xi jinping", "trump", "modi", "netanyahu", "zelensky"]
        for leader in leaders_keywords:
            if leader in text_lower:
                entities["leaders"].append(leader.title())
        
        entities["countries"] = list(set(entities["countries"]))
        entities["leaders"] = list(set(entities["leaders"]))
        return entities

entity_recognizer = EntityRecognizer()
