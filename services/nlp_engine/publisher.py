import json
import logging
from kafka import KafkaProducer
from .config_m3 import nlp_config

logger = logging.getLogger(__name__)

class Publisher:
    def __init__(self):
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=nlp_config.KAFKA_BOOTSTRAP_SERVERS,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                acks='all',
                retries=3,
                max_in_flight_requests_per_connection=1
            )
            logger.info(f"NLP Engine: Connected to Kafka producer at {nlp_config.KAFKA_BOOTSTRAP_SERVERS}")
        except Exception as e:
            logger.error(f"NLP Engine: Failed to initialize Kafka producer: {e}")
            self.producer = None

    def publish(self, event_data: dict):
        """
        Publishes processed event data to the 'events' Kafka topic.
        """
        if not self.producer:
            logger.error("NLP Engine: Kafka producer not initialized. Cannot publish.")
            return

        try:
            topic = nlp_config.OUTPUT_TOPIC
            logger.info(f"NLP Engine: Publishing event for article {event_data.get('article_id')} to {topic}")
            future = self.producer.send(topic, value=event_data)
            future.add_callback(self._on_success)
            future.add_errback(self._on_error, event_data.get('event_id'))
        except Exception as e:
            logger.error(f"NLP Engine: Error publishing event: {e}")

    def _on_success(self, record_metadata):
        logger.debug(f"NLP Engine: Message successfully published to {record_metadata.topic}")

    def _on_error(self, excp, event_id):
        logger.error(f"NLP Engine: Failed to publish event {event_id}: {excp}")

    def flush(self):
        if self.producer:
            self.producer.flush()

publisher = Publisher()
