"""
run_discovery.py
Phase 1 entry point.

1. Queries Overpass (OSM) for businesses by category
2. Deduplicates and inserts into businesses table
3. For each business, finds social media account URLs
4. Queues found accounts for Phase 2 scraping

Usage:
    python run_discovery.py                        # full run, all active categories
    python run_discovery.py --category hair_salon  # one category only
    python run_discovery.py --status               # show database summary
    python run_discovery.py --find-social          # run social finder on existing businesses
"""

import argparse
import logging
import json
import sys
import time

from database import init_db, get_db
from config import CATEGORIES, DB_PATH, OVERPASS_DELAY_S
from discovery.overpass import discover as overpass_discover
from discovery.deduplicator import deduplicate_and_insert, print_stats
from discovery.social_finder import find_social_accounts

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("discovery.log"),
    ]
)
log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Step 1: Discover businesses from Overpass
# ---------------------------------------------------------------------------

def run_discovery(target_category: str | None = None) -> None:
    init_db()

    categories_to_run = {}
    if target_category:
        if target_category not in CATEGORIES:
            log.error(f"Unknown category: {target_category}")
            log.info(f"Available: {', '.join(CATEGORIES.keys())}")
            sys.exit(1)
        categories_to_run = {target_category: CATEGORIES[target_category]}
    else:
        categories_to_run = {k: v for k, v in CATEGORIES.items() if v.get("active")}

    log.info(f"Running discovery for {len(categories_to_run)} categories")

    total_inserted = 0
    total_merged   = 0

    for i, (cat_key, cat) in enumerate(categories_to_run.items(), 1):
        log.info(f"\n{'─'*55}")
        log.info(f"[{i}/{len(categories_to_run)}] CATEGORY: {cat_key}")
        log.info(f"{'─'*55}")

        businesses = overpass_discover(
            category=cat_key,
            osm_tag_pairs=cat["osm_tags"],
            expected_platforms=cat["expected_platforms"],
        )

        if not businesses:
            log.warning(f"No businesses found for {cat_key}")
        else:
            inserted, merged = deduplicate_and_insert(businesses)
            total_inserted += inserted
            total_merged   += merged
            log.info(f"Inserted: {inserted} new | Merged: {merged} dupes")

        # Be polite to Overpass between category queries
        if i < len(categories_to_run):
            log.info(f"Waiting {OVERPASS_DELAY_S}s before next category...")
            time.sleep(OVERPASS_DELAY_S)

    log.info(f"\n{'='*55}")
    log.info(f"DISCOVERY COMPLETE")
    log.info(f"  New businesses: {total_inserted}")
    log.info(f"  Merged dupes:   {total_merged}")
    log.info(f"{'='*55}")

    with get_db(DB_PATH) as conn:
        print_stats(conn)

    # Automatically kick off social finding after discovery
    log.info("\nStarting social account finder...")
    run_social_finder(limit=None)


# ---------------------------------------------------------------------------
# Step 2: Find social accounts for discovered businesses
# ---------------------------------------------------------------------------

def run_social_finder(limit: int | None = None) -> None:
    """
    Runs the social finder against businesses that haven't had
    social accounts looked up yet (last_collected IS NULL).
    """
    with get_db(DB_PATH) as conn:
        query = """
            SELECT id, name, name_normalised, website,
                   osm_facebook, osm_instagram, osm_twitter,
                   osm_linkedin, osm_youtube, osm_tiktok,
                   expected_platforms
            FROM businesses
            WHERE last_collected IS NULL
            ORDER BY id ASC
        """
        if limit:
            query += f" LIMIT {limit}"

        businesses = [dict(r) for r in conn.execute(query).fetchall()]

    if not businesses:
        log.info("No businesses pending social account discovery")
        return

    log.info(f"Finding social accounts for {len(businesses)} businesses...")

    for i, biz in enumerate(businesses, 1):
        CHAINS = ["mcdonald","burger king","subway","starbucks","tim horton",
                  "pizza pizza","pizza nova","kfc","popeyes","wendy","harvey",
                  "a&w","second cup","domino","mary brown","tahini","quiznos",
                  "baskin","dairy queen","little caesar","five guys","chipotle"]
        if any(c in biz["name"].lower() for c in CHAINS):
            log.info(f"  Skipping chain: {biz['name']}")
            continue
        log.info(f"\n[{i}/{len(businesses)}] {biz['name']}")

        accounts = find_social_accounts(biz)

        with get_db(DB_PATH) as conn:
            # Store found accounts in social_profiles
            for platform, data in accounts.items():
                try:
                    conn.execute("""
                        INSERT INTO social_profiles
                            (business_id, platform, url, discovered_via, account_exists)
                        VALUES (?, ?, ?, ?, NULL)
                        ON CONFLICT(business_id, platform)
                        DO UPDATE SET url = excluded.url,
                                      discovered_via = excluded.discovered_via
                    """, [biz["id"], platform, data["url"], data["via"]])
                except Exception as e:
                    log.error(f"Failed to store {platform} for {biz['name']}: {e}")

            # Queue confirmed accounts for Phase 2 scraping
            expected = json.loads(biz.get("expected_platforms") or "[]")
            for platform, data in accounts.items():
                priority = 1 if platform in expected else 2
                try:
                    conn.execute("""
                        INSERT OR IGNORE INTO scan_queue
                            (business_id, job_type, platform, url, priority)
                        VALUES (?, 'scrape', ?, ?, ?)
                    """, [biz["id"], platform, data["url"], priority])
                except Exception as e:
                    log.error(f"Failed to queue {platform} for {biz['name']}: {e}")

            # Flag missing expected platforms as findings
            for platform in expected:
                if platform not in accounts:
                    try:
                        conn.execute("""
                            INSERT OR IGNORE INTO findings
                                (business_id, angle, platform, severity, detail, cold_call_line)
                            VALUES (?, 'presence', ?, 'high', ?, ?)
                        """, [
                            biz["id"],
                            platform,
                            f"No {platform.capitalize()} account found",
                            f"I couldn't find a {platform.capitalize()} page for "
                            f"{biz['name']} — your competitors in the area all have one"
                        ])
                    except Exception as e:
                        log.error(f"Failed to log missing {platform}: {e}")

            # Mark business as having had social finder run
            conn.execute("""
                UPDATE businesses SET last_collected = datetime('now')
                WHERE id = ?
            """, [biz["id"]])

            conn.commit()

        found_list = ", ".join(
            f"{p} ({d['via']})" for p, d in accounts.items()
        ) or "none found"
        log.info(f"  Found: {found_list}")


# ---------------------------------------------------------------------------
# Status view
# ---------------------------------------------------------------------------

def show_status() -> None:
    try:
        with get_db(DB_PATH) as conn:
            print_stats(conn)

            total    = conn.execute("SELECT COUNT(*) FROM businesses").fetchone()[0]
            profiled = conn.execute(
                "SELECT COUNT(DISTINCT business_id) FROM social_profiles"
            ).fetchone()[0]
            queued   = conn.execute(
                "SELECT COUNT(*) FROM scan_queue WHERE status = 'pending'"
            ).fetchone()[0]

            print(f"\nPIPELINE STATE")
            print(f"{'─'*40}")
            print(f"  Businesses discovered:  {total}")
            print(f"  Social accounts found:  {profiled} businesses")
            print(f"  Queued for scraping:    {queued} jobs")

            print(f"\nACCOUNTS FOUND BY PLATFORM")
            print(f"{'─'*40}")
            rows = conn.execute("""
                SELECT platform, COUNT(*) as n,
                       SUM(CASE WHEN discovered_via = 'osm'         THEN 1 ELSE 0 END) as from_osm,
                       SUM(CASE WHEN discovered_via = 'website'     THEN 1 ELSE 0 END) as from_web,
                       SUM(CASE WHEN discovered_via = 'handle_guess'THEN 1 ELSE 0 END) as guessed
                FROM social_profiles
                GROUP BY platform ORDER BY n DESC
            """).fetchall()
            for r in rows:
                print(f"  {r['platform']:<12} {r['n']:>4} accounts  "
                      f"(osm:{r['from_osm']} web:{r['from_web']} guess:{r['guessed']})")

            print(f"\nTOP LEADS BY MISSING PLATFORMS")
            print(f"{'─'*60}")
            leads = conn.execute("""
                SELECT b.name, b.category,
                       COUNT(f.id) as missing_count
                FROM businesses b
                LEFT JOIN findings f ON b.id = f.business_id
                    AND f.angle = 'presence'
                    AND f.severity = 'high'
                GROUP BY b.id
                HAVING missing_count > 0
                ORDER BY missing_count DESC
                LIMIT 15
            """).fetchall()
            for r in leads:
                print(f"  {r['name'][:35]:<35} {r['category']:<15} "
                      f"{r['missing_count']} missing platforms")

    except Exception as e:
        print(f"Error reading database: {e}")
        print("Run: python run_discovery.py")


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Lead Radar — Discovery Phase")
    parser.add_argument("--status",      action="store_true",
                        help="Show database summary")
    parser.add_argument("--category",    type=str, default=None,
                        help="Run one category only (e.g. hair_salon)")
    parser.add_argument("--find-social", action="store_true",
                        help="Run social finder on existing businesses without re-discovering")
    args = parser.parse_args()

    if args.status:
        show_status()
    elif args.find_social:
        init_db()
        run_social_finder()
    else:
        run_discovery(target_category=args.category)
