"""DipMapper places crawler (GitHub Actions, "Data collector 2" workflow, started by hand).
1. Waterfront venues for every beach town and every lake or river profile: restaurants, bars, cafés, pubs, beer gardens and ice-cream
   places on the shore (sea, beach, lake, river) and seafood restaurants nearby, with opening hours, terrace, wheelchair, website,
   phone and the nearest car park - from OpenStreetMap (ODbL, attribution on every page that uses it).
2. Open place data from Wikidata (CC0): beaches, coves, bays, lagoons, lakes, reservoirs, waterfalls, springs, hot springs, fjords,
   islands, marinas and lighthouses with coordinates, country, a Commons photo and a popularity measure (Wikipedia language versions).
Result: data-collect2.json (gzip + base64 inside JSON, read by the DipMapper build). Polite: identifying User-Agent, two requests at a
time per Overpass server, pauses between requests, hard deadline well inside the job limit."""
import json, time, gzip, base64, threading, urllib.request, urllib.parse, concurrent.futures, os
from math import radians, sin, cos, asin, sqrt
T0 = time.time(); DEADLINE = T0 + 75 * 60
UA = 'DipMapper places crawler/1.0 (+https://dipmapper.com; info@dipmapper.com)'
HOSTS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://maps.mail.ru/osm/tools/overpass/api/interpreter', 'https://overpass.private.coffee/api/interpreter']
SEM = {h: threading.Semaphore(1) for h in HOSTS}
BAD = {h: 0 for h in HOSTS}
DIAG = []  # servers that keep failing are tried last
AM = 'restaurant|bar|cafe|pub|biergarten|ice_cream'
KEEP = ('sport', 'covered', 'indoor', 'fee', 'operator', 'season', 'cuisine', 'opening_hours', 'website', 'contact:website', 'phone', 'contact:phone', 'outdoor_seating', 'wheelchair', 'reservation', 'takeaway',
        'diet:vegetarian', 'diet:vegan', 'addr:street', 'addr:housenumber', 'addr:city', 'addr:postcode', 'description', 'name:en', 'brand', 'stars', 'smoking', 'dog', 'internet_access', 'payment:cards')

def km(a, b, c, d):
    x = sin(radians(c - a) / 2); y = sin(radians(d - b) / 2); return 12742 * asin(sqrt(x * x + cos(radians(a)) * cos(radians(c)) * y * y))

def overpass(q, tag):
    # the public Overpass servers answer 502/429 or an empty page when busy: try every server, back off, try again (up to ~4 minutes per area)
    for k in range(8):
        if time.time() > DEADLINE: return None
        for h in sorted(HOSTS, key=lambda x: BAD[x]):
            with SEM[h]:
                try:
                    r = urllib.request.urlopen(urllib.request.Request(h, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': UA}), timeout=150)
                    b = r.read()
                    if not b.strip().startswith(b'{'): raise ValueError('not JSON (server busy)')
                    j = json.loads(b)
                    if j.get('remark'):
                        DIAG.append(tag + ': ' + j['remark'][:200])
                        if 'error' in j['remark'].lower(): raise ValueError('remark: ' + j['remark'][:80])
                    time.sleep(1.0); BAD[h] = max(0, BAD[h] - 1); return j
                except Exception as e:
                    BAD[h] += 1; print('overpass', tag, h.split('/')[2], str(e)[:70])
        time.sleep(min(60, 8 * (k + 1)))
    return None

def bbox(la, lo, r):
    from math import cos, radians
    d = r / 111.0; e = r / (111.0 * max(0.2, cos(radians(la))))
    return '%.4f,%.4f,%.4f,%.4f' % (la - d, lo - e, la + d, lo + e)

def query(la, lo, r):
    # one light question per area: water outlines clipped to a small box, named places to eat and drink, ice rinks, car parks;
    # DipMapper measures the distance to the shore itself (the busy public servers give up on "near a 300-km coastline" questions)
    return ('[out:json][timeout:120][bbox:%s];'
            '(way[natural~"^(coastline|beach|water)$"];rel[natural=water];way[waterway~"^(river|canal)$"];)->.w;.w out geom qt;out count;'
            'nwr[amenity~"^(%s)$"][name];out tags center qt 900;out count;'
            'nwr[leisure=ice_rink];out tags center qt 40;out count;'
            'nwr[amenity=parking];out tags center qt 2500;') % (bbox(la, lo, r), AM)

def _pts(x):
    if 'geometry' in x: return [(p['lat'], p['lon']) for p in x['geometry'] if p]
    out = []
    for m in x.get('members', []):
        out += [(p['lat'], p['lon']) for p in m.get('geometry', []) if p]
    return out

def pos(x):
    if 'lat' in x: return x['lat'], x['lon']
    c = x.get('center') or {}
    return c.get('lat'), c.get('lon')

def venues(t):
    if time.time() > DEADLINE: return None
    from math import cos, radians, hypot
    la, lo = t['la'], t['lo']
    j = overpass(query(la, lo, 5 if t['k'] in ('town', 'pick') else 14), t['id'])
    if not j: return None
    groups, cur = [], []
    for x in j.get('elements', []):
        if x.get('type') == 'count': groups.append(cur); cur = []; continue
        cur.append(x)
    groups.append(cur)
    while len(groups) < 4: groups.append([])
    water, food, ice, park = groups[0], groups[1], groups[2], groups[3]
    kx = 111320 * cos(radians(la)); ky = 110540
    G = {}
    for w in water:
        tg = w.get('tags', {}); kind = 'sea' if tg.get('natural') == 'coastline' else 'beach' if tg.get('natural') == 'beach' else 'river' if tg.get('waterway') else 'lake'
        ps = _pts(w)
        if len(ps) < 2: continue
        if kind == 'lake':
            xs = [p[1] for p in ps]; ys = [p[0] for p in ps]
            if hypot((max(xs) - min(xs)) * kx, (max(ys) - min(ys)) * ky) < 120: continue  # ponds, pools and fountains
        for p1, p2 in zip(ps, ps[1:]):
            for c in {(int(p1[0] * 100), int(p1[1] * 100)), (int(p2[0] * 100), int(p2[1] * 100)), (int((p1[0] + p2[0]) * 50), int((p1[1] + p2[1]) * 50))}:
                G.setdefault(c, []).append((p1, p2, kind))
    def segd(a, b, p1, p2):
        x, y = (b - lo) * kx, (a - la) * ky; x1, y1 = (p1[1] - lo) * kx, (p1[0] - la) * ky; x2, y2 = (p2[1] - lo) * kx, (p2[0] - la) * ky
        dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
        u = 0 if L == 0 else max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / L))
        return hypot(x - (x1 + u * dx), y - (y1 + u * dy))
    def near_water(a, b):
        best = None
        for ddx in (-1, 0, 1):
            for ddy in (-1, 0, 1):
                for p1, p2, kind in G.get((int(a * 100) + ddx, int(b * 100) + ddy), ()):
                    d = segd(a, b, p1, p2)
                    if best is None or d < best[0]: best = (d, kind)
        return best
    PG = {}
    for p in park:
        a, b = pos(p)
        if a is not None: PG.setdefault((int(a * 100), int(b * 100)), []).append((a, b, p.get('tags', {})))
    def near_park(a, b):
        best = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for p in PG.get((int(a * 100) + dx, int(b * 100) + dy), ()):
                    d = km(a, b, p[0], p[1]) * 1000
                    if d <= 400 and (best is None or d < best[0]): best = (d, p[2])
        return best
    out = []; lim = {'sea': 180, 'beach': 180, 'lake': 150, 'river': 90}
    for x in food + ice:
        tg = x.get('tags', {}); a, b = pos(x)
        if a is None or not tg.get('name'): continue
        cu = tg.get('cuisine', '').lower(); fish = any(s in cu for s in ('fish', 'seafood', 'oyster'))
        nw = near_water(a, b); isice = tg.get('leisure') == 'ice_rink'
        if isice: w = 'ice'
        elif nw and nw[0] <= lim[nw[1]]: w = nw[1]
        elif fish and km(la, lo, a, b) <= 10: w = 'fish'
        else: continue
        rec = {'o': x['type'][0] + str(x['id']), 'n': tg['name'][:90], 'a': 'ice_rink' if isice else tg.get('amenity', ''), 'la': round(a, 5), 'lo': round(b, 5), 'w': w,
               'm': int(nw[0]) if nw else None, 'd': round(km(la, lo, a, b), 2), 'fish': fish}
        for k in KEEP:
            if tg.get(k): rec[k] = tg[k][:160]
        pk = near_park(a, b)
        if pk: rec['pk'] = {'m': int(pk[0]), 'n': pk[1].get('name', '')[:60], 'fee': pk[1].get('fee', ''), 'cap': pk[1].get('capacity', ''), 'acc': pk[1].get('access', '')}
        out.append(rec)
    out.sort(key=lambda r: (r['w'] in ('fish', 'ice'), r['m'] if r['m'] is not None else 9999))
    if not out: DIAG.append('%s: %d water shapes, %d places, none by the water' % (t['id'], len(water), len(food)))
    return {'id': t['id'], 'k': t['k'], 'n': t['n'], 'la': la, 'lo': lo, 'at': time.strftime('%Y-%m-%d'), 'v': out[:400], 'parking_seen': len(park)}

def wikidata():
    CLS = {'beach': ('Q40080', 1), 'cove': ('Q31615', 1), 'bay': ('Q39594', 3), 'lagoon': ('Q187223', 1), 'lake': ('Q23397', 6), 'reservoir': ('Q131681', 3),
           'waterfall': ('Q34038', 1), 'spring': ('Q124714', 2), 'hot-spring': ('Q177380', 1), 'fjord': ('Q45776', 1), 'island': ('Q23442', 4),
           'marina': ('Q721207', 1), 'lighthouse': ('Q39715', 2), 'ice-rink': ('Q1060829', 1)}
    H = {'User-Agent': UA, 'Accept': 'application/sparql-results+json'}
    res = {}
    for name, (q, mins) in CLS.items():
        sp = ('SELECT ?i ?l ?d ?lat ?lon ?cc ?img ?sl ?wp WHERE { ?i wdt:P31 wd:%s; wikibase:sitelinks ?sl. FILTER(?sl >= %d) '
              '?i p:P625/psv:P625 [wikibase:geoLatitude ?lat; wikibase:geoLongitude ?lon]. '
              'OPTIONAL { ?i wdt:P17 ?c. ?c wdt:P297 ?cc } OPTIONAL { ?i wdt:P18 ?img } '
              'OPTIONAL { ?wp schema:about ?i; schema:isPartOf <https://en.wikipedia.org/> } '
              'OPTIONAL { ?i rdfs:label ?l. FILTER(LANG(?l) = "en") } OPTIONAL { ?i schema:description ?d. FILTER(LANG(?d) = "en") } }') % (q, mins)
        rows = None
        for k in range(4):
            if k: sp = sp.replace('FILTER(?sl >= %d)' % mins, 'FILTER(?sl >= %d)' % (mins * 2)); mins *= 2
            try:
                r = urllib.request.urlopen(urllib.request.Request('https://query.wikidata.org/sparql?' + urllib.parse.urlencode({'query': sp, 'format': 'json'}), headers=H), timeout=180)
                rows = json.load(r)['results']['bindings']; break
            except Exception as e:
                print('wikidata', name, e); time.sleep(20)
        if rows is None: continue
        seen = {}
        for b in rows:
            qid = b['i']['value'].rsplit('/', 1)[-1]
            if qid in seen: continue
            try: la, lo = round(float(b['lat']['value']), 5), round(float(b['lon']['value']), 5)
            except Exception: continue
            seen[qid] = [qid, b.get('l', {}).get('value', ''), la, lo, b.get('cc', {}).get('value', ''), urllib.parse.unquote(b.get('img', {}).get('value', '').rsplit('/', 1)[-1]),
                         int(b['sl']['value']), b.get('wp', {}).get('value', '').rsplit('/', 1)[-1], b.get('d', {}).get('value', '')[:120]]
        if not seen: continue
        res[name] = {'class': q, 'rows': sorted(seen.values(), key=lambda r: -r[6])}
        print('wikidata %s: %d places' % (name, len(seen)))
        time.sleep(4)
    return res

if __name__ == '__main__':
    targets = json.load(open('_tools/crawl-targets.json', encoding='utf8'))
    result = {'at': time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()), 'licence': {'venues': 'OpenStreetMap contributors, ODbL 1.0', 'wikidata': 'CC0'}, 'venues': [], 'wd': {}}
    try:
        result['wd'] = wikidata()
    except Exception as e:
        print('wikidata failed', e)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for i, r in enumerate(ex.map(venues, targets)):
            if r: result['venues'].append(r)
            if i % 25 == 0: print('venues', i, 'of', len(targets), 'areas done,', sum(len(x['v']) for x in result['venues']), 'venues', int(time.time() - T0), 's')
    raw = json.dumps(result, ensure_ascii=False, separators=(',', ':')).encode()
    json.dump({'at': result['at'], 'format': 'gzip+base64 JSON, read by the DipMapper build', 'areas': len(result['venues']),
               'venues': sum(len(x['v']) for x in result['venues']), 'diag': DIAG[:30], 'wikidata': {k: len(v['rows']) for k, v in result['wd'].items()},
               'gz': base64.b64encode(gzip.compress(raw, 9)).decode()}, open('data-collect2.json', 'w'))
    print('done: %d areas, %d venues, wikidata %s, %.1f MB raw, %.1f min' % (len(result['venues']), sum(len(x['v']) for x in result['venues']),
          {k: len(v['rows']) for k, v in result['wd'].items()}, len(raw) / 1e6, (time.time() - T0) / 60))
