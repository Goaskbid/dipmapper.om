"""DipMapper preload: the places the activity maps ask OpenStreetMap for, prepared in advance so a search answers at once
even when every public map server is busy. The live search still runs on top and adds whatever is newer.

Source: Geofabrik's regional OpenStreetMap extracts (ODbL; one download per region, refreshed at most every 28 days per region,
so a full world pass is spread over many nights). Each extract is filtered with osmium (C++), then every candidate is checked
against the exact statements the site sends (_tools/preload-spec.json) and audited before it is kept:
  - closed, disused, abandoned, demolished or private places are dropped; unnamed pools (mostly garden pools) are dropped;
  - pictures are kept only from Wikimedia Commons (licence known); other image links are dropped;
  - websites must be real http(s) addresses; coordinates must be valid.
Output: water/pre/<lat>/<lat>_<lon>.json (5-degree tiles, one folder per latitude band -> at most 72 files per folder, far under
GitHub's 1,000-entry listing limit), water/pre/index.json, water/pre/state.json. Tiles are written only when their content
changes, so unchanged regions add nothing to the repository.

Usage: python3 _tools/preload.py [minutes]       (nightly from _tools/daily.py)
       python3 _tools/preload.py --file x.osm.pbf  (process one local extract, for tests)"""
import json, os, re, sys, time, math, subprocess, tempfile, urllib.request, shutil
import socket as _so
# 24.9.64: GitHub runners resolve download servers to IPv6 first and have no IPv6 route ("Network is unreachable") – use IPv4
if not getattr(_so, '_dm4', False):
    _gai = _so.getaddrinfo
    _so.getaddrinfo = lambda host, port, family=0, *a, **k: _gai(host, port, _so.AF_INET if family in (0, _so.AF_UNSPEC) else family, *a, **k)
    _so._dm4 = True
OUT = 'water/pre'; STATE = os.path.join(OUT, 'state.json'); INDEX = os.path.join(OUT, 'index.json')
UA = 'DipMapper-preload/1.0 (+https://dipmapper.com/about; info@dipmapper.com)'
GEOFABRIK = 'https://download.geofabrik.de/index-v1-nogeom.json'
# 24.9.70: TILE_CAP was 2500 - dense 5-degree tiles (Switzerland, Italy, Germany ...) were cut and lost bathing places
REFRESH_DAYS = 28; TILE_CAP = 12000; MAX_BYTES = 2_600_000_000
SPEC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'preload-spec.json'), encoding='utf8'))
STMTS = [s for s in SPEC['s'] if s.get('pre')]
KEEP = {'name', 'name:en', 'natural', 'leisure', 'amenity', 'sport', 'canoe', 'rental', 'shop', 'historic', 'seamark:type', 'club',
        'bathing', 'swimming', 'kitesurfing', 'windsurfing', 'surfing', 'waterway', 'boat', 'emergency', 'water', 'access',
        'seamark:small_craft_facility:category', 'opening_hours', 'website', 'contact:website', 'url', 'phone', 'contact:phone',
        'email', 'contact:email', 'fee', 'charge', 'wheelchair', 'lifeguard', 'supervised', 'toilets', 'shower', 'changing_room',
        'drinking_water', 'dog', 'nudism', 'operator', 'brand', 'description', 'wikidata', 'wikipedia', 'wikimedia_commons', 'image',
        'surface', 'depth', 'swimming_pool', 'indoor', 'covered', 'heated', 'water_temperature', 'season', 'addr:city', 'addr:street',
        'addr:housenumber', 'addr:postcode', 'capacity', 'pool', 'beach', 'lit', 'sauna', 'diving', 'tourism', 'reservation',
        'payment:cash', 'start_date', 'outdoor_seating', 'cuisine', 'wreck:type', 'wreck:date_sunk', 'seamark:wreck:category', 'wreck:visible_at_low_tide', 'wreck:visible_at_high_tide', 'reservation', 'diet:vegetarian',
        # 24.9.63: marinas, known well
        'maxdepth', 'vhf', 'communication:vhf', 'seamark:harbour:category', 'seamark:radio_station:channel', 'capacity:visitors', 'mooring',
        'electricity', 'power_supply', 'fuel', 'fuel:diesel', 'fuel:octane_95', 'sanitary_dump_station', 'waste_disposal', 'crane', 'boat_repair', 'internet_access'}
LIFECYCLE = re.compile(r'^(disused|abandoned|demolished|razed|removed|was|closed|destroyed|construction|proposed):')

def match_filter(tags, f):
    neg, k, op, v, ci = f
    has = k in tags
    if not op: ok = has
    else:
        val = tags.get(k)
        if val is None: ok = op in ('!=', '!~')
        elif op == '=': ok = val == v
        elif op == '!=': ok = val != v
        elif op in ('~', '!~'):
            m = re.search(v, val, re.I if ci else 0) is not None
            ok = m if op == '~' else not m
        else: ok = False
    return (not ok) if neg else ok

def matches(t, tags):
    return any((s['t'] == 'nwr' or s['t'][0] == t) and all(match_filter(tags, f) for f in s['f']) for s in STMTS)

def osmium_expressions():
    """Prefilter for osmium tags-filter: the first key=value test of every statement, with regex alternatives expanded and
    wildcards for multi-value tags (sport=swimming;diving). Exact matching is redone in Python afterwards."""
    ex = set()
    for s in STMTS:
        neg, k, op, v, ci = s['f'][0]
        pre = {'nwr': 'nwr', 'node': 'n', 'way': 'w', 'relation': 'r'}[s['t']]
        if not op: ex.add('%s/%s' % (pre, k)); continue
        vals = []
        core = re.sub(r'\(\^\|;\)|\(;\|\$\)|[\^\$()]', '', v)
        for alt in core.split('|'):
            alt = alt.strip()
            if not alt: continue
            if '_?' in alt: vals += [alt.replace('_?', '_'), alt.replace('_?', '')]
            else: vals.append(alt)
        if op == '=': ex.add('%s/%s=%s' % (pre, k, v))
        else: ex.update('%s/%s=*%s*' % (pre, k, x) for x in vals)  # one wildcard value per expression (osmium does not take wildcard lists)
    return sorted(ex)

def audit(t, tags):
    """Quality gate. Returns cleaned tags or None."""
    if any(LIFECYCLE.match(k) for k in tags) or tags.get('disused') == 'yes' or tags.get('abandoned') == 'yes': return None
    if str(tags.get('opening_hours', '')).strip().lower() in ('closed', 'off'): return None
    acc = tags.get('access', '')
    if acc in ('private', 'no'): return None
    if tags.get('leisure') == 'swimming_pool' and (not tags.get('name') or acc == 'customers'): return None
    if tags.get('leisure') == 'slipway' and not tags.get('name') and tags.get('boat') != 'yes': return None
    out = {k: v for k, v in tags.items() if k in KEEP and v}
    for k in ('email', 'contact:email'):  # 24.9.34: private-looking mailboxes (iCloud) are not republished – site rule: no private e-mail addresses
        if '@icloud.com' in out.get(k, '').lower(): out.pop(k)
    img = out.get('image', '')
    if img and not re.search(r'^(https?://(upload|commons)\.wikimedia\.org/|File:)', img): out.pop('image')
    if out.get('wikimedia_commons') and not out['wikimedia_commons'].startswith(('File:', 'Category:')): out.pop('wikimedia_commons')
    for k in ('website', 'contact:website', 'url'):
        if k in out and not re.match(r'^https?://[^\s/]+\.[^\s]{2,}', out[k]): out.pop(k)
    for k in list(out):
        if len(out[k]) > 300: out[k] = out[k][:297] + '…'
    return out

def score(e):
    g = e[4]
    return (4 if g.get('leisure') in ('bathing_place', 'swimming_area', 'beach_resort') or g.get('amenity') == 'public_bath' else 0) + (2 if g.get('name') else 0) + (2 if g.get('wikidata') else 0) + (1 if g.get('wikimedia_commons') or g.get('image') else 0) + \
           (1 if g.get('website') or g.get('contact:website') else 0) + (1 if g.get('opening_hours') else 0) - \
           (3 if g.get('amenity') in ('restaurant', 'fast_food', 'bar', 'pub', 'cafe', 'biergarten') or g.get('tourism') in ('attraction', 'viewpoint') else 0)  # 24.9.51: food and viewpoints never crowd out water places

def center(geom):
    c = geom['coordinates']; ty = geom['type']
    if ty == 'Point': return c[1], c[0]
    pts = []
    def walk(x):
        if isinstance(x[0], (int, float)): pts.append(x)
        else:
            for y in x: walk(y)
    walk(c)
    if not pts: return None
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(ys) + max(ys)) / 2, (min(xs) + max(xs)) / 2

def tkey(la, lo): return '%d_%d' % (math.floor(la / 5) * 5, math.floor(lo / 5) * 5)
def tpath(k): return os.path.join(OUT, k.split('_')[0], k + '.json')

def process_pbf(pbf, src):
    """Returns {tile: [elements]} for one extract. Element: [type, id, lat, lon, tags, src]."""
    tmp = tempfile.mkdtemp(prefix='dmpre')
    try:
        flt = os.path.join(tmp, 'f.osm.pbf'); gj = os.path.join(tmp, 'f.geojsonseq')
        subprocess.run(['osmium', 'tags-filter', pbf] + osmium_expressions() + ['-o', flt, '-O', '--no-progress'], check=True)
        subprocess.run(['osmium', 'export', flt, '-f', 'geojsonseq', '--add-unique-id=type_id', '-o', gj, '-O', '--no-progress',
                        '--geometry-types=point,linestring,polygon'], check=True, stderr=subprocess.DEVNULL)
        T = {}; seen = set()
        for line in open(gj, encoding='utf8'):
            line = line.strip().lstrip('\x1e')
            if not line: continue
            try: f = json.loads(line)
            except ValueError: continue
            uid = f.get('id') or ''
            t = {'n': 'node', 'w': 'way', 'r': 'relation', 'a': 'way'}.get(uid[:1])
            if not t: continue
            oid = int(re.sub(r'\D', '', uid[1:]) or 0)
            if uid[:1] == 'a':  # area ids from osmium: even = way*2, odd = relation*2+1
                t = 'relation' if oid % 2 else 'way'; oid //= 2
            if (t, oid) in seen: continue
            tags = {k: str(v) for k, v in (f.get('properties') or {}).items()}
            if not matches(t, tags): continue
            g = audit(t, tags)
            if g is None: continue
            c = center(f['geometry'])
            if not c or not (-90 <= c[0] <= 90 and -180 <= c[1] <= 180): continue
            seen.add((t, oid))
            T.setdefault(tkey(*c), []).append([t, oid, round(c[0], 5), round(c[1], 5), g, src])
        return T
    finally: shutil.rmtree(tmp, ignore_errors=True)

def folder_mb():
    return sum(os.path.getsize(os.path.join(dp, f)) for dp, dn, fn in os.walk(OUT) for f in fn) / 1e6
def fair(es, cap):
    """25.0: when a dense 5-degree tile is over its cap, the places are cut fairly – best score first, and within the
    score where the cut falls, 0.1-degree cells (about 10 km) take turns. Before, the cut fell by OSM id, so whole lakes (Greifensee)
    lost every badi while the next lake kept all of its own."""
    if len(es) <= cap: return es
    by = {}
    for e in es: by.setdefault(score(e), []).append(e)
    out = []
    for sc in sorted(by, reverse=True):
        tier = sorted(by[sc], key=lambda e: (e[0], e[1]))
        if len(out) + len(tier) <= cap: out += tier; continue
        cells = {}
        for e in tier: cells.setdefault((int(e[2] * 10 // 1), int(e[3] * 10 // 1)), []).append(e)
        qs = [cells[k] for k in sorted(cells)]; i = 0
        while len(out) < cap and qs:
            q = qs[i % len(qs)]
            out.append(q.pop(0))
            if not q: qs.remove(q)
            else: i += 1
        break
    return out
def merge(T, src):
    """Replace this extract's previous elements in every tile it touches; other extracts' elements stay."""
    changed = 0
    cap = TILE_CAP if folder_mb() < 180 else 1200   # GitHub guard: keep the whole preload far below the repository and Pages limits
    touched = set(T) | {k for k, v in load_index().get('src', {}).get(src, {}).items()}
    for k in touched:
        p = tpath(k)
        old = json.load(open(p, encoding='utf8')).get('e', []) if os.path.exists(p) else []
        new_ids = {(e[0], e[1]) for e in T.get(k, [])}
        keep = [e for e in old if e[5] != src and (e[0], e[1]) not in new_ids]
        es = keep + T.get(k, [])
        es = fair(es, cap)
        es.sort(key=lambda e: (e[0], e[1]))
        body = json.dumps({'licence': 'OpenStreetMap contributors, ODbL', 'e': es}, ensure_ascii=False, separators=(',', ':'), sort_keys=True)
        if os.path.exists(p) and open(p, encoding='utf8').read() == body: continue
        if not es:
            if os.path.exists(p): os.remove(p); changed += 1
            continue
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8').write(body); changed += 1
    ix = load_index(); ix.setdefault('src', {})[src] = {k: len(v) for k, v in T.items()}
    save_index(ix)
    return changed

def load_index():
    try: return json.load(open(INDEX, encoding='utf8'))
    except Exception: return {}
def save_index(ix):
    tiles = {}
    for dp, dn, fn in os.walk(OUT):
        for f in fn:
            if re.match(r'^-?\d+_-?\d+\.json$', f): tiles[f[:-5]] = 1
    ix.update({'deg': 5, 'sub': 'lat', 'spec': SPEC.get('v', 1), 'at': time.strftime('%Y-%m-%d'), 'tiles': sorted(tiles)})
    os.makedirs(OUT, exist_ok=True); json.dump(ix, open(INDEX, 'w', encoding='utf8'), separators=(',', ':'), sort_keys=True)

def leaves():
    req = urllib.request.Request(GEOFABRIK, headers={'User-Agent': UA})
    ix = json.load(urllib.request.urlopen(req, timeout=60))
    feats = [f['properties'] for f in ix['features']]
    parents = {p.get('parent') for p in feats if p.get('parent')}
    par = {p['id']: p.get('parent') for p in feats}
    def root(i):
        while par.get(i): i = par[i]
        return i
    rank = {'europe': 0, 'north-america': 1, 'australia-oceania': 2, 'asia': 3, 'central-america': 4, 'south-america': 5, 'africa': 6}
    return sorted((rank.get(root(p['id']), 7), p['id'], p['urls']['pbf']) for p in feats if p['id'] not in parents and p.get('urls', {}).get('pbf'))

def main(minutes=30):
    T0 = time.time(); deadline = T0 + minutes * 60
    if not shutil.which('osmium'):
        subprocess.run(['sudo', 'apt-get', 'install', '-y', '-q', 'osmium-tool'], stdout=subprocess.DEVNULL)
    if not shutil.which('osmium'): print('preload: osmium not available, skipped tonight'); return
    os.makedirs(OUT, exist_ok=True)
    st = json.load(open(STATE)) if os.path.exists(STATE) else {'done': {}}
    try: L = leaves()
    except Exception as e: print('preload: Geofabrik index unavailable tonight -', str(e)[:80], '- existing tiles stay online'); return
    now = time.time()
    # 24.9.35: never-done first, continents taken in turn (one region from each continent before the next round) so the whole world fills evenly
    seen = {}; RL = []
    for r, i, u in L: seen[r] = seen.get(r, 0) + 1; RL.append((seen[r], r, i, u))
    due = sorted((st['done'].get(i, 0) > 0, st['done'].get(i, 0), k, r, i, u) for k, r, i, u in RL if now - st['done'].get(i, 0) > REFRESH_DAYS * 86400 or not st.setdefault('world', {}).get(i))  # 24.9.53: every extract once more for the world layer
    due = [(d, r, i, u) for _, d, _k, r, i, u in due]
    # 25.2.1: regions where a named peer covers more than we do are read first (benchmark, region by region: Swim Guide's
    # six countries, Wild Swimming Britain) – the rest of the world keeps its turn right after them
    PRIO = set('us-northeast us-pacific us-south us-west florida texas hawaii louisiana alabama mississippi north-carolina south-carolina virginia maryland delaware new-jersey new-york connecticut rhode-island massachusetts new-hampshire maine washington oregon alaska puerto-rico queensland victoria western-australia south-australia tasmania northern-territory australian-capital-territory'.split())
    due = sorted(due, key=lambda x: 0 if (not st['done'].get(x[2]) and x[2].split('/')[-1] in PRIO) else 1)
    n = 0
    for _, _r, i, u in due:
        if time.time() > deadline - 240: break
        tmp = tempfile.mkdtemp(prefix='dmpbf')
        try:
            req = urllib.request.Request(u, method='HEAD', headers={'User-Agent': UA})
            size = int(urllib.request.urlopen(req, timeout=30).headers.get('Content-Length') or 0)
            if size > MAX_BYTES: print('preload: skip', i, size // 10**6, 'MB (too large for one night)'); st['done'][i] = now; continue
            pbf = os.path.join(tmp, 'x.osm.pbf')
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=600) as r, open(pbf, 'wb') as w:
                shutil.copyfileobj(r, w, 1 << 22)
            T = process_pbf(pbf, i)
            ch = merge(T, i); st['done'][i] = time.time(); n += 1
            try:
                import world
                if world.run(pbf, T, i): st.setdefault('world', {})[i] = time.time()
            except Exception as e: print('world: not run -', str(e)[:80])
            print('preload: %s %d MB -> %d places in %d tiles (%d files changed)' % (i, size // 10**6, sum(map(len, T.values())), len(T), ch))
        except Exception as e:
            print('preload: %s failed tonight - %s; its previous tiles stay online' % (i, str(e)[:100]))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        json.dump(st, open(STATE, 'w'), separators=(',', ':'), sort_keys=True)
        time.sleep(2)
    print('preload: %d extracts processed, %d of %d regions due, %.0f min' % (n, max(0, len(due) - n), len(L), (time.time() - T0) / 60))
    try: explorer_points()
    except Exception as e: print('explorer points: skipped -', str(e)[:80])

XS = {  # 24.9.20: world-level point lists for the Sailing, Kitesurfing, Windsurfing and Surfing explorers (OSM, ODbL)
    'sail': lambda g: g.get('leisure') in ('marina', 'slipway') or g.get('club') == 'sailing' or 'sailing' in g.get('sport', '') or 'sail' in g.get('rental', ''),
    'kite': lambda g: g.get('kitesurfing') in ('yes', 'designated') or 'kite' in g.get('sport', '') or 'kite' in g.get('rental', ''),
    'wind': lambda g: g.get('windsurfing') in ('yes', 'designated') or 'windsurf' in g.get('sport', '') or 'windsurf' in g.get('rental', ''),
    'surf': lambda g: g.get('surfing') in ('yes', 'designated', 'wave') or g.get('sport', '') == 'surfing' or ';surfing' in g.get('sport', ''),
}
def explorer_points():
    """One small file per explorer: [lat, lon, category letter, name] for every matching preloaded place, so the explorers open on a world map."""
    out = {k: {} for k in XS}
    for dp, dn, fn in os.walk(OUT):
        for f in fn:
            if not re.match(r'^-?\d+_-?\d+\.json$', f): continue
            try: es = json.load(open(os.path.join(dp, f), encoding='utf8')).get('e', [])
            except Exception: continue
            for e in es:
                g = e[4]
                for k, fn_ in XS.items():
                    if fn_(g):
                        c = 'm' if g.get('leisure') == 'marina' else 's' if g.get('leisure') == 'slipway' else 'c' if g.get('club') or g.get('amenity') == 'school' else 'r' if g.get('rental') or g.get('shop') else 'p'
                        out[k][(round(e[2], 3), round(e[3], 3))] = [round(e[2], 4), round(e[3], 4), c, (g.get('name') or '')[:60], e[0][0] + str(e[1])]
    os.makedirs('water/xs', exist_ok=True)
    for k, d in out.items():
        path = 'water/xs/%s.json' % k
        try: prev = json.load(open(path, encoding='utf8')).get('p', [])
        except Exception: prev = []
        old = len(prev)
        keep = {(r[4] if len(r) > 4 else '%s,%s' % (r[0], r[1])): r for r in prev}  # 24.9.30: merge – keeps the weekly worldwide sport points
        for r in d.values(): keep[r[4]] = r
        rows = sorted(keep.values())
        if not rows or len(rows) < old / 2: print('explorer points: %s kept (%d new vs %d)' % (k, len(rows), old)); continue
        body = json.dumps({'licence': 'OpenStreetMap contributors, ODbL', 'at': time.strftime('%Y-%m-%d'), 'p': rows}, ensure_ascii=False, separators=(',', ':'))
        if len(body) > 4_000_000: rows = [r for r in rows if r[3] or r[2] != 'p']; body = json.dumps({'licence': 'OpenStreetMap contributors, ODbL', 'at': time.strftime('%Y-%m-%d'), 'p': rows}, ensure_ascii=False, separators=(',', ':'))
        open(path, 'w', encoding='utf8').write(body); print('explorer points: %s %d' % (k, len(rows)))

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--file':
        T = process_pbf(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'local'); print('changed', merge(T, sys.argv[3] if len(sys.argv) > 3 else 'local'), {k: len(v) for k, v in T.items()})
    else: main(float(sys.argv[1]) if len(sys.argv) > 1 else 30)
