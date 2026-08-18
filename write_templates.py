import os
os.makedirs("templates", exist_ok=True)

CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body { background: #0C1220; color: #E8EDF5; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; font-size: 14px; display: flex; min-height: 100vh; }
.sidebar { width: 200px; background: #0A0F1A; border-right: 1px solid #1A2640; padding: 24px 0; position: fixed; top: 0; left: 0; height: 100vh; display: flex; flex-direction: column; }
.logo { padding: 0 20px 24px; font-size: 16px; font-weight: 600; color: #00C9A7; }
.logo span { color: #7A8BA0; font-weight: 400; }
.nav-link { display: block; padding: 10px 20px; color: #7A8BA0; text-decoration: none; font-size: 13px; border-left: 2px solid transparent; }
.nav-link:hover { color: #E8EDF5; background: #131D2E; }
.nav-link.active { color: #E8EDF5; border-left-color: #00C9A7; background: #131D2E; }
.sidebar-stats { margin-top: auto; padding: 16px 20px; border-top: 1px solid #1A2640; }
.sv { font-size: 20px; font-weight: 500; } .sl { font-size: 11px; color: #7A8BA0; margin-bottom: 8px; }
.main { margin-left: 200px; padding: 28px 32px; width: calc(100% - 200px); }
.page-title { font-size: 20px; font-weight: 500; margin-bottom: 4px; }
.page-sub { font-size: 13px; color: #7A8BA0; margin-bottom: 24px; }
.stat-bar { display: grid; grid-template-columns: repeat(4,1fr); gap: 12px; margin-bottom: 24px; }
.stat-card { background: #131D2E; border: 1px solid #1A2640; border-radius: 8px; padding: 14px 18px; }
.stat-card .n { font-size: 28px; font-weight: 500; line-height: 1; margin-bottom: 4px; }
.stat-card .l { font-size: 12px; color: #7A8BA0; }
.tabs { display: flex; border-bottom: 1px solid #1A2640; margin-bottom: 16px; }
.tab { padding: 8px 18px; font-size: 13px; color: #7A8BA0; text-decoration: none; border-bottom: 2px solid transparent; margin-bottom: -1px; }
.tab:hover { color: #E8EDF5; } .tab.active { color: #E8EDF5; border-bottom-color: #E8EDF5; font-weight: 500; }
.lead-row { display: flex; align-items: center; padding: 12px 14px; border-left: 3px solid #1A2640; border-radius: 0 6px 6px 0; text-decoration: none; color: inherit; margin-bottom: 2px; }
.lead-row:hover { background: #131D2E; }
.lead-row.hot { border-left-color: #FF4757; } .lead-row.warm { border-left-color: #F5A623; }
.lead-info { flex: 1; min-width: 0; }
.lead-name { font-size: 14px; font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.lead-meta { font-size: 12px; color: #7A8BA0; margin-top: 2px; }
.lead-score { text-align: right; min-width: 60px; margin-left: 12px; }
.score-num { font-size: 22px; font-weight: 500; line-height: 1; }
.score-num.hot { color: #FF4757; } .score-num.warm { color: #F5A623; } .score-num.cool { color: #7A8BA0; }
.bar-wrap { height: 2px; background: #1A2640; border-radius: 1px; margin-top: 6px; }
.bar { height: 100%; border-radius: 1px; }
.badge { display: inline-block; font-size: 11px; font-weight: 500; padding: 2px 7px; border-radius: 3px; }
.bh { background: rgba(255,71,87,.15); color: #FF4757; }
.bw { background: rgba(245,166,35,.15); color: #F5A623; }
.bc { background: rgba(122,139,160,.15); color: #7A8BA0; }
.bg { background: rgba(46,204,113,.15); color: #2ECC71; }
.bt { background: rgba(0,201,167,.15); color: #00C9A7; }
.card { background: #131D2E; border: 1px solid #1A2640; border-radius: 8px; padding: 16px 20px; margin-bottom: 12px; }
.card-title { font-size: 13px; font-weight: 500; margin-bottom: 12px; }
.finding { display: flex; gap: 10px; align-items: flex-start; padding: 8px 0; border-top: 1px solid #1A2640; }
.finding:first-child { border-top: none; padding-top: 0; }
.fdot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; margin-top: 5px; }
.fdot.high { background: #FF4757; } .fdot.medium { background: #F5A623; } .fdot.low { background: #00C9A7; }
.fd { font-size: 13px; color: #B0BFCF; line-height: 1.5; }
.fc { font-size: 12px; color: #7A8BA0; margin-top: 2px; font-style: italic; }
.angle-box { background: rgba(255,71,87,.08); border: 1px solid rgba(255,71,87,.2); border-left: 3px solid #FF4757; border-radius: 6px; padding: 12px 14px; margin-bottom: 12px; }
.angle-lbl { font-size: 11px; color: #FF4757; font-weight: 500; margin-bottom: 4px; }
.angle-txt { font-size: 13px; color: #B0BFCF; line-height: 1.5; }
.call-header { background: #131D2E; border: 1px solid #1A2640; border-radius: 8px; padding: 28px; margin-bottom: 16px; text-align: center; }
.call-name { font-size: 28px; font-weight: 600; margin-bottom: 8px; }
.call-phone { font-size: 20px; color: #00C9A7; margin-bottom: 4px; }
.call-phone a { color: #00C9A7; text-decoration: none; }
.outcome-grid { display: grid; grid-template-columns: repeat(3,1fr); gap: 8px; margin-bottom: 16px; }
.obtn { padding: 10px; border: 1px solid #1A2640; background: transparent; color: #7A8BA0; border-radius: 6px; cursor: pointer; font-size: 13px; font-family: inherit; }
.obtn:hover { border-color: #7A8BA0; color: #E8EDF5; }
.sel-interested { border-color: #00C9A7 !important; color: #00C9A7 !important; background: rgba(0,201,167,.1) !important; }
.sel-callback { border-color: #F5A623 !important; color: #F5A623 !important; background: rgba(245,166,35,.1) !important; }
.sel-not_interested { border-color: #FF4757 !important; color: #FF4757 !important; background: rgba(255,71,87,.1) !important; }
.sel-converted { border-color: #2ECC71 !important; color: #2ECC71 !important; background: rgba(46,204,113,.1) !important; }
.sel-no_answer,.sel-voicemail { border-color: #7A8BA0 !important; background: rgba(122,139,160,.1) !important; }
textarea,input[type=text],input[type=date] { background: #0C1220; border: 1px solid #1A2640; border-radius: 6px; color: #E8EDF5; padding: 8px 12px; font-size: 13px; width: 100%; font-family: inherit; }
textarea { resize: vertical; min-height: 80px; }
.btn { padding: 9px 20px; border-radius: 6px; border: 1px solid; cursor: pointer; font-size: 13px; font-weight: 500; font-family: inherit; text-decoration: none; display: inline-block; }
.btn-p { background: rgba(0,201,167,.15); border-color: #00C9A7; color: #00C9A7; }
.btn-g { background: transparent; border-color: #1A2640; color: #7A8BA0; }
.btn-g:hover { border-color: #7A8BA0; color: #E8EDF5; }
.oc-interested,.oc-converted { color: #2ECC71; } .oc-callback { color: #F5A623; }
.oc-not_interested,.oc-wrong_number { color: #FF4757; }
.oc-no_answer,.oc-voicemail { color: #7A8BA0; }
.lbl { font-size: 11px; color: #7A8BA0; text-transform: uppercase; letter-spacing: .5px; margin-bottom: 6px; }
.divider { border: none; border-top: 1px solid #1A2640; margin: 16px 0; }
.muted { color: #7A8BA0; } .sm { font-size: 12px; } .mt4 { margin-top: 4px; } .mt8 { margin-top: 8px; } .mt12 { margin-top: 12px; } .mb12 { margin-bottom: 12px; }
.flex { display: flex; } .gap8 { gap: 8px; } .ac { align-items: center; } .jb { justify-content: space-between; }
select { background: #0C1220; border: 1px solid #1A2640; border-radius: 6px; color: #E8EDF5; padding: 7px 10px; font-size: 13px; }
.grid2 { display: grid; grid-template-columns: 1fr 320px; gap: 16px; }
.empty { text-align: center; padding: 40px; color: #7A8BA0; font-size: 13px; }
"""

BASE_TOP = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lead Radar{% if title %} — {{ title }}{% endif %}</title>
<style>""" + CSS + """</style>
</head>
<body>
<nav class="sidebar">
  <div class="logo">Lead<span>Radar</span></div>
  <a href="/" class="nav-link {% if active=='leads' %}active{% endif %}">&#9776; Lead Queue</a>
  <a href="/export" class="nav-link">&#8659; Export CSV</a>
  <div class="sidebar-stats">
    <div class="sv" style="color:#FF4757">{{ hot }}</div><div class="sl">Hot leads</div>
    <div class="sv" style="color:#F5A623">{{ warm }}</div><div class="sl">Warm leads</div>
    <div class="sv" style="color:#00C9A7">{{ calls }}</div><div class="sl">Calls logged</div>
  </div>
</nav>
<main class="main">"""

BASE_BTM = """</main></body></html>"""


# ── LEADS TEMPLATE ──
open("templates/leads.html","w").write(BASE_TOP + """
<div class="page-title">Lead Queue</div>
<div class="page-sub">Toronto &middot; Social media audit pipeline</div>
<div class="stat-bar">
  <div class="stat-card"><div class="n">{{ tot }}</div><div class="l">Scored leads</div></div>
  <div class="stat-card"><div class="n" style="color:#FF4757">{{ hot }}</div><div class="l">Hot leads</div></div>
  <div class="stat-card"><div class="n" style="color:#F5A623">{{ warm }}</div><div class="l">Warm leads</div></div>
  <div class="stat-card"><div class="n" style="color:#2ECC71">{{ conv }}</div><div class="l">Converted</div></div>
</div>
<div class="flex ac jb mb12">
  <div class="tabs" style="border:none;margin:0">
    <a href="/?tab=all" class="tab {% if tab=='all' %}active{% endif %}">All ({{ tot }})</a>
    <a href="/?tab=hot" class="tab {% if tab=='hot' %}active{% endif %}">Hot ({{ hot }})</a>
    <a href="/?tab=warm" class="tab {% if tab=='warm' %}active{% endif %}">Warm ({{ warm }})</a>
    <a href="/?tab=called" class="tab {% if tab=='called' %}active{% endif %}">Called ({{ calls }})</a>
  </div>
  <select onchange="window.location='/?tab={{ tab }}&cat='+this.value">
    <option value="">All categories</option>
    {% for c in cats %}<option value="{{ c }}" {% if c==cat %}selected{% endif %}>{{ c }}</option>{% endfor %}
  </select>
</div>
{% if rows %}
{% for r in rows %}
{% set pri = r.priority or 'cool' %}
{% set score = r.composite_score or 0 %}
{% set pct = [((score/80)*100)|int, 100]|min %}
{% set col = '#FF4757' if pri=='hot' else '#F5A623' if pri=='warm' else '#1A2640' %}
<a href="/business/{{ r.id }}" class="lead-row {{ pri }}">
  <div class="lead-info">
    <div class="lead-name">{{ r.name }}</div>
    <div class="lead-meta">{{ r.category }} &middot; {{ (r.address or '').split(',')[0] }}</div>
    <div class="flex ac mt4" style="gap:4px">
      {% if r.highs %}<span class="badge bh">{{ r.highs }} high</span>{% endif %}
      {% if r.last_outcome %}<span class="badge oc-{{ r.last_outcome }}" style="font-size:10px">{{ r.last_outcome.replace('_',' ') }}</span>{% endif %}
    </div>
    <div class="bar-wrap mt4"><div class="bar" style="width:{{ pct }}%;background:{{ col }}"></div></div>
  </div>
  <div class="lead-score">
    <div class="score-num {{ pri }}">{{ score|int }}</div>
    <div class="sm muted mt4">{{ pri }}</div>
  </div>
</a>
{% endfor %}
{% else %}
<div class="empty">No scored leads yet — run: python3 run_collection.py --limit 50</div>
{% endif %}
""" + BASE_BTM)

# ── BUSINESS TEMPLATE ──
open("templates/business.html","w").write(BASE_TOP + """
<div class="flex ac gap8 mb12">
  <a href="/" class="btn btn-g" style="padding:6px 14px">&larr; Back</a>
  <a href="/call/{{ b.id }}" class="btn btn-p">&#128222; Call Mode</a>
</div>
{% set pri = score.priority or 'cool' %}
{% set col = '#FF4757' if pri=='hot' else '#F5A623' if pri=='warm' else '#7A8BA0' %}
{% set lbl = 'Hot lead' if pri=='hot' else 'Warm lead' if pri=='warm' else 'Cool lead' %}
{% set bcls = 'bh' if pri=='hot' else 'bw' if pri=='warm' else 'bc' %}
<div class="card mb12">
  <div class="flex ac jb">
    <div>
      <div style="font-size:18px;font-weight:600">{{ b.name }}</div>
      <div class="sm muted mt4">{{ b.address or 'No address' }} &middot; {{ b.category or '' }}</div>
      {% if b.phone %}<div class="mt8"><a href="tel:{{ b.phone }}" style="color:#00C9A7;text-decoration:none">&#128222; {{ b.phone }}</a></div>{% endif %}
    </div>
    <div style="text-align:right">
      <span class="badge {{ bcls }}" style="font-size:13px;padding:4px 12px">{{ lbl }}</span>
      <div style="font-size:28px;font-weight:500;margin-top:8px;color:{{ col }}">{{ (score.composite_score or 0)|int }}</div>
      <div class="sm muted">lead score</div>
    </div>
  </div>
</div>
{% if top %}
<div class="angle-box">
  <div class="angle-lbl">&#128222; Lead angle &mdash; {{ top.platform or '' }}</div>
  <div class="angle-txt">{{ top.cold_call_line or top.detail or '' }}</div>
</div>
{% endif %}
<div class="grid2">
  <div>
    <div class="lbl">Audit Findings</div>
    {% if findings %}
    {% set ns = namespace(last_angle='') %}
    {% for f in findings %}
    {% if f.angle != ns.last_angle %}
    {% if not loop.first %}</div>{% endif %}
    <div class="card">
    <div class="card-title">{{ f.angle.replace('_',' ').title() }}</div>
    {% set ns.last_angle = f.angle %}
    {% endif %}
    <div class="finding">
      <div class="fdot {{ f.severity }}"></div>
      <div>
        <div class="fd">{{ f.detail }}</div>
        {% if f.evidence %}<div class="fc">{{ f.evidence }}</div>{% endif %}
        {% if f.revenue_frame %}<div class="fc" style="color:#F5A623">{{ f.revenue_frame }}</div>{% endif %}
      </div>
    </div>
    {% if loop.last %}</div>{% endif %}
    {% endfor %}
    {% else %}
    <div class="card"><div class="empty">No findings yet</div></div>
    {% endif %}
  </div>
  <div>
    <div class="card mb12">
      <div class="card-title">Social Profiles</div>
      {% if profiles %}
      {% for p in profiles %}
      <div style="padding:10px 0;border-top:1px solid #1A2640">
        <div class="flex ac jb">
          <span style="font-weight:500">{{ p.platform.capitalize() }}</span>
          {% if p.account_exists %}<span class="badge bg">Found</span>{% else %}<span class="badge bh">Not found</span>{% endif %}
        </div>
        {% if p.follower_count is not none %}<div class="sm muted mt4">{{ "{:,}".format(p.follower_count) }} followers &nbsp;{% if p.post_count is not none %}{{ p.post_count }} posts{% endif %}</div>{% endif %}
        {% if p.bio_text %}<div class="sm muted" style="margin-top:3px">{{ p.bio_text[:100] }}</div>{% endif %}
        {% if p.url %}<div style="margin-top:3px"><a href="{{ p.url }}" target="_blank" style="color:#00C9A7;font-size:12px;word-break:break-all">{{ p.url[:45] }}...</a></div>{% endif %}
      </div>
      {% endfor %}
      {% else %}<div class="sm muted">No profiles scraped yet</div>{% endif %}
    </div>
    <div class="card">
      <div class="flex ac jb mb12">
        <div class="card-title" style="margin:0">Call Log</div>
        <a href="/call/{{ b.id }}" class="btn btn-p" style="padding:5px 12px;font-size:12px">+ Log call</a>
      </div>
      {% if calls %}
      {% for c in calls %}
      <div style="padding:10px 0;border-top:1px solid #1A2640">
        <div class="flex ac jb mb4">
          <span class="badge oc-{{ c.outcome }}">{{ c.outcome.replace('_',' ') }}</span>
          <span class="sm muted">{{ c.called_at[:16].replace('T',' ') }}</span>
        </div>
        {% if c.notes %}<div class="sm" style="color:#B0BFCF;line-height:1.5">{{ c.notes }}</div>{% endif %}
      </div>
      {% endfor %}
      {% else %}<div class="sm muted">No calls yet</div>{% endif %}
    </div>
  </div>
</div>
""" + BASE_BTM)

# ── CALL TEMPLATE ──
open("templates/call.html","w").write(BASE_TOP + """
<div class="flex ac gap8 mb12">
  <a href="/business/{{ b.id }}" class="btn btn-g" style="padding:6px 14px">&larr; Back to audit</a>
</div>
<div style="max-width:600px;margin:0 auto">
  <div class="call-header">
    <div class="call-name">{{ b.name }}</div>
    <div class="call-phone">
      {% if b.phone %}<a href="tel:{{ b.phone }}">{{ b.phone }}</a>
      {% else %}<span style="color:#7A8BA0">No phone number in database</span>{% endif %}
    </div>
    <div class="sm muted mt4">{{ b.address or '' }}</div>
    {% if last %}<div class="sm muted mt8">Last call: <span class="oc-{{ last.outcome }}">{{ last.outcome.replace('_',' ') }}</span></div>{% endif %}
  </div>
  {% if findings %}
  <div class="card mb12">
    <div class="card-title">What to say</div>
    {% for f in findings %}
    <div class="finding">
      <div class="fdot {{ f.severity }}"></div>
      <div>
        <div class="fd">{{ f.detail }}</div>
        <div class="fc">&ldquo;{{ f.cold_call_line or f.detail }}&rdquo;</div>
      </div>
    </div>
    {% endfor %}
  </div>
  {% endif %}
  <div class="card">
    <div class="card-title">Log this call</div>
    <form method="POST">
      <div class="lbl">Outcome</div>
      <div class="outcome-grid">
        {% for o in ['interested','callback','not_interested','no_answer','voicemail','converted'] %}
        <button type="button" class="obtn" onclick="pick(this,'{{ o }}')">{{ o.replace('_',' ').title() }}</button>
        {% endfor %}
      </div>
      <input type="hidden" name="outcome" id="oval" value="no_answer">
      <div class="lbl mt12">Notes</div>
      <textarea name="notes" placeholder="What did they say? Any objections? Next steps?" style="margin-bottom:12px"></textarea>
      <div class="lbl">Follow-up date (optional)</div>
      <input type="date" name="follow_up" style="margin-bottom:16px">
      <button type="submit" class="btn btn-p" style="width:100%;text-align:center">Save &amp; back to audit</button>
    </form>
  </div>
</div>
<script>
function pick(btn,val){
  document.querySelectorAll('.obtn').forEach(b=>b.className='obtn');
  btn.className='obtn sel-'+val;
  document.getElementById('oval').value=val;
}
</script>
""" + BASE_BTM)

print("All templates created")
print("  templates/leads.html")
print("  templates/business.html")
print("  templates/call.html")
