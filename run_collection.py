"""
run_collection.py
Phase 2 entry point. Drains the scan_queue, scrapes each social profile,
stores results, and generates findings + lead scores.

Usage:
    python3 run_collection.py              # scrape everything queued
    python3 run_collection.py --limit 20   # test with 20 jobs only
    python3 run_collection.py --status     # show results so far
"""

import argparse
import logging
import sys
import time

from database import get_db
from config import DB_PATH
from collection.scraper import scrape_platform
from collection.analyser import analyse_business

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("collection.log"),
    ]
)
log = logging.getLogger(__name__)


def pop_job(conn) -> dict | None:
    """Claim the next pending scrape job atomically."""
    row = conn.execute("""
        UPDATE scan_queue
        SET status = 'running',
            last_attempt = datetime('now'),
            attempts = attempts + 1
        WHERE id = (
            SELECT id FROM scan_queue
            WHERE status = 'pending'
              AND attempts < 3
            ORDER BY priority ASC, queued_at ASC
            LIMIT 1
        )
        RETURNING *
    """).fetchone()
    conn.commit()
    return dict(row) if row else None


def process_job(job: dict) -> bool:
    """Scrape one job, store results, run analyser. Returns True on success."""
    platform    = job["platform"]
    url         = job["url"]
    business_id = job["business_id"]

    log.info(f"  Scraping {platform}: {url}")

    profile = scrape_platform(platform, url)

    with get_db(DB_PATH) as conn:
        # Store scraped data
        conn.execute("""
            INSERT INTO social_profiles
                (business_id, platform, url, account_exists, http_status,
                 follower_count, following_count, post_count,
                 has_profile_pic, bio_text, bio_link, bio_link_status,
                 is_private, response_rate, last_post_days)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            ON CONFLICT(business_id, platform) DO UPDATE SET
                account_exists  = excluded.account_exists,
                http_status     = excluded.http_status,
                follower_count  = excluded.follower_count,
                following_count = excluded.following_count,
                post_count      = excluded.post_count,
                has_profile_pic = excluded.has_profile_pic,
                bio_text        = excluded.bio_text,
                bio_link        = excluded.bio_link,
                bio_link_status = excluded.bio_link_status,
                is_private      = excluded.is_private,
                response_rate   = excluded.response_rate,
                last_post_days  = excluded.last_post_days,
                collected_at    = datetime('now')
        """, [
            business_id, platform, url,
            1 if profile.get("exists") else 0,
            profile.get("http_status"),
            profile.get("follower_count"),
            profile.get("following_count"),
            profile.get("post_count"),
            1 if profile.get("has_profile_pic") else 0,
            profile.get("bio_text"),
            profile.get("bio_link"),
            profile.get("bio_link_status"),
            1 if profile.get("is_private") else 0,
            profile.get("response_rate"),
            profile.get("last_post_days"),
        ])

        # Mark job done or blocked
        status = "done"
        if profile.get("error") == "login_wall":
            status = "blocked"
        elif profile.get("exists") is None:
            status = "failed"

        conn.execute("""
            UPDATE scan_queue SET status = ? WHERE id = ?
        """, [status, job["id"]])
        conn.commit()

    # Run analyser to generate findings + lead score
    score = analyse_business(business_id)

    exists_str = "exists" if profile.get("exists") else "NOT FOUND"
    followers  = profile.get("follower_count")
    follower_str = f" | {followers:,} followers" if followers is not None else ""
    log.info(f"    {exists_str}{follower_str} | lead score → {score:.0f}")

    return status == "done"


def run_collection(limit: int | None = None) -> None:
    pending = _count_pending()
    if pending == 0:
        log.info("No jobs pending. Run discovery first.")
        return

    cap = min(limit, pending) if limit else pending
    log.info(f"Starting collection — {cap} jobs to process")

    done = 0
    failed = 0

    for i in range(cap):
        with get_db(DB_PATH) as conn:
            job = pop_job(conn)

        if not job:
            log.info("Queue empty")
            break

        biz_name = _get_biz_name(job["business_id"])
        log.info(f"\n[{i+1}/{cap}] {biz_name}")

        success = process_job(job)
        if success:
            done += 1
        else:
            failed += 1

    log.info(f"\n{'='*50}")
    log.info(f"COLLECTION COMPLETE")
    log.info(f"  Processed: {done + failed}")
    log.info(f"  Success:   {done}")
    log.info(f"  Failed:    {failed}")
    log.info(f"{'='*50}\n")

    show_results()


def show_results() -> None:
    with get_db(DB_PATH) as conn:
        total_scored = conn.execute(
            "SELECT COUNT(*) FROM lead_scores"
        ).fetchone()[0]

        hot  = conn.execute(
            "SELECT COUNT(*) FROM lead_scores WHERE priority = 'hot'"
        ).fetchone()[0]
        warm = conn.execute(
            "SELECT COUNT(*) FROM lead_scores WHERE priority = 'warm'"
        ).fetchone()[0]

        print(f"\n{'='*65}")
        print(f"  LEAD SCORES")
        print(f"{'='*65}")
        print(f"  Businesses scored: {total_scored}")
        print(f"  Hot leads:         {hot}")
        print(f"  Warm leads:        {warm}")

        print(f"\n  TOP LEADS")
        print(f"  {'Name':<30} {'Category':<15} {'Score':>6} {'Priority':<8} Issues")
        print(f"  {'─'*30} {'─'*15} {'─'*6} {'─'*8} {'─'*20}")

        leads = conn.execute("""
            SELECT b.name, b.category, ls.composite_score, ls.priority,
                   COUNT(f.id) as finding_count,
                   SUM(CASE f.severity WHEN 'high' THEN 1 ELSE 0 END) as highs
            FROM businesses b
            JOIN lead_scores ls ON b.id = ls.business_id
            LEFT JOIN findings f ON b.id = f.business_id
            GROUP BY b.id
            ORDER BY ls.composite_score DESC
            LIMIT 20
        """).fetchall()

        for r in leads:
            issues = f"{r['highs']} high, {r['finding_count'] - r['highs']} other"
            print(f"  {r['name'][:29]:<30} {r['category'][:14]:<15} "
                  f"{r['composite_score']:>6.0f} {r['priority']:<8} {issues}")

        print(f"\n  FINDINGS BREAKDOWN")
        print(f"  {'─'*50}")
        findings = conn.execute("""
            SELECT angle, severity, COUNT(*) n
            FROM findings
            GROUP BY angle, severity
            ORDER BY angle,
                CASE severity WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END
        """).fetchall()

        current_angle = None
        for r in findings:
            if r["angle"] != current_angle:
                current_angle = r["angle"]
                print(f"\n  {current_angle.upper()}")
            print(f"    {r['severity']:<8} {r['n']:>4} businesses")

        print(f"\n{'='*65}\n")


def _count_pending() -> int:
    with get_db(DB_PATH) as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM scan_queue WHERE status = 'pending'"
        ).fetchone()[0]


def _get_biz_name(business_id: int) -> str:
    with get_db(DB_PATH) as conn:
        row = conn.execute(
            "SELECT name FROM businesses WHERE id = ?", [business_id]
        ).fetchone()
    return row["name"] if row else f"Business #{business_id}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lead Radar — Collection Phase")
    parser.add_argument("--limit",  type=int, default=None,
                        help="Max jobs to process (default: all)")
    parser.add_argument("--status", action="store_true",
                        help="Show results without scraping")
    args = parser.parse_args()

    if args.status:
        show_results()
    else:
        run_collection(limit=args.limit)