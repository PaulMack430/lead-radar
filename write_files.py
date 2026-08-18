open("collection/scraper.py", "w").write("""
import re, json, time, logging, requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from config import DOMAIN_DELAYS, SCRAPE_TIMEOUT, HEAD_CHECK_TIMEOUT, YOUTUBE_API_KEY

log = logging.getLogger(__name__)
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36", "Accept-Language": "en-US,en;q=0.9", "Referer": "https://www.google.com/"}

def scrape_platform(platform, url):
    base = {"platform": platform, "url": url, "http_status": None, "exists": None, "follower_count": None, "following_count": None, "post_count": None, "has_profile_pic": None, "bio_text": None, "bio_link": None, "bio_link_status": None, "is_private": None, "response_rate": None, "last_post_days": None, "error": None}
    scrapers = {"instagram": scrape_instagram, "facebook": scrape_facebook, "tiktok": scrape_tiktok, "youtube": scrape_youtube, "linkedin": scrape_head_only, "twitter": scrape_head_only}
    try:
        result = scrapers.get(platform, scrape_head_only)(url)
        base.update(result)
    except Exception as e:
        log.error(f"Scraper error [{platform}]: {e}")
        base["error"] = str(e)
    return base

def scrape_instagram(url):
    _rate_limit("www.instagram.com")
    html, status = _fetch(url)
    if not html or status != 200:
        return {"http_status": status, "exists": status != 404 if status else None}
    if "Log in to Instagram" in html or "loginPage" in html:
        soup = BeautifulSoup(html, "html.parser")
        og = _parse_og(soup)
        return {"http_status": 200, "exists": True, "has_profile_pic": bool(og.get("og:image")), "error": "login_wall"}
    soup = BeautifulSoup(html, "html.parser")
    og = _parse_og(soup)
    profile = {"http_status": status, "exists": True, "has_profile_pic": bool(og.get("og:image") and "44884218_345707102882519" not in og.get("og:image", ""))}
    desc = og.get("og:description", "")
    profile.update(_parse_ig_counts(desc))
    profile["bio_text"] = desc.split(" - See Instagram")[0][:200] if " - See Instagram" in desc else desc[:200]
    profile["is_private"] = "This Account is Private" in html or '"is_private":true' in html
    bio_match = re.search(r'"external_url"\\s*:\\s*"([^"]+)"', html)
    if bio_match:
        bio_url = bio_match.group(1).replace("\\\\u0026", "&")
        profile["bio_link"] = bio_url
        profile["bio_link_status"] = _head_check(bio_url)
    post_match = re.search(r'"edge_owner_to_timeline_media"\\s*:\\s*\\{"count"\\s*:\\s*(\\d+)', html)
    if post_match:
        profile["post_count"] = int(post_match.group(1))
    return profile

def _parse_ig_counts(desc):
    result = {}
    for key, pattern in [("follower_count", r"([\\d,.]+[KkMm]?)\\s+Followers?"), ("following_count", r"([\\d,.]+[KkMm]?)\\s+Following"), ("post_count", r"([\\d,.]+[KkMm]?)\\s+Posts?")]:
        m = re.search(pattern, desc, re.IGNORECASE)
        if m:
            result[key] = _parse_count(m.group(1))
    return result

def scrape_facebook(url):
    _rate_limit("www.facebook.com")
    html, status = _fetch(url)
    if not html or status == 404:
        return {"http_status": status, "exists": False}
    soup = BeautifulSoup(html, "html.parser")
    og = _parse_og(soup)
    profile = {"http_status": status, "exists": True, "has_profile_pic": bool(og.get("og:image")), "bio_text": og.get("og:description")}
    if "Log in to Facebook" in html:
        profile["error"] = "login_wall_partial"
        return profile
    m = re.search(r"Typically replies within [^<\\"]+", html, re.IGNORECASE)
    if m:
        profile["response_rate"] = m.group(0)[:80]
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
            date = data.get("dateModified") or data.get("datePublished")
            if date:
                from datetime import datetime, timezone
                dt = datetime.fromisoformat(date.replace("Z", "+00:00"))
                profile["last_post_days"] = (datetime.now(timezone.utc) - dt).days
                break
        except Exception:
            continue
    return profile

def scrape_tiktok(url):
    _rate_limit("www.tiktok.com")
    html, status = _fetch(url)
    if not html or status == 404:
        return {"http_status": status, "exists": status != 404 if status else None}
    profile = {"http_status": status, "exists": True}
    for key, pattern in [("follower_count", r'"followerCount"\\s*:\\s*(\\d+)'), ("following_count", r'"followingCount"\\s*:\\s*(\\d+)'), ("post_count", r'"videoCount"\\s*:\\s*(\\d+)')]:
        m = re.search(pattern, html)
        if m:
            profile[key] = int(m.group(1))
    bio_match = re.search(r'"signature"\\s*:\\s*"([^"]*)"', html)
    if bio_match:
        profile["bio_text"] = bio_match.group(1)
    soup = BeautifulSoup(html, "html.parser")
    profile["has_profile_pic"] = bool(_parse_og(soup).get("og:image"))
    return profile

def scrape_youtube(url):
    if YOUTUBE_API_KEY:
        handle = re.search(r"youtube\\.com/(?:@|c/|channel/)([^/?]+)", url)
        if handle:
            try:
                r = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "statistics,snippet", "forHandle": handle.group(1), "key": YOUTUBE_API_KEY}, timeout=10)
                items = r.json().get("items", [])
                if items:
                    stats = items[0].get("statistics", {})
                    snippet = items[0].get("snippet", {})
                    return {"http_status": 200, "exists": True, "follower_count": int(stats.get("subscriberCount", 0)), "post_count": int(stats.get("videoCount", 0)), "bio_text": snippet.get("description", "")[:300], "has_profile_pic": bool(snippet.get("thumbnails"))}
            except Exception:
                pass
    _rate_limit("www.youtube.com")
    html, status = _fetch(url)
    if not html:
        return {"http_status": status, "exists": False}
    profile = {"http_status": status, "exists": True}
    m = re.search(r'"subscriberCountText"\\s*:\\s*\\{"simpleText"\\s*:\\s*"([^"]+)"', html)
    if m:
        profile["follower_count"] = _parse_count(m.group(1).replace(" subscribers", "").strip())
    soup = BeautifulSoup(html, "html.parser")
    og = _parse_og(soup)
    profile["bio_text"] = og.get("og:description", "")[:300]
    profile["has_profile_pic"] = bool(og.get("og:image"))
    return profile

def scrape_head_only(url):
    _rate_limit(urlparse(url).netloc)
    status = _head_check(url)
    return {"http_status": status, "exists": status == 200 if status else None}

def _fetch(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=SCRAPE_TIMEOUT, allow_redirects=True)
        return r.text, r.status_code
    except requests.RequestException:
        return None, None

def _head_check(url):
    try:
        r = requests.head(url, headers=HEADERS, timeout=HEAD_CHECK_TIMEOUT, allow_redirects=True)
        return r.status_code
    except requests.RequestException:
        return None

def _rate_limit(domain):
    time.sleep(DOMAIN_DELAYS.get(domain, 2.0))

def _parse_og(soup):
    return {m.get("property", m.get("name", "")): m.get("content", "") for m in soup.find_all("meta") if m.get("property", "").startswith("og:") or m.get("name", "").startswith("og:")}

def _parse_count(raw):
    raw = raw.replace(",", "").strip()
    if raw.upper().endswith("K"): return int(float(raw[:-1]) * 1000)
    if raw.upper().endswith("M"): return int(float(raw[:-1]) * 1000000)
    try: return int(float(raw))
    except: return 0
""")
print("scraper.py written")
