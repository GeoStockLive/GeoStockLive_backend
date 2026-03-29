import os
from dotenv import load_dotenv

load_dotenv()

class NLPConfig:
    KAFKA_BOOTSTRAP_SERVERS = os.getenv('KAFKA_BOOTSTRAP_SERVERS', 'localhost:9092')
    INPUT_TOPIC = os.getenv('KAFKA_PROCESSED_TOPIC', 'processed_articles')
    OUTPUT_TOPIC = os.getenv('KAFKA_EVENTS_TOPIC', 'events')
    
    # NLP Settings
    SPACY_MODEL = os.getenv('SPACY_MODEL', 'en_core_web_sm')

nlp_config = NLPConfig()
