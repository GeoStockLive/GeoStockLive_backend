import redis
import json
import logging
from services.api_gateway.config import REDIS_URL, REDIS_HOST, REDIS_PORT

logger = logging.getLogger(__name__)

class RedisService:
    def __init__(self):
        try:
            if REDIS_URL:
                self.r = redis.Redis.from_url(REDIS_URL, decode_responses=True)
            else:
                self.r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0, decode_responses=True)
            self.r.ping()
            logger.info("Connected to Redis")
        except Exception as e:
            logger.warning(f"Failed to connect to Redis: {e}. Caching will be disabled.")
            self.r = None

    def get_cache(self, key):
        if not self.r: return None
        data = self.r.get(key)
        return json.loads(data) if data else None

    def set_cache(self, key, value, ttl=60):
        if not self.r: return
        self.r.setex(key, ttl, json.dumps(value, default=str))

redis_service = RedisService()
