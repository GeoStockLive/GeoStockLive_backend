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
        Stores an event and its entities in the database.
        """
        conn = self._get_connection()
        try:
            with conn.cursor() as cursor:
                # 1. Insert Event
                insert_event_query = """
                INSERT INTO events (
                    id, title, content, event_type, sentiment_score, source_id, timestamp
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
                RETURNING id;
                """
                
                cursor.execute(insert_event_query, (
                    event_data['event_id'],
                    event_data['title'],
                    event_data['content'],
                    event_data['event_type'],
                    event_data['sentiment_score'],
                    event_data['source_id'],
                    event_data['event_time']
                ))
                
                inserted_id = cursor.fetchone()
                
                # If ON CONFLICT DO NOTHING triggered, inserted_id might be None
                if not inserted_id:
                    conn.rollback()
                    return event_data['event_id']

                # 2. Insert Entities
                entities_data = []
                for country in event_data.get('countries', []):
                    entities_data.append((event_data['event_id'], 'country', country))
                for asset in event_data.get('assets', []):
                    entities_data.append((event_data['event_id'], 'asset', asset))
                
                if entities_data:
                    insert_entities_query = """
                    INSERT INTO event_entities (event_id, entity_type, entity_name)
                    VALUES (%s, %s, %s)
                    """
                    cursor.executemany(insert_entities_query, entities_data)

                conn.commit()
                return event_data['event_id']
        except Exception as e:
            conn.rollback()
            logger.error(f"Error storing event in database: {e}")
            raise

    def close(self):
        if self.conn:
            self.conn.close()

event_repository = EventRepository()
