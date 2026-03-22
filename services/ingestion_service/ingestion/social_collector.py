import logging
import praw
import tweepy
from services.ingestion_service.config import config
from services.ingestion_service.ingestion.article_normalizer import normalizer
from services.ingestion_service.ingestion.deduplicator import deduplicator
from services.ingestion_service.ingestion.publisher import publisher

logger = logging.getLogger(__name__)

def fetch_twitter():
    """
    Fetches live tweets based on specific handles ONLY. All tweets from these 
    highly relevant sources are passed to NLP Engine.
    """
    if not config.TWITTER_BEARER_TOKEN:
        logger.warning("Twitter Bearer Token not found. Skipping Twitter.")
        return

    try:
        client = tweepy.Client(bearer_token=config.TWITTER_BEARER_TOKEN)
        
        # Build query: From specific handles
        query = " OR ".join([f"from:{h.replace('@', '')}" for h in config.TWITTER_HANDLES]) + " -is:retweet lang:en"
        
        tweets = client.search_recent_tweets(query=query, max_results=10)
        
        if not tweets.data:
            return

        for tweet in tweets.data:
            article_data = {
                "type": "tweet",
                "source": "Twitter",
                "title": f"Tweet by {tweet.author_id}",
                "content": tweet.text,
                "url": f"https://twitter.com/i/web/status/{tweet.id}",
                "timestamp": str(tweet.created_at) if tweet.created_at else "", 
                "language": "en"
            }
            
            normalized = normalizer.normalize(article_data)
            if not deduplicator.is_duplicate(normalized):
                publisher.publish(normalized)
                logger.info(f"[Ingested] Tweet: {normalized['content'][:60]}...")
                
    except Exception as e:
        logger.error(f"Error fetching Twitter: {e}")

def fetch_reddit():
    """Fetches latest posts from geopolitical & financial subreddits."""
    if not config.REDDIT_CLIENT_ID or not config.REDDIT_CLIENT_SECRET:
        logger.warning("Reddit credentials not found. Skipping Reddit.")
        return

    try:
        reddit = praw.Reddit(
            client_id=config.REDDIT_CLIENT_ID,
            client_secret=config.REDDIT_CLIENT_SECRET,
            user_agent=config.REDDIT_USER_AGENT
        )
        
        for sub_name in config.REDDIT_SUBS:
            subreddit = reddit.subreddit(sub_name)
            for post in subreddit.new(limit=10):
                content = post.selftext if post.selftext else post.title

                article_data = {
                    "type": "reddit",
                    "source": f"Reddit:r/{sub_name}",
                    "title": post.title,
                    "content": content,
                    "url": f"https://reddit.com{post.permalink}",
                    "timestamp": str(post.created_utc),
                    "language": "en"
                }
                
                normalized = normalizer.normalize(article_data)
                if not deduplicator.is_duplicate(normalized):
                    publisher.publish(normalized)
                    logger.info(f"[Ingested] Reddit Post: {normalized['title'][:60]}...")
                    
    except Exception as e:
        logger.error(f"Error fetching Reddit: {e}")
