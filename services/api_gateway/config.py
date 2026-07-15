import os
from dotenv import load_dotenv

load_dotenv()

# API Settings
API_TITLE = "GeoStockLive API Gateway"
API_VERSION = "1.0.0"
DEBUG = os.getenv("DEBUG", "True") == "True"

# Kafka Settings
KAFKA_BROKER = os.getenv("KAFKA_BROKER", "localhost:9092")
KAFKA_TOPICS = ["trading_signals", "risk_scores", "alerts"]

# Redis Settings
REDIS_URL = os.getenv("REDIS_URL")
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
CACHE_TTL_SIGNALS = 5
CACHE_TTL_RISK = 10
CACHE_TTL_EVENTS = 15

# Database Settings
DB_NAME = os.getenv("DB_NAME", "GeoStockLive")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "pgadmin123")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")

# Auth Settings
JWT_SECRET = os.getenv("JWT_SECRET", "super-secret-key-change-in-prod")
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
