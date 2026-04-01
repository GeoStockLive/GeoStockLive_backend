import requests
from fastapi import APIRouter, HTTPException, Query
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# API Key - ideally from env, but keeping consistency with requested pattern
API_KEY = "7c48d5d9a40542aa853b812fba65dff7" 

@router.get("/history")
async def get_stock_history(
    symbol: str = Query(..., description="Stock symbol (e.g., AAPL)"),
    interval: str = Query("1h", description="Time interval (1min, 5min, 1h, etc.)"),
    outputsize: int = Query(500, description="Number of data points")
):
    url = f"https://api.twelvedata.com/time_series?symbol={symbol}&interval={interval}&outputsize={outputsize}&apikey={API_KEY}"
    
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if data.get("status") == "error":
            logger.error(f"[MARKET] Twelve Data error: {data.get('message')}")
            raise HTTPException(status_code=400, detail=data.get("message"))
            
        return data
    except Exception as e:
        logger.error(f"[MARKET] Proxy failure: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Market data proxy failed: {str(e)}")
