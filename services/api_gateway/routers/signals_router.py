from fastapi import APIRouter
from services.api_gateway.services.db_service import db_service
from services.api_gateway.services.redis_service import redis_service
from services.api_gateway.config import CACHE_TTL_SIGNALS

router = APIRouter()

@router.get("/")
async def get_signals():
    cache_key = "latest_signals"
    cached_data = redis_service.get_cache(cache_key)
    if cached_data:
        return cached_data
    
    signals = db_service.get_latest_signals()
    redis_service.set_cache(cache_key, signals, CACHE_TTL_SIGNALS)
    return signals
