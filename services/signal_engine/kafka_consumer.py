import logging
from kafka import KafkaConsumer
import json
from services.signal_engine.config_m6 import KAFKA_BROKER, INPUT_TOPIC
from services.signal_engine.signal_generator import signal_generator
from services.signal_engine.publisher import publisher

from services.utils.kafka_helper import create_consumer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SignalConsumer:
    def __init__(self):
        try:
            self.consumer = create_consumer(INPUT_TOPIC)
        except Exception as e:
            logger.error(f"Signal Engine: Failed to initialize Kafka consumer: {e}")
            self.consumer = None

    def start(self):
        if not self.consumer:
            logger.error("Signal Engine: Consumer not available. Exiting.")
            return
        logger.info(f"Signal Engine Consumer started on topic: {INPUT_TOPIC}")
        for message in self.consumer:
            try:
                risk_data = message.value
                event_id = risk_data.get('event_id', 'unknown')
                logger.info(f"Signal Engine: Consumed risk score for event {event_id}")

                # Generate signals
                signals = signal_generator.generate_signals(risk_data)

                # Publish signals
                if signals:
                    publisher.publish_signals(event_id, signals)
                else:
                    logger.info(f"Signal Engine: No actionable signals for event {event_id}")

            except Exception as e:
                logger.error(f"Signal Engine: Processing error: {e}")

if __name__ == "__main__":
    consumer = SignalConsumer()
    consumer.start()
