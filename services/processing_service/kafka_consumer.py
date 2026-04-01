import json
import logging
from kafka import KafkaConsumer
from .config import config

logger = logging.getLogger(__name__)

class Consumer:
    def __init__(self):
        try:
            self.consumer = KafkaConsumer(
                config.INPUT_TOPIC,
                bootstrap_servers=config.KAFKA_BOOTSTRAP_SERVERS,
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                auto_offset_reset='earliest',
                enable_auto_commit=True,
                group_id='processing-service-group'
            )
            logger.info(f"Connected to Kafka consumer at {config.KAFKA_BOOTSTRAP_SERVERS}, topic: {config.INPUT_TOPIC}")
        except Exception as e:
            logger.error(f"Failed to initialize Kafka consumer: {e}")
            self.consumer = None

    def start_consuming(self, process_callback):
        """
        Starts consuming messages and calls the callback for each article.
        """
        if not self.consumer:
            logger.error("Kafka consumer not initialized. Cannot start.")
            return

        logger.info("Started consuming messages...")
        try:
            for message in self.consumer:
                article = message.value
                logger.info(f"Received article {article.get('id')} for processing")
                process_callback(article)
        except Exception as e:
            logger.error(f"Error in consumer loop: {e}")

consumer = Consumer()
