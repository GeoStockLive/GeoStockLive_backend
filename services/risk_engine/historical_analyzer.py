import psycopg2
import logging
from datetime import datetime, timedelta
# Import config from event engine as we'll reuse the connection details
try:
    from services.event_engine.config_m4 import event_config
except ImportError:
    # Fallback/Mock for testing
    from .config_m5_mock import event_config 

logger = logging.getLogger(__name__)

class HistoricalAnalyzer:
    def __init__(self):
        self.conn_params = {
            "dbname": getattr(event_config, 'DB_NAME', 'geotrade'),
            "user": getattr(event_config, 'DB_USER', 'admin'),
            "password": getattr(event_config, 'DB_PASSWORD', 'secret'),
            "host": getattr(event_config, 'DB_HOST', 'localhost'),
            "port": getattr(event_config, 'DB_PORT', 5432)
        }
        self.conn = None

    def _get_connection(self):
        if not self.conn or self.conn.closed:
            try:
                self.conn = psycopg2.connect(**self.conn_params)
            except Exception as e:
                logger.error(f"Risk Engine: Failed to connect for historical analysis: {e}")
                return None
        return self.conn

    def get_event_frequency(self, event_data: dict, days: int = 30) -> float:
        """
        Calculates a frequency multiplier based on historical occurrences.
        If more than 5 similar events in the last 'days', return 1.5, else 1.0.
        """
        event_type = event_data.get('event_type')
        countries = event_data.get('countries', [])
        if not countries:
            return 1.0
            
        country = countries[0]
        conn = self._get_connection()
        if not conn:
            return 1.0
            
        try:
            with conn.cursor() as cursor:
                time_threshold = datetime.utcnow() - timedelta(days=days)
                # Query the 'events' table created in Module 4
                query = """
                SELECT SUM(source_count) FROM events
                WHERE event_type = %s AND %s = ANY(countries)
                AND event_time > %s;
                """
                cursor.execute(query, (event_type, country, time_threshold))
                result = cursor.fetchone()
                count = result[0] if result[0] is not None else 0
                
                if count > 5:
                    return 1.5
                return 1.0
        except Exception as e:
            logger.error(f"Risk Engine: Error querying historical frequency: {e}")
            return 1.0

    def close(self):
        if self.conn:
            self.conn.close()

historical_analyzer = HistoricalAnalyzer()
