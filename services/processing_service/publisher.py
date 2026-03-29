import json
import logging
from kafka import KafkaProducer
from .config import config

logger = logging.getLogger(__name__)

class Publisher:
    def __init__(self):
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=config.KAFKA_BOOTSTRAP_SERVERS,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                acks='all',
                retries=config.MAX_RETRIES,
                max_in_flight_requests_per_connection=1
            )
            logger.info(f"Connected to Kafka producer at {config.KAFKA_BOOTSTRAP_SERVERS}")
        except Exception as e:
            logger.error(f"Failed to initialize Kafka producer: {e}")
            self.producer = None

    def publish(self, article_data: dict):
        """
        Publishes processed article data to the output Kafka topic.
        """
        if not self.producer:
            logger.error("Kafka producer not initialized. Cannot publish.")
            return

        try:
            logger.info(f"Publishing processed article {article_data.get('id')} to {config.OUTPUT_TOPIC}")
            future = self.producer.send(config.OUTPUT_TOPIC, value=article_data)
            # Add callbacks if needed
            future.add_callback(self._on_success)
            future.add_errback(self._on_error, article_data.get('id'))
        except Exception as e:
            logger.error(f"Error publishing article {article_data.get('id')} to Kafka: {e}")

    def _on_success(self, record_metadata):
        logger.debug(f"Article successfully published to {record_metadata.topic}")

    def _on_error(self, excp, article_id):
        logger.error(f"Failed to publish article {article_id}: {excp}")

    def flush(self):
        if self.producer:
            self.producer.flush()

publisher = Publisher()
