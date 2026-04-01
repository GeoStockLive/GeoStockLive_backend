import logging

logger = logging.getLogger(__name__)

ASSET_RULES = {
    "gold": {
        "high_risk": "BUY",
        "low_risk": "SELL",
        "sentiment_weight": -1.0 # Negative sentiment increases price
    },
    "oil": {
        "event_types": ["military_escalation", "sanctions", "trade_war"],
        "high_risk": "BUY",
        "low_risk": "NEUTRAL",
        "sentiment_weight": -0.8
    },
    "equities": {
        "high_risk": "SELL",
        "low_risk": "BUY",
        "sentiment_weight": 1.0 # Positive sentiment increases price
    },
    "vix": {
        "high_risk": "BUY",
        "low_risk": "SELL",
        "sentiment_weight": -1.0
    }
}

def get_asset_signal(asset: str, risk_score: float, sentiment: float, event_type: str) -> str:
    """
    Returns BUY, SELL, or HOLD based on asset logic.
    """
    asset = asset.lower()
    if asset not in ASSET_RULES:
        return "HOLD"
    
    rules = ASSET_RULES[asset]
    
    # High Risk Scenario
    if risk_score >= 0.7:
        return rules.get("high_risk", "HOLD")
    
    # Low Risk Scenario
    if risk_score <= 0.3:
        return rules.get("low_risk", "HOLD")
    
    # Sentiment-based logic for neutral risk (0.3 - 0.7)
    weight = rules.get("sentiment_weight", 0)
    weighted_sentiment = sentiment * weight
    
    if weighted_sentiment > 2.0:
        return "BUY"
    elif weighted_sentiment < -2.0:
        return "SELL"
    
    return "HOLD"
