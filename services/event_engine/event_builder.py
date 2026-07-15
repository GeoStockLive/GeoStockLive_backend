import uuid
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

def build_event(nlp_data: dict) -> dict:
    """
    Standardizes the event data structure for Module 4.
    If 'event_id' is missing from NLP data, it generates one.
    Ensures 'source_count' is initialized.
    """
    event = {
        "event_id": nlp_data.get("event_id", str(uuid.uuid4())),
        "article_id": nlp_data.get("article_id"),
        "title": nlp_data.get("title", "Untitled Event"),
        "content": nlp_data.get("content", ""),
        "source_id": nlp_data.get("source_id", 1),
        "event_type": nlp_data.get("event_type"),
        "countries": nlp_data.get("countries", []),
        "assets": nlp_data.get("assets", []),
        "sentiment_score": nlp_data.get("sentiment_score", 0),
        "event_time": nlp_data.get("event_time", datetime.utcnow().isoformat() + "Z"),
        "source_count": nlp_data.get("source_count", 1)
    }
    return event
