"""DipMapper world layer (24.9.53): everything around the water – and the places to eat and drink everywhere.

Runs inside the nightly preload, once per Geofabrik extract. It reads the extract against _tools/world-ontology.json,
keeps what passes the audit, links each place to the nearest mapped water place (beach, bathing place, marina, pier,
ferry) and to the nearest town, and merges the result into water/world/<lat>/<lat>_<lon>.json (1-degree tiles).
Within a tile the richest places come first: by the water, then named with hours, website or Wikidata.
GitHub guard: at most 300 places per tile, 120 once the folder passes 60 MB, so the layer can never outgrow the
repository or Pages limits. When zoomed in, the site adds every remaining mapped place in view live from OpenStreetMap.
Data © OpenStreetMap contributors, ODbL."""
import json, math, os, re, subprocess, tempfile, shutil, time
HERE = os.path.dirname(os.path.abspath(__file__))
ONTO = json.load(open(os.path.join(HERE, 'world-ontology.json'), encoding='utf8'))
OUT = 'water/world'; INDEX = os.path.join(OUT, 'index.json')
CAP, CAP_FULL, BUDGET_MB = 300, 120, 60
CL = [(c[0], c[1], {k: re.compile(v) for k, v in c[4].items()}, c[5]) for c in ONTO['classes']]
WATER_CL = {c[0] for c in ONTO['classes'] if c[1] == 'water'}   # 24.9.58: places to get on the water rank first in every tile
KEYS = sorted({k for c in ONTO['classes'] for k in c[4] if k not in ('name', 'cuisine')})
WATERY = {'beach', 'beach_resort', 'bathing_place', 'swimming_area', 'marina', 'slipway', 'ferry_terminal', 'pier', 'boat_rental', 'dive_centre', 'hot_spring'}
WK = {'beach': 'beach', 'beach_resort': 'beach', 'bathing_place': 'bathing place', 'swimming_area': 'bathing place', 'marina': 'marina', 'slipway': 'slipway',
      'ferry_terminal': 'ferry pier', 'pier': 'pier', 'boat_rental': 'boat hire', 'dive_centre': 'dive centre', 'hot_spring': 'hot spring'}

def expressions():
    ex = set()
    for c in ONTO['classes']:
        for k, v in c[4].items():
            if k in ('name', 'cuisine'): continue
            for alt in re.sub(r'[\^\$()]', '', v).split('|'): ex.add('nwr/%s=%s' % (k, alt))
    ex.update('n/place=%s' % p for p in ('city', 'town', 'village'))
    return sorted(ex)
BATH_RX = re.compile(r'(^|\W)(strandbad|seebad|freibad|flussbad|naturbad|badi|badeanlage|badeplatz|bad\s|lido|piscina|schwimmbad|hallenbad)', re.I)
def is_bathing(t):
    """24.9.63: lidos, bathing places and pools belong to the swim layer with their full card – never drawn a second time
    as a dive club, water park or beach bar because of a secondary tag."""
    return (t.get('leisure') in ('bathing_place', 'swimming_area', 'beach_resort', 'swimming_pool') or t.get('amenity') == 'public_bath'
            or 'swimming' in t.get('sport', '') or bool(BATH_RX.search(t.get('name', ''))))
def classify(t):
    if is_bathing(t): return None, None
    for cid, grp, rules, near in CL:
        if all(k in t and r.search(t[k]) for k, r in rules.items()): return cid, near
    return None, None
def dist(a, b, c, d):
    x = math.radians(d - b) * math.cos(math.radians((a + c) / 2)); y = math.radians(c - a); return 6371000 * math.hypot(x, y)
class Grid:
    def __init__(s, cell): s.c = cell; s.g = {}
    def add(s, la, lo, v): s.g.setdefault((int(la // s.c), int(lo // s.c)), []).append((la, lo, v))
    def near(s, la, lo, r):
        i, j = int(la // s.c), int(lo // s.c); best = None
        for a in (i - 1, i, i + 1):
            for b in (j - 1, j, j + 1):
                for p in s.g.get((a, b), ()):
                    d = dist(la, lo, p[0], p[1])
                    if d <= r and (best is None or d < best[0]): best = (d, p[2])
        return best
def anchors(T):
    g = Grid(0.01)
    for es in T.values():
        for e in es:
            t = e[4]; k = next((t.get(x) for x in ('natural', 'leisure', 'amenity', 'man_made') if t.get(x) in WATERY), None)
            if k: g.add(e[2], e[3], (t.get('name:en') or t.get('name') or '', WK.get(k, k)))
    return g
def row(cid, t, la, lo, nr, town, oid):
    """[class, name, lat, lon, metres to water, water place, town, hours, website, flags, osm id, cuisine, wikidata] (+ source extract)"""
    fl = ''.join(f for f, ok in (('o', t.get('outdoor_seating') == 'yes'), ('w', t.get('wheelchair') == 'yes'), ('d', bool(t.get('wikidata'))), ('v', 'vegan' in t.get('diet:vegan', '') or t.get('diet:vegan') in ('yes', 'only'))) if ok)
    web = t.get('website') or t.get('contact:website') or ''
    if not re.match(r'^https?://[^\s/]+\.[^\s]{2,}$', web) or len(web) > 160: web = ''
    oh = t.get('opening_hours', '')[:90]
    return [cid, (t.get('name:en') or t.get('name') or '')[:80], round(la, 5), round(lo, 5), int(nr[0]) if nr else -1, (nr[1][0] + '|' + nr[1][1])[:70] if nr else '',
            town or '', oh, web, fl, oid, t.get('cuisine', '').replace('_', ' ').split(';')[0][:24], (t.get('wikidata', '').split(';')[0].strip() if re.match(r'^Q\d+$', t.get('wikidata', '').split(';')[0].strip()) else '')]
def score(r):
    return (4 if 0 <= r[4] <= 300 else 2 if 0 <= r[4] <= 1000 else 0) + (2 if r[1] else 0) + (1 if r[7] else 0) + (1 if r[8] else 0) + (2 if 'd' in r[9] else 0) + (1 if r[0] in ('fish', 'beachbar', 'lighthouse', 'waterfall', 'island', 'aquarium') else 0) + (3 if r[0] in WATER_CL else 0)
def tkey(la, lo): return '%d_%d' % (math.floor(la), math.floor(lo))
def tpath(k): return os.path.join(OUT, k.split('_')[0], k + '.json')

def extract(pbf, T):
    """{tile: [rows]} for one extract. T = the water places the preload just found in the same extract (the anchors)."""
    tmp = tempfile.mkdtemp(prefix='dmworld')
    try:
        flt = os.path.join(tmp, 'w.osm.pbf'); gj = os.path.join(tmp, 'w.geojsonseq')
        subprocess.run(['osmium', 'tags-filter', pbf] + expressions() + ['-o', flt, '-O', '--no-progress'], check=True)
        subprocess.run(['osmium', 'export', flt, '-f', 'geojsonseq', '--add-unique-id=type_id', '-o', gj, '-O', '--no-progress', '--geometry-types=point,linestring,polygon'], check=True, stderr=subprocess.DEVNULL)
        A = anchors(T); towns = Grid(0.15); cand = []
        for line in open(gj, encoding='utf8'):
            line = line.strip().lstrip('\x1e')
            if not line: continue
            try: f = json.loads(line)
            except ValueError: continue
            t = {k: str(v) for k, v in (f.get('properties') or {}).items()}
            g = f.get('geometry') or {}; c = g.get('coordinates')
            if not c: continue
            if g['type'] == 'Point': la, lo = c[1], c[0]
            else:
                pts = []
                def walk(x):
                    if isinstance(x[0], (int, float)): pts.append(x)
                    else:
                        for y in x: walk(y)
                walk(c); la, lo = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2, (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
            if t.get('place') in ('city', 'town', 'village') and t.get('name'):
                towns.add(la, lo, t.get('name:en') or t['name']); continue
            if any(re.match(r'^(disused|abandoned|demolished|was|removed|closed):', k) for k in t) or t.get('access') in ('private', 'no'): continue
            if str(t.get('opening_hours', '')).lower() in ('closed', 'off'): continue
            cid, need = classify(t)
            if not cid or not (t.get('name') or cid in ('toilets', 'shower', 'water', 'viewpoint', 'picnic', 'fishing', 'birdhide', 'lighthouse', 'slipway', 'putin')): continue
            cand.append((cid, need, t, la, lo, f.get('id', '')))
        out = {}
        for cid, need, t, la, lo, oid in cand:
            nr = A.near(la, lo, max(need or 0, 1000))
            if need and (not nr or nr[0] > need): continue
            tw = towns.near(la, lo, 15000)
            out.setdefault(tkey(la, lo), []).append(row(cid, t, la, lo, nr, tw[1] if tw else '', oid))
        return out
    finally: shutil.rmtree(tmp, ignore_errors=True)

def folder_mb():
    return sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(OUT) for f in fs) / 1e6 if os.path.isdir(OUT) else 0
def merge(W, src):
    """Replace this extract's earlier rows in every tile it touches; rows of neighbouring extracts stay."""
    ix = load_index(); prev = ix.get('src', {}).get(src, [])
    cap = CAP if folder_mb() < BUDGET_MB else CAP_FULL; changed = 0
    for k in set(W) | set(prev):
        p = tpath(k)
        try: old = json.load(open(p, encoding='utf8'))['e']
        except Exception: old = []
        new = W.get(k, []); ids = {r[10] for r in new}
        es = [r for r in old if r[13] != src and r[10] not in ids] + [r + [src] for r in new]
        es.sort(key=lambda r: (-score(r), r[10])); es = es[:cap]; es.sort(key=lambda r: r[10])
        body = json.dumps({'licence': 'OpenStreetMap contributors, ODbL', 'e': es}, ensure_ascii=False, separators=(',', ':'))
        if os.path.exists(p) and open(p, encoding='utf8').read() == body: continue
        if not es:
            if os.path.exists(p): os.remove(p); changed += 1
            continue
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8').write(body); changed += 1
    ix.setdefault('src', {})[src] = sorted(W); save_index(ix)
    return changed
def load_index():
    try: return json.load(open(INDEX, encoding='utf8'))
    except Exception: return {}
def save_index(ix):
    tiles, counts, total = [], {}, 0
    for d, _, fs in os.walk(OUT):
        for f in fs:
            if re.match(r'^-?\d+_-?\d+\.json$', f):
                tiles.append(f[:-5])
                for r in json.load(open(os.path.join(d, f), encoding='utf8'))['e']: counts[r[0]] = counts.get(r[0], 0) + 1; total += 1
    ix.update({'v': ONTO['v'], 'deg': 1, 'at': time.strftime('%Y-%m-%d'), 'tiles': sorted(tiles), 'counts': counts, 'total': total,
               'groups': ONTO['groups'], 'classes': [[c[0], c[1], c[2], c[3]] for c in ONTO['classes']]})
    os.makedirs(OUT, exist_ok=True); json.dump(ix, open(INDEX, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'), sort_keys=True)

def run(pbf, T, src):
    try:
        W = extract(pbf, T); ch = merge(W, src)
        print('world: %s -> %d places in %d tiles (%d files changed)' % (src, sum(map(len, W.values())), len(W), ch)); return True
    except Exception as e:
        print('world: %s skipped - %s' % (src, str(e)[:120])); return False

def seed(R='.'):
    """Fills the world layer at once from what DipMapper already holds (the town venue files water/osm and the preloaded
    water places), under the source name 'seed'. The nightly extract passes replace and extend it place by place."""
    import glob
    T = {}
    for f in glob.glob(os.path.join(R, 'water', 'pre', '*', '*.json')):
        try: T[f] = json.load(open(f, encoding='utf8')).get('e', [])
        except Exception: pass
    A = anchors(T); W = {}
    def put(cid, t, la, lo, oid):
        nr = A.near(la, lo, 1000)
        W.setdefault(tkey(la, lo), []).append(row(cid, t, la, lo, nr, t.get('addr:city', ''), oid))
    seen = set()
    for f in glob.glob(os.path.join(R, 'water', 'osm', '*.json')):
        try: d = json.load(open(f, encoding='utf8'))
        except Exception: continue
        town = (d.get('area') or {}).get('name', '') if isinstance(d.get('area'), dict) else ''
        for grp in ('fish', 'bars', 'food'):
            for v in d.get(grp, []):
                t = dict(v.get('tags') or {}); oid = (v.get('type') or 'node')[0] + str(v.get('id'))
                if not t.get('name') or v.get('lat') is None or oid in seen: continue
                cid, _ = classify(t)
                if not cid: cid = 'beachbar' if grp == 'bars' else 'fish' if grp == 'fish' else 'restaurant'
                if town and not t.get('addr:city'): t['addr:city'] = town
                seen.add(oid); put(cid, t, v['lat'], v['lon'], oid)
    for es in T.values():
        for e in es:
            t = e[4]; cid, need = classify(t); oid = e[0][0] + str(e[1])
            if not cid or oid in seen or not t.get('name'): continue
            seen.add(oid); put(cid, t, e[2], e[3], oid)
    ch = merge(W, 'seed'); print('world seed: %d places in %d tiles (%d files changed)' % (sum(map(len, W.values())), len(W), ch)); purge(R); return ch

if __name__ == '__main__':
    import sys; os.chdir(sys.argv[1] if len(sys.argv) > 1 else '.'); seed('.')

def purge(R='.'):
    """24.9.63: removes lidos and bathing places that older passes filed as a water-activity class or beach bar –
    they belong to the swim layer, with their full card."""
    import glob
    WG = {c[0] for c in ONTO['classes'] if c[1] == 'water'} | {'beachbar'}
    n = 0
    for f in glob.glob(os.path.join(R, OUT, '*', '*.json')):
        if f.endswith('index.json'): continue
        try: d = json.load(open(f, encoding='utf8'))
        except Exception: continue
        e = d.get('e', [])
        k = [r for r in e if not (r[0] in WG and BATH_RX.search(str(r[1])))]
        if len(k) != len(e):
            n += len(e) - len(k); d['e'] = k
            json.dump(d, open(f, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('world purge: %d bathing places handed back to the swim layer' % n)
    return n

def pagelinks(R='.'):
    """A band on the food pages that opens the live map with every place to eat and drink (idempotent, between markers)."""
    ix = load_index() if os.path.isabs(OUT) else (json.load(open(os.path.join(R, INDEX), encoding='utf8')) if os.path.exists(os.path.join(R, INDEX)) else {})
    grp = {c[0]: c[1] for c in ix.get('classes', [])}
    n = sum(v for k, v in (ix.get('counts') or {}).items() if grp.get(k) in ('eat', 'drink'))
    blk = ('<!--dmWorldLk--><section class="wlB"><div><b>Every restaurant, bar and café on the live map</b><span>%s places to eat and drink checked in advance, the ones by the water first – '
           'zoom in and every mapped one around you appears, inland too.</span></div><a class="wlA" href="/spots?eat=1"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-map"/></svg>Open the live map</a></section><!--/dmWorldLk-->') % format(n, ',')
    out = []
    for f in ('fish-restaurants.html', 'waterfront-bars-restaurants.html'):
        p = os.path.join(R, f)
        if not os.path.exists(p): continue
        s = open(p, encoding='utf8').read(); o = s
        s = re.sub(r'<!--dmWorldLk-->.*?<!--/dmWorldLk-->', '', s, flags=re.S)
        i = s.find('class="dmTabMap"'); j = s.find('</section>', i) + 10 if i > 0 else s.find('</h1>') + 5   # right under the map: the map stays first
        if j > 10: s = s[:j] + blk + s[j:]
        if s != o: open(p, 'w', encoding='utf8').write(s); out.append(f)
    return out
