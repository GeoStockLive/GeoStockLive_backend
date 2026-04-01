import logging
from .risk_calculator import risk_calculator
from .historical_analyzer import historical_analyzer

logger = logging.getLogger(__name__)

def calculate_country_risk(event: dict) -> float:
    """
    Calculates risk score for a single event associated with a specific country.
    """
    try:
        # Calculate historical frequency multiplier
        frequency_multiplier = historical_analyzer.get_event_frequency(event)
        
        # Calculate the base risk score
        risk_score = risk_calculator.calculate_risk_score(event, frequency_multiplier)
        
        return risk_score
    except Exception as e:
        logger.error(f"Error in country risk model: {e}")
        return 0.5
