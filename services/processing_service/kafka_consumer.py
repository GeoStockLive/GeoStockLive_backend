import json
import logging
from services.utils.kafka_helper import create_consumer
from .config import config

logger = logging.getLogger(__name__)

class Consumer:
    def __init__(self):
        try:
            self.consumer = create_consumer(
                config.INPUT_TOPIC,
                auto_offset_reset='earliest',
                enable_auto_commit=True,
                group_id='processing-service-group'
            )
            logger.info(f"Connected to Kafka consumer, topic: {config.INPUT_TOPIC}")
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
