import json
import logging
from kafka import KafkaConsumer
from .config_m4 import event_config
from .country_risk_model import calculate_country_risk
from .region_risk_model import calculate_region_risk
from .publisher import publisher

logger = logging.getLogger(__name__)

class RiskWorker:
    def __init__(self):
        try:
            self.consumer = KafkaConsumer(
                'events', # Consume from Event Engine output
                bootstrap_servers=getattr(event_config, 'KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092'),
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                auto_offset_reset='earliest',
                enable_auto_commit=True,
                group_id='risk-engine-group'
            )
            logger.info("Risk Engine: Subscribed to 'events' topic.")
        except Exception as e:
            logger.error(f"Risk Engine: Kafka connection error: {e}")
            self.consumer = None

    def process_event(self, event_data: dict):
        """
        Orchestration pipeline: Calculate Risk → Store → Publish
        """
        try:
            # 1. Calculate Country Risk
            country_risk = calculate_country_risk(event_data)
            
            # 2. Refine with Region Risk (Optional but implemented)
            countries = event_data.get('countries', [])
            country = countries[0] if countries else 'Global'
            final_risk = calculate_region_risk(country, country_risk)
            
            logger.info(f"Risk Engine: Final Risk Score for {country}: {final_risk}")
            
            # 3. Store and Publish
            publisher.store_risk_score(
                event_data['event_id'],
                country,
                final_risk,
                event_data.get('event_time', '')
            )
            publisher.publish(event_data, final_risk)
            
        except Exception as e:
            logger.error(f"Risk Engine: Pipeline failure for event {event_data.get('event_id', 'unknown')}: {e}")

    def start(self):
        if not self.consumer:
            logger.error("Risk Engine: Consumer not available. Exiting.")
            return

        logger.info("Risk Engine: Worker started.")
        try:
            for message in self.consumer:
                self.process_event(message.value)
        except Exception as e:
            logger.error(f"Risk Engine: Error in consumer loop: {e}")

    def stop(self):
        logger.info("Risk Engine: Shutting down.")
        publisher.producer.flush()

if __name__ == "__main__":
    worker = RiskWorker()
    worker.start()
