"""
discovery/deduplicator.py
Merges business records from Overpass — same business can appear as
both a node and a way, or appear twice under different OSM tag pairs.
"""

import re
import logging
from difflib import SequenceMatcher
from database import get_db
from config import FUZZY_THRESHOLD, DB_PATH

log = logging.getLogger(__name__)


def deduplicate_and_insert(businesses: list[dict]) -> tuple[int, int]:
    """
    Deduplicates a list of business dicts and inserts into the database.
    Returns (inserted, merged).
    """
    inserted = 0
    merged   = 0

    with get_db(DB_PATH) as conn:
        existing = [
            dict(r) for r in conn.execute(
                "SELECT id, name_normalised, address, osm_id, osm_type FROM businesses"
            ).fetchall()
        ]

        for biz in businesses:
            match_id = _find_match(biz, existing)

            if match_id:
                _merge_into(conn, match_id, biz)
                merged += 1
            else:
                row_id = _insert(conn, biz)
                if row_id:
                    inserted += 1
                    existing.append({
                        "id":               row_id,
                        "name_normalised":  biz.get("name_normalised", ""),
                        "address":          biz.get("address", ""),
                        "osm_id":           biz.get("osm_id"),
                        "osm_type":         biz.get("osm_type"),
                    })

        conn.commit()

    return inserted, merged


def _find_match(biz: dict, existing: list[dict]) -> int | None:
    osm_id   = biz.get("osm_id")
    osm_type = biz.get("osm_type")

    for row in existing:
        # Exact OSM ID match
        if osm_id and row.get("osm_id") == osm_id and row.get("osm_type") == osm_type:
            return row["id"]

        # Fuzzy name + same street number
        if (_names_match(biz.get("name_normalised", ""),
                         row.get("name_normalised", "")) and
            _addresses_match(biz.get("address", ""),
                             row.get("address", ""))):
            return row["id"]

    return None


def _names_match(a: str, b: str) -> bool:
    if not a or not b:
        return False
    # Sort words so "Joe Barber" and "Barber Joe" still match
    a_sorted = " ".join(sorted(a.split()))
    b_sorted = " ".join(sorted(b.split()))
    ratio = SequenceMatcher(None, a_sorted, b_sorted).ratio() * 100
    return ratio >= FUZZY_THRESHOLD


def _addresses_match(a: str, b: str) -> bool:
    num_a = _street_number(a)
    num_b = _street_number(b)
    return bool(num_a and num_b and num_a == num_b)


def _street_number(address: str) -> str:
    m = re.match(r"^(\d+)", (address or "").strip())
    return m.group(1) if m else ""


def _merge_into(conn, existing_id: int, incoming: dict) -> None:
    """Fill in null fields in existing record with incoming data."""
    existing = dict(conn.execute(
        "SELECT * FROM businesses WHERE id = ?", [existing_id]
    ).fetchone())

    updates = {}
    fillable = [
        "phone", "website", "city", "postcode",
        "latitude", "longitude", "address",
        "osm_facebook", "osm_instagram", "osm_twitter",
        "osm_linkedin", "osm_youtube", "osm_tiktok",
    ]
    for field in fillable:
        if not existing.get(field) and incoming.get(field):
            updates[field] = incoming[field]

    if updates:
        set_clause = ", ".join(f"{k} = ?" for k in updates)
        conn.execute(
            f"UPDATE businesses SET {set_clause} WHERE id = ?",
            list(updates.values()) + [existing_id]
        )


def _insert(conn, biz: dict) -> int | None:
    cols  = ", ".join(biz.keys())
    placeholders = ", ".join("?" for _ in biz)
    try:
        cursor = conn.execute(
            f"INSERT OR IGNORE INTO businesses ({cols}) VALUES ({placeholders})",
            list(biz.values())
        )
        return cursor.lastrowid if cursor.lastrowid else None
    except Exception as e:
        log.error(f"Insert failed for {biz.get('name')}: {e}")
        return None


def print_stats(conn) -> None:
    total    = conn.execute("SELECT COUNT(*) FROM businesses").fetchone()[0]
    cats     = conn.execute(
        "SELECT category, COUNT(*) n FROM businesses GROUP BY category ORDER BY n DESC"
    ).fetchall()
    with_social = conn.execute(
        "SELECT COUNT(*) FROM businesses WHERE osm_facebook IS NOT NULL "
        "OR osm_instagram IS NOT NULL"
    ).fetchone()[0]

    print(f"\n{'='*50}")
    print(f"  DISCOVERY SUMMARY")
    print(f"{'='*50}")
    print(f"  Total businesses:       {total}")
    print(f"  With OSM social tags:   {with_social}  ← ready to scrape immediately")
    print(f"\n  By category:")
    for r in cats:
        print(f"    {r['category']:<22} {r['n']}")
    print(f"{'='*50}\n")
