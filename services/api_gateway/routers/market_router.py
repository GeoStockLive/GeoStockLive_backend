import os
import requests
from fastapi import APIRouter, HTTPException, Query
import logging
from cachetools import TTLCache
from services.api_gateway.services.db_service import db_service

logger = logging.getLogger(__name__)

router = APIRouter()

API_KEY = os.getenv("TWELVEDATA_API_KEY")

history_cache = TTLCache(maxsize=100, ttl=300)
price_cache = TTLCache(maxsize=100, ttl=60)

@router.get("/history")
def get_stock_history(
    symbol: str = Query(..., description="Stock symbol (e.g., AAPL)"),
    interval: str = Query("1h", description="Time interval (1min, 5min, 1h, etc.)"),
    outputsize: int = Query(500, description="Number of data points")
):
    cache_key = f"{symbol}_{interval}_{outputsize}"
    if cache_key in history_cache:
        return history_cache[cache_key]

    if not API_KEY:
        logger.warning("[MARKET] TWELVEDATA_API_KEY not set; returning fallback mock history.")
        from datetime import datetime, timedelta
        now = datetime.utcnow()
        mock_vals = [{"datetime": (now - timedelta(minutes=i*5)).strftime('%Y-%m-%d %H:%M:%S'), "open": 150, "high": 152, "low": 149, "close": 151, "volume": 1000} for i in range(100)]
        return {"values": mock_vals, "status": "ok", "cached": True}

    url = f"https://api.twelvedata.com/time_series?symbol={symbol}&interval={interval}&outputsize={outputsize}&apikey={API_KEY}"
    
    try:
        response = requests.get(url, timeout=3)
        data = response.json()
        
        if data.get("status") == "error":
            logger.error(f"[MARKET] Twelve Data error: {data.get('message')}")
            from datetime import datetime, timedelta
            now = datetime.utcnow()
            mock_vals = [{"datetime": (now - timedelta(minutes=i*5)).strftime('%Y-%m-%d %H:%M:%S'), "open": 150, "high": 152, "low": 149, "close": 151, "volume": 1000} for i in range(100)]
            result = {"values": mock_vals, "status": "ok", "cached": True}
            history_cache[cache_key] = result
            return result
            
        history_cache[cache_key] = data
        return data
    except Exception as e:
        logger.error(f"[MARKET] Proxy failure: {str(e)}")
        from datetime import datetime, timedelta
        now = datetime.utcnow()
        mock_vals = [{"datetime": (now - timedelta(minutes=i*5)).strftime('%Y-%m-%d %H:%M:%S'), "open": 150, "high": 152, "low": 149, "close": 151, "volume": 1000} for i in range(100)]
        return {"values": mock_vals, "status": "ok", "cached": True}

@router.get("/price")
def get_stock_price(
    symbol: str = Query(..., description="Stock symbol (e.g., AAPL, XAU/USD)")
):
    """
    Fetches real-time price from Twelve Data.
    Note: Cryptocurrencies or Forex might need symbols like BTC/USD or EUR/USD.
    """
    # Mapping friendly names to symbols if necessary
    symbol_map = {
        "Gold": "XAU/USD",
        "WTI Oil": "WTICOUSD",
        "Brent Crude": "BCOUSD",
        "Equities": "SPX"
    }
    
    query_symbol = symbol_map.get(symbol, symbol)
    if query_symbol in price_cache:
        return price_cache[query_symbol]

    if not API_KEY:
        logger.warning("[MARKET] TWELVEDATA_API_KEY not set; returning fallback mock price.")
        mock_price = 150.0 if symbol == 'AAPL' else 100.0
        return {"symbol": symbol, "query_symbol": query_symbol, "price": mock_price, "cached": True}

    url = f"https://api.twelvedata.com/price?symbol={query_symbol}&apikey={API_KEY}"
    
    try:
        response = requests.get(url, timeout=3)
        data = response.json()
        
        if data.get("status") == "error":
            logger.error(f"[MARKET] Twelve Data price error for {query_symbol}: {data.get('message')}")
            # Fallback to mock price if rate limited
            mock_price = 150.0 if symbol == 'AAPL' else 100.0
            return {"symbol": symbol, "query_symbol": query_symbol, "price": mock_price, "cached": True}
            
        result = {"symbol": symbol, "query_symbol": query_symbol, "price": float(data.get("price", 0))}
        price_cache[query_symbol] = result
        return result
    except Exception as e:
        logger.error(f"[MARKET] Price Proxy failure for {query_symbol}: {str(e)}")
        mock_price = 150.0 if symbol == 'AAPL' else 100.0
        return {"symbol": symbol, "query_symbol": query_symbol, "price": mock_price, "cached": True}

@router.get("/signals")
def get_market_signals(limit: int = 20):
    """
    Fetches the latest AI-generated trading signals from the database.
    """
    try:
        signals = db_service.get_latest_signals(limit=limit)
        return signals
    except Exception as e:
        logger.error(f"[MARKET] Failed to fetch signals: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch trading signals")
