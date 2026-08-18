content = open("app.py").read()

# Replace the leads() route with an updated version that adds platform scores
old = """        rows = c.execute(f'''SELECT b.id,b.name,b.category,b.phone,b.address,ls.composite_score,ls.priority,
            SUM(CASE f.severity WHEN "high" THEN 1 ELSE 0 END) as highs,
            MAX(cc.outcome) as last_outcome
            FROM businesses b JOIN lead_scores ls ON b.id=ls.business_id
            LEFT JOIN findings f ON b.id=f.business_id
            LEFT JOIN cold_calls cc ON b.id=cc.business_id
            {where} GROUP BY b.id ORDER BY ls.composite_score DESC LIMIT 150''').fetchall()
    return render_template("leads.html", rows=[dict(r) for r in rows],
        tab=tab, cat=cat, cats=cats, tot=tot, hot=hot, warm=warm, calls=calls, conv=conv)"""

new = """        rows = c.execute(f'''SELECT b.id,b.name,b.category,b.phone,b.address,ls.composite_score,ls.priority,
            SUM(CASE f.severity WHEN "high" THEN 1 ELSE 0 END) as highs,
            MAX(cc.outcome) as last_outcome
            FROM businesses b JOIN lead_scores ls ON b.id=ls.business_id
            LEFT JOIN findings f ON b.id=f.business_id
            LEFT JOIN cold_calls cc ON b.id=cc.business_id
            {where} GROUP BY b.id ORDER BY ls.composite_score DESC LIMIT 150''').fetchall()

        # Add per-platform scores to each row
        PLATFORMS = ["facebook","instagram","tiktok","youtube","linkedin","twitter"]
        enriched = []
        for r in rows:
            rd = dict(r)
            # Get platforms found for this business
            profiles = c.execute(
                "SELECT platform, account_exists FROM social_profiles WHERE business_id=?",
                [r["id"]]
            ).fetchall()
            found_platforms = {p["platform"]: p["account_exists"] for p in profiles}

            # Get per-platform finding scores
            findings = c.execute(
                "SELECT platform, severity FROM findings WHERE business_id=?",
                [r["id"]]
            ).fetchall()
            sev_weights = {"high":10,"medium":2,"low":1}
            plat_scores = {}
            for f in findings:
                p = f["platform"] or ""
                plat_scores[p] = plat_scores.get(p, 0) + sev_weights.get(f["severity"], 0)

            platform_scores = []
            for p in PLATFORMS:
                pfound = p in found_platforms and found_platforms[p] == 1
                pscore = plat_scores.get(p, 0)
                pcolor = "#FF4757" if not pfound else "#00C9A7" if pscore == 0 else "#F5A623" if pscore < 10 else "#FF4757"
                platform_scores.append((p[:2].upper(), pscore, pcolor, pfound))
            rd["platform_scores"] = platform_scores
            enriched.append(rd)

    return render_template("leads.html", rows=enriched,
        tab=tab, cat=cat, cats=cats, tot=tot, hot=hot, warm=warm, calls=calls, conv=conv)"""

open("app.py","w").write(content.replace(old, new))
print("app.py updated")
