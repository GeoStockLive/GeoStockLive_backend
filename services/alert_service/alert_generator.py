from datetime import datetime

def generate_alert_message(event_summary: dict) -> dict:
    """
    Converts raw signals into a human-readable alert object.
    """
    country = event_summary.get('country', 'International')
    event_type = event_summary.get('event_type', 'Geopolitical Change').replace('_', ' ').title()
    risk_score = event_summary.get('risk_score', 0.5)
    signals = event_summary.get('signals', [])
    
    risk_level = "CRITICAL" if risk_score >= 0.8 else "HIGH" if risk_score >= 0.6 else "MEDIUM"
    
    message = f"🚨 {risk_level} ALERT: {event_type} detected for {country}.\n\n"
    message += "Recommendations:\n"
    
    signal_list = []
    for s in signals:
        asset = s['asset'].upper()
        action = s['action']
        conf = int(s.get('confidence', 0) * 100)
        line = f"• {asset} → {action} ({conf}%)"
        message += line + "\n"
        signal_list.append(line)
        
    return {
        "title": f"GeoStockLive: {risk_level} ALERT",
        "message": message,
        "signals": signal_list,
        "risk": risk_level,
        "timestamp": datetime.now().isoformat()
    }
