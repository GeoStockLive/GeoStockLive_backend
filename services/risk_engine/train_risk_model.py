import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error
import joblib
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def train_model(csv_path: str, model_save_path: str):
    logger.info(f"Loading data from {csv_path}")
    if not os.path.exists(csv_path):
        logger.error(f"CSV file not found: {csv_path}")
        return

    df = pd.read_csv(csv_path)
    
    # Feature selection: 
    # Current available in Event Engine: Sentiment Score. 
    # Economic_News_Flag and Federal_Rate_Change_Flag can be added to event metadata or derived.
    features = ['Sentiment_Score', 'Economic_News_Flag', 'Federal_Rate_Change_Flag', 'VIX_Close']
    target = 'GeoPolitical_Risk_Score'

    # Check if all required columns exist
    missing_cols = [col for col in features + [target] if col not in df.columns]
    if missing_cols:
        logger.error(f"Missing columns in CSV: {missing_cols}")
        return

    X = df[features]
    y = df[target]

    # Handle missing values (simple approach)
    X = X.fillna(X.mean())
    y = y.fillna(y.mean())

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    logger.info("Training Random Forest Regressor...")
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # Evaluate
    predictions = model.predict(X_test)
    mse = mean_squared_error(y_test, predictions)
    logger.info(f"Model Training Complete. Mean Squared Error: {mse:.4f}")

    # Save the model
    joblib.dump(model, model_save_path)
    logger.info(f"Model saved to {model_save_path}")

if __name__ == "__main__":
    csv_file = "Market_Trend_External.csv"
    model_file = "services/risk_engine/risk_model.joblib"
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(model_file), exist_ok=True)
    
    train_model(csv_file, model_file)
