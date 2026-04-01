import logging
import sys
import os

# Add the project root to sys.path
sys.path.append(os.getcwd())

from services.alert_service.alert_rules import should_trigger_alert
from services.alert_service.alert_generator import generate_alert_message
from services.alert_service.notifiers.channels import (
    send_email_alert, send_telegram_alert, send_websocket_alert
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_alert_pipeline():
    logger.info("Starting Smoke Test for Alert Engine...")

    # Mock high-risk event summary
    high_risk_event = {
        "event_id": "evt-999",
        "country": "Taiwan",
        "event_type": "military_escalation",
        "risk_score": 0.88,
        "signals": [
            {"asset": "gold", "action": "BUY", "confidence": 0.85},
            {"asset": "equities", "action": "SELL", "confidence": 0.79}
        ]
    }

    # Mock low-risk event
    low_risk_event = {
        "event_id": "evt-111",
        "country": "Germany",
        "event_type": "trade_agreement",
        "risk_score": 0.2,
        "signals": [
            {"asset": "equities", "action": "BUY", "confidence": 0.4}
        ]
    }

    test_events = [high_risk_event, low_risk_event]

    for event in test_events:
        logger.info(f"--- Testing Event {event['event_id']} ({event['event_type']}) ---")
        if should_trigger_alert(event):
            logger.info("Condition Met: Generating Alert...")
            alert = generate_alert_message(event)
            
            # Verify notification delivery (mocks)
            send_email_alert(alert)
            send_telegram_alert(alert)
            send_websocket_alert(alert)
        else:
            logger.info("Condition Not Met: No alert sent.")

    logger.info("Alert Engine Smoke Test Completed.")

if __name__ == "__main__":
    test_alert_pipeline()
