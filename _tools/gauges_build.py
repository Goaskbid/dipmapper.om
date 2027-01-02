"""25.1.3: live river levels for the German federal waterways (PEGELONLINE, WSV – free, no registration; data licence
DL-DE Zero 2.0). The daily job stores a snapshot in water/gauges/de.json; the river pages list the gauges along the river
with the level, trend and the official low/mean/high band, and the browser refreshes the values live when it can.
A failed download keeps the last snapshot (with its time) – a stale value is shown as stale, never as current."""
import json, os, sys, time, html, re, urllib.request
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT = os.path.join(R, 'water', 'gauges'); F = os.path.join(OUT, 'de.json')
API = 'https://www.pegelonline.wsv.de/webservices/rest-api/v2/stations.json?includeTimeseries=true&includeCurrentMeasurement=true'
RIV = {'rhine': ('RHEIN', 'Rhine'), 'elbe': ('ELBE', 'Elbe'), 'danube': ('DONAU', 'Danube')}
STATE = {'low': 'below mean low water', 'normal': 'normal range', 'high': 'above mean high water', 'unknown': 'no band published', 'out-dated': 'reading out of date', 'commented': 'reading flagged by the agency'}
def fetch():
    req = urllib.request.Request(API, headers={'User-Agent': 'DipMapper/25.1 (+https://dipmapper.com; info@dipmapper.com)'})
    with urllib.request.urlopen(req, timeout=60) as r: j = json.load(r)
    out = []
    for s in j:
        w = next((t for t in s.get('timeseries', []) if t.get('shortname') == 'W'), None)
        if not w or s.get('latitude') is None: continue
        c = w.get('currentMeasurement') or {}
        out.append([s.get('longname') or s.get('shortname'), (s.get('water') or {}).get('shortname', ''), s.get('km'), round(s['latitude'], 5), round(s['longitude'], 5),
                    c.get('value'), c.get('timestamp'), c.get('trend'), c.get('stateMnwMhw'), s.get('uuid'), w.get('unit', 'cm')])
    return out
def pages(G, built):
    E = lambda x: html.escape(str(x if x is not None else ''), quote=True); n = 0
    for slug, (code, name) in RIV.items():
        f = os.path.join(R, 'rivers', slug + '.html')
        if not os.path.exists(f): continue
        rows = sorted([g for g in G if g[1] == code and g[5] is not None], key=lambda g: g[2] or 0)
        h = open(f, encoding='utf8').read(); o = h
        h = re.sub(r'<!--dmGauge-->.*?<!--/dmGauge-->', '', h, flags=re.S)
        if rows:
            tr = ''.join('<tr data-u="%s"><td>%s</td><td>%s</td><td class="gv">%s %s</td><td class="gt">%s</td><td class="gs">%s</td></tr>' % (
                E(g[9]), E(g[0].title()), '' if g[2] is None else 'km %s' % round(g[2], 1), E(g[5]), E(g[10]),
                {1: 'rising', -1: 'falling', 0: 'steady'}.get(g[7], '–'), E(STATE.get(g[8], g[8] or '–'))) for g in rows)
            blk = ('<!--dmGauge--><section class="tbox dmGauge" id="levels" data-dm-section="Conditions"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-wave"/></svg> Water levels along the %s in Germany</h2>'
                   '<p>%d gauges of the German Federal Waterways and Shipping Administration, from upstream to downstream. Reading as of <time class="gT" datetime="%s">%s</time>; the page refreshes the values when it can reach the agency.</p>'
                   '<div class="tblW"><table class="dmGT"><thead><tr><th>Gauge</th><th>River km</th><th>Level</th><th>Trend</th><th>Compared with the usual range</th></tr></thead><tbody>%s</tbody></table></div>'
                   '<p class="note">Source: <a href="https://www.pegelonline.wsv.de/gast/start" target="_blank" rel="noopener">PEGELONLINE, WSV</a> (Data licence Germany – Zero 2.0). A gauge level is not a swimming clearance: currents, shipping and local bans decide – check the local rules before you go in.</p>'
                   '<script>(function(){var b=document.querySelector(".dmGauge");if(!b||!window.fetch)return;fetch("https://www.pegelonline.wsv.de/webservices/rest-api/v2/stations.json?waters=%s&includeTimeseries=true&includeCurrentMeasurement=true").then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){var t=null;j.forEach(function(s){var tr=b.querySelector(\'tr[data-u="\'+s.uuid+\'"]\');var w=(s.timeseries||[]).filter(function(x){return x.shortname==="W"})[0];if(!tr||!w||!w.currentMeasurement)return;var c=w.currentMeasurement;tr.querySelector(".gv").textContent=c.value+" "+(w.unit||"cm");tr.querySelector(".gt").textContent=c.trend===1?"rising":c.trend===-1?"falling":c.trend===0?"steady":"–";if(!t||c.timestamp>t)t=c.timestamp});if(t){var e=b.querySelector(".gT");e.setAttribute("datetime",t);e.textContent=new Date(t).toLocaleString("en-GB",{day:"numeric",month:"short",hour:"2-digit",minute:"2-digit"})+" (live)"}}).catch(function(){})})()</script></section><!--/dmGauge-->') % (
                name, len(rows), E(built), E(built[:16].replace('T', ' ')) + ' UTC', code, tr)
            m = re.search(r'<!--dmOnto-->', h)
            h = (h[:m.start()] + blk + h[m.start():]) if m else h.replace('</main>', blk + '</main>', 1)
        if h != o: open(f, 'w', encoding='utf8').write(h); n += 1
    return n
def run():
    os.makedirs(OUT, exist_ok=True)
    try:
        G = fetch(); built = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
        if len(G) > 100: json.dump({'src': 'PEGELONLINE, WSV (DL-DE Zero 2.0)', 'built': built, 'g': G}, open(F, 'w'), ensure_ascii=False, separators=(',', ':'))
    except Exception as e: print('gauges: download failed, keeping the last snapshot:', str(e)[:100])
    if not os.path.exists(F): print('gauges: no snapshot yet'); return 0
    d = json.load(open(F)); n = pages(d['g'], d['built']); print('gauges: %d gauges, %d river pages' % (len(d['g']), n)); return n
if __name__ == '__main__': run()
