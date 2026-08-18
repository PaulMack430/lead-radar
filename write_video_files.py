import os
os.makedirs("collection", exist_ok=True)

open("collection/video_collector.py", "w").write("""
import re, json, time, logging, requests
from datetime import datetime, timezone
from database import get_db
from config import DB_PATH, YOUTUBE_API_KEY, DOMAIN_DELAYS, SCRAPE_TIMEOUT

log = logging.getLogger(__name__)
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36", "Accept-Language": "en-US,en;q=0.9", "Referer": "https://www.google.com/"}

def collect_tiktok_videos(business_id, url):
    time.sleep(DOMAIN_DELAYS.get("www.tiktok.com", 5.0))
    try:
        r = requests.get(url, headers=HEADERS, timeout=SCRAPE_TIMEOUT, allow_redirects=True)
        html = r.text
    except Exception as e:
        log.error(f"TikTok fetch failed {url}: {e}")
        return 0
    videos = _parse_tiktok_videos(html)
    if not videos:
        log.warning(f"No videos found: {url}")
        return 0
    stored = _store_videos(business_id, "tiktok", videos)
    _calculate_trends(business_id, "tiktok")
    return stored

def _parse_tiktok_videos(html):
    videos = []
    for pattern in [r'"playCount"\\s*:\\s*(\\d+)', r'"diggCount"\\s*:\\s*(\\d+)']:
        if re.search(pattern, html):
            break
    else:
        return []
    view_m  = re.findall(r'"playCount"\\s*:\\s*(\\d+)', html)
    like_m  = re.findall(r'"diggCount"\\s*:\\s*(\\d+)', html)
    comm_m  = re.findall(r'"commentCount"\\s*:\\s*(\\d+)', html)
    share_m = re.findall(r'"shareCount"\\s*:\\s*(\\d+)', html)
    time_m  = re.findall(r'"createTime"\\s*:\\s*(\\d+)', html)
    desc_m  = re.findall(r'"desc"\\s*:\\s*"([^"]{0,200})"', html)
    count = min(len(view_m), 30)
    for i in range(count):
        try:
            views = int(view_m[i])
            if views == 0:
                continue
            create_time = int(time_m[i]) if i < len(time_m) else 0
            published = datetime.fromtimestamp(create_time, tz=timezone.utc).isoformat() if create_time else None
            videos.append({
                "video_id":      f"tt_{i}_{views}",
                "title":         desc_m[i] if i < len(desc_m) else "",
                "view_count":    views,
                "like_count":    int(like_m[i]) if i < len(like_m) else 0,
                "comment_count": int(comm_m[i]) if i < len(comm_m) else 0,
                "share_count":   int(share_m[i]) if i < len(share_m) else 0,
                "published_at":  published,
            })
        except Exception:
            continue
    log.info(f"  TikTok: extracted {len(videos)} videos")
    return videos

def collect_youtube_videos(business_id, url):
    if not YOUTUBE_API_KEY:
        return 0
    handle_match = re.search(r"youtube\\.com/(?:@([^/?]+)|c/([^/?]+)|channel/([^/?]+))", url)
    if not handle_match:
        return 0
    handle = handle_match.group(1) or handle_match.group(2)
    channel_id = handle_match.group(3)
    if not channel_id and handle:
        try:
            r = requests.get("https://www.googleapis.com/youtube/v3/channels",
                params={"part":"id","forHandle":handle,"key":YOUTUBE_API_KEY}, timeout=10)
            items = r.json().get("items",[])
            channel_id = items[0]["id"] if items else None
        except Exception:
            return 0
    if not channel_id:
        return 0
    try:
        r = requests.get("https://www.googleapis.com/youtube/v3/channels",
            params={"part":"contentDetails","id":channel_id,"key":YOUTUBE_API_KEY}, timeout=10)
        items = r.json().get("items",[])
        if not items:
            return 0
        playlist_id = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
        r2 = requests.get("https://www.googleapis.com/youtube/v3/playlistItems",
            params={"part":"contentDetails","playlistId":playlist_id,"maxResults":50,"key":YOUTUBE_API_KEY}, timeout=10)
        video_ids = [i["contentDetails"]["videoId"] for i in r2.json().get("items",[])]
        if not video_ids:
            return 0
        r3 = requests.get("https://www.googleapis.com/youtube/v3/videos",
            params={"part":"statistics,snippet","id":",".join(video_ids),"key":YOUTUBE_API_KEY}, timeout=10)
        videos = []
        for item in r3.json().get("items",[]):
            stats = item.get("statistics",{})
            snippet = item.get("snippet",{})
            pub = snippet.get("publishedAt","")
            videos.append({
                "video_id":      item["id"],
                "title":         snippet.get("title","")[:200],
                "view_count":    int(stats.get("viewCount",0) or 0),
                "like_count":    int(stats.get("likeCount",0) or 0),
                "comment_count": int(stats.get("commentCount",0) or 0),
                "share_count":   0,
                "published_at":  pub[:19].replace("T"," ") if pub else None,
            })
        stored = _store_videos(business_id, "youtube", videos)
        _calculate_trends(business_id, "youtube")
        return stored
    except Exception as e:
        log.error(f"YouTube API error: {e}")
        return 0

def _store_videos(business_id, platform, videos):
    stored = 0
    with get_db(DB_PATH) as conn:
        for v in videos:
            try:
                conn.execute("INSERT INTO video_stats (business_id,platform,video_id,title,view_count,like_count,comment_count,share_count,published_at) VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT(platform,video_id) DO UPDATE SET view_count=excluded.view_count,like_count=excluded.like_count,comment_count=excluded.comment_count,share_count=excluded.share_count,collected_at=datetime('now')",
                    [business_id,platform,v["video_id"],v.get("title",""),v.get("view_count",0),v.get("like_count",0),v.get("comment_count",0),v.get("share_count",0),v.get("published_at")])
                stored += 1
            except Exception as e:
                log.debug(f"Video insert: {e}")
        conn.commit()
    return stored

def _calculate_trends(business_id, platform):
    with get_db(DB_PATH) as conn:
        videos = [dict(r) for r in conn.execute("SELECT view_count,like_count,comment_count,share_count,published_at,title FROM video_stats WHERE business_id=? AND platform=? ORDER BY published_at DESC",[business_id,platform]).fetchall()]
    if not videos:
        return
    now = datetime.now(timezone.utc)
    dated = []
    for v in videos:
        pub = v.get("published_at")
        try:
            dt = datetime.fromisoformat(str(pub).replace("Z","+00:00"))
            if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
            dated.append({**v,"days_ago":(now-dt).days})
        except Exception:
            dated.append({**v,"days_ago":999})
    working = [v for v in dated if v["days_ago"]<=548] or dated
    days_span = max((v["days_ago"] for v in working),default=30)
    days_span = max(days_span,1)
    label = "last month" if days_span<=35 else "last 3 months" if days_span<=95 else "last 6 months" if days_span<=185 else "last year" if days_span<=370 else f"last {days_span//30} months"
    views_list = [v["view_count"] for v in working if v["view_count"]>0]
    likes_list = [v["like_count"] for v in working]
    comms_list = [v["comment_count"] for v in working]
    avg_views = sum(views_list)/len(views_list) if views_list else 0
    avg_likes = sum(likes_list)/len(likes_list) if likes_list else 0
    avg_comments = sum(comms_list)/len(comms_list) if comms_list else 0
    avg_engagement = (avg_likes+avg_comments)/avg_views*100 if avg_views>0 else 0
    best = max(working,key=lambda v:v["view_count"],default=None)
    best_views = best["view_count"] if best else 0
    best_date = best.get("published_at","")[:10] if best else ""
    best_title = best.get("title","")[:100] if best else ""
    sorted_views = sorted(views_list)
    median = sorted_views[len(sorted_views)//2] if sorted_views else 1
    virality_ratio = round(best_views/median if median>0 else 1.0,2)
    posts_per_month = round(len(working)/(days_span/30),2)
    growth_trend = "insufficient_data"
    if len(views_list)>=4:
        mid=len(views_list)//2
        early_avg=sum(views_list[mid:])/max(len(views_list[mid:]),1)
        late_avg=sum(views_list[:mid])/max(len(views_list[:mid]),1)
        ratio=late_avg/early_avg if early_avg>0 else 1
        growth_trend = "growing" if ratio>=1.3 else "declining" if ratio<=0.7 else "flat"
    with get_db(DB_PATH) as conn:
        conn.execute("INSERT INTO content_trends (business_id,platform,video_count,avg_views,avg_likes,avg_comments,avg_engagement,best_video_views,best_video_date,best_video_title,virality_ratio,growth_trend,posts_per_month,days_of_data,timeframe_label) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(business_id,platform) DO UPDATE SET video_count=excluded.video_count,avg_views=excluded.avg_views,avg_likes=excluded.avg_likes,avg_comments=excluded.avg_comments,avg_engagement=excluded.avg_engagement,best_video_views=excluded.best_video_views,best_video_date=excluded.best_video_date,best_video_title=excluded.best_video_title,virality_ratio=excluded.virality_ratio,growth_trend=excluded.growth_trend,posts_per_month=excluded.posts_per_month,days_of_data=excluded.days_of_data,timeframe_label=excluded.timeframe_label,calculated_at=datetime('now')",
            [business_id,platform,len(working),round(avg_views,1),round(avg_likes,1),round(avg_comments,1),round(avg_engagement,2),best_views,best_date,best_title,virality_ratio,growth_trend,posts_per_month,days_span,label])
        conn.commit()
    log.info(f"  Trends: {len(working)} videos | avg {avg_views:.0f} views | best {best_views:,} | ratio {virality_ratio}x | {growth_trend}")

def get_local_competition(business_id, platform="tiktok", radius_km=2.0):
    with get_db(DB_PATH) as conn:
        b = conn.execute("SELECT * FROM businesses WHERE id=?",[business_id]).fetchone()
        if not b or not b["latitude"]:
            return []
        rows = conn.execute("""
            SELECT b2.id,b2.name,b2.address,sp.follower_count,
                   ct.avg_views,ct.avg_engagement,ct.best_video_views,
                   ct.best_video_title,ct.growth_trend,ct.virality_ratio,
                   ct.posts_per_month,ct.timeframe_label,ct.video_count,
                   (6371*acos(min(1.0,cos(radians(?))*cos(radians(b2.latitude))*cos(radians(b2.longitude)-radians(?))+sin(radians(?))*sin(radians(b2.latitude))))) AS distance_km
            FROM businesses b2
            LEFT JOIN social_profiles sp ON b2.id=sp.business_id AND sp.platform=?
            LEFT JOIN content_trends ct ON b2.id=ct.business_id AND ct.platform=?
            WHERE b2.category=? AND b2.latitude IS NOT NULL
            HAVING distance_km<=?
            ORDER BY COALESCE(ct.avg_views,0) DESC
        """,[b["latitude"],b["longitude"],b["latitude"],platform,platform,b["category"],radius_km]).fetchall()
    results = []
    for i,r in enumerate(rows,1):
        d = dict(r)
        d["rank"] = i
        d["is_target"] = r["id"]==business_id
        d["total"] = len(rows)
        results.append(d)
    return results
""")
print("video_collector.py written")

open("run_videos.py", "w").write("""
import argparse, logging, sys
from database import get_db
from config import DB_PATH
from collection.video_collector import collect_tiktok_videos, collect_youtube_videos, get_local_competition

logging.basicConfig(level=logging.INFO,format="%(asctime)s  %(levelname)-7s  %(message)s",datefmt="%H:%M:%S",handlers=[logging.StreamHandler(sys.stdout),logging.FileHandler("videos.log")])
log = logging.getLogger(__name__)

def run_video_collection(platform=None, limit=None):
    with get_db(DB_PATH) as conn:
        jobs = []
        if platform in (None,"tiktok"):
            rows = conn.execute(\"\"\"SELECT sp.business_id,sp.url,b.name FROM social_profiles sp
                JOIN businesses b ON b.id=sp.business_id
                WHERE sp.platform='tiktok' AND sp.account_exists=1
                AND sp.business_id NOT IN (SELECT DISTINCT business_id FROM content_trends WHERE platform='tiktok')
                ORDER BY b.name\"\"\").fetchall()
            jobs += [{"platform":"tiktok",**dict(r)} for r in rows]
        if platform in (None,"youtube"):
            rows = conn.execute(\"\"\"SELECT sp.business_id,sp.url,b.name FROM social_profiles sp
                JOIN businesses b ON b.id=sp.business_id
                WHERE sp.platform='youtube' AND sp.account_exists=1
                AND sp.discovered_via!='handle_guess'
                AND sp.business_id NOT IN (SELECT DISTINCT business_id FROM content_trends WHERE platform='youtube')
                ORDER BY b.name\"\"\").fetchall()
            jobs += [{"platform":"youtube",**dict(r)} for r in rows]
    if limit: jobs = jobs[:limit]
    if not jobs:
        log.info("No new accounts to collect")
        show_status()
        return
    log.info(f"Collecting video data for {len(jobs)} accounts")
    done = 0
    for i,j in enumerate(jobs,1):
        log.info(f"\\n[{i}/{len(jobs)}] {j['name']} — {j['platform']}")
        count = collect_tiktok_videos(j["business_id"],j["url"]) if j["platform"]=="tiktok" else collect_youtube_videos(j["business_id"],j["url"])
        log.info(f"  Stored {count} videos" if count else "  No videos retrieved")
        if count: done += 1
    log.info(f"\\nDone: {done}/{len(jobs)}")
    show_status()

def show_status():
    with get_db(DB_PATH) as conn:
        try:
            total_v = conn.execute("SELECT COUNT(*) FROM video_stats").fetchone()[0]
            total_t = conn.execute("SELECT COUNT(*) FROM content_trends").fetchone()[0]
        except Exception:
            print("Video tables not ready — run collection first")
            return
        print(f"\\n{'='*65}\\n  VIDEO DATA  |  {total_v:,} videos stored  |  {total_t} businesses with trends\\n{'='*65}")
        trends = conn.execute(\"\"\"SELECT b.name,ct.platform,ct.video_count,ct.avg_views,
            ct.best_video_views,ct.growth_trend,ct.virality_ratio,ct.timeframe_label,ct.avg_engagement
            FROM content_trends ct JOIN businesses b ON b.id=ct.business_id
            ORDER BY ct.avg_views DESC LIMIT 20\"\"\").fetchall()
        print(f"  {'Name':<28} {'Plat':<8} {'Videos':>6} {'Avg Views':>10} {'Best':>10} {'Trend':<12} {'Ratio':>6}")
        print(f"  {'─'*28} {'─'*8} {'─'*6} {'─'*10} {'─'*10} {'─'*12} {'─'*6}")
        icons = {"growing":"↑","declining":"↓","flat":"→","insufficient_data":"?"}
        for r in trends:
            icon = icons.get(r["growth_trend"],"?")
            print(f"  {r['name'][:27]:<28} {r['platform']:<8} {r['video_count']:>6} {r['avg_views']:>10,.0f} {r['best_video_views']:>10,} {icon+' '+str(r['growth_trend']):<12} {r['virality_ratio']:>6.1f}x")
        print(f"{'='*65}\\n")

if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit",type=int,default=None)
    parser.add_argument("--platform",type=str,default=None,choices=["tiktok","youtube"])
    parser.add_argument("--status",action="store_true")
    args = parser.parse_args()
    if args.status: show_status()
    else: run_video_collection(platform=args.platform,limit=args.limit)
""")
print("run_videos.py written")
