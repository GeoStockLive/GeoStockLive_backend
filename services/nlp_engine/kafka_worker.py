import json
import logging
import uuid
from datetime import datetime
from kafka import KafkaConsumer
from .config_m3 import nlp_config
from .entity_recognition import entity_recognizer
from .event_classifier import event_classifier
from .sentiment_engine import sentiment_engine
from .asset_mapper import asset_mapper
from .country_mapper import country_mapper
from .publisher import publisher

logger = logging.getLogger(__name__)

class NLPWorker:
    def __init__(self):
        try:
            self.consumer = KafkaConsumer(
                nlp_config.INPUT_TOPIC,
                bootstrap_servers=nlp_config.KAFKA_BOOTSTRAP_SERVERS,
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                auto_offset_reset='earliest',
                enable_auto_commit=True,
                group_id='nlp-engine-group'
            )
            logger.info(f"NLP Engine: Connected to Kafka consumer at {nlp_config.KAFKA_BOOTSTRAP_SERVERS}, topic: {nlp_config.INPUT_TOPIC}")
        except Exception as e:
            logger.error(f"NLP Engine: Failed to initialize Kafka consumer: {e}")
            self.consumer = None

    def process_article(self, article_data: dict):
        """
        Runs the NLP pipeline on a processed article.
        """
        article_id = article_data.get('id', 'unknown')
        logger.info(f"NLP Engine: Processing article {article_id}")
        
        try:
            # 1. Entity Extraction
            entities = entity_recognizer.extract_entities(article_data)
            
            # 2. Event Classification
            event_type = event_classifier.classify_event(article_data)
            
            # 3. Sentiment Scoring
            sentiment = sentiment_engine.calculate_sentiment(article_data)
            
            # 4. Asset Mapping
            assets = asset_mapper.map_assets(event_type)
            
            # 5. Region Enrichment (using first country found)
            countries = entities.get('countries', [])
            
            # 6. Construct Event data
            event_id = str(uuid.uuid4())
            timestamp = datetime.utcnow().isoformat() + "Z"
            
            event_data = {
                "event_id": event_id,
                "article_id": article_id,
                "title": article_data.get('title', 'Untitled Event'),
                "content": article_data.get('content', ''),
                "source_id": article_data.get('source_id', 1), # Default to Reuters for now
                "event_type": event_type,
                "countries": countries,
                "assets": assets,
                "sentiment_score": sentiment,
                "event_time": timestamp
            }
            
            # 7. Publish Event
            publisher.publish(event_data)
            
        except Exception as e:
            logger.error(f"NLP Engine: Error processing article {article_id}: {e}")

    def start(self):
        """
        Starts the worker loop.
        """
        if not self.consumer:
            logger.error("NLP Engine: Consumer not initialized. Cannot start worker.")
            return

        logger.info("NLP Engine: Worker started. Listening for messages...")
        try:
            for message in self.consumer:
                article = message.value
                self.process_article(article)
        except Exception as e:
            logger.error(f"NLP Engine: Error in worker loop: {e}")

    def stop(self):
        logger.info("NLP Engine: Stopping worker...")
        publisher.flush()

if __name__ == "__main__":
    # For standalone testing if needed
    logging.basicConfig(level=logging.INFO)
    worker = NLPWorker()
    worker.start()
