"""DipMapper 24.9.43 – nearest public-transport stop for every place and venue (OpenStreetMap via Overpass, ODbL).
Catch-up: a limited number of places per night, nearest first by priority (places, then venues); results kept a year.
Writes water/kg/transit.json  {"la,lo": [name, kind, metres]}  (kind: train, subway, tram, ferry, bus). Usage: python3 _tools/transit_bake.py [repo] [n]"""
import glob, json, math, os, re, sys, time, urllib.parse, urllib.request
R = sys.argv[1] if len(sys.argv) > 1 else '.'
HOSTS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter']
UA = 'DipMapperTransit/1.0 (+https://dipmapper.com; info@dipmapper.com)'
def km(a, b, c, d):
    p = math.pi / 180; x = math.sin((c - a) * p / 2); y = math.sin((d - b) * p / 2)
    return 12742 * math.asin(math.sqrt(x * x + math.cos(a * p) * math.cos(c * p) * y * y))
def kind(t):
    if t.get('railway') in ('station', 'halt') or t.get('train') == 'yes': return 'train'
    if t.get('station') == 'subway' or t.get('subway') == 'yes' or t.get('railway') == 'subway_entrance': return 'subway'
    if t.get('railway') == 'tram_stop' or t.get('tram') == 'yes': return 'tram'
    if t.get('amenity') == 'ferry_terminal' or t.get('ferry') == 'yes': return 'ferry'
    return 'bus'
def best(elements, la, lo):
    b = None
    for e in elements:
        t = e.get('tags') or {}; nm = t.get('name:en') or t.get('name')
        if not nm: continue
        x, y = e.get('lat') or (e.get('center') or {}).get('lat'), e.get('lon') or (e.get('center') or {}).get('lon')
        if x is None: continue
        d = km(la, lo, x, y) * 1000; k = kind(t)
        score = d * {'train': 0.6, 'subway': 0.7, 'ferry': 0.7, 'tram': 0.85, 'bus': 1.0}[k]   # a station a little further beats a bus stop next door
        if b is None or score < b[3]: b = [nm[:60], k, int(round(d)), score]
    return b[:3] if b else []
def query(pts):
    parts = ''.join('node(around:900,%.5f,%.5f)[public_transport~"platform|stop_position|station"];node(around:900,%.5f,%.5f)[highway=bus_stop];node(around:1500,%.5f,%.5f)[railway~"station|halt|tram_stop"];node(around:1500,%.5f,%.5f)[amenity=ferry_terminal];' % (la, lo, la, lo, la, lo, la, lo) for la, lo in pts)
    return '[out:json][timeout:60];(%s);out tags center;' % parts
def targets():
    pts = []
    try:
        for p in json.load(open(os.path.join(R, 'home-index.json'), encoding='utf8'))['p']:
            if p.get('la') is not None: pts.append((p['la'], p['lo']))
    except Exception: pass
    for f in glob.glob(os.path.join(R, 'pick-*.html')) + glob.glob(os.path.join(R, 'pick', '*.html')):
        m = re.search(r'<dl class="dmFacts"[^>]*data-la="([-\d.]+)" data-lo="([-\d.]+)"', open(f, encoding='utf8').read())
        if m: pts.append((float(m.group(1)), float(m.group(2))))
    for f in glob.glob(os.path.join(R, 'water/osm/*.json')):
        try: d = json.load(open(f, encoding='utf8'))
        except Exception: continue
        for g in ('fish', 'food', 'bars'):
            for v in d.get(g, []):
                la = v.get('lat') or (v.get('center') or {}).get('lat'); lo = v.get('lon') or (v.get('center') or {}).get('lon')
                if la is not None: pts.append((la, lo))
    seen, out = set(), []
    for la, lo in pts:
        k = '%.3f,%.3f' % (la, lo)
        if k not in seen: seen.add(k); out.append((round(la, 3), round(lo, 3)))
    return out
def run(n=240, minutes=12):
    p = os.path.join(R, 'water', 'kg', 'transit.json')
    try: cache = json.load(open(p, encoding='utf8'))
    except Exception: cache = {}
    meta = cache.pop('_at', {})
    todo = [t for t in targets() if '%.3f,%.3f' % t not in cache or time.time() - meta.get('%.3f,%.3f' % t, 0) > 365 * 86400][:n]
    t0 = time.time(); done = fails = 0
    for i in range(0, len(todo), 8):
        if time.time() - t0 > minutes * 60 or fails > 6: break
        batch = todo[i:i + 8]; j = None
        for h in HOSTS:
            try:
                req = urllib.request.Request(h, data=urllib.parse.urlencode({'data': query(batch)}).encode(), headers={'User-Agent': UA})
                j = json.load(urllib.request.urlopen(req, timeout=90)); break
            except Exception as e: print('transit:', h.split('/')[2], str(e)[:60]); time.sleep(5)
        if j is None: fails += 1; continue
        els = j.get('elements', [])
        for la, lo in batch:
            near = [e for e in els if km(la, lo, e.get('lat') or (e.get('center') or {}).get('lat') or 0, e.get('lon') or (e.get('center') or {}).get('lon') or 0) < 1.6]
            k = '%.3f,%.3f' % (la, lo); cache[k] = best(near, la, lo); meta[k] = int(time.time()); done += 1
        time.sleep(3)
    cache['_at'] = meta
    json.dump(cache, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('transit: %d places checked tonight, %d of %d still to do' % (done, max(0, len(todo) - done), len(todo)))
    return done
if __name__ == '__main__': run(int(sys.argv[2]) if len(sys.argv) > 2 else 240)
