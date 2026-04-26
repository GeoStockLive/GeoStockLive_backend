import os
from dotenv import load_dotenv

load_dotenv()

class EventConfig:
    KAFKA_BOOTSTRAP_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
    INPUT_TOPIC = os.getenv('KAFKA_EVENTS_TOPIC', 'events')
    OUTPUT_TOPIC = os.getenv('KAFKA_RISK_TOPIC', 'risk_scores')
    
    # Database Settings
    DB_NAME = os.getenv('DB_NAME', 'GeoStockLive')
    DB_USER = os.getenv('DB_USER', 'postgres')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'pgadmin123')
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = os.getenv('DB_PORT', '5432')

event_config = EventConfig()
