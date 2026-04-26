import logging
from apscheduler.schedulers.background import BackgroundScheduler
from services.ingestion_service.ingestion.rss_fetcher import fetch_rss
from services.ingestion_service.ingestion.social_collector import fetch_twitter, fetch_reddit
# YOUTUBE DISABLED — uncomment when API quota is available
# from services.ingestion_service.ingestion.transcript_fetcher import fetch_youtube_transcripts

logger = logging.getLogger(__name__)

from datetime import datetime

class IngestionScheduler:
    def __init__(self):
        self.scheduler = BackgroundScheduler()

    def start(self):
        now = datetime.now()
        # Schedule RSS fetching every 1 minute
        self.scheduler.add_job(fetch_rss, 'interval', minutes=1, id='rss_job', next_run_time=now)
        
        # Schedule Social fetching every 2 minutes
        self.scheduler.add_job(fetch_reddit, 'interval', minutes=2, id='reddit_job', next_run_time=now)
        self.scheduler.add_job(fetch_twitter, 'interval', minutes=2, id='twitter_job', next_run_time=now)
        
        # Schedule YouTube fetching every 5 minutes (Disabled for now to conserve quota)
        # self.scheduler.add_job(fetch_youtube_transcripts, 'interval', minutes=5, id='youtube_job', next_run_time=now)
        
        self.scheduler.start()
        logger.info("Ingestion Scheduler started. First fetch cycle executing immediately...")

    def stop(self):
        self.scheduler.shutdown()
        logger.info("Ingestion Scheduler stopped.")

ingestion_scheduler = IngestionScheduler()
