import psycopg2
from psycopg2.extras import RealDictCursor
import logging
from services.api_gateway.config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT

logger = logging.getLogger(__name__)

class DBService:
    def __init__(self):
        try:
            self.conn = psycopg2.connect(
                dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT
            )
            logger.info("Connected to PostgreSQL")
        except Exception as e:
            logger.warning(f"Failed to connect to PostgreSQL: {e}. Using mock data for API.")
            self.conn = None

    def get_latest_signals(self, limit=50):
        if not self.conn:
            return [{"asset": "gold", "action": "BUY", "confidence": 0.82, "timestamp": "2026-03-29T02:30:00Z"}]
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM trading_signals ORDER BY timestamp DESC LIMIT %s", (limit,))
            return cur.fetchall()

    def get_recent_events(self, limit=50):
        if not self.conn:
            return [{"country": "Ukraine", "event_type": "military_escalation", "sentiment": -4.5, "timestamp": "2026-03-29T02:30:00Z"}]
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM events ORDER BY timestamp DESC LIMIT %s", (limit,))
            return cur.fetchall()

    def get_risk_scores(self):
        if not self.conn:
            return {"Ukraine": 0.85, "Russia": 0.78, "China": 0.45}
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT country, risk_score FROM risk_scores")
            return {row['country']: row['risk_score'] for row in cur.fetchall()}

    def get_country_details(self, country_name):
        if not self.conn:
            # Enhanced mock for testing missing components
            return {
                "country": country_name, 
                "risk": {"risk_score": 0.85}, 
                "events": [
                    {
                        "event_type": "military_escalation", 
                        "title": "Consensus: Regional Movement",
                        "sentiment_score": -4.2,
                        "source_count": 14,
                        "assets": ["Gold", "WTI Oil", "USD"],
                        "timestamp": "2026-03-29T12:00:00Z"
                    }
                ]
            }
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            # Query events where countries list contains this country
            cur.execute("SELECT id, event_type, title, content, sentiment_score, source_count, assets, timestamp FROM events WHERE countries @> ARRAY[%s]::VARCHAR[] ORDER BY timestamp DESC LIMIT 10", (country_name,))
            events = cur.fetchall()
            
            # Query specific country risk
            cur.execute("SELECT risk_score, last_updated FROM risk_scores WHERE country = %s", (country_name,))
            risk = cur.fetchone()
            
            return {
                "country": country_name, 
                "risk": risk or {"risk_score": 0.5}, # Fallback if no specific record
                "events": events
            }

db_service = DBService()
