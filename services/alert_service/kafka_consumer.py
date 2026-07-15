import logging
import json
import time
from kafka import KafkaConsumer
from services.alert_service.config_m7 import KAFKA_BROKER, INPUT_TOPIC
from services.alert_service.alert_rules import should_trigger_alert
from services.alert_service.alert_generator import generate_alert_message
from services.alert_service.notifiers.channels import (
    send_email_alert, send_telegram_alert, send_websocket_alert
)

from services.utils.kafka_helper import create_consumer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AlertConsumer:
    def __init__(self):
        try:
            self.consumer = create_consumer(INPUT_TOPIC)
        except Exception as e:
            logger.error(f"Alert Engine: Failed to initialize Kafka consumer: {e}")
            self.consumer = None
        self.event_buffer = {} # Grouping signals by event_id

    def process_event(self, event_id: str):
        """
        Processes a group of signals for a single event.
        """
        event_summary = self.event_buffer.get(event_id)
        if not event_summary:
            return

        if should_trigger_alert(event_summary):
            logger.info(f"Triggering Alert for event {event_id}")
            alert = generate_alert_message(event_summary)
            
            # Send via all channels
            send_email_alert(alert)
            send_telegram_alert(alert)
            send_websocket_alert(alert)
        else:
            logger.info(f"Event {event_id} did not meet alert thresholds.")
        
        # Cleanup
        del self.event_buffer[event_id]

    def start(self):
        if not self.consumer:
            logger.error("Alert Engine: Consumer not available. Exiting.")
            return
        logger.info(f"Alert Engine Consumer listening on {INPUT_TOPIC}")
        for message in self.consumer:
            try:
                signal_data = message.value
                event_id = signal_data.get('event_id', 'unknown')
                
                # Buffer and group signals
                if event_id not in self.event_buffer:
                    self.event_buffer[event_id] = {
                        "event_id": event_id,
                        "risk_score": signal_data.get('confidence', 0.5), # From M6
                        "country": signal_data.get('country', 'Unknown'),
                        "event_type": signal_data.get('event_type', 'trade'),
                        "signals": []
                    }
                
                self.event_buffer[event_id]["signals"].append(signal_data)
                
                # In a real system, we'd wait a few ms or count signals.
                # For now, we'll process if we have a signal.
                # In production, use a timer to "flush" the buffer.
                self.process_event(event_id)

            except Exception as e:
                logger.error(f"Alert Engine: Processing error: {e}")

if __name__ == "__main__":
    consumer = AlertConsumer()
    consumer.start()
