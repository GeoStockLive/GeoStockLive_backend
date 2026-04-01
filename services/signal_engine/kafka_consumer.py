import logging
from kafka import KafkaConsumer
import json
from services.signal_engine.config_m6 import KAFKA_BROKER, INPUT_TOPIC
from services.signal_engine.signal_generator import signal_generator
from services.signal_engine.publisher import publisher

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SignalConsumer:
    def __init__(self):
        self.consumer = KafkaConsumer(
            INPUT_TOPIC,
            bootstrap_servers=KAFKA_BROKER,
            value_deserializer=lambda x: json.loads(x.decode('utf-8'))
        )

    def start(self):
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
