import time
import threading
import psycopg2
import uuid
from services.api_gateway.config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT

# Import the workers
from services.nlp_engine.kafka_worker import NLPWorker
from services.event_engine.kafka_consumer import EventWorker
from services.risk_engine.kafka_consumer import RiskWorker
from services.signal_engine.kafka_consumer import SignalConsumer

# Import Ingestion Publisher
from services.ingestion_service.ingestion.publisher import publisher as ingestion_publisher

def run_workers():
    print("Starting background engines...")
    nlp = NLPWorker()
    threading.Thread(target=nlp.start, daemon=True).start()
    
    event = EventWorker()
    threading.Thread(target=event.start, daemon=True).start()
    
    risk = RiskWorker()
    threading.Thread(target=risk.start, daemon=True).start()
    
    signal = SignalConsumer()
    threading.Thread(target=signal.start, daemon=True).start()
    
    print("Engines are listening. Waiting for 3 seconds to ensure Kafka connections are established...")
    time.sleep(3)

def check_db_for_event(title):
    print(f"\nChecking database for Event with title: {title}...")
    conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD, host=DB_HOST, port=DB_PORT)
    cur = conn.cursor()
    
    # Check Events Table
    cur.execute("SELECT id, title FROM events WHERE title = %s ORDER BY timestamp DESC LIMIT 1", (title,))
    event = cur.fetchone()
    if event:
        event_id = event[0]
        print(f"[SUCCESS] Event successfully persisted to DB: {event[1]} (ID: {event_id})")
    else:
        print(f"[FAIL] Event NOT found in DB.")
        conn.close()
        return
        
    # Check Event Entities
    cur.execute("SELECT entity_type, entity_name FROM event_entities WHERE event_id = %s", (event_id,))
    entities = cur.fetchall()
    if entities:
        print(f"[SUCCESS] Extracted Entities in DB: {entities}")
    else:
        print(f"[FAIL] No entities extracted.")
        
    # Check Risk Scores
    cur.execute("SELECT country, risk_score FROM risk_scores WHERE primary_event_id = %s", (event_id,))
    risk = cur.fetchone()
    if risk:
        print(f"[SUCCESS] Risk Score updated in DB: {risk[0]} -> {risk[1]}")
    else:
        print(f"[FAIL] Risk Score not updated.")
        
    # Check Trading Signals
    cur.execute("SELECT asset, action, confidence FROM trading_signals WHERE linked_event_id = %s", (event_id,))
    signals = cur.fetchall()
    if signals:
        print(f"[SUCCESS] Trading Signals generated in DB: {signals}")
    else:
        print(f"[FAIL] No trading signals generated.")
        
    conn.close()

if __name__ == "__main__":
    run_workers()
    
    test_event_id = str(uuid.uuid4())
    print(f"\nInjecting a test event into the pipeline (ID: {test_event_id})...")
    
    raw_article = {
        "id": test_event_id,
        "title": "Sudden Military Coup Reported in Brazil",
        "content": "A sudden military coup has overthrown the government in Brazil. Oil exports have been frozen immediately, causing chaos in global markets.",
        "url": "http://test.com/brazil-coup",
        "source": "TestScript",
        "published_at": "2026-07-12T12:00:00Z"
    }
    
    ingestion_publisher.publish(raw_article)
    ingestion_publisher.flush()
    
    print("Event published to Kafka (raw_news topic). Waiting for engines to process (5 seconds)...")
    time.sleep(5)
    
    check_db_for_event("Sudden Military Coup Reported in Brazil")
    print("\nVerification Complete.")
