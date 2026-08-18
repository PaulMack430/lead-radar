content = open("templates/leads.html").read()

NEW_ROW = """{% if rows %}
{% for r in rows %}
{% set pri = r.priority or 'cool' %}
{% set score = r.composite_score or 0 %}
{% set pct = [((score/80)*100)|int, 100]|min %}
{% set col = '#FF4757' if pri=='hot' else '#F5A623' if pri=='warm' else '#1A2640' %}
<a href="/business/{{ r.id }}" class="lead-row {{ pri }}" style="display:block;padding:14px 16px;text-decoration:none;color:inherit;border-left:3px solid {{ col }};border-radius:0 6px 6px 0;margin-bottom:3px;">
  <div style="display:flex;align-items:flex-start;justify-content:space-between;gap:12px">
    <div style="flex:1;min-width:0">
      <div style="font-size:14px;font-weight:500;color:#E8EDF5">{{ r.name }}</div>
      <div style="font-size:12px;color:#7A8BA0;margin-top:2px">{{ r.category }} · {{ (r.address or '').split(',')[0] }}</div>
      <div style="display:flex;gap:6px;margin-top:10px;flex-wrap:wrap">
        {% for plat, pscore, pcolor, pfound in r.platform_scores %}
        <div style="text-align:center;min-width:44px">
          <div style="font-size:10px;color:#7A8BA0;margin-bottom:3px">{{ plat|upper }}</div>
          <div style="padding:4px 6px;border-radius:4px;font-size:12px;font-weight:500;background:{{ 'rgba(255,71,87,0.12)' if not pfound else 'rgba(0,201,167,0.08)' }};color:{{ '#FF4757' if not pfound else '#00C9A7' if pscore==0 else '#F5A623' if pscore<10 else '#FF4757' }};border:1px solid {{ 'rgba(255,71,87,0.3)' if not pfound else 'rgba(0,201,167,0.2)' if pscore==0 else 'rgba(245,166,35,0.3)' if pscore<10 else 'rgba(255,71,87,0.3)' }}">
            {% if not pfound %}—{% else %}{% if pscore == 0 %}✓{% else %}{{ pscore }}{% endif %}{% endif %}
          </div>
        </div>
        {% endfor %}
      </div>
    </div>
    <div style="text-align:right;flex-shrink:0">
      <div style="font-size:28px;font-weight:600;line-height:1;color:{{ col }}">{{ score|int }}</div>
      <div style="font-size:11px;color:#7A8BA0;margin-top:2px">{{ pri }}</div>
      {% if r.highs %}<div style="margin-top:6px"><span class="badge bh">{{ r.highs }} high</span></div>{% endif %}
      {% if r.last_outcome %}<div style="margin-top:4px"><span class="badge oc-{{ r.last_outcome }}" style="font-size:10px">{{ r.last_outcome.replace('_',' ') }}</span></div>{% endif %}
    </div>
  </div>
  <div style="height:2px;background:#1A2640;border-radius:1px;margin-top:10px">
    <div style="height:100%;width:{{ pct }}%;background:{{ col }};border-radius:1px"></div>
  </div>
</a>
{% endfor %}
{% else %}
<div class="empty">No scored leads yet — run: python3 run_collection.py --limit 50</div>
{% endif %}"""

# Replace the rows block
import re
old = re.search(r'{% if rows %}.*?{% endif %}', content, re.DOTALL)
if old:
    content = content[:old.start()] + NEW_ROW + content[old.end():]
    open("templates/leads.html","w").write(content)
    print("leads.html updated")
else:
    print("Could not find rows block")
