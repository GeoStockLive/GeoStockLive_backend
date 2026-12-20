import os
import logging
from dotenv import load_dotenv
from googleapiclient.discovery import build
from youtube_transcript_api import YouTubeTranscriptApi

load_dotenv()

# Disable API Discovery cache warnings
logging.getLogger('googleapiclient.discovery_cache').setLevel(logging.ERROR)

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

def test_yt_api():
    if not YOUTUBE_API_KEY:
        print("❌ YOUTUBE_API_KEY environment variable is not set.")
        return

    print("--- Testing YouTube API Key from environment ---")
    try:
        # 1. Test Search API
        youtube = build('youtube', 'v3', developerKey=YOUTUBE_API_KEY, cache_discovery=False)
        request = youtube.search().list(
            q="stock market news",
            part="snippet",
            maxResults=1,
            type="video"
        )
        response = request.execute()
        
        if response.get('items'):
            video_id = response['items'][0]['id']['videoId']
            title = response['items'][0]['snippet']['title']
            print(f"✅ Search Success! Found video: '{title}' (ID: {video_id})")
            
            # 2. Test Transcript API (Using the version-specific methods found in dir())
            print(f"--- Attempting Transcript Fetch for {video_id} ---")
            try:
                # Try the 'list' then 'fetch' pattern since dir() showed these
                # Many versions of this library use list_transcripts, but this one has 'list'
                try:
                    # Attempt 1: Standard newer way
                    from youtube_transcript_api import YouTubeTranscriptApi as YTA
                    transcript = YTA.get_transcript(video_id)
                    print(f"✅ Transcript Success (Standard)! First line: {transcript[0]['text']}")
                except AttributeError:
                    # Attempt 2: Version 1.2.4 specific (possibly custom fork or very old)
                    print("⚠️ Standard 'get_transcript' missing. Trying '.list().fetch()'...")
                    # Based on dir(), list and fetch exist. 
                    # Usually list() returns an object that has fetch()
                    transcript = YouTubeTranscriptApi().list(video_id).fetch()
                    print(f"✅ Transcript Success (Legacy)! First line: {transcript[0]['text']}")
                    
            except Exception as e:
                print(f"❌ Transcript Error: {str(e)}")
                print("Suggestion: This API key works for searching, but the video chosen might not have captions enabled, or the library version is incompatible.")
        else:
            print("❌ No videos found. Check API key quotas or restrictions.")
            
    except Exception as e:
        print(f"❌ API Search Error: {str(e)}")

if __name__ == "__main__":
    test_yt_api()
