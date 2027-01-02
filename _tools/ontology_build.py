"""DipMapper 25.1 – the water ontology made real.

Every town, spot guide, fishing water, highlight, wildlife encounter, event, Ramsar wetland, atlas feature, official bathing
water and curated place is joined to the water body it lies on (sea, gulf, bay, strait, lake or river – Natural Earth, public
domain, with Wikidata IDs) and to its country. Water bodies are joined to each other (part of, borders). Species are joined
to the waters where they are seen, with months. Output:
  water/kg/entities.json      canonical entity registry (id, type, name, coordinates, page, relations, sources)
  water/kg/waterbodies.json   per water body: counts, countries, quality, temperature, members
  water/kg/ontology.jsonld    the schema (classes, relations, schema.org mapping)
  seas/*.html lakes/*.html rivers/*.html and water-bodies.html  – one page per water body with real substance
  a "Where it belongs" block and linked JSON-LD on town guides, spot guides, fishing waters, highlights and species pages
  BreadcrumbList JSON-LD on every page that shows a breadcrumb but had none.
Pure Python (no extra packages), facts only. Usage: python3 _tools/ontology_build.py [root]"""
import collections, glob, html, json, math, os, re, sys, time
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(R, '_tools'))
E = lambda s: html.escape(str(s), quote=True)
TODAY = time.strftime('%Y-%m-%d')
SITE = 'https://dipmapper.com'
MS = 'JFMAMJJASOND'
MN3 = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
def ic(n): return '<svg class="ic" aria-hidden="true" focusable="false"><use href="/icons.svg#i-%s"/></svg>' % n
def P(*a): return os.path.join(R, *a)
def J(p, d=None):
    try: return json.load(open(P(p), encoding='utf8'))
    except Exception: return d
def slug(s):
    import unicodedata
    s = s.translate(str.maketrans({'ø': 'o', 'Ø': 'O', 'æ': 'ae', 'ß': 'ss', 'ð': 'd', 'þ': 'th', 'ł': 'l'}))
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:70]
def km(a, b, c, d):
    p = math.pi / 180; x = math.sin((c - a) * p / 2); y = math.sin((d - b) * p / 2)
    return 12742 * math.asin(math.sqrt(x * x + math.cos(a * p) * math.cos(c * p) * y * y))
CCN = J('water/kg/cc-names.json', {}) or {}
CCFIX = {'el': 'gr', 'uk': 'gb'}
def ncc(cc): c = (cc or '').lower(); return CCFIX.get(c, c)
def ccname(cc): return CCN.get((cc or '').upper()) or CCN.get((cc or '').lower()) or (cc or '').upper()
def flag(cc):
    cc = (cc or '').lower()
    return '<img class="fl" src="/flags/%s.png" width="20" height="15" alt="" loading="lazy">' % cc if cc and os.path.exists(P('flags', cc + '.png')) else ''

# ---------------- water-body geometry (pure Python index) ----------------
KINDLAB = {'ocean': 'Ocean', 'sea': 'Sea', 'gulf': 'Gulf', 'bay': 'Bay', 'strait': 'Strait', 'sound': 'Sound', 'channel': 'Channel', 'lagoon': 'Lagoon',
           'fjord': 'Fjord', 'inlet': 'Inlet', 'reef': 'Reef', 'river': 'River', 'lake': 'Lake'}
RANK = {'ocean': 5, 'sea': 4, 'gulf': 3, 'bay': 2, 'strait': 2, 'sound': 2, 'channel': 2, 'lagoon': 1, 'fjord': 1, 'inlet': 1, 'reef': 1, 'river': 0, 'lake': 0}
CELL = 0.25
class Geo:
    def __init__(self):
        raw = J('_tools/ne/waterbodies.json')
        self.B = []; self.edges = collections.defaultdict(list); self.rings = {}
        used = collections.Counter()
        for grp in ('marine', 'lakes', 'rivers'):
            for w in raw[grp]:
                k = w['k'] if w['k'] in KINDLAB else ('sea' if grp == 'marine' else w['k'])
                base = slug(w['n']); sl = base
                if used[base]: sl = '%s-%d' % (base, used[base] + 1)
                used[base] += 1
                i = len(self.B)
                self.B.append({'i': i, 'n': w['n'], 'k': k, 'q': w.get('q'), 'grp': grp, 'slug': sl})
                g = w['g']; polys = []
                if g['type'] == 'Polygon': polys = [g['coordinates']]
                elif g['type'] == 'MultiPolygon': polys = g['coordinates']
                lines = []
                if g['type'] == 'LineString': lines = [g['coordinates']]
                elif g['type'] == 'MultiLineString': lines = g['coordinates']
                rings = [r for p in polys for r in p]
                self.rings[i] = rings
                xs = [c[0] for r in rings + lines for c in r]; ys = [c[1] for r in rings + lines for c in r]
                if not xs: continue
                self.B[i]['bb'] = (min(xs), min(ys), max(xs), max(ys))
                self.B[i]['c'] = ((min(ys) + max(ys)) / 2, (min(xs) + max(xs)) / 2)
                for r in rings + lines:
                    for a, b in zip(r, r[1:]):
                        for cx in range(int(math.floor(min(a[0], b[0]) / CELL)), int(math.floor(max(a[0], b[0]) / CELL)) + 1):
                            for cy in range(int(math.floor(min(a[1], b[1]) / CELL)), int(math.floor(max(a[1], b[1]) / CELL)) + 1):
                                self.edges[(cx, cy)].append((i, a[0], a[1], b[0], b[1]))
        self.cache = {}
        self.lakegrid = collections.defaultdict(list)
        for b in self.B:
            if b['grp'] == 'lakes' and b.get('bb'):
                x0, y0, x1, y1 = b['bb']
                for gx in range(int(math.floor(x0)), int(math.floor(x1)) + 1):
                    for gy in range(int(math.floor(y0)), int(math.floor(y1)) + 1): self.lakegrid[(gx, gy)].append(b['i'])
    def vote(self, la, lo):
        """The water a guide faces: look 4, 8 and 15 km out in twelve directions and count which sea or lake each sample lies in."""
        if not hasattr(self, 'margrid'):
            self.margrid = collections.defaultdict(list)
            for b in self.B:
                if b['grp'] == 'marine' and b.get('bb'):
                    x0, y0, x1, y1 = b['bb']
                    for gx in range(int(math.floor(x0)), int(math.floor(x1)) + 1):
                        for gy in range(int(math.floor(y0)), int(math.floor(y1)) + 1): self.margrid[(gx, gy)].append(b['i'])
        v = collections.Counter(); k = math.cos(math.radians(la))
        for r, w in ((0, 4), (4, 3), (8, 2), (15, 1)):
            for a in (range(12) if r else [0]):
                y = la + r / 111.2 * math.cos(a * math.pi / 6); x = lo + r / 111.2 / max(0.2, k) * math.sin(a * math.pi / 6)
                hit = None
                for i in self.lakegrid.get((int(math.floor(x)), int(math.floor(y))), []):
                    if self.inside(i, x, y): hit = i; break
                if hit is None:
                    cands = [i for i in self.margrid.get((int(math.floor(x)), int(math.floor(y))), []) if self.inside(i, x, y)]
                    if cands: hit = min(cands, key=lambda i: RANK.get(self.B[i]['k'], 3))
                if hit is not None: v[hit] += w
        if v:
            top = v.most_common()
            best = top[0][0]
            # a lake wins only if the guide really sits on it (most samples), the sea otherwise
            return best
        return self.water_of(la, lo, sea_km=60)
    def inside(self, i, x, y):
        bb = self.B[i].get('bb')
        if not bb or not (bb[0] <= x <= bb[2] and bb[1] <= y <= bb[3]): return False
        c = False
        for r in self.rings.get(i, []):
            for (x1, y1), (x2, y2) in zip(r, r[1:]):
                if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-15) + x1: c = not c
        return c
    def near(self, la, lo, rad_deg):
        """{body index: distance in km} for edges within rad_deg"""
        k = math.cos(math.radians(la)); out = {}
        cx0, cy0 = int(math.floor(lo / CELL)), int(math.floor(la / CELL)); n = int(rad_deg / CELL) + 1
        for cx in range(cx0 - n, cx0 + n + 1):
            for cy in range(cy0 - n, cy0 + n + 1):
                for i, x1, y1, x2, y2 in self.edges.get((cx, cy), ()):
                    ax, ay, bx, by = (x1 - lo) * k, y1 - la, (x2 - lo) * k, y2 - la
                    dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy
                    t = 0 if L == 0 else max(0, min(1, -(ax * dx + ay * dy) / L))
                    px, py = ax + t * dx, ay + t * dy; d = math.hypot(px, py) * 111.2
                    if d < out.get(i, 1e9): out[i] = d
        return out
    def water_of(self, la, lo, river_km=1.0, sea_km=25.0, lake_km=2.5):
        key = (round(la, 2), round(lo, 2), river_km)
        if key in self.cache: return self.cache[key]
        nb = self.near(la, lo, max(sea_km, lake_km, river_km) / 111.0 / max(0.3, math.cos(math.radians(la))) + 0.01)
        best = None
        lakes = [(d, i) for i, d in nb.items() if self.B[i]['grp'] == 'lakes' and d <= lake_km]
        for i in (self.lakegrid.get((int(math.floor(lo)), int(math.floor(la))), []) if not lakes else []):
            if self.inside(i, lo, la): lakes.append((0, i))
        if lakes: best = min(lakes)[1]
        if best is None:
            sea = [(d, i) for i, d in nb.items() if self.B[i]['grp'] == 'marine' and d <= sea_km]
            if sea:
                d0 = min(sea)[0]
                # prefer the most specific feature among those almost as close (a bay inside its sea)
                cand = sorted([(RANK.get(self.B[i]['k'], 3), d, i) for d, i in sea if d <= d0 + 3])
                best = cand[0][2]
        if best is None:
            rv = [(d, i) for i, d in nb.items() if self.B[i]['grp'] == 'rivers' and d <= river_km]
            if rv: best = min(rv)[1]
        self.cache[key] = best
        return best

# ---------------- entity collection ----------------
def page_coords(h):
    m = re.search(r'"latitude":\s*(-?[\d.]+),\s*"longitude":\s*(-?[\d.]+)', h) or re.search(r'data-la="(-?[\d.]+)" data-lo="(-?[\d.]+)"', h)
    return (float(m.group(1)), float(m.group(2))) if m else None
def h1(h):
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S); return html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else None
def collect():
    ents = []  # dict(id,type,name,la,lo,cc,url,extra)
    ni = J('near-index.json', {}) or {}
    for t in ni.get('towns', []):
        ents.append({'id': 'town:' + t[0][5:], 'type': 'Town', 'name': t[1], 'cc': ncc(t[2]), 'la': t[3], 'lo': t[4], 'url': '/' + t[0], 'note': t[5] if len(t) > 5 else ''})
    for f in sorted(glob.glob(P('spot', '*.html'))):
        h = open(f, encoding='utf8').read(); c = page_coords(h); s = os.path.basename(f)[:-5]
        if c: ents.append({'id': 'spot:' + s, 'type': {'kite': 'KiteSpot', 'wind': 'WindsurfSpot', 'surf': 'SurfSpot', 'sail': 'SailingArea'}.get(s.split('-')[0], 'Spot'), 'name': h1(h) or s, 'la': c[0], 'lo': c[1], 'url': '/spot/' + s, 'cc': ''})
    for f in sorted(glob.glob(P('waters', '*.html'))):
        h = open(f, encoding='utf8').read(); s = os.path.basename(f)[:-5]
        m = re.search(r'data-la="(-?[\d.]+)"[^>]*?data-lo="(-?[\d.]+)"', h) or re.search(r'data-lo="(-?[\d.]+)"', h)
        c = page_coords(h)
        g = re.search(r'data-g="([^"]*)"', h)
        if c: ents.append({'id': 'fw:' + s, 'type': 'FishingWater', 'name': h1(h) or s, 'la': c[0], 'lo': c[1], 'url': '/waters/' + s, 'groups': (g.group(1).split(',') if g else []), 'cc': ''})
    for f in sorted(glob.glob(P('hl', '*.html'))):
        h = open(f, encoding='utf8').read(); c = page_coords(h); s = os.path.basename(f)[:-5]
        if c: ents.append({'id': 'exp:' + s, 'type': 'Experience', 'name': h1(h) or s, 'la': c[0], 'lo': c[1], 'url': '/hl/' + s, 'cc': ''})
    for it in (J('water/encounters.json', {}) or {}).get('items', []):
        if isinstance(it.get('la'), (int, float)):
            ents.append({'id': 'enc:' + it['id'], 'type': 'WildlifeEncounter', 'name': it['name'], 'la': it['la'], 'lo': it['lo'], 'cc': ncc(it.get('cc')), 'url': '/wildlife-encounters#' + it['id'], 'species': it.get('species', []), 'months': it.get('months', []), 'auth': it.get('authority', '')})
    for w in ni.get('wild', []):
        sp = re.sub(r'^/wildlife-species-', '', w[6] or '') if w[6] else ''
        ents.append({'id': 'ws:' + slug(w[0])[:60], 'type': 'WildlifeSpot', 'name': w[0], 'la': w[2], 'lo': w[3], 'cc': ncc(w[1]), 'url': w[6] or '/wildlife-calendar', 'species': [sp] if sp else [], 'months': w[4] or [], 'group': w[5]})
    for e in (J('water/events.json', {}) or {}).get('e', []):
        if isinstance(e.get('la'), (int, float)):
            ents.append({'id': 'ev:' + e['id'], 'type': 'Event', 'name': e['n'], 'la': e['la'], 'lo': e['lo'], 'cc': ncc(e.get('cc')), 'url': '/events#ev-' + e['id'], 'when': e.get('usual') or e.get('from') or ''})
    for r in (J('water/ramsar.json', {}) or {}).get('p', []):
        if isinstance(r[2], (int, float)):
            ents.append({'id': 'wd:' + r[0], 'type': 'Wetland', 'name': r[1], 'la': r[2], 'lo': r[3], 'cc': ncc(r[4]), 'url': '', 'qid': r[0], 'area': r[9] if len(r) > 9 else None})
    for f in glob.glob(P('atlas', '*.html')):
        pg = os.path.basename(f)[:-5]; kind = pg.split('-')[0]
        for m in re.finditer(r'<article class="atC" id="([^"]+)">(.*?)</article>', open(f, encoding='utf8').read(), re.S):
            nm = re.search(r'<h3>(?:<span>\d+</span>)?(.*?)</h3>', m.group(2)); ll = re.search(r'destination=(-?[\d.]+),(-?[\d.]+)', m.group(2))
            if nm and ll:
                ents.append({'id': 'atlas:%s.%s' % (pg, m.group(1)), 'type': 'WaterFeature', 'kind': kind, 'name': html.unescape(re.sub(r'<[^>]+>', '', nm.group(1))).strip()[:80], 'la': float(ll.group(1)), 'lo': float(ll.group(2)), 'url': '/atlas/%s#%s' % (pg, m.group(1)), 'cc': ''})
    sw = {p[3]: p for p in (J('sx/sw/index.json', {}) or {}).get('pts', [])}
    for k, p in sw.items():
        ents.append({'id': 'swim:' + k.split('/')[-1], 'type': 'SwimCity', 'name': p[0], 'la': p[1], 'lo': p[2], 'url': k, 'cc': ''})
    return ents

def run():
    t0 = time.time(); G = Geo()
    ents = collect()
    VOTE = ('Town', 'KiteSpot', 'WindsurfSpot', 'SurfSpot', 'SailingArea', 'FishingWater', 'Experience', 'WildlifeEncounter', 'WildlifeSpot', 'SwimCity', 'Event')
    for e in ents:
        if e['type'] in VOTE:
            r = G.water_of(e['la'], e['lo'], river_km=1.5 if e['type'] in ('FishingWater', 'Experience') else 0.8, sea_km=0.01, lake_km=2.5)
            e['wb'] = r if r is not None else G.vote(e['la'], e['lo'])
        else: e['wb'] = G.water_of(e['la'], e['lo'], river_km=0.8)
    # bathing waters (EEA) and curated places, aggregated per water body
    bw = collections.defaultdict(lambda: {'n': 0, 'E': 0, 'G': 0, 'S': 0, 'P': 0, 'y': None, 'cc': collections.Counter(), 'cat': collections.Counter(), 'trend': collections.Counter(), 'top': []})
    for f in glob.glob(P('water', 'w_*.json')):
        d = J(os.path.relpath(f, R), {}) or {}; yrs = d.get('y') or []
        for p in d.get('p', []):
            try: la, lo, name, cc, cat, hist = p[0], p[1], p[2], p[3], p[4], p[5]
            except Exception: continue
            i = G.water_of(la, lo, river_km=1.0, sea_km=8)
            if i is None: continue
            b = bw[i]; b['n'] += 1; b['cc'][ncc(cc)] += 1; b['cat'][cat] += 1
            q = (hist or '')[:1]
            if q in 'EGSP' and q: b[q] += 1
            if yrs: b['y'] = yrs[0]
            if len(hist or '') >= 4 and hist[0] in 'EGSP' and hist[3] in 'EGSP':
                b['trend']['up' if 'PSGE'.index(hist[0]) > 'PSGE'.index(hist[3]) else 'down' if 'PSGE'.index(hist[0]) < 'PSGE'.index(hist[3]) else 'same'] += 1
    import curjson
    cu = curjson.load(P('water', 'cur', 'curated.json'), {'p': []}) or {'p': []}
    cur = collections.defaultdict(collections.Counter); curcc = collections.defaultdict(collections.Counter)
    for p in cu['p']:
        try: kind, la, lo, cc = p[1], p[3], p[4], p[5]
        except Exception: continue
        i = G.water_of(la, lo, river_km=0.6, sea_km=5)
        if i is not None: cur[i][kind] += 1; curcc[i][ncc(cc)] += 1
    # sea temperature now per water body (NOAA CRW values already fetched for swim cities)
    st = J('water/swimtemp.json', {}) or {}
    temps = collections.defaultdict(list)
    for e in ents:
        if e['type'] == 'SwimCity' and e['wb'] is not None and e['url'] in st:
            v = st[e['url']]
            if isinstance(v, dict) and v.get('t') is not None and v.get('d'): temps[e['wb']].append((v['t'], v['d'][-1][0]))
    # members per water body
    mem = collections.defaultdict(list)
    for e in ents:
        if e['wb'] is not None: mem[e['wb']].append(e)
    # parents: each non-ocean marine body touches larger ones; the biggest rank it touches at the most points is its parent
    parent = {}; borders = collections.defaultdict(collections.Counter)
    for cellv in G.edges.values():
        ids = {x[0] for x in cellv if G.B[x[0]]['grp'] == 'marine'}
        for a in ids:
            for b in ids:
                if a != b: borders[a][b] += 1
    for a, cnt in borders.items():
        up = [(RANK.get(G.B[b]['k'], 0), n, b) for b, n in cnt.items() if RANK.get(G.B[b]['k'], 0) > RANK.get(G.B[a]['k'], 0)]
        if up: parent[a] = max(up)[2]
    corr = J('_tools/ne/corrections.json', {}) or {}
    byname = {}
    for b in G.B:
        if b['grp'] == 'marine': byname.setdefault(b['n'], b['i'])
    for a, p_ in (corr.get('parent') or {}).items():
        if a in byname and p_ in byname: parent[byname[a]] = byname[p_]
    eo = corr.get('entity') or {}
    for e in ents:
        if e['id'] in eo and eo[e['id']][0] in byname:
            old = e['wb']; e['wb'] = byname[eo[e['id']][0]]
            if old is not None and e in mem.get(old, []): mem[old].remove(e)
            mem[e['wb']].append(e)
    # score: which water bodies get a page
    def score(i):
        m = mem.get(i, []); c = collections.Counter(e['type'] for e in m)
        s = 5 * c['Town'] + 3 * (c['KiteSpot'] + c['WindsurfSpot'] + c['SurfSpot'] + c['SailingArea']) + 3 * c['FishingWater'] + 3 * c['WildlifeEncounter'] + 2 * c['Experience'] + 2 * c['WildlifeSpot'] + c['Event'] + c['Wetland'] + c['SwimCity'] + c['WaterFeature'] * 0.3
        s += bw[i]['n'] / 25 if i in bw else 0
        s += sum(cur[i].values()) / 250 if i in cur else 0
        kinds = sum(1 for k in ('Town', 'FishingWater', 'WildlifeEncounter', 'WildlifeSpot', 'Experience', 'Event', 'Wetland', 'SwimCity', 'WaterFeature') if c[k]) + (1 if bw.get(i, {}).get('n') else 0) + (1 if cur.get(i) else 0) + (1 if any(c[k] for k in ('KiteSpot', 'WindsurfSpot', 'SurfSpot', 'SailingArea')) else 0)
        return s, kinds
    pages = {}
    for i, b in enumerate(G.B):
        s, k = score(i)
        if s >= 8 and k >= 3: pages[i] = s
    def url(i):
        b = G.B[i]; d = 'lakes' if b['grp'] == 'lakes' else 'rivers' if b['grp'] == 'rivers' else 'seas'
        return '/%s/%s' % (d, b['slug'])
    # ---------------- registry ----------------
    wbs = {}
    for i in set(list(mem) + list(bw) + list(cur)):
        b = G.B[i]; m = mem.get(i, [])
        cc = collections.Counter(); [cc.update({e['cc']: 1}) for e in m if e.get('cc')]; cc.update(bw[i]['cc'] if i in bw else {}); cc.update(curcc.get(i, {}))
        wbs[b['slug'] if b['grp'] != 'rivers' else 'river-' + b['slug']] = {
            'id': 'wb:' + b['slug'], 'name': b['n'], 'kind': b['k'], 'wikidata': b.get('q'), 'page': url(i) if i in pages else None,
            'part_of': ('wb:' + G.B[parent[i]]['slug']) if i in parent else None,
            'countries': [c for c, _ in cc.most_common(12) if c],
            'members': collections.Counter(e['type'] for e in m), 'bathing': ({k: bw[i][k] for k in ('n', 'E', 'G', 'S', 'P', 'y')} if i in bw else None),
            'curated': dict(cur.get(i, {})), 'sst': (round(sum(t for t, _ in temps[i]) / len(temps[i]), 1), max(d for _, d in temps[i]), len(temps[i])) if temps.get(i) else None}
    reg = []
    for e in ents:
        if e['type'] == 'SwimCity': continue
        rel = [['locatedIn', 'country:' + e['cc']]] if e.get('cc') else []
        if e['wb'] is not None: rel.append(['liesOn', 'wb:' + G.B[e['wb']]['slug']])
        for sp in e.get('species', []): rel.append(['observes', 'species:' + sp])
        for g in e.get('groups', []) if e['type'] == 'FishingWater' else []: rel.append(['knownFor', 'fishgroup:' + g])
        reg.append({'id': e['id'], 'type': e['type'], 'name': e['name'], 'la': round(e['la'], 5), 'lo': round(e['lo'], 5), 'page': e.get('url') or None, 'rel': rel})
    # species -> water bodies with months (from encounters and wildlife spots)
    spw = collections.defaultdict(lambda: collections.defaultdict(set))
    for e in ents:
        if e['type'] in ('WildlifeEncounter', 'WildlifeSpot') and e['wb'] is not None:
            for sp in e.get('species', []):
                spw[sp][e['wb']].update(e.get('months') or [])
    os.makedirs(P('water', 'kg'), exist_ok=True)
    json.dump({'built': TODAY, 'licence': 'DipMapper ontology. Water bodies: Natural Earth (public domain) with Wikidata IDs; places: OpenStreetMap contributors (ODbL); bathing waters: EEA (CC BY 4.0)',
               'entities': reg}, open(P('water', 'kg', 'entities.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    json.dump({'built': TODAY, 'waterbodies': wbs}, open(P('water', 'kg', 'waterbodies.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'), default=list)
    write_schema()
    # ---------------- water-body pages ----------------
    import curate_osm; curate_osm.R = R
    for d in ('seas', 'lakes', 'rivers'):
        os.makedirs(P(d), exist_ok=True)
        for f in glob.glob(P(d, '*.html')):
            if os.path.basename(f) != 'index.html' and '/' + d + '/' + os.path.basename(f)[:-5] not in {url(i) for i in pages}: os.remove(f)
    hub = []
    for i in sorted(pages, key=lambda i: -pages[i]):
        desc = [i]; k_ = 0
        while k_ < len(desc):
            desc += [j for j, pj in parent.items() if pj == desc[k_] and j not in desc]; k_ += 1
        allm = [e for j in desc for e in mem.get(j, [])]
        hub.append(render_wb(G, i, url, allm, bw.get(i), cur.get(i, {}), temps.get(i), parent, borders, pages, spw, curate_osm))
    render_hub(G, hub, curate_osm)
    n_onto = place_blocks(G, ents, url, pages, parent, spw)
    n_bc = breadcrumbs()
    try:   # the ontology page names the new layer and its open files
        f = P('water-ontology.html'); h = open(f, encoding='utf8').read(); h = re.sub(r'<!--dmOntoNew-->.*?<!--/dmOntoNew-->', '', h, flags=re.S)
        blk = ('<!--dmOntoNew--><section class="obB"><h2>%s Water bodies: the backbone of the ontology</h2><p>Since version 25.1 every town guide, spot guide, fishing water, highlight, wildlife season, event and Ramsar wetland – %s entities in all – is joined to the sea, gulf, bay, strait, lake or river it lies on (%s water bodies, outlines from Natural Earth with Wikidata identifiers), and water bodies are joined to the seas and oceans they belong to. '
               '%s of them have their own page: <a href="/water-bodies">Seas, lakes and rivers</a>. The schema is published as <a href="/water/kg/ontology.jsonld">ontology.jsonld</a> and the entity registry as <a href="/water/kg/entities.json">entities.json</a>, both rebuilt every night.</p></section><!--/dmOntoNew-->') % (ic('wave'), format(len(reg), ','), format(len(wbs), ','), len(pages))
        k = h.rfind('</main>')
        if k > 0: open(f, 'w', encoding='utf8').write(h[:k] + blk + h[k:])
    except Exception as e: print('ontology page note skipped:', str(e)[:80])
    print('ontology: %d entities, %d water bodies linked, %d water-body pages, %d pages with "where it belongs", %d breadcrumbs added (%.0fs)' % (len(reg), len(wbs), len(pages), n_onto, n_bc, time.time() - t0))
    return len(pages)

PLURAL = {'Town guide': 'Town guides', 'Where to swim': 'Where to swim', 'Highlight': 'Highlights', 'Event': 'Events', 'Ramsar wetland': 'Ramsar wetlands', 'Atlas feature': 'Atlas features', 'Fishing water': 'Fishing waters', 'Surf spot': 'Surf spots', 'Kite spot': 'Kite spots', 'Windsurf spot': 'Windsurf spots', 'Sailing area': 'Sailing areas', 'Wildlife encounter': 'Wildlife encounters', 'Wildlife season': 'Wildlife seasons'}
FGRP = {'pred': ('Predators', 'asp pike perch zander walleye muskellunge largemouth-bass smallmouth-bass peacock-bass huchen giant-snakehead dorado-river murray-cod barramundi catfish'),
        'trout': ('Trout, char and grayling', 'brown-trout brown-trout-south rainbow-trout rainbow-trout-south sea-trout char arctic-char-na lake-trout lake-trout-na grayling yamame ayu whitefish steelhead'),
        'salmon': ('Salmon', 'atlantic-salmon chinook coho sockeye steelhead sea-trout huchen'),
        'carp': ('Carp and coarse fish', 'carp tench bream white-bream roach barbel chub mekong-catfish'),
        'night': ('Night fishing', 'catfish eel burbot'),
        'coastal': ('Coastal sea fish', 'sea-bass gilthead dentex red-mullet garfish mackerel horse-mackerel bluefish striped-bass red-drum kob mulloway leerfish kahawai wrasse japanese-seabass red-seabream nz-snapper snapper-red black-sea-bass shad-elf'),
        'bottom': ('Bottom fish', 'cod atlantic-cod-arctic pacific-cod halibut atlantic-halibut ling lingcod saithe plaice grouper hamour sablefish whiting pollack flathead'),
        'pelagic': ('Offshore and big game', 'blue-marlin sailfish bluefin yellowfin wahoo mahi-mahi giant-trevally roosterfish amberjack barracuda cobia kingfish queenfish yellowtail-sa mackerel-sa'),
        'flats': ('Flats fishing', 'bonefish permit tarpon snook barracuda')}
_FN = {}
def fname(sl):
    if sl not in _FN:
        try: _FN[sl] = h1(open(P('fish', sl + '.html'), encoding='utf8').read()) or sl
        except Exception: _FN[sl] = sl.replace('-', ' ').capitalize()
    return _FN[sl]
TYPEICON = {'Town': ('city', 'Town guide'), 'KiteSpot': ('wind', 'Kite spot'), 'WindsurfSpot': ('wind', 'Windsurf spot'), 'SurfSpot': ('surf', 'Surf spot'), 'SailingArea': ('boat', 'Sailing area'),
            'FishingWater': ('fish', 'Fishing water'), 'Experience': ('star', 'Highlight'), 'WildlifeEncounter': ('whale', 'Wildlife encounter'), 'WildlifeSpot': ('binoculars', 'Wildlife season'),
            'Event': ('calendar', 'Event'), 'Wetland': ('leaf', 'Ramsar wetland'), 'WaterFeature': ('pin', 'Atlas feature'), 'SwimCity': ('swim', 'Where to swim')}
CURLAB = {'swim': 'beaches and bathing places', 'marina': 'marinas', 'dive-site': 'dive sites', 'dive-centre': 'dive centres', 'surf': 'surf spots', 'kite-wind': 'kite and windsurf spots', 'sailing': 'sailing clubs',
          'paddle-row': 'paddling and rowing places', 'boat-rental': 'boat rentals', 'ferry': 'ferry piers', 'fish-food': 'fish restaurants', 'lighthouse': 'lighthouses', 'wreck': 'wrecks', 'pier': 'piers',
          'slipway': 'slipways', 'fishing': 'fishing places', 'island': 'islands', 'bay': 'bays', 'cape': 'capes', 'waterfall': 'waterfalls', 'thermal': 'thermal baths', 'spring': 'springs', 'pool': 'pools',
          'waterpark': 'water parks', 'water-eat': 'waterfront restaurants', 'water-bar': 'waterfront bars', 'water-stay': 'waterfront stays', 'viewpoint': 'viewpoints', 'aquarium': 'aquariums', 'wake': 'wake parks',
          'wildlife': 'wildlife places', 'castle': 'waterside castles', 'cave': 'sea caves', 'sauna': 'saunas', 'ice': 'ice rinks', 'shop': 'water-sports shops', 'putin': 'put-ins'}
SCHEMA_T = {'lake': 'LakeBodyOfWater', 'river': 'RiverBodyOfWater', 'ocean': 'OceanBodyOfWater'}
def wbtype(k): return SCHEMA_T.get(k, 'SeaBodyOfWater')
def kindword(b, parent_name=None):
    k = KINDLAB.get(b['k'], 'Water body').lower()
    return k

def render_wb(G, i, url, mem, bw, cur, temps, parent, borders, pages, spw, curate_osm):
    b = G.B[i]; u = url(i); name = b['n']
    by = collections.defaultdict(list)
    for e in mem: by[e['type']].append(e)
    cc = collections.Counter(e['cc'] for e in mem if e.get('cc'))
    if bw: cc.update(bw['cc'])
    countries = [c for c, _ in cc.most_common(60) if c]
    par = G.B[parent[i]] if i in parent else None
    # map points
    pts = []; cats = []
    def addcat(k, lab, col, icn):
        if k not in [c[0] for c in cats]: cats.append([k, lab, col, icn])
    for t, (icn, lab) in TYPEICON.items():
        L = by.get(t, [])
        if t == 'WaterFeature': L = L[:400]
        if not L: continue
        col = {'Town': '#0b6e7f', 'FishingWater': '#b45309', 'Experience': '#7c3aed', 'WildlifeEncounter': '#6741d9', 'WildlifeSpot': '#6741d9', 'Event': '#c2410c', 'Wetland': '#4d7c0f', 'WaterFeature': '#0891b2', 'SwimCity': '#0e7490'}.get(t, '#1d4ed8')
        addcat(t, lab, col, icn)
        for e in L:
            if e.get('url'): pts.append([e['name'], e['la'], e['lo'], e['url'], t, e.get('note') or lab, None, e.get('cc') or ''])
    mapf = 'water/kg/wb/%s.json' % b['slug']
    os.makedirs(P('water', 'kg', 'wb'), exist_ok=True)
    json.dump({'pts': pts, 'cats': cats, 'ic': 'wave', 'col': '#0b6e7f'}, open(P(mapf), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    facts = []
    facts.append(('Type', KINDLAB.get(b['k'], 'Water body') + (' · part of <a href="%s">%s</a>' % (url(parent[i]), E(par['n'])) if par and parent[i] in pages else (' · part of %s' % E(par['n']) if par else ''))))
    if countries: facts.append(('Shores in', ' '.join('<span class="obC">%s %s</span>' % (flag(c), E(ccname(c))) for c in countries[:8])))
    if bw and bw['n']:
        n = bw['n']; ex = bw['E']; yr = bw['y']
        facts.append(('Official bathing waters', '%d sites · %d%% rated excellent%s · source: EEA' % (n, round(100 * ex / n), (' in %s' % yr) if yr else '')))
    if temps:
        t = round(sum(x for x, _ in temps) / len(temps)); d = max(x for _, x in temps)
        facts.append(('Sea temperature now', '%d °C (mean of %d coastal readings, %s · NOAA Coral Reef Watch)' % (t, len(temps), d)))
    if cur:
        top = sorted(cur.items(), key=lambda x: -x[1])[:8]
        facts.append(('Mapped on its shores', ', '.join('%s %s' % (format(n, ','), CURLAB.get(k, k)) for k, n in top) + ' · OpenStreetMap'))
    if b.get('q'): facts.append(('Reference', '<a href="https://www.wikidata.org/wiki/%s" rel="noopener">Wikidata %s</a> · outline: Natural Earth' % (b['q'], b['q'])))
    nb = [G.B[j] for j, _ in borders.get(i, collections.Counter()).most_common(8) if j in pages and j != parent.get(i)]
    if nb: facts.append(('Borders', ', '.join('<a href="%s">%s</a>' % (url(j['i']), E(j['n'])) for j in nb)))
    fh = ''.join('<div class="obF"><dt>%s</dt><dd>%s</dd></div>' % (E(k), v) for k, v in facts)
    def cards(t, L, sub=lambda e: ''):
        if not L: return ''
        icn, lab = TYPEICON[t]
        return '<div class="obS"><h3>%s %s <small>%d</small></h3><ul class="obL">%s</ul></div>' % (ic(icn), E(PLURAL.get(lab, lab)), len(L), ''.join('<li>%s<a href="%s">%s</a>%s</li>' % (flag(e.get('cc')), E(e['url']), E(e['name']), ('<span>%s</span>' % E(sub(e))) if sub(e) else '') for e in sorted(L, key=lambda e: e['name'])[:60] if e.get('url')))
    sp_here = []
    for sp, d in spw.items():
        if i in d: sp_here.append((sp, sorted(d[i])))
    def mstrip(ms): return '<span class="hlM">%s</span>' % ''.join('<i class="%s">%s</i>' % ('on' if k + 1 in ms else '', MS[k]) for k in range(12))
    species = ''
    if sp_here:
        species = '<div class="obS"><h3>%s Wildlife seen here <small>%d</small></h3><ul class="obL obSp">%s</ul></div>' % (ic('whale'), len(sp_here), ''.join('<li><a href="/wildlife-species-%s">%s</a>%s</li>' % (E(sp), E(sp.replace('-', ' ').capitalize()), mstrip(ms)) for sp, ms in sorted(sp_here)[:40] if os.path.exists(P('wildlife-species-%s.html' % sp))))
    kids = [G.B[j] for j, pj in parent.items() if pj == i and j in pages]
    kidsec = ('<div class="obS"><h3>%s Its gulfs, bays and straits <small>%d</small></h3><ul class="obL">%s</ul></div>' % (ic('wave'), len(kids), ''.join('<li><a href="%s">%s</a><span>%s</span></li>' % (url(k['i']), E(k['n']), KINDLAB.get(k['k'], '')) for k in sorted(kids, key=lambda k: k['n'])))) if kids else ''
    sec = kidsec + ''.join([cards('Town', by.get('Town', []), lambda e: e.get('note', '')), cards('SwimCity', by.get('SwimCity', [])),
                   cards('SurfSpot', by.get('SurfSpot', [])), cards('KiteSpot', by.get('KiteSpot', []) + by.get('WindsurfSpot', [])), cards('SailingArea', by.get('SailingArea', [])),
                   cards('FishingWater', by.get('FishingWater', [])), species, cards('WildlifeEncounter', by.get('WildlifeEncounter', []), lambda e: ''.join(MS[m - 1] for m in e.get('months', []))),
                   cards('Experience', by.get('Experience', [])), cards('Event', by.get('Event', []), lambda e: e.get('when', '')),
                   ('<div class="obS"><h3>%s Ramsar wetlands <small>%d</small></h3><ul class="obL">%s</ul></div>' % (ic('leaf'), len(by['Wetland']), ''.join('<li>%s<a href="https://www.wikidata.org/wiki/%s" rel="noopener">%s</a></li>' % (flag(e['cc']), E(e['qid']), E(e['name'])) for e in sorted(by['Wetland'], key=lambda e: e['name'])[:40]))) if by.get('Wetland') else '',
                   cards('WaterFeature', by.get('WaterFeature', []), lambda e: e.get('kind', '').capitalize())])
    kw = KINDLAB.get(b['k'], 'Water body').lower()
    n_t = len(by.get('Town', [])); n_all = len([e for e in mem if e['type'] != 'WaterFeature'])
    def andlist(cn): return cn[0] if len(cn) == 1 else ', '.join(cn[:-1]) + ' and ' + cn[-1]
    THE = {'Netherlands', 'United States', 'United Kingdom', 'Philippines', 'Bahamas', 'Maldives', 'Seychelles', 'Dominican Republic', 'United Arab Emirates', 'Czech Republic', 'Czechia', 'Comoros', 'Marshall Islands', 'Solomon Islands', 'Cayman Islands', 'Faroe Islands'}
    cn = [('the ' + ccname(c)) if ccname(c) in THE else ccname(c) for c in countries[:4]]; more = len(countries) - 4
    tail = ((andlist(cn) if more <= 0 else ', '.join(cn) + ' and %d more %s' % (more, 'country' if more == 1 else 'countries'))) if cn else ''
    nm = ('the ' + name) if b['grp'] != 'lakes' and not name.lower().startswith(('lake ', 'lago ', 'loch ')) else name
    if b['grp'] == 'lakes': lede = '%s lies %s%s' % (E(nm), 'in ' if len(countries) <= 1 else 'between ', E(tail) if tail else 'inland')
    elif b['grp'] == 'rivers': lede = '%s flows through %s' % (E(nm[:1].upper() + nm[1:]), E(tail)) if tail else E(nm[:1].upper() + nm[1:])
    else:
        lede = E(nm[:1].upper() + nm[1:]) + ((' is part of the %s' % E(par['n'])) if par else '')
        if tail: lede += (' and touches ' if par else ' touches ') + E(tail)
    lede += '.'
    if n_all: lede += ' DipMapper joins %d of its guides and places to it%s.' % (n_all, (' – %d of them town guides' % n_t) if n_t else '')
    css = ('<style>.obG{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:10px 18px;margin:14px 0 22px;padding:0}.obF{background:#fff;border:1px solid #dcebe8;border-radius:16px 4px 16px 4px;padding:10px 14px}'
           '.obF dt{font-size:.78rem;text-transform:uppercase;letter-spacing:.06em;color:#0b6e7f;font-weight:700}.obF dd{margin:4px 0 0;font-size:.95rem;color:#1e293b}.obC{display:inline-flex;gap:4px;align-items:center;margin:0 8px 4px 0}'
           '.obW{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr));gap:14px}.obS{background:#fff;border:1px solid #dcebe8;border-radius:18px 4px 18px 4px;padding:14px 16px}.obS h3{margin:0 0 8px;font-size:1.02rem;display:flex;gap:6px;align-items:center}'
           '.obS h3 small{color:#64748b;font-weight:600}.obL{list-style:none;margin:0;padding:0;columns:1}.obL li{display:flex;gap:6px;align-items:center;flex-wrap:wrap;padding:4px 0;border-top:1px solid #eef4f3;font-size:.93rem}.obL li span{color:#64748b;font-size:.84rem;flex-basis:100%}'
           '.obSp li span.hlM{flex-basis:auto;margin-left:auto}.obSp .hlM i{width:14px;height:16px;font:700 9px/16px Manrope,system-ui,sans-serif}</style>')
    body = css + ('<nav class="dmCrumb" aria-label="Breadcrumb"><a href="/">DipMapper</a> › <a href="/water-bodies">Seas, lakes and rivers</a> › %s</nav><h1>%s</h1>'
                  '<section class="dmTabMap" data-src="/%s" aria-label="Map: %s"><div class="tmHd"><h2>%s Everything DipMapper links to the %s</h2><p>Towns, spot guides, fishing waters, wildlife seasons, highlights, events and wetlands – tap a dot.</p></div><div class="tmMap" role="region" aria-label="Map: %s"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>'
                  '<p class="lede">%s</p><dl class="obG">%s</dl><div class="obW">%s</div>'
                  '<p class="chSrc">Background: outline and name from Natural Earth (public domain)%s; places from OpenStreetMap contributors (ODbL) and DipMapper\'s own guides; bathing waters from the European Environment Agency (CC BY 4.0); sea temperature from NOAA Coral Reef Watch. Places are assigned to the nearest water body on the map (within 25 km of the sea, 2.5 km of a lake or 1 km of a river), so a town between two seas appears on the closer one. Built %s.</p>') % (
        E(name), E(name), mapf, E(name), ic('map'), E(kw), E(name), lede, fh, sec, (' and Wikidata %s' % b['q']) if b.get('q') else '', TODAY)
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': wbtype(b['k']), '@id': SITE + u + '#water', 'name': name, 'url': SITE + u, 'sameAs': ['https://www.wikidata.org/wiki/' + b['q']] if b.get('q') else [],
           'containedInPlace': ({'@type': wbtype(par['k']), 'name': par['n'], '@id': SITE + url(parent[i]) + '#water'} if par and parent[i] in pages else ({'@type': wbtype(par['k']), 'name': par['n']} if par else None)),
           'containsPlace': [{'@type': 'Place', 'name': e['name'], 'url': SITE + e['url']} for e in by.get('Town', [])[:30]]},
          {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'DipMapper', 'item': SITE + '/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Seas, lakes and rivers', 'item': SITE + '/water-bodies'}, {'@type': 'ListItem', 'position': 3, 'name': name, 'item': SITE + u}]}]}
    if not ld['@graph'][0]['containedInPlace']: del ld['@graph'][0]['containedInPlace']
    desc = ('%s: %s%s – towns, spot guides, fishing waters, wildlife seasons, official bathing waters%s on one map.' % (name, KINDLAB.get(b['k'], 'water body').lower(), (' of the ' + par['n']) if par else '', ' and today\'s sea temperature' if temps else ''))[:165]
    curate_osm.page(u.lstrip('/') + '.html', '%s – towns, beaches, wildlife and water quality' % name if len(name) < 34 else name + ' – places, wildlife, water quality', desc, body, ld)
    return (name, b['k'], u, b.get('q'), len(mem), countries[:3], G.B[i].get('c'))

def render_hub(G, hub, curate_osm):
    pts = [[n, c[0], c[1], u, ('lake' if k == 'lake' else 'river' if k == 'river' else 'sea'), '%s · %d linked' % (KINDLAB.get(k, 'Water body'), m), None, ''] for n, k, u, q, m, cs, c in hub if c]
    json.dump({'pts': pts, 'cats': [['sea', 'Seas, gulfs and bays', '#0b6e7f', 'wave'], ['lake', 'Lakes', '#0891b2', 'drop'], ['river', 'Rivers', '#1d4ed8', 'river']], 'ic': 'wave', 'col': '#0b6e7f'},
              open(P('water', 'kg', 'wb-index.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    rows = {'sea': [], 'lake': [], 'river': []}
    for n, k, u, q, m, cs, c in hub: rows['lake' if k == 'lake' else 'river' if k == 'river' else 'sea'].append('<li>%s<a href="%s">%s</a><span>%s · %d linked places</span></li>' % (''.join(flag(x) for x in cs), u, E(n), KINDLAB.get(k, ''), m))
    body = ('<style>.obL{list-style:none;margin:0;padding:0}.obL li{display:flex;gap:6px;align-items:center;flex-wrap:wrap;padding:5px 0;border-top:1px solid #eef4f3}.obL li span{color:#64748b;font-size:.85rem;margin-left:auto}.obW{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%%,330px),1fr));gap:14px}.obS{background:#fff;border:1px solid #dcebe8;border-radius:18px 4px 18px 4px;padding:14px 16px}</style>'
            '<nav class="dmCrumb" aria-label="Breadcrumb"><a href="/">DipMapper</a> › Seas, lakes and rivers</nav><h1>Seas, lakes and rivers</h1>'
            '<section class="dmTabMap" data-src="/water/kg/wb-index.json" aria-label="Map: water bodies"><div class="tmHd"><h2>%s The water bodies of the DipMapper ontology</h2><p>Each one joins the towns, spots, fishing waters, wildlife seasons, bathing waters and events on its shores.</p></div><div class="tmMap" role="region" aria-label="Map: water bodies"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>'
            '<p class="lede">Every place on DipMapper belongs to a water body. These pages show what each sea, gulf, lake and river holds – from town guides and surf spots to whale seasons, official water quality and today\'s sea temperature – so you can plan by the water itself, not by a list of places.</p>'
            '<div class="obW"><div class="obS"><h2>%s Seas, gulfs and bays</h2><ul class="obL">%s</ul></div><div class="obS"><h2>%s Lakes</h2><ul class="obL">%s</ul></div><div class="obS"><h2>%s Rivers</h2><ul class="obL">%s</ul></div></div>'
            '<p class="chSrc">Background: water-body outlines and names from Natural Earth (public domain) with Wikidata identifiers; how the ontology is built: <a href="/water-ontology">water ontology</a>.</p>') % (
        ic('map'), ic('wave'), ''.join(rows['sea']), ic('drop'), ''.join(rows['lake']), ic('river'), ''.join(rows['river']))
    curate_osm.page('water-bodies.html', 'Seas, lakes and rivers – the water bodies behind every place', 'Every sea, gulf, lake and river DipMapper covers, each with its towns, spots, fishing waters, wildlife seasons, bathing-water quality and sea temperature.', body,
                    {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Seas, lakes and rivers', 'url': SITE + '/water-bodies'})

def place_blocks(G, ents, url, pages, parent, spw):
    """'Where it belongs' block + linked JSON-LD on detail pages."""
    n = 0
    byid = {}
    for e in ents: byid.setdefault(e['type'], []).append(e)
    files = {}
    for e in ents:
        if e['type'] in ('Town', 'KiteSpot', 'WindsurfSpot', 'SurfSpot', 'SailingArea', 'FishingWater', 'Experience') and e.get('url'):
            files[P(e['url'].lstrip('/') + '.html')] = e
    near_town = {}
    towns = byid.get('Town', [])
    for path, e in files.items():
        if not os.path.exists(path): continue
        rows = []; ldx = {'@context': 'https://schema.org', '@type': 'Place', '@id': SITE + e['url'] + '#place', 'name': e['name'], 'geo': {'@type': 'GeoCoordinates', 'latitude': round(e['la'], 5), 'longitude': round(e['lo'], 5)}}
        wb = e.get('wb'); within = []
        if wb is not None:
            b = G.B[wb]; link = ('<a href="%s">%s</a>' % (url(wb), E(b['n']))) if wb in pages else E(b['n'])
            pp = parent.get(wb); pl = ''
            if pp is not None: pl = ' · part of ' + (('<a href="%s">%s</a>' % (url(pp), E(G.B[pp]['n']))) if pp in pages else E(G.B[pp]['n']))
            rows.append((ic('wave'), 'Lies on', '%s <span class="obK">%s</span>%s' % (link, KINDLAB.get(b['k'], ''), pl)))
            node = {'@type': wbtype(b['k']), 'name': b['n']}
            if wb in pages: node['@id'] = SITE + url(wb) + '#water'
            if b.get('q'): node['sameAs'] = 'https://www.wikidata.org/wiki/' + b['q']
            within.append(node)
        if e['type'] == 'Town' or e['type'] in ('KiteSpot', 'WindsurfSpot', 'SurfSpot', 'SailingArea'):
            if not hasattr(place_blocks, 'ST'):
                place_blocks.ST = J('water/swimtemp.json', {}) or {}; place_blocks.SC = J('water/swimclim.json', {}) or {}
                place_blocks.SW = [x for x in ents if x['type'] == 'SwimCity' and x['url'] in place_blocks.ST]
            c = min(((km(e['la'], e['lo'], x['la'], x['lo']), x) for x in place_blocks.SW if x.get('wb') == e.get('wb')), default=None, key=lambda z: z[0])
            if c and c[0] <= 20:
                v = place_blocks.ST[c[1]['url']]; cl = place_blocks.SC.get(c[1]['url'])
                if isinstance(v, dict) and v.get('t') is not None and v.get('d'):
                    mo = int(v['d'][-1][0][5:7]); dd_ = v['d'][-1][0]; txt = '<b>%s °C</b> now <span class="obK">(%d %s, satellite reading %s)</span>' % (round(v['t']), int(dd_[8:10]), MN3[int(dd_[5:7]) - 1], ('%d km away' % round(c[0])) if c[0] >= 1 else 'here')
                    if cl and cl.get('m') and len(cl['m']) == 12: txt += ' · %s average %s °C <span class="obK">(%d–%d)</span>' % (['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][mo - 1], round(cl['m'][mo - 1]), cl['y'][0], cl['y'][1])
                    txt += ' · <a href="%s">where to swim</a> <span class="obK">· NOAA Coral Reef Watch</span>' % E(c[1]['url'])
                    rows.append((ic('drop'), 'Sea temperature', txt))
        cc = e.get('cc') or ''
        if not cc:
            t = min(((km(e['la'], e['lo'], x['la'], x['lo']), x) for x in towns), default=None, key=lambda z: z[0])
            if t and t[0] < 60: cc = t[1]['cc']
        if cc:
            rows.append((ic('flag'), 'Country', '%s %s' % (flag(cc), E(ccname(cc))))); within.append({'@type': 'Country', 'name': ccname(cc)})
        if within: ldx['containedInPlace'] = within
        # same water, other kinds of guide (meaningful: shares the water body), nearest first
        if wb is not None:
            same = [x for x in ents if x.get('wb') == wb and x is not e and x['type'] in ('Town', 'SwimCity', 'KiteSpot', 'WindsurfSpot', 'SurfSpot', 'SailingArea', 'FishingWater', 'Experience', 'WildlifeEncounter', 'Event') and x.get('url')]
            same = [x for x in same if km(e['la'], e['lo'], x['la'], x['lo']) <= 250]
            same.sort(key=lambda x: km(e['la'], e['lo'], x['la'], x['lo']))
            grp = collections.OrderedDict()
            for x in same:
                lab = TYPEICON[x['type']][1]
                if len(grp.setdefault(lab, [])) < 4: grp[lab].append(x)
            for lab, L in list(grp.items())[:8]:
                icn = [v[0] for k, v in TYPEICON.items() if v[1] == lab][0]
                rows.append((ic(icn), PLURAL.get(lab, lab) + ' on the same water', ', '.join('<a href="%s">%s</a> <span class="obK">%d km</span>' % (E(x['url']), E(x['name']), round(km(e['la'], e['lo'], x['la'], x['lo']))) for x in L)))
            sps = sorted((sp, sorted(d[wb])) for sp, d in spw.items() if wb in d and os.path.exists(P('wildlife-species-%s.html' % sp)))
            if sps: rows.append((ic('whale'), 'Wildlife on this water', ', '.join('<a href="/wildlife-species-%s">%s</a> <span class="obK">%s</span>' % (sp, E(sp.replace('-', ' ').capitalize()), ''.join(MS[m - 1] for m in ms)) for sp, ms in sps[:8])))
        if e['type'] == 'FishingWater' and e.get('groups'):
            parts = []
            for g in e['groups']:
                if g not in FGRP: continue
                lab, sps = FGRP[g]
                L = [x for x in sps.split() if os.path.exists(P('fish', x + '.html'))][:5]
                parts.append('<b>%s</b> <span class="obK">guides:</span> %s' % (E(lab), ', '.join('<a href="/fish/%s">%s</a>' % (x, E(fname(x))) for x in L)))
            if parts: rows.insert(2 if len(rows) >= 2 else len(rows), (ic('fish'), 'Known for', '<br>'.join(parts) + '<br><span class="obK">Species guides for each group – the rules and the fish of this water are on this page.</span>'))
        if not rows:
            s0 = open(path, encoding='utf8').read(); s1 = re.sub(r'<!--dmOnto-->.*?<!--/dmOnto-->', '', s0, flags=re.S)
            if s1 != s0: open(path, 'w', encoding='utf8').write(s1); n += 1
            continue
        blk = ('<!--dmOnto--><section class="obB" data-dm-section="Overview" aria-label="Where it belongs"><h2>%s Where it belongs</h2><dl>%s</dl><p class="obN">From the DipMapper ontology: every guide is joined to its water body and country; links share the same water. <a href="/water-bodies">All seas, lakes and rivers</a></p></section>'
               '<style>.obB{margin:28px 0;padding:16px 18px;background:#f4faf9;border:1px solid #dcebe8;border-radius:18px 4px 18px 4px}.obB h2{display:flex;gap:8px;align-items:center;margin:0 0 10px;font-size:1.15rem}.obB dl{margin:0;display:grid;gap:8px}'
               '.obB dl div{display:grid;grid-template-columns:minmax(150px,220px) 1fr;gap:10px;align-items:start}.obB dt{display:flex;gap:6px;align-items:center;font-weight:700;color:#0b4f5c;font-size:.9rem}.obB dd{margin:0;font-size:.93rem}.obK{color:#64748b;font-size:.82rem}.obN{margin:10px 0 0;font-size:.82rem;color:#64748b}'
               '@media(max-width:640px){.obB dl div{grid-template-columns:1fr;gap:2px}}</style>'
               '<script type="application/ld+json" data-dm="onto">%s</script><!--/dmOnto-->') % (ic('compass'), ''.join('<div><dt>%s %s</dt><dd>%s</dd></div>' % (i_, E(k), v) for i_, k, v in rows), json.dumps(ldx, ensure_ascii=False, separators=(',', ':')))
        s = open(path, encoding='utf8').read()
        s2 = re.sub(r'<!--dmOnto-->.*?<!--/dmOnto-->', '', s, flags=re.S)
        if '<!--dm-chapter-->' in s2 and False: pass
        k = s2.rfind('</main>')
        if k < 0: continue
        s2 = s2[:k] + blk + s2[k:]
        if s2 != s: open(path, 'w', encoding='utf8').write(s2); n += 1
    # fish species pages: the fishing waters known for its group, and the water bodies they lie on
    fws = [e for e in ents if e['type'] == 'FishingWater']
    for path in glob.glob(P('fish', '*.html')):
        sl = os.path.basename(path)[:-5]
        if sl == 'index': continue
        gs = [g for g, (lab, sps) in FGRP.items() if sl in sps.split()]
        if not gs: continue
        L = [e for e in fws if set(e.get('groups', [])) & set(gs)]
        if not L: continue
        bywb = collections.Counter(G.B[e['wb']]['i'] for e in L if e.get('wb') is not None)
        rows = ''.join('<li><a href="%s">%s</a>%s</li>' % (E(e['url']), E(e['name']), (' <span class="obK">%s</span>' % E(G.B[e['wb']]['n'])) if e.get('wb') is not None else '') for e in sorted(L, key=lambda e: e['name'])[:24])
        wbl = ', '.join(('<a href="%s">%s</a>' % (url(i), E(G.B[i]['n'])) if i in pages else E(G.B[i]['n'])) + ' <span class="obK">%d</span>' % n for i, n in bywb.most_common(10))
        blk = ('<!--dmOnto--><section class="obB" data-dm-section="Overview" aria-label="Where to fish for it"><h2>%s Fishing waters for this group</h2><p>%s – %d waters in our fishing register are known for this group of fish%s.</p><ul class="obWL">%s</ul><p class="obN">From the DipMapper ontology: fishing waters are tagged by the groups of fish they are known for; whether this exact species lives there, and the local rules, are on each water\'s page.</p></section>'
               '<style>.obB{margin:28px 0;padding:16px 18px;background:#f4faf9;border:1px solid #dcebe8;border-radius:18px 4px 18px 4px}.obB h2{display:flex;gap:8px;align-items:center;margin:0 0 10px;font-size:1.15rem}.obWL{list-style:none;margin:0;padding:0;columns:2 260px}.obWL li{padding:4px 0;break-inside:avoid}.obK{color:#64748b;font-size:.82rem}.obN{margin:10px 0 0;font-size:.82rem;color:#64748b}</style><!--/dmOnto-->') % (
            ic('fish'), ' and '.join(E(FGRP[g][0]) for g in gs), len(L), ('; most lie on ' + wbl) if wbl else '', rows)
        s0 = open(path, encoding='utf8').read(); s2 = re.sub(r'<!--dmOnto-->.*?<!--/dmOnto-->', '', s0, flags=re.S); k = s2.rfind('</main>')
        if k > 0:
            s2 = s2[:k] + blk + s2[k:]
            if s2 != s0: open(path, 'w', encoding='utf8').write(s2); n += 1
    # species pages: the waters where the animal is seen, with months
    for path in glob.glob(P('wildlife-species-*.html')):
        sp = os.path.basename(path)[len('wildlife-species-'):-5]
        d = spw.get(sp)
        if not d: continue
        rows = []
        for wb, ms in sorted(d.items(), key=lambda x: G.B[x[0]]['n']):
            b = G.B[wb]; link = ('<a href="%s">%s</a>' % (url(wb), E(b['n']))) if wb in pages else E(b['n'])
            rows.append('<li>%s <span class="obK">%s</span><span class="hlM">%s</span></li>' % (link, KINDLAB.get(b['k'], ''), ''.join('<i class="%s">%s</i>' % ('on' if k + 1 in ms else '', MS[k]) for k in range(12))))
        blk = ('<!--dmOnto--><section class="obB" data-dm-section="Overview" aria-label="Where it is seen"><h2>%s The waters where it is seen</h2><ul class="obWL">%s</ul><p class="obN">From the DipMapper ontology: each wildlife season and encounter is joined to the sea, lake or river it lies on; months as published by the operators and authorities named on those pages. <a href="/water-bodies">All seas, lakes and rivers</a></p></section>'
               '<style>.obB{margin:28px 0;padding:16px 18px;background:#f4faf9;border:1px solid #dcebe8;border-radius:18px 4px 18px 4px}.obB h2{display:flex;gap:8px;align-items:center;margin:0 0 10px;font-size:1.15rem}.obWL{list-style:none;margin:0;padding:0}.obWL li{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:5px 0;border-top:1px solid #e3efed}.obWL .hlM{margin-left:auto}.obWL .hlM i{width:15px;height:17px;font:700 9px/17px Manrope,system-ui,sans-serif}.obK{color:#64748b;font-size:.82rem}.obN{margin:10px 0 0;font-size:.82rem;color:#64748b}</style><!--/dmOnto-->') % (ic('wave'), ''.join(rows))
        s0 = open(path, encoding='utf8').read(); s2 = re.sub(r'<!--dmOnto-->.*?<!--/dmOnto-->', '', s0, flags=re.S); k = s2.rfind('</main>')
        if k > 0:
            s2 = s2[:k] + blk + s2[k:]
            if s2 != s0: open(path, 'w', encoding='utf8').write(s2); n += 1
    return n

def breadcrumbs():
    """BreadcrumbList JSON-LD from the visible breadcrumb, on pages that show one but carry none."""
    n = 0
    for f in glob.glob(P('**', '*.html'), recursive=True):
        rel = os.path.relpath(f, R)
        if rel.startswith(('_tools', '.git', 'node_modules', 'vendor')): continue
        s = open(f, encoding='utf8', errors='surrogateescape').read()
        if 'BreadcrumbList' in s or 'noindex' in s[:5000]: continue
        m = re.search(r'<(nav|p) class="(?:dmCrumb|crumb)"[^>]*>(.*?)</\1>', s, re.S)
        if not m: continue
        parts = [x.strip() for x in re.split(r'›|&rsaquo;', m.group(2)) if x.strip()]
        items = []
        for x in parts:
            a = re.search(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', x)
            if a: items.append((html.unescape(re.sub(r'<[^>]+>', '', a.group(2))).strip(), a.group(1)))
            else: items.append((html.unescape(re.sub(r'<[^>]+>', '', x)).strip(), None))
        can = re.search(r'<link rel="canonical" href="([^"]+)"', s)
        if len(items) < 2 or not can: continue
        el = []
        for k, (nm, href) in enumerate(items):
            if not nm: continue
            it = {'@type': 'ListItem', 'position': len(el) + 1, 'name': nm}
            it['item'] = (SITE + href if href and href.startswith('/') else href) if href else can.group(1)
            el.append(it)
        ld = '<script type="application/ld+json" data-dm="crumb">%s</script>' % json.dumps({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': el}, ensure_ascii=False, separators=(',', ':'))
        k = s.find('</head>')
        if k < 0: continue
        open(f, 'w', encoding='utf8', errors='surrogateescape').write(s[:k] + ld + s[k:]); n += 1
    return n

def write_schema():
    cls = [('WaterBody', 'BodyOfWater', 'Ocean, sea, gulf, bay, strait, sound, channel, lagoon, fjord, lake or river (Natural Earth, Wikidata)'),
           ('Country', 'Country', 'Sovereign country or territory'), ('Town', 'TouristDestination', 'Waterfront town guide'), ('SwimCity', 'Place', 'Where-to-swim city page'),
           ('SurfSpot', 'SportsActivityLocation', 'Surf spot guide'), ('KiteSpot', 'SportsActivityLocation', 'Kite spot guide'), ('WindsurfSpot', 'SportsActivityLocation', 'Windsurf spot guide'),
           ('SailingArea', 'SportsActivityLocation', 'Sailing area guide'), ('FishingWater', 'Place', 'Fishing water'), ('Experience', 'TouristAttraction', 'Hand-picked highlight'),
           ('WildlifeEncounter', 'TouristAttraction', 'Responsible in-water or boat encounter with an authority'), ('WildlifeSpot', 'Place', 'Place and months where a species is seen'),
           ('Species', 'Taxon', 'Fish or wildlife species'), ('Event', 'Event', 'Water event or festival'), ('Wetland', 'Place', 'Ramsar wetland (Wikidata)'),
           ('WaterFeature', 'Place', 'Atlas feature: beach, bay, island, lagoon, waterfall, hot spring, lighthouse, reservoir, fjord, cove, spring, marina'),
           ('BathingWater', 'Place', 'Official EU bathing water with four seasons of classes (EEA)'), ('CuratedPlace', 'Place', 'Mapped place by the water (OpenStreetMap)')]
    rel = [('liesOn', 'Any place', 'WaterBody', 'nearest water body: 25 km sea, 2.5 km lake, 1 km river'), ('partOf', 'WaterBody', 'WaterBody', 'gulf or bay in its sea, sea in its ocean (shared outline)'),
           ('borders', 'WaterBody', 'WaterBody', 'outlines touch'), ('locatedIn', 'Any place', 'Country', 'country'), ('observes', 'WildlifeEncounter / WildlifeSpot', 'Species', 'with months'),
           ('sameWater', 'Place', 'Place', 'two guides on the same water body'), ('offers', 'Place', 'Activity', 'activity class'), ('near', 'Town', 'Place', 'within 25 km')]
    json.dump({'@context': {'@vocab': 'https://dipmapper.com/ontology#', 'schema': 'https://schema.org/'}, 'name': 'DipMapper water ontology', 'version': '25.1', 'built': TODAY,
               'classes': [{'id': a, 'schema': 'schema:' + b, 'comment': c} for a, b, c in cls], 'relations': [{'id': a, 'domain': b, 'range': c, 'rule': d} for a, b, c, d in rel]},
              open(P('water', 'kg', 'ontology.jsonld'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)

if __name__ == '__main__': run()
