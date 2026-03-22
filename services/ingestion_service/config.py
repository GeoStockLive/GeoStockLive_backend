import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
    KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "news_articles")
    
    # ---------------------------------------------------------
    # TRUSTED GEOPOLITICAL SOURCES
    # All data from these sources will be scraped and passed 
    # to Kafka for the NLP Engine to classify.
    # ---------------------------------------------------------

    # 1. News Sources (RSS feeds for rapid scraping)
    RSS_FEEDS = {
        "CNBC": "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=101&keywords=stocks",
        "Bloomberg": "https://www.bloomberg.com/feeds/bview/most-read.xml",
        "WSJ": "https://feeds.a.dj.com/rss/RSSMarketsMain.xml",
        "NYT": "https://rss.nytimes.com/services/xml/rss/nyt/Business.xml"
    }

    # 2. Twitter / Social Sources
    TWITTER_BEARER_TOKEN = os.getenv("TWITTER_BEARER_TOKEN")
    TWITTER_HANDLES = ["@spectatorindex", "@geopolitics", "@disclosetv", "@BNONews"]
    
    REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
    REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
    REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT", "GeoStockLive v1.0")
    REDDIT_SUBS = ["geopolitics", "stocks", "worldnews"]

    # 3. YouTube Channels for Geopolitics Transcripts
    YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
    YOUTUBE_CHANNELS = [
        # Real-time / Event detection
        "TLDR", "PBS", "DW", "Al Jazeera",
        # Interpretation / Market reasoning
        "VisualPolitik", "TLDR Business", "Economics Explained",
        # Strategy / Long-term signals
        "CaspianReport", "Stratfor", "CSIS"
    ]

config = Config()
