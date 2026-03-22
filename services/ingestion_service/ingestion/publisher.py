import json
import logging
from kafka import KafkaProducer
from services.ingestion_service.config import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Publisher:
    def __init__(self):
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=config.KAFKA_BOOTSTRAP_SERVERS,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                acks='all',
                retries=3,
                max_in_flight_requests_per_connection=1
            )
            logger.info(f"Connected to Kafka at {config.KAFKA_BOOTSTRAP_SERVERS}")
        except Exception as e:
            logger.error(f"Failed to initialize Kafka producer: {e}")
            self.producer = None

    def publish(self, message: dict):
        # ---------------------------------------------------------
        # Terminal Output for Live Testing
        # ---------------------------------------------------------
        print("\n" + "="*50)
        print(f"🚀 PUBLISHING TO KAFKA TOPIC: {config.KAFKA_TOPIC}")
        print("="*50)
        print(json.dumps(message, indent=2))
        print("="*50 + "\n")

        if not self.producer:
            logger.error("Kafka producer not initialized. Message dropped.")
            return

        try:

            future = self.producer.send(config.KAFKA_TOPIC, value=message)
            # Asynchronous delivery reporting
            future.add_callback(self._on_success)
            future.add_errback(self._on_error, message)
        except Exception as e:
            logger.error(f"Error publishing to Kafka: {e}")

    def _on_success(self, record_metadata):
        pass # Message delivered

    def _on_error(self, excp, message):
        logger.error(f"Failed to publish message: {excp} | Message ID: {message.get('id')}")

    def flush(self):
        if self.producer:
            self.producer.flush()

publisher = Publisher()
