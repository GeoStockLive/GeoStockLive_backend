import logging
from apscheduler.schedulers.background import BackgroundScheduler
from services.ingestion_service.ingestion.api_fetcher import fetch_live_apis

logger = logging.getLogger(__name__)

from datetime import datetime

class IngestionScheduler:
    def __init__(self):
        self.scheduler = BackgroundScheduler()

    def start(self):
        now = datetime.now()
        # Fetch live APIs every 5 minutes (to stay within free rate limits)
        self.scheduler.add_job(fetch_live_apis, 'interval', minutes=5, id='api_fetch_job', next_run_time=now)
        
        self.scheduler.start()
        logger.info("Ingestion Scheduler started. First fetch cycle executing immediately...")

    def stop(self):
        self.scheduler.shutdown()
        logger.info("Ingestion Scheduler stopped.")

ingestion_scheduler = IngestionScheduler()
