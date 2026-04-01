import logging
import signal
import sys
from .kafka_consumer import RiskWorker

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def signal_handler(sig, frame):
    logger.info("Risk Engine: Shutting down...")
    sys.exit(0)

def main():
    logger.info("Risk Engine: Starting service (M5)...")
    
    # Register signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start the worker loop
    worker = RiskWorker()
    worker.start()

if __name__ == "__main__":
    main()
