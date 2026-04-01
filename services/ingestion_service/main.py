import logging
import signal
import sys
from .ingestion.scheduler import ingestion_scheduler
from .ingestion.publisher import publisher

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def signal_handler(sig, frame):
    logger.info("Shutting down Ingestion Service...")
    ingestion_scheduler.stop()
    publisher.flush()
    sys.exit(0)

def main():
    logger.info("Starting Ingestion Service (M1)...")
    
    # Register signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start the scheduler
    ingestion_scheduler.start()
    
    # Keep the main thread alive
    try:
        while True:
            signal.pause() # This works on Unix; for Windows we might need a sleep loop
    except AttributeError:
        # Fallback for Windows
        import time
        while True:
            time.sleep(1)

if __name__ == "__main__":
    main()
