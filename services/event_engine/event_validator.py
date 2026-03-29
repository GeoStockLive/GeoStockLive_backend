import logging

logger = logging.getLogger(__name__)

VALID_EVENT_TYPES = ['military_escalation', 'sanctions', 'peace_talks', 'trade_war', 'general_news']

def validate_event(event_data: dict) -> dict:
    """
    Validates the event data contract.
    Raises ValueError if validation fails.
    """
    if not event_data.get('event_type') in VALID_EVENT_TYPES:
        raise ValueError(f"Invalid event type: {event_data.get('event_type')}")

    if not event_data.get('countries'):
        # In this system, events must be tied to at least one country or 'Global'
        raise ValueError("No countries specified for the event")

    sentiment = event_data.get('sentiment_score', 0)
    if not (-5 <= sentiment <= 5):
        raise ValueError(f"Sentiment score {sentiment} out of valid range [-5, 5]")

    # Check for mandatory technical fields
    if not event_data.get('article_id'):
        raise ValueError("Missing article_id reference")
        
    return event_data
