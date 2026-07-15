import time
import threading
from services.nlp_engine.kafka_worker import NLPWorker
from services.event_engine.kafka_consumer import EventWorker
from services.risk_engine.kafka_consumer import RiskWorker
from services.signal_engine.kafka_consumer import SignalConsumer

def start_background_engines():
    print("Starting background NLP Engine...")
    nlp = NLPWorker()
    threading.Thread(target=nlp.start, daemon=True).start()
    
    print("Starting background Event Engine...")
    event = EventWorker()
    threading.Thread(target=event.start, daemon=True).start()
    
    print("Starting background Risk Engine...")
    risk = RiskWorker()
    threading.Thread(target=risk.start, daemon=True).start()
    
    print("Starting background Signal Engine...")
    signal = SignalConsumer()
    threading.Thread(target=signal.start, daemon=True).start()

if __name__ == "__main__":
    print("Booting GeoStockLive Worker Node...")
    start_background_engines()
    print("All engines are running. Press Ctrl+C to stop.")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Shutting down workers...")
