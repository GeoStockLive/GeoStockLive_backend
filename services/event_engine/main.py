import logging
import signal
import sys
from .kafka_consumer import EventWorker

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def signal_handler(sig, frame):
    logger.info("Shutting down Event Engine Service...")
    sys.exit(0)

def main():
    logger.info("Starting Event Engine Service (M4)...")
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start the worker
    worker = EventWorker()
    worker.start()

if __name__ == "__main__":
    main()
