import logging

logger = logging.getLogger(__name__)

# Predefined rules for event classification
EVENT_RULES = {
    "military_escalation": ["attack", "bomb", "airstrike", "war", "invasion", "missile", "troop", "conflict"],
    "sanctions": ["sanction", "ban", "restriction", "tariff", "embargo", "blacklist"],
    "peace_talks": ["agreement", "peace", "ceasefire", "diplomacy", "treaty", "negotiation"],
    "trade_war": ["trade war", "export control", "import ban", "economic sanctions"]
}

class EventClassifier:
    def classify_event(self, article_data: dict) -> str:
        """
        Classifies the article into an event type based on keyword matching.
        """
        text = article_data.get('clean_text', '').lower()
        if not text:
            return "unknown"

        try:
            for event_type, keywords in EVENT_RULES.items():
                for keyword in keywords:
                    if keyword in text:
                        return event_type
            
            return "general_news"
        except Exception as e:
            logger.error(f"Event classification failed: {e}")
            return "unknown"

event_classifier = EventClassifier()
