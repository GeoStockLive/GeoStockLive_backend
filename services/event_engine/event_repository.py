import psycopg2
import logging
from .config_m4 import event_config

logger = logging.getLogger(__name__)

class EventRepository:
    def __init__(self):
        self.conn_params = {
            "dbname": event_config.DB_NAME,
            "user": event_config.DB_USER,
            "password": event_config.DB_PASSWORD,
            "host": event_config.DB_HOST,
            "port": event_config.DB_PORT
        }
        self.conn = None

    def _get_connection(self):
        if not self.conn or self.conn.closed:
            try:
                self.conn = psycopg2.connect(**self.conn_params)
            except Exception as e:
                logger.error(f"Failed to connect to database: {e}")
                raise
        return self.conn

    def store_event(self, event_data: dict):
        """
        Stores an event in the database. Uses ON CONFLICT to merge duplicates.
        """
        conn = self._get_connection()
        try:
            with conn.cursor() as cursor:
                insert_query = """
                INSERT INTO events (
                    event_id, article_id, event_type, countries, assets, 
                    sentiment_score, event_time, source_count
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (event_type, countries, event_time) DO UPDATE
                SET source_count = events.source_count + 1,
                    sentiment_score = (events.sentiment_score + EXCLUDED.sentiment_score) / 2
                RETURNING event_id;
                """
                
                # Note: We average the sentiment score on conflict as a simple merge strategy
                
                cursor.execute(insert_query, (
                    event_data['event_id'],
                    event_data['article_id'],
                    event_data['event_type'],
                    event_data['countries'],
                    event_data['assets'],
                    event_data['sentiment_score'],
                    event_data['event_time'],
                    event_data.get('source_count', 1)
                ))
                conn.commit()
                return cursor.fetchone()[0]
        except Exception as e:
            conn.rollback()
            logger.error(f"Error storing event in database: {e}")
            raise

    def close(self):
        if self.conn:
            self.conn.close()

event_repository = EventRepository()
