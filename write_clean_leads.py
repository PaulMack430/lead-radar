open("templates/leads.html","w").write("""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lead Radar — Leads</title>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { background: #0C1220; color: #E8EDF5; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; font-size: 14px; display: flex; min-height: 100vh; }
.sidebar { width: 200px; background: #0A0F1A; border-right: 1px solid #1A2640; padding: 24px 0; position: fixed; top: 0; left: 0; height: 100vh; display: flex; flex-direction: column; }
.logo { padding: 0 20px 24px; font-size: 16px; font-weight: 600; color: #00C9A7; }
.logo span { color: #7A8BA0; font-weight: 400; }
.nav-link { display: block; padding: 10px 20px; color: #7A8BA0; text-decoration: none; font-size: 13px; border-left: 2px solid transparent; }
.nav-link:hover { color: #E8EDF5; background: #131D2E; }
.nav-link.active { color: #E8EDF5; border-left-color: #00C9A7; background: #131D2E; }
.sidebar-stats { margin-top: auto; padding: 16px 20px; border-top: 1px solid #1A2640; }
.sv { font-size: 20px; font-weight: 500; }
.sl { font-size: 11px; color: #7A8BA0; margin-bottom: 8px; }
.main { margin-left: 200px; padding: 28px 32px; width: calc(100% - 200px); }
.stat-bar { display: grid; grid-template-columns: repeat(4,1fr); gap: 12px; margin-bottom: 24px; }
.stat-card { background: #131D2E; border: 1px solid #1A2640; border-radius: 8px; padding: 14px 18px; }
.stat-card .n { font-size: 28px; font-weight: 500; line-height: 1; margin-bottom: 4px; }
.stat-card .l { font-size: 12px; color: #7A8BA0; }
.tabs { display: flex; border-bottom: 1px solid #1A2640; margin-bottom: 16px; }
.tab { padding: 8px 18px; font-size: 13px; color: #7A8BA0; text-decoration: none; border-bottom: 2px solid transparent; margin-bottom: -1px; }
.tab:hover { color: #E8EDF5; }
.tab.active { color: #E8EDF5; border-bottom-color: #E8EDF5; font-weight: 500; }
.lead-row { display: block; padding: 14px 16px; text-decoration: none; color: inherit; border-left: 3px solid #1A2640; border-radius: 0 6px 6px 0; margin-bottom: 3px; }
.lead-row:hover { background: #131D2E; }
.lead-row.hot { border-left-color: #FF4757; }
.lead-row.warm { border-left-color: #F5A623; }
.badge { display: inline-block; font-size: 11px; font-weight: 500; padding: 2px 7px; border-radius: 3px; }
.bh { background: rgba(255,71,87,.15); color: #FF4757; }
.bar-wrap { height: 2px; background: #1A2640; border-radius: 1px; margin-top: 10px; }
.bar { height: 100%; border-radius: 1px; }
select { background: #0C1220; border: 1px solid #1A2640; border-radius: 6px; color: #E8EDF5; padding: 7px 10px; font-size: 13px; }
.plat-box { padding: 4px 6px; border-radius: 4px; font-size: 11px; font-weight: 600; text-align: center; min-width: 36px; }
.empty { text-align: center; padding: 40px; color: #7A8BA0; font-size: 13px; }
</style>
</head>
<body>
<nav class="sidebar">
  <div class="logo">Lead<span>Radar</span></div>
  <a href="/" class="nav-link active">&#9776; Lead Queue</a>
  <a href="/export" class="nav-link">&#8659; Export CSV</a>
  <div class="sidebar-stats">
    <div class="sv" style="color:#FF4757">{{ hot }}</div><div class="sl">Hot leads</div>
    <div class="sv" style="color:#F5A623">{{ warm }}</div><div class="sl">Warm leads</div>
    <div class="sv" style="color:#00C9A7">{{ calls }}</div><div class="sl">Calls logged</div>
  </div>
</nav>
<main class="main">
  <div style="font-size:20px;font-weight:500;margin-bottom:4px">Lead Queue</div>
  <div style="font-size:13px;color:#7A8BA0;margin-bottom:24px">Toronto &middot; Social media audit pipeline</div>

  <div class="stat-bar">
    <div class="stat-card"><div class="n">{{ tot }}</div><div class="l">Scored leads</div></div>
    <div class="stat-card"><div class="n" style="color:#FF4757">{{ hot }}</div><div class="l">Hot leads</div></div>
    <div class="stat-card"><div class="n" style="color:#F5A623">{{ warm }}</div><div class="l">Warm leads</div></div>
    <div class="stat-card"><div class="n" style="color:#2ECC71">{{ conv }}</div><div class="l">Converted</div></div>
  </div>

  <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:16px">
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
        <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:16px">
          <div style="flex:1;min-width:0">
            <div style="font-size:14px;font-weight:500">{{ r.name }}</div>
            <div style="font-size:12px;color:#7A8BA0;margin-top:2px">{{ r.category }} &middot; {{ (r.address or '').split(',')[0] }}</div>
            <div style="display:flex;gap:5px;margin-top:10px;flex-wrap:wrap;align-items:center">
              {% for plat, pscore, pcolor, pfound in r.platform_scores %}
                <div style="text-align:center">
                  <div style="font-size:9px;color:#7A8BA0;margin-bottom:2px">{{ plat }}</div>
                  <div class="plat-box" style="background:{% if not pfound %}rgba(255,71,87,0.12){% elif pscore==0 %}rgba(0,201,167,0.08){% elif pscore<10 %}rgba(245,166,35,0.1){% else %}rgba(255,71,87,0.12){% endif %};color:{% if not pfound %}#FF4757{% elif pscore==0 %}#00C9A7{% elif pscore<10 %}#F5A623{% else %}#FF4757{% endif %};border:1px solid {% if not pfound %}rgba(255,71,87,0.3){% elif pscore==0 %}rgba(0,201,167,0.2){% elif pscore<10 %}rgba(245,166,35,0.3){% else %}rgba(255,71,87,0.3){% endif %}">
                    {% if not pfound %}&mdash;{% elif pscore == 0 %}&#10003;{% else %}{{ pscore }}{% endif %}
                  </div>
                </div>
              {% endfor %}
              {% if r.highs %}<span class="badge bh" style="margin-left:8px">{{ r.highs }} high</span>{% endif %}
              {% if r.last_outcome %}<span style="font-size:10px;color:#7A8BA0;margin-left:4px">{{ r.last_outcome.replace('_',' ') }}</span>{% endif %}
            </div>
          </div>
          <div style="text-align:right;flex-shrink:0">
            <div style="font-size:30px;font-weight:600;line-height:1;color:{{ col }}">{{ score|int }}</div>
            <div style="font-size:11px;color:#7A8BA0;margin-top:2px">{{ pri }}</div>
          </div>
        </div>
        <div class="bar-wrap"><div class="bar" style="width:{{ pct }}%;background:{{ col }}"></div></div>
      </a>
    {% endfor %}
  {% else %}
    <div class="empty">No scored leads yet — run: python3 run_collection.py --limit 50</div>
  {% endif %}
</main>
</body>
</html>
""")
print("leads.html rewritten cleanly")
