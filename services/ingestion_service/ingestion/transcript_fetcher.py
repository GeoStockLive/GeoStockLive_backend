import logging
import re
from youtube_transcript_api import YouTubeTranscriptApi
from services.ingestion_service.config import config
from services.ingestion_service.ingestion.article_normalizer import normalizer
from services.ingestion_service.ingestion.deduplicator import deduplicator
from services.ingestion_service.ingestion.publisher import publisher

logger = logging.getLogger(__name__)

from googleapiclient.discovery import build

def fetch_youtube_transcripts():
    """
    Dynamically fetches the latest videos from geopolitical channels
    configured in config.py and processes their transcripts.
    """
    if not hasattr(config, "YOUTUBE_API_KEY") or not config.YOUTUBE_API_KEY:
        logger.warning("YouTube API Key not found. Skipping YouTube.")
        return

    try:
        # Resolve: 'file_cache is only supported with oauth2client<4.0.0'
        youtube = build("youtube", "v3", developerKey=config.YOUTUBE_API_KEY, cache_discovery=False)
        
        for channel_name in config.YOUTUBE_CHANNELS:
            try:
                # Resolve channel name to ID
                ch_req = youtube.search().list(part="snippet", type="channel", q=channel_name, maxResults=1)
                ch_res = ch_req.execute()
                
                if not ch_res.get("items"):
                    logger.warning(f"Could not find channel: {channel_name}")
                    continue
                    
                channel_id = ch_res["items"][0]["snippet"]["channelId"]
                
                # Fetch newest 2 videos
                vid_req = youtube.search().list(
                    part="id", type="video", channelId=channel_id, order="date", maxResults=2
                )
                vid_res = vid_req.execute()
                
                for item in vid_res.get("items", []):
                    video_id = item["id"]["videoId"]
                    process_video_transcript(video_id, channel_name)
                    
            except Exception as e:
                logger.error(f"YouTube search error for {channel_name}: {e}")
                
    except Exception as build_err:
        logger.error(f"Failed to build YouTube API client: {build_err}")

def process_video_transcript(video_id: str, channel_name: str):
    try:
        # Standard usage for youtube-transcript-api 0.6.2
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)

        full_text = " ".join([t['text'] for t in transcript_list])
        
        # Clean transcript text
        full_text = re.sub(r'\[.*?\]', '', full_text)

        article_data = {
            "type": "transcript",
            "source": f"YouTube:{channel_name}",
            "title": f"Transcript for Video {video_id}",
            "content": full_text,
            "url": f"https://www.youtube.com/watch?v={video_id}",
            "language": "en"
        }
        
        normalized = normalizer.normalize(article_data)
        if not deduplicator.is_duplicate(normalized):
            publisher.publish(normalized)
            logger.info(f"[Ingested] YouTube Transcript Context from: {channel_name}")
            
    except Exception as e:
        logger.error(f"Error fetching transcript for {video_id}: {e}")
