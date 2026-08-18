open("collection/analyser.py", "w").write("""
import json, logging
from database import get_db
from config import DB_PATH, ANGLE_WEIGHTS

log = logging.getLogger(__name__)

def analyse_business(business_id):
    with get_db(DB_PATH) as conn:
        business = dict(conn.execute("SELECT * FROM businesses WHERE id = ?", [business_id]).fetchone() or {})
        profiles = [dict(r) for r in conn.execute("SELECT * FROM social_profiles WHERE business_id = ?", [business_id]).fetchall()]
    if not business:
        return 0.0
    with get_db(DB_PATH) as conn:
        conn.execute("DELETE FROM findings WHERE business_id = ? AND angle != 'presence'", [business_id])
        conn.commit()
    all_findings = []
    for profile in profiles:
        platform = profile.get("platform", "")
        findings = _angle_presence(profile, platform) + _angle_temporal(profile, platform) + _angle_journey(profile, platform)
        for f in findings:
            f["business_id"] = business_id
            f["platform"] = platform
        all_findings.extend(findings)
    with get_db(DB_PATH) as conn:
        for f in all_findings:
            try:
                conn.execute("INSERT INTO findings (business_id, angle, platform, severity, detail, evidence, cold_call_line, revenue_frame) VALUES (?,?,?,?,?,?,?,?)",
                    [f["business_id"], f["angle"], f["platform"], f["severity"], f["detail"], f.get("evidence"), f.get("cold_call_line"), f.get("revenue_frame")])
            except Exception as e:
                log.debug(f"Finding insert: {e}")
        conn.commit()
    return _calculate_score(business_id)

def _angle_presence(profile, platform):
    findings = []
    if profile.get("account_exists") == 0:
        findings.append({"angle": "presence", "severity": "high", "detail": f"{platform.capitalize()} account URL is broken", "cold_call_line": f"The {platform.capitalize()} link for your business goes to a dead page"})
        return findings
    if profile.get("is_private"):
        findings.append({"angle": "presence", "severity": "medium", "detail": f"{platform.capitalize()} is set to private", "cold_call_line": f"Your {platform.capitalize()} is private — new customers can't see your content"})
    if profile.get("has_profile_pic") == 0:
        findings.append({"angle": "presence", "severity": "medium", "detail": f"No profile picture on {platform.capitalize()}", "cold_call_line": f"Your {platform.capitalize()} has no profile picture — looks abandoned"})
    bio = profile.get("bio_text") or ""
    if len(bio.strip()) < 20:
        findings.append({"angle": "presence", "severity": "low", "detail": f"Bio on {platform.capitalize()} is empty or too short", "evidence": f"Current bio: '{bio.strip()[:50]}'" if bio.strip() else "No bio set"})
    return findings

def _angle_temporal(profile, platform):
    findings = []
    post_count = profile.get("post_count")
    last_days = profile.get("last_post_days")
    if post_count == 0:
        findings.append({"angle": "temporal", "severity": "high", "detail": f"Zero posts on {platform.capitalize()} — account is empty", "evidence": "0 posts", "cold_call_line": f"Your {platform.capitalize()} exists but has never had a post", "revenue_frame": "An empty account hurts trust more than no account"})
    elif post_count is not
