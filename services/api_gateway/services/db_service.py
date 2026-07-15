import psycopg2
from psycopg2.extras import RealDictCursor
import logging
from services.api_gateway.config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT
from services.country_standardization import standardize_country_name

logger = logging.getLogger(__name__)

class DBService:
    def __init__(self):
        self.conn = None
        self.get_connection()

    def get_connection(self):
        if self.conn is None or self.conn.closed != 0:
            try:
                self.conn = psycopg2.connect(
                    dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT
                )
                logger.info("Connected to PostgreSQL")
            except Exception as e:
                logger.error(f"Failed to connect to PostgreSQL: {e}")
                self.conn = None
                raise Exception("Database connection failed") from e
        return self.conn

    def get_latest_signals(self, limit=50):
        self.get_connection()
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM trading_signals ORDER BY timestamp DESC LIMIT %s", (limit,))
            return cur.fetchall()

    def get_recent_events(self, limit=50):
        self.get_connection()
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT e.*, 
                       ARRAY(SELECT entity_name FROM event_entities WHERE event_id = e.id AND entity_type = 'country') as countries,
                       ARRAY(SELECT entity_name FROM event_entities WHERE event_id = e.id AND entity_type = 'asset') as assets
                FROM events e 
                ORDER BY e.timestamp DESC LIMIT %s
            """, (limit,))
            return cur.fetchall()

    def get_risk_scores(self):
        self.get_connection()
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT country, risk_score FROM risk_scores")
            return {row['country']: row['risk_score'] for row in cur.fetchall()}

    def get_country_details(self, country_name):
        standard_name = standardize_country_name(country_name)
        self.get_connection()
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            # Query events where countries list contains this country
            cur.execute("""
                SELECT e.id, e.event_type, e.title, e.content, e.sentiment_score, 1 as source_count, 
                       ARRAY(SELECT entity_name FROM event_entities WHERE event_id = e.id AND entity_type = 'asset') as assets, 
                       e.timestamp 
                FROM events e
                JOIN event_entities ee ON e.id = ee.event_id
                WHERE ee.entity_type = 'country' AND ee.entity_name = %s
                ORDER BY e.timestamp DESC LIMIT 10
            """, (standard_name,))
            events = cur.fetchall()
            
            # Query specific country risk
            cur.execute("SELECT risk_score, last_updated FROM risk_scores WHERE country = %s", (standard_name,))
            risk = cur.fetchone()
            
            result = {
                "country": standard_name, 
                "risk": risk or {"risk_score": 0.5}, # Fallback if no specific record
                "events": events
            }
            logger.info(f"DB Service: Returning details for '{standard_name}' with {len(events)} events.")
            return result

    def get_risk_matrix(self):
        """
        Dynamically generates a regional risk matrix based on live country risk scores.
        """
        self.get_connection()
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT country, risk_score FROM risk_scores")
            scores = {row['country']: row['risk_score'] for row in cur.fetchall()}

            # Helper to map a numeric risk (0-1) to a category string
            def categorize_risk(score):
                if score > 0.8: return "critical"
                if score > 0.6: return "elevated"
                if score > 0.4: return "guarded"
                return "low"

            # Regional groupings
            regions = {
                "East Asia": ["China", "Taiwan", "Japan", "South Korea"],
                "Middle East": ["Iran", "Israel", "Saudi Arabia", "Yemen"],
                "European Union": ["Germany", "France", "Poland", "Ukraine"],
                "North America": ["United States", "Canada", "Mexico"]
            }

            matrix = []
            import random
            
            for region, countries in regions.items():
                # Average risk for the region
                region_scores = [scores.get(c, 0.5) for c in countries if c in scores]
                avg_score = sum(region_scores) / len(region_scores) if region_scores else 0.5

                # Generate pseudo-dynamic sub-category risks based on the average
                geo = categorize_risk(avg_score * random.uniform(0.9, 1.2))
                fin = categorize_risk(avg_score * random.uniform(0.7, 1.1))
                inf = categorize_risk(avg_score * random.uniform(0.6, 1.0))
                cyber = categorize_risk(avg_score * random.uniform(0.8, 1.3))
                
                matrix.append({
                    "region": region,
                    "geo": geo, "geoLabel": f"Geo: {geo.upper()}",
                    "fin": fin, "finLabel": f"Fin: {fin.upper()}",
                    "inf": inf, "infLabel": f"Inf: {inf.upper()}",
                    "cyber": cyber, "cyberLabel": f"Cyber: {cyber.upper()}"
                })
            
            return matrix

db_service = DBService()
