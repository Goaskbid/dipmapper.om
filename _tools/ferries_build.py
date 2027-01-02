"""25.1.3: "ferry routes" – passenger and car ferry lines mapped in OpenStreetMap (route=ferry, ODbL), harvested weekly in
30° blocks (resumable within a daily time budget), stored as water/ferries/t_<lat>_<lon>.json with both ends, operator and
duration where mapped; the town guides list the lines that leave within 4 km, with a link to the operator when mapped."""
import json, os, re, sys, time, math, glob, html, urllib.request, urllib.parse
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT = os.path.join(R, 'water', 'ferries'); STATE = os.path.join(OUT, 'state.json'); PART = os.path.join(OUT, 'partial.json')
EP = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']
Q = '[out:json][timeout:170];way["route"="ferry"]["name"]({b});out tags geom;'
def ask(b):
    d = urllib.parse.urlencode({'data': Q.format(b=b)}).encode(); last = None
    for u in EP:
        try:
            with urllib.request.urlopen(urllib.request.Request(u, d, {'User-Agent': 'DipMapper/25.1 (+https://dipmapper.com; info@dipmapper.com)'}), timeout=190) as r: return json.load(r)
        except Exception as e: last = e; time.sleep(20)
    raise last
def harvest(st, budget=int(os.environ.get("DM_BUDGET", 600))):
    os.makedirs(OUT, exist_ok=True)
    if not st.get('todo'):
        st['todo'] = ['%d,%d' % (la, lo) for la in range(-60, 90, 30) for lo in range(-180, 180, 30)]; json.dump({}, open(PART, 'w'))
    L = json.load(open(PART)) if os.path.exists(PART) else {}; t0 = time.time()
    while st['todo'] and time.time() - t0 < budget:
        la, lo = map(int, st['todo'][0].split(','))
        try: j = ask('%d,%d,%d,%d' % (la, lo, min(la + 30, 85), lo + 30))
        except Exception as e: print('ferries: block failed, retried next run:', str(e)[:80]); break
        for e in j.get('elements', []):
            g = e.get('geometry') or []; t = e.get('tags', {})
            if len(g) < 2: continue
            a, b = g[0], g[-1]
            if math.hypot(a['lat'] - b['lat'], a['lon'] - b['lon']) < 0.01: continue
            L[str(e['id'])] = [t.get('name:en') or t['name'], t.get('operator', ''), round(a['lat'], 4), round(a['lon'], 4), round(b['lat'], 4), round(b['lon'], 4),
                              t.get('duration', ''), (t.get('website') or t.get('url') or '')[:300], 'car' if t.get('motor_vehicle') == 'yes' or t.get('motorcar') == 'yes' else '']
        st['todo'].pop(0); json.dump(L, open(PART, 'w'), separators=(',', ':')); time.sleep(8)
    json.dump(st, open(STATE, 'w'))
    if st['todo']: print('ferries: %d blocks left for the next run' % len(st['todo'])); return None
    os.remove(PART); return list(L.values())
def dur(v):
    m = re.match(r'^(\d{1,2}):(\d{2})', v or '')
    if not m: return ''
    h, mi = int(m.group(1)), int(m.group(2))
    return 'crossing about ' + (('%d h' % h if h else '') + (' %d min' % mi if mi else '')).strip()
def km(a, b, c, d): r = math.pi / 180; x = math.sin((c - a) * r / 2) ** 2 + math.cos(a * r) * math.cos(c * r) * math.sin((d - b) * r / 2) ** 2; return 12742 * math.asin(math.sqrt(x))
def tiles(L):
    for f in glob.glob(os.path.join(OUT, 't_*.json')): os.remove(f)
    T = {}
    for x in L:
        for la, lo in ((x[2], x[3]), (x[4], x[5])):
            k = 't_%d_%d' % (math.floor(la / 10) * 10, math.floor(lo / 10) * 10)
            if x not in T.setdefault(k, []): T[k].append(x)
    for k, v in T.items(): json.dump({'src': 'OpenStreetMap contributors (ODbL)', 'f': v}, open(os.path.join(OUT, k + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
def pages():
    T = {os.path.basename(f)[:-5]: json.load(open(f))['f'] for f in glob.glob(os.path.join(OUT, 't_*.json'))}
    towns = json.load(open(os.path.join(R, 'plan-index.json')))['towns']; n = 0; E = lambda s: html.escape(str(s), quote=True)
    for t in towns:
        f = os.path.join(R, t['id'] + '.html')
        if not os.path.exists(f): continue
        near = {}
        for x in T.get('t_%d_%d' % (math.floor(t['la'] / 10) * 10, math.floor(t['lo'] / 10) * 10), []):
            for i, (la, lo) in enumerate(((x[2], x[3]), (x[4], x[5]))):
                d = km(t['la'], t['lo'], la, lo)
                if d <= 4: near[x[0] + x[1]] = (d, x, i)
        h = open(f, encoding='utf8').read(); o = h
        h = re.sub(r'<!--dmFerry-->.*?<!--/dmFerry-->', '', h, flags=re.S)
        if near:
            li = []
            for d, x, i in sorted(near.values(), key=lambda v: v[0])[:8]:
                other = (x[4], x[5]) if i == 0 else (x[2], x[3]); dist = km(x[2], x[3], x[4], x[5])
                nm = ('<a href="%s" target="_blank" rel="noopener nofollow">%s</a>' % (E(x[7]), E(x[0]))) if x[7].startswith('http') else E(x[0])
                bits = [b for b in (E(x[1]) if x[1] else '', 'about %d km across' % round(dist) if dist >= 1 else '', dur(x[6]), 'takes cars' if x[8] else '') if b]
                li.append('<li><span class="dmCamI"><svg aria-hidden="true"><use href="/icons.svg#i-ferry"/></svg></span><span><b>%s</b><small>%s</small></span></li>' % (nm, ' · '.join(bits) or 'ferry line'))
            blk = ('<!--dmFerry--><section class="tbox dmFerryS" id="ferries" data-dm-section="Getting there"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-ferry"/></svg> Ferry lines from %s</h2><ul class="dmCams">%s</ul>'
                   '<p class="note">Ferry lines mapped in OpenStreetMap (© OpenStreetMap contributors, ODbL), checked weekly. Timetables and fares come from the operator – check them before you travel; many lines run only in season.</p></section><!--/dmFerry-->') % (E(t['n']), ''.join(li))
            m = re.search(r'<!--dmCams-->', h) or re.search(r'<section class="tbox w dmDip"', h) or re.search(r'<section[^>]*id="safety"', h)
            h = (h[:m.start()] + blk + h[m.start():]) if m else h.replace('</main>', blk + '</main>', 1)
        if h != o: open(f, 'w', encoding='utf8').write(h); n += 1
    return n
def run(force=False):
    os.makedirs(OUT, exist_ok=True); st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    if force or st.get('todo') or time.time() - st.get('t', 0) > 6.5 * 86400:
        L = harvest(st)
        if L is not None and (len(L) > 300 or not st.get('n')):
            tiles(L); json.dump({'t': time.time(), 'n': len(L), 'todo': []}, open(STATE, 'w'))
    n = pages(); print('ferries: town guides updated: %d' % n); return n
if __name__ == '__main__': run('--force' in sys.argv)
