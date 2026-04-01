from fastapi import APIRouter
from services.api_gateway.services.db_service import db_service
from services.api_gateway.services.redis_service import redis_service
from services.api_gateway.config import CACHE_TTL_EVENTS

router = APIRouter()

@router.get("/")
async def get_events():
    cache_key = "recent_events"
    cached = redis_service.get_cache(cache_key)
    if cached: return cached
    
    events = db_service.get_recent_events()
    redis_service.set_cache(cache_key, events, CACHE_TTL_EVENTS)
    return events
