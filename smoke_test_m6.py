import logging
import sys
import os
import json

# Add the project root to sys.path
sys.path.append(os.getcwd())

from services.signal_engine.signal_generator import signal_generator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_signal_generation():
    logger.info("Starting Smoke Test for Signal Engine...")

    # Mock high-risk data
    risk_events = [
        {
            "event_id": "evt-123",
            "event_type": "military_escalation",
            "risk_score": 0.85,
            "sentiment_score": -4.2,
            "assets": ["gold", "oil", "equities"]
        },
        {
            "event_id": "evt-456",
            "event_type": "peace_talks",
            "risk_score": 0.20,
            "sentiment_score": 3.5,
            "assets": ["gold", "equities"]
        }
    ]

    for risk_data in risk_events:
        logger.info(f"--- Processing Risk Data for Event {risk_data['event_id']} ---")
        signals = signal_generator.generate_signals(risk_data)
        
        for sig in signals:
            logger.info(f"Generated Signal: {sig['action']} for {sig['asset']} (Confidence: {sig['confidence']})")

    logger.info("Signal Engine Smoke Test Completed.")

if __name__ == "__main__":
    test_signal_generation()
