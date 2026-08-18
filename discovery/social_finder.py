"""
discovery/social_finder.py

Given a business record, finds its social media account URLs.
Three-layer approach — each layer only runs if the previous didn't find everything.

Layer 1: OSM tags     — free, already in the record, instant
Layer 2: Website      — scrape footer/header for social links
Layer 3: Handle guess — construct likely URLs + HEAD check

Results are stored in social_profiles and queued for full scraping in Phase 2.
"""

import re
import time
import logging
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
from config import DOMAIN_DELAYS, SCRAPE_TIMEOUT, HEAD_CHECK_TIMEOUT, HANDLE_GUESS_PLATFORMS

log = logging.getLogger(__name__)

HEADERS = {
    "User-Agent":      "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept":          "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}

# Regex patterns to extract handles/paths from social URLs found on websites
SOCIAL_PATTERNS = {
    "facebook":  r"facebook\.com/(?!sharer|share|dialog|photo|watch|"
                 r"events|groups|hashtag|pages/create|login)([A-Za-z0-9._\-]+)",
    "instagram": r"instagram\.com/([A-Za-z0-9._]+)(?:[/?]|$)",
    "tiktok":    r"tiktok\.com/@([A-Za-z0-9._\-]+)",
    "linkedin":  r"linkedin\.com/company/([A-Za-z0-9_\-]+)",
    "youtube":   r"youtube\.com/(?:c/|channel/|@)([A-Za-z0-9_\-]+)",
    "twitter":   r"(?:twitter|x)\.com/([A-Za-z0-9_]+)(?:[/?]|$)",
}

PLATFORM_BASES = {
    "facebook":  "https://www.facebook.com/",
    "instagram": "https://www.instagram.com/",
    "tiktok":    "https://www.tiktok.com/@",
    "linkedin":  "https://www.linkedin.com/company/",
    "youtube":   "https://www.youtube.com/@",
    "twitter":   "https://twitter.com/",
}


def find_social_accounts(business: dict) -> dict[str, dict]:
    """
    Main entry point. Returns dict of:
    {
      "instagram": {"url": "https://...", "via": "website"},
      "facebook":  {"url": "https://...", "via": "osm"},
      ...
    }
    Only includes accounts that were found (missing = not included).
    """
    found = {}
    name    = business.get("name", "")
    website = business.get("website")

    # -----------------------------------------------------------------------
    # Layer 1: OSM tags — already in the record, zero cost
    # -----------------------------------------------------------------------
    osm_platforms = ["facebook", "instagram", "twitter", "linkedin", "youtube", "tiktok"]
    for platform in osm_platforms:
        url = business.get(f"osm_{platform}")
        if url:
            found[platform] = {"url": url, "via": "osm"}
            log.debug(f"  [{name}] {platform} from OSM: {url}")

    if len(found) >= 3:
        log.info(f"  [{name}] OSM had {len(found)} social links — skipping website scrape")
        return found

    # -----------------------------------------------------------------------
    # Layer 2: Scrape the business website
    # -----------------------------------------------------------------------
    if website:
        log.info(f"  [{name}] Scraping website for social links: {website}")
        website_found = _scrape_website(website, business.get("name_normalised", ""))
        for platform, url in website_found.items():
            if platform not in found:
                found[platform] = {"url": url, "via": "website"}
                log.info(f"  [{name}] {platform} from website: {url}")

    if len(found) >= 2:
        return found

    # -----------------------------------------------------------------------
    # Layer 3: Handle guessing + HEAD check
    # Only for platforms that give clean 404s for non-existent accounts
    # -----------------------------------------------------------------------
    if not website:
        return found

    log.info(f"  [{name}] Trying handle guesses")
    handles = _generate_handles(name)

    for platform in HANDLE_GUESS_PLATFORMS:
        if platform in found:
            continue
        for handle in handles:
            url = PLATFORM_BASES[platform] + handle
            status = _head_check(url)
            if status == 200:
                found[platform] = {"url": url, "via": "handle_guess"}
                log.info(f"  [{name}] {platform} guessed: {url}")
                break
            time.sleep(0.5)

    return found


# ---------------------------------------------------------------------------
# Layer 2: Website scraping
# ---------------------------------------------------------------------------

def _scrape_website(url: str, name_normalised: str) -> dict[str, str]:
    """
    Fetches the business website and extracts social media links.
    Checks the homepage, then tries /contact if homepage finds nothing.
    """
    found = {}

    for target_url in [url, _contact_url(url)]:
        if not target_url:
            continue
        html = _fetch(target_url)
        if not html:
            continue

        page_found = _extract_social_links(html, target_url, name_normalised)
        found.update(page_found)

        if len(found) >= 3:
            break

    return found


def _extract_social_links(html: str, page_url: str,
                           name_normalised: str) -> dict[str, str]:
    """Parse HTML and extract social media links, filtering out generic/share links."""
    soup   = BeautifulSoup(html, "html.parser")
    found  = {}
    domain = urlparse(page_url).netloc

    for tag in soup.find_all("a", href=True):
        href = tag.get("href", "")
        if not href:
            continue

        # Make relative URLs absolute
        if not href.startswith("http"):
            href = urljoin(page_url, href)

        # Skip self-links
        if domain in href:
            continue

        for platform, pattern in SOCIAL_PATTERNS.items():
            if platform in found:
                continue
            match = re.search(pattern, href, re.IGNORECASE)
            if match:
                handle = match.group(1).rstrip("/")
                # Filter out obviously wrong handles
                if _is_valid_handle(handle, platform):
                    found[platform] = PLATFORM_BASES[platform] + handle
                    break

    return found


def _is_valid_handle(handle: str, platform: str) -> bool:
    """Filter out generic/system handles that aren't business profiles."""
    blocklist = {
        "facebook":  {"home", "pages", "events", "groups", "watch",
                      "marketplace", "gaming", "fundraisers"},
        "instagram": {"explore", "reels", "stories", "p", "tv"},
        "twitter":   {"home", "explore", "notifications", "messages",
                      "i", "share", "intent"},
        "linkedin":  {"feed", "jobs", "learning", "messaging"},
        "youtube":   {"feed", "results", "watch", "playlist"},
        "tiktok":    {"discover", "trending", "following", "live"},
    }
    if handle.lower() in blocklist.get(platform, set()):
        return False
    if len(handle) < 2:
        return False
    return True


def _contact_url(base_url: str) -> str | None:
    """Construct a /contact page URL to try if the homepage has no social links."""
    parsed = urlparse(base_url)
    if parsed.path and parsed.path != "/":
        return None   # already on a sub-page, don't guess further
    return base_url.rstrip("/") + "/contact"


# ---------------------------------------------------------------------------
# Layer 3: Handle guessing
# ---------------------------------------------------------------------------

def _generate_handles(name: str) -> list[str]:
    """
    Generate likely social media handle variations from a business name.
    Returns ordered list from most to least likely.
    'Joe\'s Barber Shop & Styling' →
    ['joesbarbershopstyling', 'joesbarbershop', 'joesbarber', 'joes_barber_shop']
    """
    # Strip to alphanumeric + spaces
    clean = re.sub(r"[^a-z0-9\s]", "", name.lower()).strip()
    words = clean.split()

    if not words:
        return []

    candidates = []

    # All words joined (most common pattern)
    candidates.append("".join(words))

    # First 2 words (short version — very common)
    if len(words) >= 2:
        candidates.append("".join(words[:2]))

    # First 3 words
    if len(words) >= 3:
        candidates.append("".join(words[:3]))

    # With underscores
    candidates.append("_".join(words))

    # First word only (for very distinctive names)
    if len(words[0]) > 4:
        candidates.append(words[0])

    # Deduplicate preserving order
    seen = set()
    unique = []
    for c in candidates:
        if c not in seen and len(c) >= 3:
            seen.add(c)
            unique.append(c)

    return unique


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

def _fetch(url: str) -> str | None:
    """Fetch a page, returning HTML or None on failure."""
    domain = urlparse(url).netloc
    delay  = DOMAIN_DELAYS.get(domain, 2.0)
    time.sleep(delay)
    try:
        r = requests.get(url, headers=HEADERS, timeout=SCRAPE_TIMEOUT,
                         allow_redirects=True)
        if r.status_code == 200:
            return r.text
    except requests.RequestException:
        pass
    return None


def _head_check(url: str) -> int | None:
    """
    Quick existence check. Returns HTTP status code or None on error.
    200 = exists, 404 = definitely doesn't exist,
    302→login = might exist but can't confirm.
    """
    domain = urlparse(url).netloc
    delay  = DOMAIN_DELAYS.get(domain, 1.0) * 0.5  # HEAD is cheaper, slightly faster ok
    time.sleep(delay)
    try:
        r = requests.head(
            url, headers=HEADERS,
            timeout=HEAD_CHECK_TIMEOUT,
            allow_redirects=True
        )
        return r.status_code
    except requests.RequestException:
        return None
