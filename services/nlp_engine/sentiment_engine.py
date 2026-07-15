import logging
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

logger = logging.getLogger(__name__)

# Note: VADER is specifically attuned to social media sentiments and news, 
# making it significantly more 'real' than keyword matching.
analyzer = SentimentIntensityAnalyzer()

class SentimentEngine:
    def calculate_sentiment(self, article_data: dict) -> float:
        """
        Calculates sentiment using the VADER engine.
        Range: -5 to +5 (mapped from VADER -1 to +1)
        """
        text = article_data.get('clean_text', '') or article_data.get('content', '') or article_data.get('title', '')
        if not text:
            return 0.0
            
        try:
            # Polarity scores gives: {'neg': 0.0, 'neu': 0.0, 'pos': 0.0, 'compound': 0.0}
            scores = analyzer.polarity_scores(text)
            compound = scores['compound']
            
            # Map compound score (-1.0 to 1.0) to project's (-5.0 to 5.0) scale
            return round(compound * 5.0, 2)
            
        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")
            return 0.0

sentiment_engine = SentimentEngine()
