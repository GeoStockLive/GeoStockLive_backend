import logging
import sys
import os

# Add the project root to sys.path
sys.path.append(os.getcwd())

from services.risk_engine.risk_calculator import risk_calculator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_ml_risk_calculation():
    logger.info("Starting Smoke Test for ML Risk Engine...")

    # Mock event data
    test_events = [
        {
            "event_type": "military_escalation",
            "sentiment_score": -4.5,
            "countries": ["Ukraine", "Russia"],
            "description": "Explosions reported in multiple cities."
        },
        {
            "event_type": "peace_talks",
            "sentiment_score": 3.2,
            "countries": ["Israel", "Palestine"],
            "description": "Ceasefire agreement signed."
        },
        {
            "event_type": "economic_sanctions",
            "sentiment_score": -2.0,
            "countries": ["Iran"],
            "description": "New economic sanctions imposed on central bank."
        }
    ]

    for event in test_events:
        risk_score = risk_calculator.calculate_risk_score(event)
        logger.info(f"Event: {event['event_type']} | Sentiment: {event['sentiment_score']} | Predicted Risk: {risk_score}")

    logger.info("Smoke Test Completed.")

if __name__ == "__main__":
    test_ml_risk_calculation()
