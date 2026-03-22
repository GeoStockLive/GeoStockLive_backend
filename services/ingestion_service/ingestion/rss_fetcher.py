import logging
import feedparser
from newspaper import Article
from services.ingestion_service.config import config
from services.ingestion_service.ingestion.article_normalizer import normalizer
from services.ingestion_service.ingestion.deduplicator import deduplicator
from services.ingestion_service.ingestion.publisher import publisher

logger = logging.getLogger(__name__)

def fetch_rss():
    """
    1. Polls RSS for fast article discovery from trusted config sources.
    2. Uses Newspaper3k to scrape the full body of the article.
    3. Passes ALL articles to Kafka for the NLP engine to classify.
    """
    for source_name, url in config.RSS_FEEDS.items():
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries:
                title = entry.get('title', '')
                link = entry.get('link', '')
                summary = entry.get('summary', '')

                # Scrape the full article text
                try:
                    article = Article(link)
                    article.download()
                    article.parse()
                    full_content = article.text if article.text else summary
                except Exception as eval_err:
                    logger.warning(f"Failed to scrape full text for {link}: {eval_err}")
                    full_content = summary

                article_data = {
                    "type": "news",
                    "source": source_name,
                    "title": title,
                    "content": full_content,
                    "url": link,
                    "timestamp": entry.get('published'),
                    "language": "en"
                }
                
                normalized_article = normalizer.normalize(article_data)
                
                if not deduplicator.is_duplicate(normalized_article):
                    publisher.publish(normalized_article)
                    logger.info(f"[Ingested] News: {normalized_article['title'][:60]}...")
                
        except Exception as e:
            logger.error(f"Error fetching News from {source_name}: {e}")
