import logging
import psycopg2
from kafka import KafkaProducer
import json
from services.signal_engine.config_m6 import (
    KAFKA_BROKER, OUTPUT_TOPIC, DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT
)

logger = logging.getLogger(__name__)

class Publisher:
    def __init__(self):
        self.producer = KafkaProducer(
            bootstrap_servers=KAFKA_BROKER,
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
        self.conn = psycopg2.connect(
            dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT
        )
        self._init_db()

    def _init_db(self):
        try:
            with self.conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS trading_signals (
                        id SERIAL PRIMARY KEY,
                        event_id VARCHAR(50),
                        asset VARCHAR(20),
                        action VARCHAR(10),
                        confidence FLOAT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)
                self.conn.commit()
        except Exception as e:
            logger.error(f"Signal Engine: DB Init failed: {e}")

    def publish_signals(self, event_id: str, signals: list):
        for sig in signals:
            try:
                # 1. Publish to Kafka
                message = {
                    "event_id": event_id,
                    "asset": sig["asset"],
                    "action": sig["action"],
                    "confidence": sig["confidence"]
                }
                self.producer.send(OUTPUT_TOPIC, message)
                
                # 2. Store in Database
                with self.conn.cursor() as cur:
                    cur.execute("""
                        INSERT INTO trading_signals (event_id, asset, action, confidence)
                        VALUES (%s, %s, %s, %s)
                    """, (event_id, sig["asset"], sig["action"], sig["confidence"]))
                self.conn.commit()
                
                logger.info(f"Signal Engine: Published {sig['action']} for {sig['asset']}")
            except Exception as e:
                logger.error(f"Signal Engine: Publish failed for {sig['asset']}: {e}")

publisher = Publisher()
