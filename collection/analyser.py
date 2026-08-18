"""
collection/analyser.py
Turns scraped social_profiles data into findings and lead scores.
Covers angles 1, 4, 5, 6 with pure logic — no AI needed.
Angles 2 (competitive), 3 (content), 7 (sentiment) come in Phase 3.
"""

import json
import logging
from database import get_db
from config import DB_PATH, ANGLE_WEIGHTS

log = logging.getLogger(__name__)


def analyse_business(business_id: int) -> float:
    """
    Run all logic-based angles for one business.
    Returns the composite lead score.
    """
    with get_db(DB_PATH) as conn:
        business = dict(conn.execute(
            "SELECT * FROM businesses WHERE id = ?", [business_id]
        ).fetchone() or {})

        profiles = [dict(r) for r in conn.execute(
            "SELECT * FROM social_profiles WHERE business_id = ?", [business_id]
        ).fetchall()]

        expected = json.loads(business.get("expected_platforms") or "[]")

    if not business:
        return 0.0

    # Clear old findings and scores for this business
    with get_db(DB_PATH) as conn:
        conn.execute(
            "DELETE FROM findings WHERE business_id = ? AND angle != 'presence'",
            [business_id]
        )
        conn.commit()

    all_findings = []

    for profile in profiles:
        platform = profile.get("platform", "")

        # Skip platforms we couldn't check
        if profile.get("account_exists") is None and not profile.get("http_status"):
            continue

        findings  = []
        findings += _angle_presence(profile, platform)
        findings += _angle_temporal(profile, platform)
        findings += _angle_journey(profile, platform)
        findings += _angle_completeness(profile, platform)

        for f in findings:
            f["business_id"] = business_id
            f["platform"]    = platform

        all_findings.extend(findings)

    # Store findings
    with get_db(DB_PATH) as conn:
        for f in all_findings:
            try:
                conn.execute("""
                    INSERT INTO findings
                        (business_id, angle, platform, severity, detail,
                         evidence, cold_call_line, revenue_frame)
                    VALUES (?,?,?,?,?,?,?,?)
                """, [
                    f["business_id"], f["angle"], f["platform"],
                    f["severity"], f["detail"],
                    f.get("evidence"), f.get("cold_call_line"),
                    f.get("revenue_frame"),
                ])
            except Exception as e:
                log.debug(f"Finding insert error: {e}")
        conn.commit()

    # Calculate and store lead score
    score = _calculate_score(business_id)
    return score


def _angle_presence(profile: dict, platform: str) -> list:
    findings = []

    exists = profile.get("account_exists")
    if exists == 0:
        findings.append({
            "angle":         "presence",
            "severity":      "high",
            "detail":        f"{platform.capitalize()} account URL returns 404 — link is broken",
            "cold_call_line": f"The {platform.capitalize()} link I found for your business "
                              f"goes to a dead page — anyone clicking it hits a 404 error",
        })
        return findings  # no point checking other signals if account is gone

    if profile.get("is_private"):
        findings.append({
            "angle":         "presence",
            "severity":      "medium",
            "detail":        f"{platform.capitalize()} account is set to private",
            "cold_call_line": f"Your {platform.capitalize()} is set to private — "
                              f"new customers can't see your content before following you",
        })

    if profile.get("has_profile_pic") == 0:
        findings.append({
            "angle":         "presence",
            "severity":      "medium",
            "detail":        f"No profile picture on {platform.capitalize()}",
            "cold_call_line": f"Your {platform.capitalize()} profile has no picture — "
                              f"it looks like an abandoned or fake account to new visitors",
        })

    bio = profile.get("bio_text") or ""
    if len(bio.strip()) < 20:
        findings.append({
            "angle":         "presence",
            "severity":      "low",
            "detail":        f"Bio/description on {platform.capitalize()} is empty or too short",
            "evidence":      f"Current bio: '{bio.strip()[:50]}'" if bio.strip() else "No bio set",
            "cold_call_line": f"Your {platform.capitalize()} bio doesn't explain what you do — "
                              f"people landing on your profile don't know if you're relevant to them",
        })

    return findings


def _angle_temporal(profile: dict, platform: str) -> list:
    findings = []

    post_count = profile.get("post_count")
    last_days  = profile.get("last_post_days")

    if post_count is not None:
        if post_count == 0:
            findings.append({
                "angle":         "temporal",
                "severity":      "high",
                "detail":        f"Zero posts on {platform.capitalize()} — account is completely empty",
                "evidence":      "0 posts",
                "cold_call_line": f"Your {platform.capitalize()} account exists but has never had "
                                  f"a single post — it looks like you started and gave up immediately",
                "revenue_frame":  "An empty account actively hurts trust — worse than no account",
            })
        elif post_count < 5:
            findings.append({
                "angle":         "temporal",
                "severity":      "high",
                "detail":        f"Only {post_count} posts on {platform.capitalize()} — account looks abandoned",
                "evidence":      f"{post_count} total posts",
                "cold_call_line": f"You've only posted {post_count} times on {platform.capitalize()} — "
                                  f"that tells customers the account isn't active",
            })

    if last_days is not None:
        if last_days > 180:
            findings.append({
                "angle":         "temporal",
                "severity":      "high",
                "detail":        f"No {platform.capitalize()} activity in {last_days} days",
                "evidence":      f"Last post: {last_days} days ago",
                "cold_call_line": f"Your last {platform.capitalize()} post was {last_days} days ago — "
                                  f"when customers check your page it looks like you might be closed",
                "revenue_frame":  "Inactive accounts lose algorithm reach entirely after 90 days",
            })
        elif last_days > 90:
            findings.append({
                "angle":         "temporal",
                "severity":      "medium",
                "detail":        f"{platform.capitalize()} posting has slowed significantly — last post {last_days} days ago",
                "evidence":      f"Last post: {last_days} days ago",
            })

    # Follower count signals
    follower_count = profile.get("follower_count")
    if follower_count is not None and platform in ("instagram", "tiktok", "youtube"):
        if follower_count < 100:
            findings.append({
                "angle":    "temporal",
                "severity": "low",
                "detail":   f"Only {follower_count:,} followers on {platform.capitalize()} — very limited reach",
                "evidence": f"{follower_count:,} followers",
            })

    return findings


def _angle_journey(profile: dict, platform: str) -> list:
    """Customer journey — bio link check."""
    findings = []

    if platform not in ("instagram", "tiktok"):
        return findings

    bio_link   = profile.get("bio_link")
    link_status = profile.get("bio_link_status")

    if not bio_link:
        findings.append({
            "angle":         "customer_journey",
            "severity":      "medium",
            "detail":        f"No bio link on {platform.capitalize()} — nowhere to send interested followers",
            "cold_call_line": f"You have no link in your {platform.capitalize()} bio — "
                              f"anyone who wants to book or visit has to go find you themselves",
        })
    elif link_status and link_status >= 400:
        findings.append({
            "angle":         "customer_journey",
            "severity":      "high",
            "detail":        f"Bio link on {platform.capitalize()} returns {link_status} — broken link",
            "evidence":      f"URL: {bio_link} → HTTP {link_status}",
            "cold_call_line": f"The link in your {platform.capitalize()} bio is broken — "
                              f"anyone clicking it gets an error page instead of your website",
            "revenue_frame":  "Every follower who clicks your bio link hits a dead end",
        })

    return findings


def _angle_completeness(profile: dict, platform: str) -> list:
    """Profile completeness — are the fillable fields actually filled."""
    findings = []

    if platform == "facebook":
        if not profile.get("response_rate"):
            findings.append({
                "angle":    "completeness",
                "severity": "low",
                "detail":   "No Facebook response rate badge — messaging may not be set up",
            })

    return findings


def _calculate_score(business_id: int) -> float:
    """
    Weighted sum of findings by severity across angles.
    Higher score = more problems = warmer lead.
    """
    severity_weights = {"high": 10, "medium": 5, "low": 2}

    with get_db(DB_PATH) as conn:
        findings = [dict(r) for r in conn.execute(
            "SELECT angle, severity FROM findings WHERE business_id = ?",
            [business_id]
        ).fetchall()]

    if not findings:
        return 0.0

    angle_scores = {}
    for f in findings:
        angle    = f["angle"]
        weight   = severity_weights.get(f["severity"], 0)
        angle_scores[angle] = angle_scores.get(angle, 0) + weight

    # Apply angle weights
    composite = sum(
        score * ANGLE_WEIGHTS.get(angle, 1.0)
        for angle, score in angle_scores.items()
    )

    priority = "hot" if composite >= 40 else "warm" if composite >= 20 else "cool"

    with get_db(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO lead_scores (business_id, composite_score, priority)
            VALUES (?, ?, ?)
            ON CONFLICT(business_id) DO UPDATE SET
                composite_score = excluded.composite_score,
                priority = excluded.priority,
                scored_at = datetime('now')
        """, [business_id, round(composite, 1), priority])
        conn.commit()

    return composite
