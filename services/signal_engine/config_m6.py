import os
from dotenv import load_dotenv

load_dotenv()

# Kafka Settings
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
INPUT_TOPIC = "risk_scores"
OUTPUT_TOPIC = "trading_signals"

# Database Settings
DB_NAME = os.getenv("DB_NAME", "geostocklive")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "password")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")

# Signal Thresholds
HIGH_RISK_THRESHOLD = 0.7
LOW_RISK_THRESHOLD = 0.3
NEUTRAL_SENTIMENT_RANGE = (-1.0, 1.0)
