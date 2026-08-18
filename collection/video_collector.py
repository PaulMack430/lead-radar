import re, json, time, logging, requests
from datetime import datetime, timezone
from database import get_db
from config import DB_PATH, YOUTUBE_API_KEY, DOMAIN_DELAYS, SCRAPE_TIMEOUT

log = logging.getLogger(__name__)
HEADERS = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36', 'Accept-Language': 'en-US,en;q=0.9', 'Referer': 'https://www.google.com/'}

def collect_tiktok_videos(business_id, url):
    time.sleep(DOMAIN_DELAYS.get('www.tiktok.com', 5.0))
    try:
        r = requests.get(url, headers=HEADERS, timeout=SCRAPE_TIMEOUT, allow_redirects=True)
        html = r.text
    except Exception as e:
        log.error(f'TikTok fetch failed {url}: {e}')
        return 0
    videos = _parse_tiktok(html)
    if not videos:
        return 0
    stored = _store_videos(business_id, 'tiktok', videos)
    _calculate_trends(business_id, 'tiktok')
    return stored

def _parse_tiktok(html):
    videos = []
    view_m  = re.findall(r'"playCount"\s*:\s*(\d+)', html)
    like_m  = re.findall(r'"diggCount"\s*:\s*(\d+)', html)
    comm_m  = re.findall(r'"commentCount"\s*:\s*(\d+)', html)
    share_m = re.findall(r'"shareCount"\s*:\s*(\d+)', html)
    time_m  = re.findall(r'"createTime"\s*:\s*(\d+)', html)
    desc_m  = re.findall(r'"desc"\s*:\s*"([^"]{0,200})"', html)
    for i in range(min(len(view_m), 30)):
        try:
            views = int(view_m[i])
            if views == 0: continue
            ct = int(time_m[i]) if i < len(time_m) else 0
            pub = datetime.fromtimestamp(ct, tz=timezone.utc).isoformat() if ct else None
            videos.append({'video_id': f'tt_{i}_{views}', 'title': desc_m[i] if i < len(desc_m) else '', 'view_count': views, 'like_count': int(like_m[i]) if i < len(like_m) else 0, 'comment_count': int(comm_m[i]) if i < len(comm_m) else 0, 'share_count': int(share_m[i]) if i < len(share_m) else 0, 'published_at': pub})
        except Exception: continue
    log.info(f'  TikTok: {len(videos)} videos extracted')
    return videos

def collect_youtube_videos(business_id, url):
    if not YOUTUBE_API_KEY: return 0
    hm = re.search(r'youtube\.com/(?:@([^/?]+)|c/([^/?]+)|channel/([^/?]+))', url)
    if not hm: return 0
    handle = hm.group(1) or hm.group(2)
    channel_id = hm.group(3)
    if not channel_id and handle:
        try:
            r = requests.get('https://www.googleapis.com/youtube/v3/channels', params={'part':'id','forHandle':handle,'key':YOUTUBE_API_KEY}, timeout=10)
            items = r.json().get('items',[])
            channel_id = items[0]['id'] if items else None
        except Exception: return 0
    if not channel_id: return 0
    try:
        r = requests.get('https://www.googleapis.com/youtube/v3/channels', params={'part':'contentDetails','id':channel_id,'key':YOUTUBE_API_KEY}, timeout=10)
        items = r.json().get('items',[])
        if not items: return 0
        pid = items[0]['contentDetails']['relatedPlaylists']['uploads']
        r2 = requests.get('https://www.googleapis.com/youtube/v3/playlistItems', params={'part':'contentDetails','playlistId':pid,'maxResults':50,'key':YOUTUBE_API_KEY}, timeout=10)
        vids = [i['contentDetails']['videoId'] for i in r2.json().get('items',[])]
        if not vids: return 0
        r3 = requests.get('https://www.googleapis.com/youtube/v3/videos', params={'part':'statistics,snippet','id':','.join(vids),'key':YOUTUBE_API_KEY}, timeout=10)
        videos = []
        for item in r3.json().get('items',[]):
            s = item.get('statistics',{})
            sn = item.get('snippet',{})
            pub = sn.get('publishedAt','')
            videos.append({'video_id':item['id'],'title':sn.get('title','')[:200],'view_count':int(s.get('viewCount',0) or 0),'like_count':int(s.get('likeCount',0) or 0),'comment_count':int(s.get('commentCount',0) or 0),'share_count':0,'published_at':pub[:19].replace('T',' ') if pub else None})
        stored = _store_videos(business_id, 'youtube', videos)
        _calculate_trends(business_id, 'youtube')
        return stored
    except Exception as e:
        log.error(f'YouTube error: {e}')
        return 0

def _store_videos(business_id, platform, videos):
    stored = 0
    with get_db(DB_PATH) as conn:
        for v in videos:
            try:
                conn.execute('INSERT INTO video_stats (business_id,platform,video_id,title,view_count,like_count,comment_count,share_count,published_at) VALUES (?,?,?,?,?,?,?,?,?) ON CONFLICT(platform,video_id) DO UPDATE SET view_count=excluded.view_count,like_count=excluded.like_count,comment_count=excluded.comment_count,share_count=excluded.share_count,collected_at=datetime("now")',[business_id,platform,v['video_id'],v.get('title',''),v.get('view_count',0),v.get('like_count',0),v.get('comment_count',0),v.get('share_count',0),v.get('published_at')])
                stored += 1
            except Exception as e: log.debug(f'Video insert: {e}')
        conn.commit()
    return stored

def _calculate_trends(business_id, platform):
    with get_db(DB_PATH) as conn:
        videos = [dict(r) for r in conn.execute('SELECT view_count,like_count,comment_count,published_at,title FROM video_stats WHERE business_id=? AND platform=? ORDER BY published_at DESC',[business_id,platform]).fetchall()]
    if not videos: return
    now = datetime.now(timezone.utc)
    dated = []
    for v in videos:
        pub = v.get('published_at')
        try:
            dt = datetime.fromisoformat(str(pub).replace('Z','+00:00'))
            if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
            dated.append({**v,'days_ago':(now-dt).days})
        except Exception: dated.append({**v,'days_ago':999})
    working = [v for v in dated if v['days_ago']<=548] or dated
    days_span = max((v['days_ago'] for v in working),default=30)
    days_span = max(days_span,1)
    label = 'last month' if days_span<=35 else 'last 3 months' if days_span<=95 else 'last 6 months' if days_span<=185 else 'last year' if days_span<=370 else f'last {days_span//30} months'
    vl = [v['view_count'] for v in working if v['view_count']>0]
    ll = [v['like_count'] for v in working]
    cl = [v['comment_count'] for v in working]
    avg_v = sum(vl)/len(vl) if vl else 0
    avg_l = sum(ll)/len(ll) if ll else 0
    avg_c = sum(cl)/len(cl) if cl else 0
    avg_e = (avg_l+avg_c)/avg_v*100 if avg_v>0 else 0
    best = max(working,key=lambda v:v['view_count'],default=None)
    bv = best['view_count'] if best else 0
    bd = best.get('published_at','')[:10] if best else ''
    bt = best.get('title','')[:100] if best else ''
    sv = sorted(vl)
    median = sv[len(sv)//2] if sv else 1
    vr = round(bv/median if median>0 else 1.0,2)
    ppm = round(len(working)/(days_span/30),2)
    gt = 'insufficient_data'
    if len(vl)>=4:
        mid=len(vl)//2
        ea=sum(vl[mid:])/max(len(vl[mid:]),1)
        la=sum(vl[:mid])/max(len(vl[:mid]),1)
        ratio=la/ea if ea>0 else 1
        gt = 'growing' if ratio>=1.3 else 'declining' if ratio<=0.7 else 'flat'
    with get_db(DB_PATH) as conn:
        conn.execute('INSERT INTO content_trends (business_id,platform,video_count,avg_views,avg_likes,avg_comments,avg_engagement,best_video_views,best_video_date,best_video_title,virality_ratio,growth_trend,posts_per_month,days_of_data,timeframe_label) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(business_id,platform) DO UPDATE SET video_count=excluded.video_count,avg_views=excluded.avg_views,avg_likes=excluded.avg_likes,avg_comments=excluded.avg_comments,avg_engagement=excluded.avg_engagement,best_video_views=excluded.best_video_views,best_video_date=excluded.best_video_date,best_video_title=excluded.best_video_title,virality_ratio=excluded.virality_ratio,growth_trend=excluded.growth_trend,posts_per_month=excluded.posts_per_month,days_of_data=excluded.days_of_data,timeframe_label=excluded.timeframe_label,calculated_at=datetime("now")',[business_id,platform,len(working),round(avg_v,1),round(avg_l,1),round(avg_c,1),round(avg_e,2),bv,bd,bt,vr,gt,ppm,days_span,label])
        conn.commit()
    log.info(f'  Trends: {len(working)} videos | avg {avg_v:.0f} views | best {bv:,} | ratio {vr}x | {gt}')

def get_local_competition(business_id, platform='tiktok', radius_km=2.0):
    with get_db(DB_PATH) as conn:
        b = conn.execute('SELECT * FROM businesses WHERE id=?',[business_id]).fetchone()
        if not b or not b['latitude']: return []
        rows = conn.execute('SELECT b2.id,b2.name,b2.address,sp.follower_count,ct.avg_views,ct.avg_engagement,ct.best_video_views,ct.best_video_title,ct.growth_trend,ct.virality_ratio,ct.posts_per_month,ct.timeframe_label,ct.video_count,(6371*acos(min(1.0,cos(radians(?))*cos(radians(b2.latitude))*cos(radians(b2.longitude)-radians(?))+sin(radians(?))*sin(radians(b2.latitude))))) AS distance_km FROM businesses b2 LEFT JOIN social_profiles sp ON b2.id=sp.business_id AND sp.platform=? LEFT JOIN content_trends ct ON b2.id=ct.business_id AND ct.platform=? WHERE b2.category=? AND b2.latitude IS NOT NULL HAVING distance_km<=? ORDER BY COALESCE(ct.avg_views,0) DESC',[b['latitude'],b['longitude'],b['latitude'],platform,platform,b['category'],radius_km]).fetchall()
    results=[]
    for i,r in enumerate(rows,1):
        d=dict(r)
        d['rank']=i
        d['is_target']=r['id']==business_id
        d['total']=len(rows)
        results.append(d)
    return results