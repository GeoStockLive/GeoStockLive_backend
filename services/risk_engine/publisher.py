import json
import logging
import psycopg2
# Reuse config from event engine
try:
    from services.event_engine.config_m4 import event_config
except ImportError:
    from .config_m5_mock import event_config

from kafka import KafkaProducer

logger = logging.getLogger(__name__)

class Publisher:
    def __init__(self):
        try:
            self.producer = KafkaProducer(
                bootstrap_servers=getattr(event_config, 'KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092'),
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                acks='all',
                retries=3
            )
            logger.info("Risk Engine: Kafka Producer initialized.")
        except Exception as e:
            logger.error(f"Risk Engine: Failed to initialize Kafka producer: {e}")
            self.producer = None

    def store_risk_score(self, event_id: str, country: str, risk_score: float, timestamp: str):
        """
        Stores computed risk scores in PostgreSQL.
        """
        try:
            conn = psycopg2.connect(
                dbname=getattr(event_config, 'DB_NAME', 'geotrade'),
                user=getattr(event_config, 'DB_USER', 'admin'),
                password=getattr(event_config, 'DB_PASSWORD', 'secret'),
                host=getattr(event_config, 'DB_HOST', 'localhost'),
                port=getattr(event_config, 'DB_PORT', 5432)
            )
            with conn.cursor() as cursor:
                insert_query = """
                INSERT INTO risk_scores (country, risk_score, primary_event_id, last_updated)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (country) DO UPDATE
                SET risk_score = EXCLUDED.risk_score,
                    primary_event_id = EXCLUDED.primary_event_id,
                    last_updated = EXCLUDED.last_updated;
                """
                cursor.execute(insert_query, (country, risk_score, event_id, timestamp))
                conn.commit()
                conn.close()
            logger.info(f"Risk Engine: Stored risk score for event {event_id}")
        except Exception as e:
            logger.error(f"Risk Engine: Database storage failure: {e}")

    def publish(self, event_data: dict, risk_score: float):
        """
        Publishes the risk score to 'risk_scores' Kafka topic.
        """
        if not self.producer:
            return

        payload = {
            "event_id": event_data['event_id'],
            "country": event_data['countries'][0] if event_data.get('countries') else "Global",
            "risk_score": risk_score,
            "last_updated": event_data.get('event_time', datetime.utcnow().isoformat()),
            "sentiment_score": event_data.get('sentiment_score', 0),
            "event_type": event_data.get('event_type', 'unknown'),
            "assets": event_data.get('assets', [])
        }
        
        try:
            self.producer.send('risk_scores', value=payload)
            self.producer.flush()
            logger.info(f"Risk Engine: Published risk score for {payload['country']}")
        except Exception as e:
            logger.error(f"Risk Engine: Kafka publishing failure: {e}")

from datetime import datetime
publisher = Publisher()
