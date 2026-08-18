open('app.py','w').write('''
from flask import Flask, render_template, request, redirect, Response
import sqlite3, csv, io
from config import DB_PATH
app = Flask(__name__)

def db():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c

def sidebar(conn):
    hot    = conn.execute("SELECT COUNT(*) FROM lead_scores WHERE priority='hot'").fetchone()[0]
    warm   = conn.execute("SELECT COUNT(*) FROM lead_scores WHERE priority='warm'").fetchone()[0]
    logged = conn.execute("SELECT COUNT(DISTINCT business_id) FROM cold_calls").fetchone()[0]
    return {"hot": hot, "warm": warm, "calls": logged}

@app.route("/")
def leads():
    tab = request.args.get("tab","all")
    cat = request.args.get("cat","")
    with db() as c:
        tot  = c.execute("SELECT COUNT(*) FROM lead_scores").fetchone()[0]
        cats = [r[0] for r in c.execute("SELECT DISTINCT category FROM businesses ORDER BY category").fetchall()]
        conv = c.execute("SELECT COUNT(*) FROM cold_calls WHERE outcome='converted'").fetchone()[0]
        sb   = sidebar(c)
        w = []
        if tab == "hot":    w.append("ls.priority='hot'")
        if tab == "warm":   w.append("ls.priority='warm'")
        if tab == "called": w.append("cc.business_id IS NOT NULL")
        if cat: w.append(f"b.category='{cat}'")
        where = ("WHERE " + " AND ".join(w)) if w else ""
        rows = c.execute(f"""SELECT b.id,b.name,b.category,b.phone,b.address,
            ls.composite_score,ls.priority,
            SUM(CASE f.severity WHEN 'high' THEN 1 ELSE 0 END) as highs,
            MAX(cc.outcome) as last_outcome
            FROM businesses b JOIN lead_scores ls ON b.id=ls.business_id
            LEFT JOIN findings f ON b.id=f.business_id
            LEFT JOIN cold_calls cc ON b.id=cc.business_id
            {where} GROUP BY b.id ORDER BY ls.composite_score DESC LIMIT 150""").fetchall()
        PLATFORMS = ["facebook","instagram","tiktok","youtube","linkedin","twitter"]
        enriched = []
        for r in rows:
            rd = dict(r)
            profiles = c.execute("SELECT platform, account_exists FROM social_profiles WHERE business_id=?",[r["id"]]).fetchall()
            found_platforms = {p["platform"]: p["account_exists"] for p in profiles}
            findings = c.execute("SELECT platform, severity FROM findings WHERE business_id=?",[r["id"]]).fetchall()
            sw = {"high":10,"medium":2,"low":1}
            ps = {}
            for f in findings:
                p = f["platform"] or ""
                ps[p] = ps.get(p,0) + sw.get(f["severity"],0)
            platform_scores = []
            for p in PLATFORMS:
                pfound = p in found_platforms and found_platforms[p]==1
                pscore = ps.get(p,0)
                platform_scores.append((p[:2].upper(), pscore, "", pfound))
            rd["platform_scores"] = platform_scores
            enriched.append(rd)
    return render_template("leads.html", rows=enriched, tab=tab, cat=cat, cats=cats,
        tot=tot, conv=conv, **sb)

@app.route("/business/<int:bid>")
def business(bid):
    with db() as c:
        b  = dict(c.execute("SELECT * FROM businesses WHERE id=?",[bid]).fetchone() or {})
        ls = c.execute("SELECT * FROM lead_scores WHERE business_id=?",[bid]).fetchone()
        score = dict(ls) if ls else {}
        findings = [dict(r) for r in c.execute("""SELECT DISTINCT angle, platform, severity,
            detail, evidence, cold_call_line, revenue_frame FROM findings WHERE business_id=?
            ORDER BY CASE angle
                WHEN 'presence' THEN 1 WHEN 'temporal' THEN 2
                WHEN 'customer_journey' THEN 3 WHEN 'completeness' THEN 4 ELSE 5 END,
            CASE severity WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END""",
            [bid]).fetchall()]
        profiles = [dict(r) for r in c.execute(
            "SELECT * FROM social_profiles WHERE business_id=? ORDER BY platform",[bid]).fetchall()]
        calls = [dict(r) for r in c.execute(
            "SELECT * FROM cold_calls WHERE business_id=? ORDER BY called_at DESC",[bid]).fetchall()]
        sb = sidebar(c)
    top = next((f for f in findings if f["severity"]=="high"), None)
    return render_template("business.html", b=b, score=score, findings=findings,
        profiles=profiles, calls=calls, top=top, **sb)

@app.route("/call/<int:bid>", methods=["GET","POST"])
def call_mode(bid):
    if request.method == "POST":
        with db() as c:
            c.execute("INSERT INTO cold_calls (business_id,outcome,notes,follow_up_date) VALUES (?,?,?,?)",
                [bid, request.form.get("outcome","no_answer"), request.form.get("notes",""),
                 request.form.get("follow_up","") or None])
            c.commit()
        return redirect(f"/business/{bid}")
    with db() as c:
        b = dict(c.execute("SELECT * FROM businesses WHERE id=?",[bid]).fetchone() or {})
        findings = [dict(r) for r in c.execute("""SELECT DISTINCT angle, platform, severity,
            detail, evidence, cold_call_line, revenue_frame FROM findings WHERE business_id=?
            ORDER BY CASE severity WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END LIMIT 4""",
            [bid]).fetchall()]
        last = c.execute("SELECT * FROM cold_calls WHERE business_id=? ORDER BY called_at DESC LIMIT 1",[bid]).fetchone()
        sb = sidebar(c)
    return render_template("call.html", b=b, findings=findings,
        last=dict(last) if last else None, **sb)

@app.route("/export")
def export():
    with db() as c:
        rows = c.execute("""SELECT b.name,b.category,b.address,b.phone,
            ls.composite_score,ls.priority,
            GROUP_CONCAT(DISTINCT sp.platform||': '||sp.url) as accounts,
            GROUP_CONCAT(CASE f.severity WHEN 'high' THEN f.detail ELSE NULL END,' | ') as issues,
            GROUP_CONCAT(CASE f.severity WHEN 'high' THEN f.cold_call_line ELSE NULL END,' | ') as lines
            FROM businesses b JOIN lead_scores ls ON b.id=ls.business_id
            LEFT JOIN findings f ON b.id=f.business_id
            LEFT JOIN social_profiles sp ON b.id=sp.business_id
            GROUP BY b.id ORDER BY ls.composite_score DESC""").fetchall()
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["Name","Category","Address","Phone","Score","Priority","Accounts","High Issues","Call Lines"])
    for r in rows: w.writerow(list(r))
    return Response(out.getvalue(), mimetype="text/csv",
        headers={"Content-Disposition":"attachment;filename=leads.csv"})

if __name__=="__main__":
    print("\\n  Lead Radar running at http://localhost:5001\\n")
    app.run(port=5001, debug=False)
''')
print('app.py rewritten cleanly')
