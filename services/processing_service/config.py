import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    KAFKA_BOOTSTRAP_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
    INPUT_TOPIC = os.getenv('KAFKA_INPUT_TOPIC', 'news_articles')
    OUTPUT_TOPIC = os.getenv('KAFKA_OUTPUT_TOPIC', 'processed_articles')
    
    # NLP Settings
    SPACY_MODEL = os.getenv('SPACY_MODEL', 'en_core_web_sm')
    
    # Retry Settings
    MAX_RETRIES = 3

config = Config()
