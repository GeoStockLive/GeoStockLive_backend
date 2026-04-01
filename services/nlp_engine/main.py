import logging
import signal
import sys
from .kafka_worker import NLPWorker

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def signal_handler(sig, frame):
    logger.info("Shutting down NLP Service...")
    # Add any cleanup here
    sys.exit(0)

def main():
    logger.info("Starting NLP Service (M3)...")
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start the worker
    worker = NLPWorker()
    worker.start()

if __name__ == "__main__":
    main()
