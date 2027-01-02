"""25.1.3: "monthly wind statistics" – the average wind at 10 m for every month, from NASA POWER's long-term climatology
(MERRA-2 based, public NASA data). Fetched once per place by the daily job and cached in water/wind/clim.json (a
climatology does not change); shown as a 12-month strip on the town guides and the kite, windsurf, sail and surf spots."""
import json, os, re, sys, time, glob, html, urllib.request
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
C = os.path.join(R, 'water', 'wind', 'clim.json')
API = 'https://power.larc.nasa.gov/api/temporal/climatology/point?parameters=WS10M&community=RE&longitude=%.3f&latitude=%.3f&format=JSON'
MO = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split(); MN = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
def places():
    out = []
    for t in json.load(open(os.path.join(R, 'plan-index.json')))['towns']:
        if os.path.exists(os.path.join(R, t['id'] + '.html')): out.append((t['id'] + '.html', t['la'], t['lo'], t['n']))
    for f in sorted(glob.glob(os.path.join(R, 'spot', '*.html'))):
        h = open(f, encoding='utf8').read(4000 if False else None)
        m = re.search(r'data-la="([-\d.]+)" data-lo="([-\d.]+)"', h); n = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
        if m: out.append((os.path.relpath(f, R), float(m.group(1)), float(m.group(2)), html.unescape(re.sub(r'<[^>]+>', '', n.group(1))).strip() if n else ''))
    return out
def fetch(cache, P, budget=int(os.environ.get("DM_BUDGET", 600))):
    t0 = time.time(); n = 0
    for f, la, lo, nm in P:
        k = '%.2f,%.2f' % (la, lo)
        if k in cache or time.time() - t0 > budget: continue
        try:
            with urllib.request.urlopen(urllib.request.Request(API % (lo, la), headers={'User-Agent': 'DipMapper/25.1 (+https://dipmapper.com)'}), timeout=60) as r: j = json.load(r)
            v = j['properties']['parameter']['WS10M']; cache[k] = [round(v[m], 2) for m in MO]; n += 1
        except Exception as e: print('wind: %s skipped: %s' % (k, str(e)[:80])); time.sleep(5)
        time.sleep(1.2)
    return n
def pages(cache, P):
    n = 0
    for f, la, lo, nm in P:
        v = cache.get('%.2f,%.2f' % (la, lo)); p = os.path.join(R, f)
        if not v or any(x is None or x < 0 for x in v): continue
        h = open(p, encoding='utf8').read(); o = h
        h = re.sub(r'<!--dmWind-->.*?<!--/dmWind-->', '', h, flags=re.S)
        top = max(v); lo_ = min(v); mx = MN[v.index(top)]; mn = MN[v.index(lo_)]
        bars = ''.join('<li style="--h:%dpx"><b>%s</b><i title="%s: %.1f m/s, %d knots, %d km/h"></i><small>%d</small></li>' % (max(8, round(x / max(top, 0.1) * 84)), MN[i][0], MN[i], x, round(x * 1.944), round(x * 3.6), round(x * 1.944)) for i, x in enumerate(v))
        blk = ('<!--dmWind--><section class="tbox dmWindC" id="wind-year" data-dm-section="Conditions"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-wind"/></svg> Wind through the year</h2>'
               '<p>Average wind at 10 m%s: strongest in %s (about %d knots), lightest in %s (about %d knots). Sea breezes, gusts and funnelling between headlands can be much stronger on the day – check the forecast before you rig.</p>'
               '<ol class="dmWB" aria-label="Average wind speed per month in knots">%s</ol><p class="note">Knots per month, long-term average. Source: <a href="https://power.larc.nasa.gov/" target="_blank" rel="noopener">NASA POWER</a> climatology (Langley Research Center), roughly a 50 km grid.</p></section><!--/dmWind-->') % (
               (' near ' + html.escape(nm)) if nm else '', mx, round(top * 1.944), mn, round(lo_ * 1.944), bars)
        m = re.search(r'<!--dmOnto-->', h) or re.search(r'<section[^>]*id="safety"', h)
        h = (h[:m.start()] + blk + h[m.start():]) if m else h.replace('</main>', blk + '</main>', 1)
        if h != o: open(p, 'w', encoding='utf8').write(h); n += 1
    return n
def run():
    os.makedirs(os.path.dirname(C), exist_ok=True)
    cache = json.load(open(C)) if os.path.exists(C) else {}
    P = places(); got = fetch(cache, P)
    json.dump(cache, open(C, 'w'), separators=(',', ':'))
    n = pages(cache, P); print('wind climatology: %d places cached (+%d), %d pages' % (len(cache), got, n)); return n
if __name__ == '__main__': run()
