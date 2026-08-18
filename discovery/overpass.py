"""
discovery/overpass.py
Queries the Overpass API (OpenStreetMap) to discover businesses
by category within a radius of the configured coordinates.

Free, no API key, no rate limit beyond being polite.
Returns businesses with name, address, phone, website,
and any social media tags already set in OSM.
"""

import requests
import time
import json
import logging
import re
from config import (
    OVERPASS_ENDPOINTS, OVERPASS_TIMEOUT, OVERPASS_DELAY_S,
    SEARCH_LAT, SEARCH_LNG, SEARCH_RADIUS_M
)

log = logging.getLogger(__name__)

# OSM tags that contain social media profile URLs or handles
OSM_SOCIAL_TAGS = {
    "facebook":  ["contact:facebook", "facebook"],
    "instagram": ["contact:instagram", "instagram"],
    "twitter":   ["contact:twitter",  "twitter"],
    "linkedin":  ["contact:linkedin"],
    "youtube":   ["contact:youtube"],
    "tiktok":    ["contact:tiktok"],
}


def build_query(osm_tag_pairs: list[tuple], lat: float, lng: float,
                radius_m: int) -> str:
    """
    Builds an Overpass QL query for multiple (key, value) tag pairs.
    Queries both nodes (point features) and ways (area features).
    Uses 'out center tags' so ways also return a centre coordinate.
    """
    union_parts = []
    for key, value in osm_tag_pairs:
        union_parts.append(
            f'  node["{key}"="{value}"](around:{radius_m},{lat},{lng});'
        )
        union_parts.append(
            f'  way["{key}"="{value}"](around:{radius_m},{lat},{lng});'
        )

    union_body = "\n".join(union_parts)

    return f"""[out:json][timeout:{OVERPASS_TIMEOUT}];
(
{union_body}
);
out center tags;"""


def run_query(query: str) -> list[dict] | None:
    """
    Executes an Overpass query against available endpoints.
    Falls back through endpoint list if one is slow or down.
    Returns list of OSM elements or None on total failure.
    """
    for endpoint in OVERPASS_ENDPOINTS:
        try:
            log.debug(f"Trying endpoint: {endpoint}")
            r = requests.post(
                endpoint,
                data={"data": query},
                timeout=OVERPASS_TIMEOUT + 10,
                headers={"User-Agent": "LeadRadar/1.0 (local business research)"}
            )

            if r.status_code == 429:
                log.warning(f"Rate limited by {endpoint} — trying next")
                continue

            if r.status_code == 504:
                log.warning(f"Timeout from {endpoint} — trying next")
                continue

            r.raise_for_status()
            data = r.json()
            elements = data.get("elements", [])
            log.info(f"Overpass returned {len(elements)} elements from {endpoint}")
            return elements

        except requests.exceptions.Timeout:
            log.warning(f"Request timed out: {endpoint}")
            continue
        except requests.RequestException as e:
            log.warning(f"Request failed ({endpoint}): {e}")
            continue

    log.error("All Overpass endpoints failed")
    return None


def parse_element(element: dict, category: str,
                  expected_platforms: list[str]) -> dict | None:
    """
    Converts a raw OSM element into our businesses table format.
    Returns None if the element has no usable name.
    """
    tags = element.get("tags", {})
    name = tags.get("name") or tags.get("brand")
    if not name:
        return None

    # Coordinates — nodes have lat/lon directly, ways have a center object
    if element["type"] == "node":
        lat = element.get("lat")
        lng = element.get("lon")
    else:
        center = element.get("center", {})
        lat = center.get("lat")
        lng = center.get("lon")

    # Build address from OSM addr:* tags
    address_parts = [
        tags.get("addr:housenumber", ""),
        tags.get("addr:street", ""),
    ]
    address = " ".join(p for p in address_parts if p).strip()
    if not address:
        address = tags.get("addr:full", "")

    # Extract social tags — normalise to full URLs where possible
    social = {}
    for platform, tag_keys in OSM_SOCIAL_TAGS.items():
        for tag_key in tag_keys:
            val = tags.get(tag_key)
            if val:
                social[f"osm_{platform}"] = _normalise_social_url(platform, val)
                break

    osm_social_count = sum(1 for k in social if social[k])
    if osm_social_count:
        log.debug(f"  OSM social tags found for {name}: {list(social.keys())}")

    return {
        "name":               name,
        "name_normalised":    _normalise_name(name),
        "address":            address or None,
        "city":               tags.get("addr:city"),
        "postcode":           tags.get("addr:postcode"),
        "phone":              tags.get("phone") or tags.get("contact:phone"),
        "website":            _clean_url(tags.get("website") or
                                        tags.get("contact:website")),
        "category":           category,
        "latitude":           lat,
        "longitude":          lng,
        "osm_id":             str(element.get("id")),
        "osm_type":           element.get("type"),
        "expected_platforms": json.dumps(expected_platforms),
        **social,
    }


def discover(category: str, osm_tag_pairs: list[tuple],
             expected_platforms: list[str]) -> list[dict]:
    """
    Full discovery run for one category.
    Returns list of business dicts ready for deduplication + insert.
    """
    log.info(f"Querying Overpass for: {category} "
             f"({', '.join(f'{k}={v}' for k, v in osm_tag_pairs)})")

    query = build_query(osm_tag_pairs, SEARCH_LAT, SEARCH_LNG, SEARCH_RADIUS_M)
    elements = run_query(query)

    if elements is None:
        log.error(f"Discovery failed for {category}")
        return []

    businesses = []
    skipped    = 0

    for element in elements:
        biz = parse_element(element, category, expected_platforms)
        if biz:
            businesses.append(biz)
            osm_has_social = any(
                biz.get(f"osm_{p}") for p in
                ["facebook", "instagram", "twitter", "linkedin", "youtube", "tiktok"]
            )
            social_note = " | has OSM social tags ✓" if osm_has_social else ""
            log.info(f"  ✓ {biz['name']} | {biz.get('address', 'no address')}"
                     f"{social_note}")
        else:
            skipped += 1

    log.info(f"Parsed {len(businesses)} businesses, skipped {skipped} (no name)")
    return businesses


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _normalise_name(name: str) -> str:
    """Lowercase + strip punctuation for deduplication comparisons."""
    return re.sub(r"[^a-z0-9\s]", "", name.lower()).strip()


def _clean_url(url: str | None) -> str | None:
    if not url:
        return None
    url = url.strip()
    if url and not url.startswith("http"):
        url = "https://" + url
    return url


def _normalise_social_url(platform: str, raw: str) -> str:
    """
    OSM social tags may contain full URLs or just handles.
    Normalise to a full URL either way.
    """
    raw = raw.strip().rstrip("/")

    if raw.startswith("http"):
        return raw

    # Strip leading @ for handle-only values
    handle = raw.lstrip("@")

    bases = {
        "facebook":  "https://www.facebook.com/",
        "instagram": "https://www.instagram.com/",
        "twitter":   "https://twitter.com/",
        "linkedin":  "https://www.linkedin.com/company/",
        "youtube":   "https://www.youtube.com/@",
        "tiktok":    "https://www.tiktok.com/@",
    }

    return bases.get(platform, "") + handle
