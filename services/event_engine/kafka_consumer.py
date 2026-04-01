import json
import logging
from kafka import KafkaConsumer
from .config_m4 import event_config
from .event_builder import build_event
from .event_validator import validate_event
from .event_repository import event_repository
from .publisher import publisher

logger = logging.getLogger(__name__)

class EventWorker:
    def __init__(self):
        try:
            self.consumer = KafkaConsumer(
                event_config.INPUT_TOPIC,
                bootstrap_servers=event_config.KAFKA_BOOTSTRAP_SERVERS,
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                auto_offset_reset='earliest',
                enable_auto_commit=True,
                group_id='event-engine-group'
            )
            logger.info(f"Event Engine: Listening for events from {event_config.INPUT_TOPIC}")
        except Exception as e:
            logger.error(f"Event Engine: Failed to initialize Kafka consumer: {e}")
            self.consumer = None

    def process_event(self, nlp_data: dict):
        """
        Orchestration pipeline: Validate → Build → Store → Publish
        """
        try:
            # 1. Validate
            validated_data = validate_event(nlp_data)
            
            # 2. Build Event (Ensures IDs and structure)
            event = build_event(validated_data)
            
            # 3. Store in Database
            event_id = event_repository.store_event(event)
            logger.info(f"Event Engine: Stored event {event_id}")
            
            # 4. Success: Publish to Risk Engine
            publisher.publish(event)
            
        except ValueError as ve:
            logger.warning(f"Event Engine: Discarding invalid event: {ve}")
        except Exception as e:
            logger.error(f"Event Engine: Error in event processing pipeline: {e}")

    def start(self):
        if not self.consumer:
            logger.error("Event Engine: Consumer not available. Exiting.")
            return

        logger.info("Event Engine: Worker started.")
        try:
            for message in self.consumer:
                self.process_event(message.value)
        except Exception as e:
            logger.error(f"Event Engine: Error in consumer loop: {e}")

    def stop(self):
        logger.info("Event Engine: Closing resources")
        publisher.flush()
        event_repository.close()

if __name__ == "__main__":
    worker = EventWorker()
    worker.start()
