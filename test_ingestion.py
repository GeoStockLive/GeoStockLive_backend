"""
Ingestion Engine - Verification Script
Tests: Config, RSS Fetching, Normalization, Deduplication
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import feedparser
from services.ingestion_service.config import config
from services.ingestion_service.ingestion.article_normalizer import normalizer
from services.ingestion_service.ingestion.deduplicator import Deduplicator

print("=" * 60)
print("  INGESTION ENGINE - MODULE VERIFICATION")
print("=" * 60)

# ---- TEST 1: Config ----
print("\n[TEST 1] Config Loading...")
print(f"  Kafka Servers : {config.KAFKA_BOOTSTRAP_SERVERS}")
print(f"  Kafka Topic   : {config.KAFKA_TOPIC}")
print(f"  RSS Feeds     : {list(config.RSS_FEEDS.keys())}")
print("  [PASS] Config OK\n")

# ---- TEST 2: RSS Fetching ----
print("[TEST 2] RSS Feed Fetching...")
total_articles = 0
for source_name, url in config.RSS_FEEDS.items():
    try:
        feed = feedparser.parse(url)
        count = len(feed.entries)
        total_articles += count
        print(f"  [PASS] {source_name}: {count} articles fetched")
        if count > 0:
            print(f"     Sample: {feed.entries[0].get('title', 'No title')[:70]}")
    except Exception as e:
        print(f"  [FAIL] {source_name}: FAILED - {e}")

print(f"\n  Total articles from all sources: {total_articles}")

# ---- TEST 3: Normalization ----
print("\n[TEST 3] Article Normalization...")
try:
    raw_data = {
        "type": "news",
        "source": "TestSource",
        "title": "Test Article Title",
        "content": "This is a test article about stock markets.",
        "url": "https://example.com/test",
        "language": "en"
    }
    normalized = normalizer.normalize(raw_data)
    assert normalized["id"] is not None
    assert normalized["type"] == "news"
    assert normalized["source"] == "TestSource"
    assert normalized["timestamp"] is not None
    print(f"  ID        : {normalized['id']}")
    print(f"  Type      : {normalized['type']}")
    print(f"  Source    : {normalized['source']}")
    print(f"  Timestamp : {normalized['timestamp']}")
    print("  [PASS] Normalization OK\n")
except Exception as e:
    print(f"  [FAIL] Normalization FAILED: {e}\n")

# ---- TEST 4: Deduplication ----
print("[TEST 4] Deduplication...")
try:
    dedup = Deduplicator()
    art1 = {"url": "https://example.com/article1", "title": "Breaking News", "content": "Content 1"}
    art2 = {"url": "https://example.com/article1", "title": "Breaking News", "content": "Content 1"}
    art3 = {"url": "https://example.com/article2", "title": "Different News", "content": "Content 2"}

    r1 = dedup.is_duplicate(art1)
    r2 = dedup.is_duplicate(art2)
    r3 = dedup.is_duplicate(art3)

    status1 = "[PASS]" if not r1 else "[FAIL]"
    status2 = "[PASS]" if r2 else "[FAIL]"
    status3 = "[PASS]" if not r3 else "[FAIL]"

    print(f"  Article 1 (new)       : is_duplicate={r1}  {status1}")
    print(f"  Article 2 (duplicate) : is_duplicate={r2}  {status2}")
    print(f"  Article 3 (new)       : is_duplicate={r3}  {status3}")

    assert not r1 and r2 and not r3
    print("  [PASS] Deduplication OK\n")
except Exception as e:
    print(f"  [FAIL] Deduplication FAILED: {e}\n")

# ---- TEST 5: Full Pipeline (RSS -> Normalize -> Dedup) ----
print("[TEST 5] Full Pipeline (RSS -> Normalize -> Deduplicate)...")
try:
    dedup = Deduplicator()
    published_count = 0
    skipped_count = 0

    for source_name, url in config.RSS_FEEDS.items():
        feed = feedparser.parse(url)
        for entry in feed.entries[:5]:
            article_data = {
                "type": "news",
                "source": source_name,
                "title": entry.get("title"),
                "content": entry.get("summary", entry.get("description", "")),
                "url": entry.get("link"),
                "language": "en"
            }
            normalized = normalizer.normalize(article_data)
            if not dedup.is_duplicate(normalized):
                published_count += 1
            else:
                skipped_count += 1

    print(f"  Published (unique) : {published_count}")
    print(f"  Skipped (duplicate): {skipped_count}")
    print("  [PASS] Full Pipeline OK\n")
except Exception as e:
    print(f"  [FAIL] Full Pipeline FAILED: {e}\n")

print("=" * 60)
print("  ALL TESTS COMPLETE")
print("=" * 60)
