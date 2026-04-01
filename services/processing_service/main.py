import logging
import signal
import sys
from .config import config
from .cleaner import clean_text
from .language_detector import detect_language
from .translator import translator
from .tokenizer import tokenizer
from .metadata_extractor import extract_metadata
from .publisher import publisher
from .kafka_consumer import consumer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def process_article(article):
    """
    Orchestrates the processing pipeline for a single article.
    """
    article_id = article.get('id', 'unknown')
    
    try:
        # 1. Clean Content
        clean_content = clean_text(article)
        if not clean_content:
            logger.warning(f"Discarding article {article_id} due to empty cleaned content")
            return

        # 2. Detect Language
        lang = detect_language(clean_content)
        
        # 3. Translate if not English
        final_text = clean_content
        if lang != 'en':
            logger.info(f"Translating article {article_id} from {lang} to en")
            final_text = translator.translate_to_english(clean_content, lang)
        
        # 4. Tokenize
        tokens = tokenizer.tokenize(final_text)
        
        # 5. Extract Metadata
        metadata = extract_metadata(final_text)
        
        # 6. Construct Processed Article Contract
        processed_data = {
            "id": article_id,
            "clean_text": final_text,
            "tokens": tokens,
            "language": lang,
            "metadata": metadata
        }
        
        # 7. Publish to Kafka
        publisher.publish(processed_data)
        
    except Exception as e:
        logger.error(f"Failed to process article {article_id}: {e}")

def signal_handler(sig, frame):
    logger.info("Shutting down Processing Service...")
    publisher.flush()
    sys.exit(0)

def main():
    logger.info("Starting Processing Service (M2)...")
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start consumer
    consumer.start_consuming(process_article)

if __name__ == "__main__":
    main()
