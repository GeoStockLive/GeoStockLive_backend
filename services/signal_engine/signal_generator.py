import logging
from services.signal_engine.asset_logic import get_asset_signal

logger = logging.getLogger(__name__)

class SignalGenerator:
    def generate_signals(self, risk_data: dict) -> list:
        """
        Input: risk_data = {
            'event_id': '...',
            'risk_score': 0.82,
            'sentiment_score': -4.5,
            'event_type': 'military_escalation',
            'assets': ['gold', 'oil']
        }
        Output: list of signals = [
            {'asset': 'gold', 'action': 'BUY', 'strength': 0.82},
            {'asset': 'oil', 'action': 'BUY', 'strength': 0.75}
        ]
        """
        signals = []
        risk_score = risk_data.get('risk_score', 0.5)
        sentiment = risk_data.get('sentiment_score', 0.0)
        event_type = risk_data.get('event_type', 'general')
        assets = risk_data.get('assets', [])

        if not assets:
            # If no assets mapped, default to safe-haven checks
            assets = ['gold', 'vix', 'equities']

        for asset in assets:
            action = get_asset_signal(asset, risk_score, sentiment, event_type)
            if action != "HOLD":
                signals.append({
                    "asset": asset,
                    "action": action,
                    "confidence": risk_score # We use risk score as temporary confidence
                })
        
        return signals

signal_generator = SignalGenerator()
