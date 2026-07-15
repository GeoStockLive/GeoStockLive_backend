import os
import logging

logger = logging.getLogger(__name__)

# Path to the trained ML model
MODEL_PATH = os.path.join(os.path.dirname(__file__), "risk_model.joblib")

class RiskCalculator:
    def __init__(self):
        self.model = None
        low_mem = os.getenv("LOW_MEMORY_MODE", "true").lower() == "true"
        if low_mem:
            logger.info("Risk Engine: Running in Low Memory Mode. ML model loading skipped.")
            return

        try:
            if os.path.exists(MODEL_PATH):
                import joblib
                self.model = joblib.load(MODEL_PATH)
                logger.info(f"Risk Engine: ML Model loaded from {MODEL_PATH}")
            else:
                logger.warning(f"Risk Engine: ML Model file not found at {MODEL_PATH}. Falling back to rule-based logic.")
        except Exception as e:
            logger.error(f"Risk Engine: Failed to load ML model: {e}")

    def calculate_risk_score(self, event_data: dict, frequency: float = 1.0) -> float:
        """
        Predicts Risk Score using the trained ML model.
        Falls back to rule-based if model is unavailable.
        """
        try:
            sentiment = float(event_data.get('sentiment_score', 0))
            
            # If ML Model is available, use it
            if self.model is not None:
                import pandas as pd
                # Prepare features for the model
                data = {
                    'Sentiment_Score': [sentiment],
                    'Economic_News_Flag': [1 if 'economic' in str(event_data).lower() else 0],
                    'Federal_Rate_Change_Flag': [1 if 'rate' in str(event_data).lower() else 0],
                    'VIX_Close': [20.0]  # Baseline volatility if unknown
                }
                X = pd.DataFrame(data)
                prediction = self.model.predict(X)[0]
                
                # Normalize prediction (0-100 to 0-1)
                normalized_prediction = round(float(min(100.0, max(0.0, prediction))) / 100.0, 2)
                return normalized_prediction

            # Fallback to Rule-Based Logic
            severity = 3.0
            normalized_sentiment = 1.0 - ((sentiment + 5.0) / 10.0)
            risk_score = min(1.0, (severity * normalized_sentiment * frequency) / 7.5)
            return round(float(risk_score), 2)
            
        except Exception as e:
            logger.error(f"Risk Engine: Calculation failure: {e}")
            return 0.5

risk_calculator = RiskCalculator()
