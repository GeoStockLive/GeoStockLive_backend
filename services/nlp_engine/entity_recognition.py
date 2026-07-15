import spacy
import logging
from services.country_standardization import standardize_country_name

logger = logging.getLogger(__name__)

class EntityRecognizer:
    def __init__(self, model="en_core_web_sm"):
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
        if not text or not self.nlp:
            return {"countries": [], "leaders": [], "commodities": []}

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
            return {"countries": [], "leaders": [], "commodities": []}

entity_recognizer = EntityRecognizer()
