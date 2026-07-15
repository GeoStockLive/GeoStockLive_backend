from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from services.api_gateway.config import API_TITLE, API_VERSION, DEBUG
from services.api_gateway.routers import (
    auth_router, signals_router, events_router, risk_router, websocket_router, market_router, webhook_router, portfolio_router
)

app = FastAPI(title=API_TITLE, version=API_VERSION, debug=DEBUG)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router, prefix="/auth", tags=["Authentication"])
app.include_router(signals_router.router, prefix="/signals", tags=["Signals"])
app.include_router(events_router.router, prefix="/events", tags=["Events"])
app.include_router(risk_router.router, prefix="/risk", tags=["Risk"])
app.include_router(market_router.router, prefix="/market", tags=["Market Data"])
app.include_router(webhook_router.router, prefix="/api/webhooks", tags=["Webhooks"])
app.include_router(portfolio_router.router, prefix="/portfolio", tags=["Portfolio"])
app.include_router(websocket_router.router, tags=["Real-time"])

@app.get("/")
async def root():
    return {"message": "GeoStockLive API Gateway is running.", "version": API_VERSION}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("services.api_gateway.main:app", host="0.0.0.0", port=8000, reload=False)
