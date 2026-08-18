import argparse, logging, sys
from database import get_db
from config import DB_PATH
from collection.video_collector import collect_tiktok_videos, collect_youtube_videos, get_local_competition

logging.basicConfig(level=logging.INFO,format='%(asctime)s  %(levelname)-7s  %(message)s',datefmt='%H:%M:%S',handlers=[logging.StreamHandler(sys.stdout),logging.FileHandler('videos.log')])
log = logging.getLogger(__name__)

def run_video_collection(platform=None, limit=None):
    with get_db(DB_PATH) as conn:
        jobs = []
        if platform in (None,'tiktok'):
            rows = conn.execute('SELECT sp.business_id,sp.url,b.name FROM social_profiles sp JOIN businesses b ON b.id=sp.business_id WHERE sp.platform="tiktok" AND sp.account_exists=1 AND sp.business_id NOT IN (SELECT DISTINCT business_id FROM content_trends WHERE platform="tiktok") ORDER BY b.name').fetchall()
            jobs += [{'platform':'tiktok',**dict(r)} for r in rows]
        if platform in (None,'youtube'):
            rows = conn.execute('SELECT sp.business_id,sp.url,b.name FROM social_profiles sp JOIN businesses b ON b.id=sp.business_id WHERE sp.platform="youtube" AND sp.account_exists=1 AND sp.discovered_via!="handle_guess" AND sp.business_id NOT IN (SELECT DISTINCT business_id FROM content_trends WHERE platform="youtube") ORDER BY b.name').fetchall()
            jobs += [{'platform':'youtube',**dict(r)} for r in rows]
    if limit: jobs = jobs[:limit]
    if not jobs:
        log.info('No new accounts to collect')
        show_status()
        return
    log.info(f'Collecting video data for {len(jobs)} accounts')
    done = 0
    for i,j in enumerate(jobs,1):
        log.info(f'\n[{i}/{len(jobs)}] {j["name"]} — {j["platform"]}')
        count = collect_tiktok_videos(j['business_id'],j['url']) if j['platform']=='tiktok' else collect_youtube_videos(j['business_id'],j['url'])
        log.info(f'  Stored {count} videos' if count else '  No videos retrieved')
        if count: done += 1
    log.info(f'\nDone: {done}/{len(jobs)}')
    show_status()

def show_status():
    with get_db(DB_PATH) as conn:
        try:
            tv = conn.execute('SELECT COUNT(*) FROM video_stats').fetchone()[0]
            tt = conn.execute('SELECT COUNT(*) FROM content_trends').fetchone()[0]
        except Exception:
            print('Video tables not ready')
            return
        print(f'\n{"="*65}')
        print(f'  VIDEO DATA  |  {tv:,} videos  |  {tt} businesses with trends')
        print(f'{"="*65}')
        trends = conn.execute('SELECT b.name,ct.platform,ct.video_count,ct.avg_views,ct.best_video_views,ct.growth_trend,ct.virality_ratio,ct.timeframe_label FROM content_trends ct JOIN businesses b ON b.id=ct.business_id ORDER BY ct.avg_views DESC LIMIT 20').fetchall()
        icons = {'growing':'↑','declining':'↓','flat':'→','insufficient_data':'?'}
        print(f'  {"Name":<28} {"Plat":<8} {"Videos":>6} {"Avg Views":>10} {"Best":>10} {"Trend":<12} {"Ratio":>6}')
        print(f'  {"─"*28} {"─"*8} {"─"*6} {"─"*10} {"─"*10} {"─"*12} {"─"*6}')
        for r in trends:
            icon = icons.get(r['growth_trend'],'?')
            print(f'  {r["name"][:27]:<28} {r["platform"]:<8} {r["video_count"]:>6} {r["avg_views"]:>10,.0f} {r["best_video_views"]:>10,} {icon+" "+str(r["growth_trend"]):<12} {r["virality_ratio"]:>6.1f}x')
        print(f'{"="*65}\n')

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit',type=int,default=None)
    parser.add_argument('--platform',type=str,default=None,choices=['tiktok','youtube'])
    parser.add_argument('--status',action='store_true')
    args = parser.parse_args()
    if args.status: show_status()
    else: run_video_collection(platform=args.platform,limit=args.limit)