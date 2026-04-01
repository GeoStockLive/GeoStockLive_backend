import logging

logger = logging.getLogger(__name__)

# Sentiment weights for key terms
SENTIMENT_KEYWORDS = {
    # Negative
    "attack": -5,
    "war": -5,
    "bomb": -5,
    "sanction": -3,
    "conflict": -4,
    "tension": -2,
    "threat": -3,
    "crisis": -4,
    "death": -5,
    "casualty": -4,
    
    # Positive/Stabilizing
    "peace": 5,
    "agreement": 4,
    "diplomacy": 3,
    "ceasefire": 5,
    "negotiation": 2,
    "resolution": 3,
    "cooperation": 3,
    "growth": 2
}

class SentimentEngine:
    def calculate_sentiment(self, article_data: dict) -> int:
        """
        Calculates a simple weighted sentiment score.
        Range: -5 to +5 (clamped)
        """
        text = article_data.get('clean_text', '').lower()
        if not text:
            return 0
            
        score = 0
        try:
            for keyword, weight in SENTIMENT_KEYWORDS.items():
                if keyword in text:
                    score += weight
            
            # Simple clamping for the score to stay within reasonable bounds for the first iteration
            # Alternatively, normalize by length or keyword frequency
            return max(-5, min(5, score))
        except Exception as e:
            logger.error(f"Sentiment calculation failed: {e}")
            return 0

sentiment_engine = SentimentEngine()
