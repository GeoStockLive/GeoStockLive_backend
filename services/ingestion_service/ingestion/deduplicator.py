import hashlib
import logging

logger = logging.getLogger(__name__)

class Deduplicator:
    def __init__(self, history_size=10000):
        self.seen_hashes = set()
        self.history_size = history_size

    def is_duplicate(self, article: dict) -> bool:
        """
        Checks if the article is a duplicate based on URL or Title/Content hash.
        """
        # Prioritize URL for uniqueness
        if article.get('url'):
            unique_key = article['url']
        else:
            # Fallback to hashing Title + Content
            text = f"{article.get('title', '')}{article.get('content', '')}"
            unique_key = hashlib.md5(text.encode('utf-8')).hexdigest()

        if unique_key in self.seen_hashes:
            return True

        # Add to seen and maintain size
        self.seen_hashes.add(unique_key)
        if len(self.seen_hashes) > self.history_size:
            # Simple eviction (not LRU, but functional for live streams)
            self.seen_hashes.pop()

        return False

deduplicator = Deduplicator()
