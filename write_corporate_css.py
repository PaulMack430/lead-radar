css = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

* { box-sizing: border-box; margin: 0; padding: 0; }
body { background: #111827; color: #F1F5F9; font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; font-size: 14px; display: flex; min-height: 100vh; }

.sidebar { width: 220px; background: #0F172A; border-right: 1px solid #1E293B; padding: 28px 0; position: fixed; top: 0; left: 0; height: 100vh; display: flex; flex-direction: column; }
.logo { padding: 0 24px 28px; font-size: 17px; font-weight: 600; color: #F1F5F9; letter-spacing: -0.3px; }
.logo span { color: #3B82F6; }
.nav-link { display: block; padding: 10px 24px; color: #94A3B8; text-decoration: none; font-size: 13px; font-weight: 500; border-left: 2px solid transparent; transition: all 0.15s; }
.nav-link:hover { color: #F1F5F9; background: #1E293B; }
.nav-link.active { color: #F1F5F9; border-left-color: #3B82F6; background: #1E293B; }
.sidebar-stats { margin-top: auto; padding: 20px 24px; border-top: 1px solid #1E293B; }
.sv { font-size: 22px; font-weight: 600; line-height: 1; }
.sl { font-size: 11px; color: #64748B; margin-bottom: 12px; margin-top: 2px; letter-spacing: 0.3px; text-transform: uppercase; }

.main { margin-left: 220px; padding: 32px 36px; width: calc(100% - 220px); }
.page-title { font-size: 22px; font-weight: 600; margin-bottom: 4px; letter-spacing: -0.3px; }
.page-sub { font-size: 13px; color: #64748B; margin-bottom: 28px; }

.stat-bar { display: grid; grid-template-columns: repeat(4,1fr); gap: 14px; margin-bottom: 28px; }
.stat-card { background: #1E293B; border: 1px solid #2D3748; border-radius: 10px; padding: 16px 20px; }
.stat-card .n { font-size: 30px; font-weight: 600; line-height: 1; margin-bottom: 6px; letter-spacing: -0.5px; }
.stat-card .l { font-size: 12px; color: #64748B; font-weight: 500; text-transform: uppercase; letter-spacing: 0.4px; }

.tabs { display: flex; border-bottom: 1px solid #1E293B; margin-bottom: 20px; }
.tab { padding: 9px 20px; font-size: 13px; font-weight: 500; color: #64748B; text-decoration: none; border-bottom: 2px solid transparent; margin-bottom: -1px; transition: all 0.15s; }
.tab:hover { color: #F1F5F9; }
.tab.active { color: #F1F5F9; border-bottom-color: #3B82F6; }

.lead-row { display: block; padding: 16px 18px; text-decoration: none; color: inherit; border-left: 3px solid #2D3748; border-radius: 0 8px 8px 0; margin-bottom: 4px; transition: background 0.1s; background: #1A2332; }
.lead-row:hover { background: #1E293B; }
.lead-row.hot  { border-left-color: #DC2626; }
.lead-row.warm { border-left-color: #D97706; }
.lead-row.cool { border-left-color: #2D3748; }

.lead-name { font-size: 14px; font-weight: 600; color: #F1F5F9; }
.lead-meta { font-size: 12px; color: #64748B; margin-top: 3px; font-weight: 400; }

.plat-wrap { display: flex; gap: 6px; margin-top: 12px; align-items: flex-end; }
.plat-item { text-align: center; }
.plat-label { font-size: 9px; font-weight: 600; color: #64748B; margin-bottom: 3px; letter-spacing: 0.5px; text-transform: uppercase; }
.plat-score { padding: 5px 8px; border-radius: 5px; font-size: 12px; font-weight: 600; min-width: 38px; text-align: center; border: 1px solid; }
.plat-missing  { background: rgba(220,38,38,0.1);  color: #F87171; border-color: rgba(220,38,38,0.25); }
.plat-ok       { background: rgba(34,197,94,0.1);  color: #4ADE80; border-color: rgba(34,197,94,0.25); }
.plat-warn     { background: rgba(217,119,6,0.1);  color: #FCD34D; border-color: rgba(217,119,6,0.25); }
.plat-bad      { background: rgba(220,38,38,0.1);  color: #F87171; border-color: rgba(220,38,38,0.25); }

.score-col { text-align: right; flex-shrink: 0; min-width: 70px; }
.score-num { font-size: 32px; font-weight: 700; line-height: 1; letter-spacing: -1px; }
.score-num.hot  { color: #DC2626; }
.score-num.warm { color: #D97706; }
.score-num.cool { color: #64748B; }
.score-lbl { font-size: 11px; font-weight: 600; letter-spacing: 0.5px; text-transform: uppercase; margin-top: 3px; }
.score-lbl.hot  { color: #DC2626; }
.score-lbl.warm { color: #D97706; }
.score-lbl.cool { color: #64748B; }

.bar-wrap { height: 2px; background: #2D3748; border-radius: 1px; margin-top: 12px; }
.bar { height: 100%; border-radius: 1px; }

.badge { display: inline-block; font-size: 10px; font-weight: 600; padding: 2px 8px; border-radius: 4px; letter-spacing: 0.3px; }
.badge-high { background: rgba(220,38,38,0.12); color: #F87171; border: 1px solid rgba(220,38,38,0.2); }
.badge-warm { background: rgba(217,119,6,0.12);  color: #FCD34D; border: 1px solid rgba(217,119,6,0.2); }

select { background: #1E293B; border: 1px solid #2D3748; border-radius: 6px; color: #F1F5F9; padding: 7px 12px; font-size: 13px; font-family: inherit; cursor: pointer; }
select:focus { outline: none; border-color: #3B82F6; }

.card { background: #1E293B; border: 1px solid #2D3748; border-radius: 10px; padding: 18px 22px; margin-bottom: 14px; }
.card-title { font-size: 12px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; color: #64748B; margin-bottom: 14px; }

.finding { display: flex; gap: 10px; align-items: flex-start; padding: 9px 0; border-top: 1px solid #1E293B; }
.finding:first-child { border-top: none; padding-top: 0; }
.fdot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; margin-top: 5px; }
.fdot.high   { background: #DC2626; }
.fdot.medium { background: #D97706; }
.fdot.low    { background: #3B82F6; }
.fd { font-size: 13px; color: #CBD5E1; line-height: 1.5; }
.fc { font-size: 12px; color: #64748B; margin-top: 2px; font-style: italic; }

.angle-box { background: rgba(220,38,38,0.06); border: 1px solid rgba(220,38,38,0.2); border-left: 3px solid #DC2626; border-radius: 8px; padding: 14px 16px; margin-bottom: 14px; }
.angle-lbl { font-size: 10px; font-weight: 700; color: #DC2626; letter-spacing: 0.5px; text-transform: uppercase; margin-bottom: 6px; }
.angle-txt { font-size: 13px; color: #CBD5E1; line-height: 1.6; }

.call-header { background: #1E293B; border: 1px solid #2D3748; border-radius: 10px; padding: 32px; margin-bottom: 16px; text-align: center; }
.call-name  { font-size: 26px; font-weight: 700; letter-spacing: -0.5px; margin-bottom: 10px; }
.call-phone { font-size: 20px; color: #3B82F6; font-weight: 500; }
.call-phone a { color: #3B82F6; text-decoration: none; }
.call-phone a:hover { text-decoration: underline; }
.call-addr  { font-size: 13px; color: #64748B; margin-top: 6px; }

.outcome-grid { display: grid; grid-template-columns: repeat(3,1fr); gap: 8px; margin-bottom: 16px; }
.obtn { padding: 11px; border: 1px solid #2D3748; background: #1A2332; color: #94A3B8; border-radius: 7px; cursor: pointer; font-size: 13px; font-weight: 500; font-family: inherit; transition: all 0.15s; }
.obtn:hover { border-color: #64748B; color: #F1F5F9; }
.sel-interested    { border-color: #3B82F6 !important; color: #60A5FA !important; background: rgba(59,130,246,0.1) !important; }
.sel-callback      { border-color: #D97706 !important; color: #FCD34D !important; background: rgba(217,119,6,0.1) !important; }
.sel-not_interested{ border-color: #DC2626 !important; color: #F87171 !important; background: rgba(220,38,38,0.1) !important; }
.sel-no_answer     { border-color: #64748B !important; color: #94A3B8 !important; background: rgba(100,116,139,0.1) !important; }
.sel-voicemail     { border-color: #64748B !important; color: #94A3B8 !important; background: rgba(100,116,139,0.1) !important; }
.sel-converted     { border-color: #16A34A !important; color: #4ADE80 !important; background: rgba(22,163,74,0.1) !important; }

textarea, input[type=text], input[type=date] { background: #111827; border: 1px solid #2D3748; border-radius: 7px; color: #F1F5F9; padding: 9px 12px; font-size: 13px; width: 100%; font-family: inherit; transition: border-color 0.15s; }
textarea { resize: vertical; min-height: 80px; }
textarea:focus, input:focus { outline: none; border-color: #3B82F6; }

.btn { padding: 9px 20px; border-radius: 7px; border: 1px solid; cursor: pointer; font-size: 13px; font-weight: 600; font-family: inherit; text-decoration: none; display: inline-block; transition: all 0.15s; letter-spacing: 0.2px; }
.btn-p { background: #2563EB; border-color: #2563EB; color: #fff; }
.btn-p:hover { background: #1D4ED8; border-color: #1D4ED8; }
.btn-g { background: transparent; border-color: #2D3748; color: #94A3B8; }
.btn-g:hover { border-color: #64748B; color: #F1F5F9; }

.oc-interested    { color: #60A5FA; }
.oc-converted     { color: #4ADE80; }
.oc-callback      { color: #FCD34D; }
.oc-not_interested{ color: #F87171; }
.oc-wrong_number  { color: #F87171; }
.oc-no_answer     { color: #94A3B8; }
.oc-voicemail     { color: #94A3B8; }

.grid2 { display: grid; grid-template-columns: 1fr 320px; gap: 18px; }
.empty { text-align: center; padding: 48px; color: #64748B; font-size: 13px; }
.lbl { font-size: 11px; font-weight: 600; color: #64748B; text-transform: uppercase; letter-spacing: 0.4px; margin-bottom: 8px; }
.divider { border: none; border-top: 1px solid #1E293B; margin: 16px 0; }
.mt4 { margin-top: 4px; } .mt8 { margin-top: 8px; } .mt12 { margin-top: 12px; } .mb12 { margin-bottom: 12px; }
.flex { display: flex; } .gap8 { gap: 8px; } .ac { align-items: center; } .jb { justify-content: space-between; }
.text-muted { color: #64748B; } .text-sm { font-size: 12px; } .fw6 { font-weight: 600; }
"""

# Write the leads template
leads = css + """
</style>
</head>
<body>
<nav class="sidebar">
  <div class="logo">Lead<span>Radar</span></div>
  <a href="/" class="nav-link active">&#9776;&nbsp; Lead Queue</a>
  <a href="/export" class="nav-link">&#8659;&nbsp; Export CSV</a>
  <div class="sidebar-stats">
    <div class="sv" style="color:#DC2626">{{ hot }}</div><div class="sl">Hot leads</div>
    <div class="sv" style="color:#D97706">{{ warm }}</div><div class="sl">Warm leads</div>
    <div class="sv" style="color:#3B82F6">{{ calls }}</div><div class="sl">Calls logged</div>
  </div>
</nav>
<main class="main">
  <div class="page-title">Lead Queue</div>
  <div class="page-sub">Toronto &middot; Social media audit pipeline</div>
  <div class="stat-bar">
    <div class="stat-card"><div class="n">{{ tot }}</div><div class="l">Scored leads</div></div>
    <div class="stat-card"><div class="n" style="color:#DC2626">{{ hot }}</div><div class="l">Hot leads</div></div>
    <div class="stat-card"><div class="n" style="color:#D97706">{{ warm }}</div><div class="l">Warm leads</div></div>
    <div class="stat-card"><div class="n" style="color:#16A34A">{{ conv }}</div><div class="l">Converted</div></div>
  </div>
  <div class="flex ac jb mb12">
    <div class="tabs" style="border:none;margin:0">
      <a href="/?tab=all"    class="tab {% if tab=='all'    %}active{% endif %}">All ({{ tot }})</a>
      <a href="/?tab=hot"    class="tab {% if tab=='hot'    %}active{% endif %}">Hot ({{ hot }})</a>
      <a href="/?tab=warm"   class="tab {% if tab=='warm'   %}active{% endif %}">Warm ({{ warm }})</a>
      <a href="/?tab=called" class="tab {% if tab=='called' %}active{% endif %}">Called ({{ calls }})</a>
    </div>
    <select onchange="window.location='/?tab={{ tab }}&cat='+this.value">
      <option value="">All categories</option>
      {% for c in cats %}<option value="{{ c }}" {% if c==cat %}selected{% endif %}>{{ c }}</option>{% endfor %}
    </select>
  </div>
  {% if rows %}
    {% for r in rows %}
      {% set pri   = r.priority or 'cool' %}
      {% set score = r.composite_score or 0 %}
      {% set pct   = [((score/80)*100)|int, 100]|min %}
      {% set col   = '#DC2626' if pri=='hot' else '#D97706' if pri=='warm' else '#2D3748' %}
      <a href="/business/{{ r.id }}" class="lead-row {{ pri }}">
        <div class="flex jb ac" style="gap:16px">
          <div style="flex:1;min-width:0">
            <div class="lead-name">{{ r.name }}</div>
            <div class="lead-meta">{{ r.category }} &middot; {{ (r.address or '').split(',')[0] }}</div>
            <div class="plat-wrap">
              {% for plat, pscore, pcolor, pfound in r.platform_scores %}
                <div class="plat-item">
                  <div class="plat-label">{{ plat }}</div>
                  <div class="plat-score {% if not pfound %}plat-missing{% elif pscore==0 %}plat-ok{% elif pscore<10 %}plat-warn{% else %}plat-bad{% endif %}">
                    {% if not pfound %}&mdash;{% elif pscore==0 %}&#10003;{% else %}{{ pscore }}{% endif %}
                  </div>
                </div>
              {% endfor %}
              <div style="margin-left:10px;display:flex;gap:5px;align-items:center">
                {% if r.highs %}<span class="badge badge-high">{{ r.highs }} high</span>{% endif %}
                {% if r.last_outcome %}<span class="text-sm text-muted">{{ r.last_outcome.replace('_',' ') }}</span>{% endif %}
              </div>
            </div>
          </div>
          <div class="score-col">
            <div class="score-num {{ pri }}">{{ score|int }}</div>
            <div class="score-lbl {{ pri }}">{{ pri }}</div>
          </div>
        </div>
        <div class="bar-wrap"><div class="bar" style="width:{{ pct }}%;background:{{ col }}"></div></div>
      </a>
    {% endfor %}
  {% else %}
    <div class="empty">No scored leads yet &mdash; run: python3 run_collection.py --limit 50</div>
  {% endif %}
</main>
</body>
</html>
"""

# Write business template
business = css + """
</style>
</head>
<body>
<nav class="sidebar">
  <div class="logo">Lead<span>Radar</span></div>
  <a href="/" class="nav-link">&#9776;&nbsp; Lead Queue</a>
  <a href="/export" class="nav-link">&#8659;&nbsp; Export CSV</a>
  <div class="sidebar-stats">
    <div class="sv" style="color:#DC2626">{{ hot }}</div><div class="sl">Hot leads</div>
    <div class="sv" style="color:#D97706">{{ warm }}</div><div class="sl">Warm leads</div>
    <div class="sv" style="color:#3B82F6">{{ calls }}</div><div class="sl">Calls logged</div>
  </div>
</nav>
<main class="main">
  <div class="flex ac gap8 mb12">
    <a href="/" class="btn btn-g" style="padding:6px 14px">&larr; Back</a>
    <a href="/call/{{ b.id }}" class="btn btn-p">&#128222;&nbsp; Call Mode</a>
  </div>
  {% set pri = score.priority or 'cool' %}
  {% set col = '#DC2626' if pri=='hot' else '#D97706' if pri=='warm' else '#64748B' %}
  {% set lbl = 'Hot Lead' if pri=='hot' else 'Warm Lead' if pri=='warm' else 'Cool Lead' %}
  <div class="card mb12">
    <div class="flex jb ac">
      <div>
        <div style="font-size:20px;font-weight:700;letter-spacing:-0.3px">{{ b.name }}</div>
        <div class="text-sm text-muted mt4">{{ b.address or 'No address' }} &middot; {{ b.category or '' }}</div>
        {% if b.phone %}<div class="mt8"><a href="tel:{{ b.phone }}" style="color:#3B82F6;text-decoration:none;font-weight:500">&#128222;&nbsp;{{ b.phone }}</a></div>{% endif %}
      </div>
      <div style="text-align:right">
        <div style="font-size:11px;font-weight:700;color:{{ col }};text-transform:uppercase;letter-spacing:0.5px;margin-bottom:4px">{{ lbl }}</div>
        <div style="font-size:36px;font-weight:700;color:{{ col }};letter-spacing:-1px;line-height:1">{{ (score.composite_score or 0)|int }}</div>
        <div class="text-sm text-muted">lead score</div>
      </div>
    </div>
  </div>
  {% if top %}
  <div class="angle-box">
    <div class="angle-lbl">&#128222;&nbsp; Lead Angle &mdash; {{ top.platform or '' }}</div>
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
            <div class="card"><div class="card-title">{{ f.angle.replace('_',' ').title() }}</div>
            {% set ns.last_angle = f.angle %}
          {% endif %}
          <div class="finding">
            <div class="fdot {{ f.severity }}"></div>
            <div>
              <div class="fd">{{ f.detail }}</div>
              {% if f.evidence %}<div class="fc">{{ f.evidence }}</div>{% endif %}
              {% if f.revenue_frame %}<div class="fc" style="color:#D97706">{{ f.revenue_frame }}</div>{% endif %}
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
            <div style="padding:10px 0;border-top:1px solid #1E293B">
              <div class="flex jb ac">
                <span class="fw6">{{ p.platform.capitalize() }}</span>
                {% if p.account_exists %}<span class="badge" style="background:rgba(22,163,74,0.1);color:#4ADE80;border:1px solid rgba(22,163,74,0.2)">Found</span>
                {% else %}<span class="badge badge-high">Not found</span>{% endif %}
              </div>
              {% if p.follower_count is not none %}<div class="text-sm text-muted mt4">{{ "{:,}".format(p.follower_count) }} followers{% if p.post_count is not none %} &middot; {{ p.post_count }} posts{% endif %}</div>{% endif %}
              {% if p.bio_text %}<div class="text-sm text-muted" style="margin-top:3px">{{ p.bio_text[:100] }}</div>{% endif %}
              {% if p.url %}<div style="margin-top:3px"><a href="{{ p.url }}" target="_blank" style="color:#3B82F6;font-size:12px;word-break:break-all">{{ p.url[:45] }}...</a></div>{% endif %}
            </div>
          {% endfor %}
        {% else %}<div class="text-sm text-muted">No profiles scraped yet</div>{% endif %}
      </div>
      <div class="card">
        <div class="flex jb ac mb12">
          <div class="card-title" style="margin:0">Call Log</div>
          <a href="/call/{{ b.id }}" class="btn btn-p" style="padding:5px 14px;font-size:12px">+ Log call</a>
        </div>
        {% if calls %}
          {% for c in calls %}
            <div style="padding:9px 0;border-top:1px solid #1E293B">
              <div class="flex jb ac" style="margin-bottom:4px">
                <span class="badge oc-{{ c.outcome }}" style="font-size:11px">{{ c.outcome.replace('_',' ') }}</span>
                <span class="text-sm text-muted">{{ c.called_at[:16].replace('T',' ') }}</span>
              </div>
              {% if c.notes %}<div class="text-sm" style="color:#CBD5E1;line-height:1.5">{{ c.notes }}</div>{% endif %}
            </div>
          {% endfor %}
        {% else %}<div class="text-sm text-muted">No calls yet</div>{% endif %}
      </div>
    </div>
  </div>
</main>
</body>
</html>
"""

# Write call template
call = css + """
</style>
</head>
<body>
<nav class="sidebar">
  <div class="logo">Lead<span>Radar</span></div>
  <a href="/" class="nav-link">&#9776;&nbsp; Lead Queue</a>
  <a href="/export" class="nav-link">&#8659;&nbsp; Export CSV</a>
  <div class="sidebar-stats">
    <div class="sv" style="color:#DC2626">{{ hot }}</div><div class="sl">Hot leads</div>
    <div class="sv" style="color:#D97706">{{ warm }}</div><div class="sl">Warm leads</div>
    <div class="sv" style="color:#3B82F6">{{ calls }}</div><div class="sl">Calls logged</div>
  </div>
</nav>
<main class="main">
  <div class="flex ac gap8 mb12">
    <a href="/business/{{ b.id }}" class="btn btn-g" style="padding:6px 14px">&larr; Back to audit</a>
  </div>
  <div style="max-width:580px;margin:0 auto">
    <div class="call-header">
      <div class="call-name">{{ b.name }}</div>
      <div class="call-phone">
        {% if b.phone %}<a href="tel:{{ b.phone }}">{{ b.phone }}</a>
        {% else %}<span class="text-muted">No phone number on file</span>{% endif %}
      </div>
      <div class="call-addr">{{ b.address or '' }}</div>
      {% if last %}<div class="text-sm text-muted mt8">Last call: <span class="oc-{{ last.outcome }}">{{ last.outcome.replace('_',' ') }}</span></div>{% endif %}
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
        <div class="lbl mt12" style="margin-bottom:6px">Notes</div>
        <textarea name="notes" placeholder="What did they say? Objections? Next steps?" style="margin-bottom:12px"></textarea>
        <div class="lbl" style="margin-bottom:6px">Follow-up date (optional)</div>
        <input type="date" name="follow_up" style="margin-bottom:18px">
        <button type="submit" class="btn btn-p" style="width:100%;text-align:center;padding:12px">Save &amp; back to audit</button>
      </form>
    </div>
  </div>
</main>
</body>
</html>
"""

# Add doctype and head to each
def wrap(body, title):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lead Radar — {title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<style>
{body}"""

open("templates/leads.html",    "w").write(wrap(leads,    "Leads"))
open("templates/business.html", "w").write(wrap(business, "Business"))
open("templates/call.html",     "w").write(wrap(call,     "Call"))
print("All 3 templates written with corporate design")
