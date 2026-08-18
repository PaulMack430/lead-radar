# Lead Radar — Project Status
*Last updated: July 27, 2026*

---

## What This Is

A local lead generation pipeline that finds small businesses, audits their
social media presence, scores them as leads, and exports a cold call sheet.
Runs entirely on your machine. No paid APIs. No subscriptions.

Two products in development (kept separate intentionally):
- **Lead Radar** — social media audit pipeline (this repo)
- **Web Auditor** — website technical audit (webaudit.py, separate)

---

## Current Pipeline State

```
4,699 businesses discovered (Toronto, 5km radius)
   87 businesses with OSM social tags (ready to scrape immediately)
   63 businesses with social accounts found
  173 jobs queued for scraping
   25 businesses fully scored
    7 hot leads
   18 warm leads
  199 high-severity findings logged
leads.csv + leads_full.csv exported and ready to use
```

---

## Build Phases

### ✅ Phase 1 — Discovery (COMPLETE)
Finds businesses from OpenStreetMap via Overpass API.
Locates their social media accounts via three methods:
1. OSM tags (contact:facebook, contact:instagram, etc.)
2. Website scraping (footer/header social links)
3. Handle guessing + HEAD check (constructs likely URLs, verifies they exist)

**Files:**
- `run_discovery.py` — main entry point
- `discovery/overpass.py` — queries OSM for businesses by category
- `discovery/social_finder.py` — finds social accounts for each business
- `discovery/deduplicator.py` — merges duplicate records

**Commands:**
```bash
python3 run_discovery.py                     # full discovery run
python3 run_discovery.py --category hair_salon  # one category only
python3 run_discovery.py --find-social       # find social accounts only
python3 run_discovery.py --status            # show database summary
```

---

### ✅ Phase 2 — Collection (COMPLETE, partially run)
Scrapes social media profiles for audit data.
Generates findings and lead scores from scraped data.

**Covers 4 of the 7 audit angles with pure logic (no AI needed):**
- Angle 1: Presence (account exists, profile complete, no broken links)
- Angle 4: Temporal (posting frequency, last activity, follower count)
- Angle 5: Customer Journey (bio link alive, nowhere to send followers)
- Angle 6: Completeness (fields filled, response rate set)

**Platform coverage:**
| Platform  | Method           | Data Retrieved                              |
|-----------|------------------|---------------------------------------------|
| Instagram | HTML scrape      | followers, posts, bio, bio link, privacy    |
| Facebook  | HTML scrape      | description, profile pic, response rate     |
| TikTok    | HTML scrape      | followers, videos, likes, bio               |
| YouTube   | Data API v3      | subscribers, video count, description       |
| LinkedIn  | HEAD check       | exists or not                               |
| Twitter   | HEAD check       | exists or not                               |

**Files:**
- `run_collection.py` — main entry point
- `collection/scraper.py` — per-platform scrapers
- `collection/analyser.py` — findings generator + lead scorer

**Commands:**
```bash
python3 run_collection.py --limit 20    # test with 20 jobs
python3 run_collection.py               # full run (all queued)
python3 run_collection.py --status      # show scored leads
```

**CSV Export:**
```bash
# Basic export
python3 -c "
import csv, sqlite3
conn = sqlite3.connect('lead_radar.db')
conn.row_factory = sqlite3.Row
rows = conn.execute('''
    SELECT b.name, b.category, b.address, b.phone,
           ls.composite_score, ls.priority,
           GROUP_CONCAT(DISTINCT sp.platform || \": \" || sp.url) as social_accounts,
           SUM(CASE f.severity WHEN \"high\" THEN 1 ELSE 0 END) as high_findings,
           GROUP_CONCAT(CASE f.severity WHEN \"high\" THEN f.detail ELSE NULL END, \" | \") as high_issues,
           GROUP_CONCAT(CASE f.severity WHEN \"high\" THEN f.cold_call_line ELSE NULL END, \" | \") as call_lines
    FROM businesses b
    JOIN lead_scores ls ON b.id = ls.business_id
    LEFT JOIN findings f ON b.id = f.business_id
    LEFT JOIN social_profiles sp ON b.id = sp.business_id
    GROUP BY b.id ORDER BY ls.composite_score DESC
''').fetchall()
with open('leads_full.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['Name','Category','Address','Phone','Score','Priority','Social Accounts','High Issues','Call Lines'])
    for r in rows:
        writer.writerow([r['name'],r['category'],r['address'],r['phone'],r['composite_score'],r['priority'],r['social_accounts'],r['high_issues'],r['call_lines']])
print(f'Exported {len(rows)} leads')
conn.close()
"
```

---

### ⬜ Phase 3 — Intelligence (NOT STARTED)
Uses Claude API to analyse content and reviews at scale.
Covers remaining 3 audit angles:
- Angle 2: Competitive benchmarking (vs nearby businesses in same category)
- Angle 3: Content analysis (caption quality, voice consistency, promotional ratio)
- Angle 7: Review sentiment (recurring complaints, unanswered questions, crisis signals)

Also generates auto-written pitch briefs per business:
- Opening line tailored to their specific top issue
- Competitive comparison (your followers vs nearest 3 competitors)
- Revenue framing (what the problem is costing them)
- Objection prep (based on what their history suggests)

**Requires:** Anthropic API key (claude-haiku-4-5, ~$0.001 per business)
**Planned file:** `run_intelligence.py`

---

### ⬜ Phase 4 — Dashboard (NOT STARTED)
Flask web UI running locally.
Three views:
1. **Lead Queue** — all scored businesses, filterable by category/priority/status
2. **Business Deep Dive** — full audit per business, all 7 angle findings
3. **Call Mode** — stripped back view for active calling (name, phone, top 3 findings, outcome logger)

Mockup already designed (see conversation history).
**Planned file:** `app.py`

---

### 💡 Phase 5 — Viral Momentum (CONCEPT STAGE)
A third product — detects businesses with breakout content.
Finds accounts where one video dramatically outperforms their average.
Different pitch: "you've got momentum, let me help you capitalise on it"
vs audit pitch: "you have problems, let me fix them."

Detection logic:
- Pull last 20 videos + view counts per account
- Calculate median view count
- Flag any video at 3x+ median
- Weight by recency (call them while the momentum is still live)

Viable on TikTok (public view counts in page HTML) and
YouTube (Data API v3, free). Instagram not viable without login.

---

## Database Schema

```
businesses       — 4,699 records (OSM discovery)
social_profiles  — scraped platform data per business
posts            — post captions and timestamps (Phase 3)
findings         — audit issues per angle per business
lead_scores      — composite scores + hot/warm/cool priority
call_briefs      — auto-generated pitch text (Phase 3)
cold_calls       — your call log (outcome, notes, follow-up date)
scan_queue       — job queue for collection workers
```

---

## File Structure

```
lead_radar/
├── README.md                  ← this file
├── config.py                  ← API keys, search area, categories
├── database.py                ← schema + connection helper
├── run_discovery.py           ← Phase 1 entry point
├── run_collection.py          ← Phase 2 entry point
├── leads.csv                  ← basic export
├── leads_full.csv             ← full export with call lines
├── lead_radar.db              ← SQLite database
├── discovery.log              ← discovery run logs
├── collection.log             ← collection run logs
├── discovery/
│   ├── __init__.py
│   ├── overpass.py            ← OSM business discovery
│   ├── social_finder.py       ← social account finder
│   └── deduplicator.py        ← duplicate merger
└── collection/
    ├── __init__.py
    ├── scraper.py             ← platform scrapers
    └── analyser.py            ← findings + lead scorer
```

---

## Two Separate Products

| | Lead Radar | Web Auditor |
|---|---|---|
| **File** | lead_radar/ | webaudit.py |
| **Database** | lead_radar.db | webaudit.db |
| **Finds** | Social media problems | Website technical problems |
| **Pitch** | "Your social presence has gaps" | "Your website has errors" |
| **Status** | Phase 2 complete | Already built |

Kept separate so they can be sold independently or bundled.

---

## Immediate Next Steps

1. Run collection on more businesses to build a bigger call list:
   ```bash
   python3 run_collection.py --limit 100
   ```

2. Build Phase 4 dashboard (Flask UI) — mockup already designed

3. Add Anthropic API key to config.py when ready to activate Phase 3

4. Consider Phase 5 viral momentum detector as a third product

---

## Known Issues / To Fix

- Chain filter applied to social finder but some chains still in queue
  from before filter was added — run the chain cleanup script if needed
- TikTok scoring weight too high — inflating scores for businesses
  missing TikTok even when TikTok isn't relevant to their category
- Instagram increasingly serving login walls — Playwright fallback
  not yet implemented (Phase 2 extension)
- YouTube API key not yet set — falling back to HTML scrape
  (less reliable for subscriber counts)
