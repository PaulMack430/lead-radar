"""
database.py
Schema and connection helper for Lead Radar.
Run directly to initialise: python database.py
"""

import sqlite3
from config import DB_PATH

SCHEMA = """
-- =========================================================
-- PHASE 1: DISCOVERY
-- =========================================================

CREATE TABLE IF NOT EXISTS businesses (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    name                TEXT NOT NULL,
    name_normalised     TEXT,
    address             TEXT,
    city                TEXT,
    postcode            TEXT,
    phone               TEXT,
    website             TEXT,
    category            TEXT,
    latitude            REAL,
    longitude           REAL,

    -- OSM source data
    osm_id              TEXT,
    osm_type            TEXT,       -- node / way / relation

    -- Social tags from OSM (bonus — some businesses have these set)
    osm_facebook        TEXT,
    osm_instagram       TEXT,
    osm_twitter         TEXT,
    osm_linkedin        TEXT,
    osm_youtube         TEXT,
    osm_tiktok          TEXT,

    -- Which platforms we expect this category to be on (JSON array)
    expected_platforms  TEXT,

    -- Pipeline state
    discovered_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_collected      TIMESTAMP,
    last_analysed       TIMESTAMP,

    UNIQUE(osm_id, osm_type)
);

CREATE INDEX IF NOT EXISTS idx_biz_category ON businesses(category);
CREATE INDEX IF NOT EXISTS idx_biz_name     ON businesses(name_normalised);


-- =========================================================
-- PHASE 2: COLLECTION
-- =========================================================

-- Confirmed social accounts, one row per platform per business
CREATE TABLE IF NOT EXISTS social_profiles (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id         INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    platform            TEXT NOT NULL,
    url                 TEXT,
    discovered_via      TEXT,   -- osm / website / handle_guess

    -- Existence and basic signals
    account_exists      INTEGER,        -- 1=yes, 0=no, NULL=unchecked
    http_status         INTEGER,

    -- Profile data
    follower_count      INTEGER,
    following_count     INTEGER,
    post_count          INTEGER,
    has_profile_pic     INTEGER,        -- 0/1
    bio_text            TEXT,
    bio_link            TEXT,
    bio_link_status     INTEGER,        -- HTTP status of the bio link URL
    is_private          INTEGER,        -- 0/1
    response_rate       TEXT,           -- Facebook badge text
    last_post_days      INTEGER,        -- days since most recent visible post

    collected_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(business_id, platform)
);

-- Scraped post captions and timestamps
CREATE TABLE IF NOT EXISTS posts (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id         INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    platform            TEXT NOT NULL,
    caption             TEXT,
    hashtags            TEXT,           -- JSON array
    post_type           TEXT,           -- image/video/reel/carousel
    posted_at           TIMESTAMP,
    collected_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_posts_biz ON posts(business_id, platform);


-- =========================================================
-- SCAN QUEUE
-- Controls what gets scraped next and in what order
-- =========================================================

CREATE TABLE IF NOT EXISTS scan_queue (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id         INTEGER NOT NULL REFERENCES businesses(id),
    job_type            TEXT NOT NULL,  -- social_find / scrape / playwright
    platform            TEXT,           -- NULL for multi-platform jobs
    url                 TEXT,
    priority            INTEGER DEFAULT 2,  -- 1=high 2=medium 3=low
    status              TEXT DEFAULT 'pending',  -- pending/running/done/failed/blocked
    attempts            INTEGER DEFAULT 0,
    last_attempt        TIMESTAMP,
    queued_at           TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(business_id, job_type, platform)
);


-- =========================================================
-- PHASE 3: INTELLIGENCE
-- =========================================================

CREATE TABLE IF NOT EXISTS angle_scores (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id         INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    angle               TEXT NOT NULL,
    score               REAL,           -- 0-10, higher = more problems = warmer lead
    weight              REAL,
    analysed_at         TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(business_id, angle)
);

CREATE TABLE IF NOT EXISTS findings (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id         INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    angle               TEXT NOT NULL,
    platform            TEXT,
    severity            TEXT NOT NULL CHECK(severity IN ('high','medium','low')),
    detail              TEXT,           -- what the problem is
    evidence            TEXT,           -- specific data point or quote
    cold_call_line      TEXT,           -- what to say on the phone
    revenue_frame       TEXT            -- what this costs them
);

CREATE INDEX IF NOT EXISTS idx_findings_biz ON findings(business_id, severity);

CREATE TABLE IF NOT EXISTS lead_scores (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id         INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    composite_score     REAL,
    priority            TEXT,           -- hot / warm / cool
    scored_at           TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(business_id)
);

CREATE TABLE IF NOT EXISTS call_briefs (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id         INTEGER NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    opening_line        TEXT,
    top_findings        TEXT,           -- JSON array
    competitive_summary TEXT,
    revenue_frame       TEXT,
    objection_prep      TEXT,
    generated_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(business_id)
);


-- =========================================================
-- PHASE 4: CALL TRACKING
-- =========================================================

CREATE TABLE IF NOT EXISTS cold_calls (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    business_id         INTEGER NOT NULL REFERENCES businesses(id),
    outcome             TEXT CHECK(outcome IN (
                            'interested','callback','not_interested',
                            'no_answer','converted','voicemail','wrong_number'
                        )),
    notes               TEXT,
    follow_up_date      TEXT,
    called_at           TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_calls_biz     ON cold_calls(business_id);
CREATE INDEX IF NOT EXISTS idx_calls_outcome ON cold_calls(outcome);
"""


def get_db(path: str = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db(path: str = DB_PATH) -> None:
    with get_db(path) as conn:
        conn.executescript(SCHEMA)
    print(f"Database ready: {path}")


if __name__ == "__main__":
    init_db()
