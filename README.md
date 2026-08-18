# Social Media Data Collector

Pulls metrics from YouTube, Instagram, Facebook, TikTok, and Snapchat
into a local SQLite database. Part of the video generation pipeline.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Fill in your API keys in .env
```

## Run

```bash
# All platforms
python -m social_collector.run

# Specific platforms
python -m social_collector.run --platform youtube tiktok

# Scheduled (every 24hrs)
python -m social_collector.scheduler
```

## What Gets Collected

| Field | YouTube | Instagram | Facebook | TikTok | Snapchat |
|---|---|---|---|---|---|
| Views | ✅ | ✅ | ✅ | ✅ | ✅ |
| Completion rate | ✅ | ✅ | ✅ | ⚠️ | ✅ |
| Likes | ✅ | ✅ | ✅ | ✅ | ❌ |
| Shares | ✅ | ✅ | ✅ | ✅ | ✅ |
| Saves | ❌ | ✅ | ❌ | ✅ | ❌ |
| Revenue | ✅ | ❌ | ⚠️ | ❌ | ✅ |
| Impressions | ✅ | ✅ | ✅ | ❌ | ✅ |
| CTR | ✅ | ❌ | ❌ | ❌ | ❌ |

⚠️ = partial or requires additional setup

## Database

All metrics stored in `./data/metrics.db` (SQLite).

Query top performers:
```python
from social_collector.db.store import get_top_videos
top = get_top_videos(platform="youtube", limit=10)
```

## Adding to the Pipeline

```python
from social_collector.db.store import get_top_videos

# Feed top performers to LLM script generator
top_videos = get_top_videos(limit=10)
# Each dict has: platform, title, views, completion_rate,
#                shares, saves, revenue_usd, score
```
