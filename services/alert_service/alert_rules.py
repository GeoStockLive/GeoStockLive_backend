from services.alert_service.config_m7 import (
    RISK_THRESHOLD, SIGNAL_CONFIDENCE_THRESHOLD, MIN_SIGNALS_FOR_ALERT
)

def should_trigger_alert(event_summary: dict) -> bool:
    """
    Decides if an event should trigger an alert.
    Input format: {
        'event_id': '...',
        'risk_score': 0.85,
        'signals': [{'asset': 'gold', 'confidence': 0.8}, ...]
    }
    """
    risk_score = event_summary.get('risk_score', 0)
    signals = event_summary.get('signals', [])
    
    # Condition 1: High Risk Score
    if risk_score >= RISK_THRESHOLD:
        return True
    
    # Condition 2: High Confidence on any single signal
    for sig in signals:
        if sig.get('confidence', 0) >= SIGNAL_CONFIDENCE_THRESHOLD:
            return True
            
    # Condition 3: Multiple signals generated
    if len(signals) >= MIN_SIGNALS_FOR_ALERT:
        return True
        
    return False
