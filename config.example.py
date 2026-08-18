import os

# =============================================================================
# API KEYS
# Copy this file to config.py and fill in your keys
# Never commit config.py with real keys in it
# =============================================================================

# YouTube Data API v3 — free, 10k requests/day
# Get it: console.cloud.google.com → Enable YouTube Data API v3 → Credentials
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")

# Anthropic — for Phase 3 intelligence layer
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# =============================================================================
# SEARCH AREA — set this to your target city
# Find coordinates: Google Maps → right click → copy lat/lng
# =============================================================================

SEARCH_LAT      = 43.6532    # Toronto city centre
SEARCH_LNG      = -79.3832
SEARCH_RADIUS_M = 5000       # 5km radius
SEARCH_CITY     = "Toronto"

# =============================================================================
# OVERPASS API — free, no key needed
# =============================================================================

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]
OVERPASS_TIMEOUT  = 90
OVERPASS_DELAY_S  = 10

# =============================================================================
# TARGET CATEGORIES
# =============================================================================

CATEGORIES = {
    "restaurant": {
        "osm_tags": [("amenity", "restaurant"), ("amenity", "fast_food")],
        "expected_platforms": ["facebook", "instagram", "tiktok"],
        "active": True,
    },
    "cafe": {
        "osm_tags": [("amenity", "cafe")],
        "expected_platforms": ["facebook", "instagram"],
        "active": True,
    },
    "bar": {
        "osm_tags": [("amenity", "bar"), ("amenity", "pub")],
        "expected_platforms": ["facebook", "instagram"],
        "active": True,
    },
    "hair_salon": {
        "osm_tags": [("shop", "hairdresser")],
        "expected_platforms": ["facebook", "instagram"],
        "active": True,
    },
    "beauty_salon": {
        "osm_tags": [("shop", "beauty")],
        "expected_platforms": ["facebook", "instagram"],
        "active": True,
    },
    "gym": {
        "osm_tags": [("leisure", "fitness_centre"), ("leisure", "sports_centre")],
        "expected_platforms": ["facebook", "instagram", "youtube"],
        "active": True,
    },
    "dentist": {
        "osm_tags": [("amenity", "dentist")],
        "expected_platforms": ["facebook", "instagram"],
        "active": True,
    },
    "contractor": {
        "osm_tags": [("craft", "plumber"), ("craft", "electrician"),
                     ("craft", "carpenter"), ("craft", "painter")],
        "expected_platforms": ["facebook"],
        "active": True,
    },
    "accountant": {
        "osm_tags": [("office", "accountant")],
        "expected_platforms": ["linkedin", "facebook"],
        "active": False,
    },
    "real_estate": {
        "osm_tags": [("office", "estate_agent")],
        "expected_platforms": ["facebook", "instagram", "linkedin"],
        "active": False,
    },
}

# =============================================================================
# DATABASE
# =============================================================================

DB_PATH = "lead_radar.db"

# =============================================================================
# SCRAPING — rate limits per domain
# =============================================================================

SCRAPE_DELAY_S = 2.0

DOMAIN_DELAYS = {
    "www.instagram.com": 12.0,
    "www.facebook.com":   8.0,
    "www.tiktok.com":     5.0,
    "www.linkedin.com":   5.0,
    "twitter.com":        4.0,
    "www.youtube.com":    3.0,
}

HEAD_CHECK_TIMEOUT  = 6
SCRAPE_TIMEOUT      = 10
PLAYWRIGHT_TIMEOUT  = 15000

# =============================================================================
# SOCIAL ACCOUNT FINDING
# =============================================================================

FUZZY_THRESHOLD = 85
HANDLE_GUESS_PLATFORMS = ["instagram", "tiktok"]

# =============================================================================
# INTELLIGENCE — Phase 3 (optional)
# =============================================================================

CLAUDE_MODEL      = "claude-haiku-4-5-20251001"
CLAUDE_MAX_TOKENS = 1500

ANGLE_WEIGHTS = {
    "presence":         1.0,
    "competitive":      1.5,
    "content":          1.4,
    "temporal":         1.2,
    "customer_journey": 1.8,
    "completeness":     1.0,
    "review_sentiment": 1.6,
}

SCORE_HOT  = 30
SCORE_WARM = 15
