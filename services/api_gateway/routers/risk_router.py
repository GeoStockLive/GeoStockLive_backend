from fastapi import APIRouter
from services.api_gateway.services.db_service import db_service
from services.api_gateway.services.redis_service import redis_service
from services.api_gateway.config import CACHE_TTL_RISK

router = APIRouter()

@router.get("/")
async def get_risk_scores():
    cache_key = "risk_scores_latest"
    cached = redis_service.get_cache(cache_key)
    if cached: return cached
    
    scores = db_service.get_risk_scores()
    redis_service.set_cache(cache_key, scores, CACHE_TTL_RISK)
    return scores

@router.get("/country/{country_name}")
async def get_country_details(country_name: str):
    return db_service.get_country_details(country_name)

@router.get("/matrix")
async def get_risk_matrix():
    return db_service.get_risk_matrix()
