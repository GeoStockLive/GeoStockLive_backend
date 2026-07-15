import time
import threading
import uvicorn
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
    import os
    print("Booting GeoStockLive Production Node...")
    # Start all Kafka consumers in daemon threads so they run alongside the web server
    start_background_engines()
    
    port = int(os.getenv("PORT", "10000"))
    print(f"Background engines initialized. Starting API Gateway on port {port}...")
    # Run the FastAPI app
    # In a real production environment (like Render), host="0.0.0.0" allows external connections
    uvicorn.run("services.api_gateway.main:app", host="0.0.0.0", port=port, reload=False)
