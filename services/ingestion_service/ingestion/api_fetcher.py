import os
import requests
import logging
from datetime import datetime
import uuid
from services.ingestion_service.ingestion.publisher import publisher

logger = logging.getLogger(__name__)

NEWS_API_KEY = os.getenv("NEWS_API_KEY")
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")

def fetch_newsapi():
    if not NEWS_API_KEY:
        logger.warning("No NewsAPI key found, skipping.")
        return

    logger.info("Fetching from NewsAPI...")
    url = f"https://newsapi.org/v2/top-headlines?category=business&language=en&apiKey={NEWS_API_KEY}"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            articles = response.json().get('articles', [])
            for item in articles:
                if not item['title'] or not item['description']:
                    continue
                
                raw_article = {
                    "id": str(uuid.uuid4()),
                    "title": item['title'],
                    "content": item['description'] + " " + (item.get('content') or ""),
                    "url": item['url'],
                    "source": item['source']['name'],
                    "published_at": item['publishedAt']
                }
                publisher.publish(raw_article)
        else:
            logger.error(f"NewsAPI error: {response.status_code} - {response.text}")
    except Exception as e:
        logger.error(f"Exception fetching NewsAPI: {e}")

def fetch_finnhub():
    if not FINNHUB_API_KEY:
        logger.warning("No Finnhub API key found, skipping.")
        return

    logger.info("Fetching from Finnhub...")
    url = f"https://finnhub.io/api/v1/news?category=general&token={FINNHUB_API_KEY}"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            articles = response.json()
            # Finnhub returns a list, limit to top 10 to avoid spamming Kafka initially
            for item in articles[:10]:
                raw_article = {
                    "id": str(item.get('id', uuid.uuid4())),
                    "title": item.get('headline', ''),
                    "content": item.get('summary', ''),
                    "url": item.get('url', ''),
                    "source": item.get('source', 'Finnhub'),
                    "published_at": datetime.utcfromtimestamp(item.get('datetime', 0)).isoformat() + 'Z'
                }
                publisher.publish(raw_article)
        else:
            logger.error(f"Finnhub error: {response.status_code} - {response.text}")
    except Exception as e:
        logger.error(f"Exception fetching Finnhub: {e}")

def fetch_live_apis():
    fetch_newsapi()
    fetch_finnhub()
