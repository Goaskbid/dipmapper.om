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
                    if j.get('remark') and not j.get('elements'):
                        DIAG.append(tag + ': ' + j['remark'][:200]); raise ValueError('remark: ' + j['remark'][:80])
                    time.sleep(1.0); BAD[h] = max(0, BAD[h] - 1); return j
                except Exception as e:
                    BAD[h] += 1; print('overpass', tag, h.split('/')[2], str(e)[:70])
        time.sleep(min(60, 8 * (k + 1)))
    return None

def q_town(la, lo):
    c = '%.5f,%.5f' % (la, lo)
    return ('[out:json][timeout:120];'
            'nwr(around:6000,%s)[amenity~"^(%s)$"][name]->.cand;'
            'way(around:6000,%s)[natural=coastline]->.cl;nwr(around:6000,%s)[natural=beach]->.be;'
            '(way(around:6000,%s)[natural=water];rel(around:6000,%s)[natural=water];)->.wt;'
            'nwr.cand(around.cl:180)->.s;nwr.cand(around.be:180)->.b;nwr.cand(around.wt:120)->.l;'
            'nwr(around:9000,%s)[amenity~"^(restaurant|fast_food)$"][cuisine~"seafood|fish|oyster|sushi",i][name]->.f;'
            'nwr(around:6000,%s)[leisure=beach_resort][name]->.r;'
            'nwr(around:15000,%s)[leisure=ice_rink]->.i;'
            '.s out tags center qt 300;out count;.b out tags center qt 300;out count;.l out tags center qt 300;out count;.f out tags center qt 150;out count;.r out tags center qt 80;out count;.i out tags center qt 60;out count;'
            '(.s;.b;.l;.f;.r;.i;)->.v;nwr(around.v:400)[amenity=parking]->.p;.p out tags center qt 600;') % (c, AM, c, c, c, c, c, c, c)

def q_water(la, lo):
    c = '%.5f,%.5f' % (la, lo)
    return ('[out:json][timeout:150];is_in(%s)->.a;(way(pivot.a)[natural=water];rel(pivot.a)[natural=water];)->.in;'
            '(way(around:1500,%s)[natural=water];rel(around:1500,%s)[natural=water];)->.nr;'
            'way(around:2500,%s)[waterway~"^(river|canal)$"]->.rv;'
            'nwr(around.in:150)[amenity~"^(%s)$"][name]->.l;'
            'nwr(around:15000,%s)[amenity~"^(%s)$"][name]->.cand;nwr.cand(around.nr:150)->.n;nwr.cand(around.rv:90)->.r;'
            '(nwr(around.in:2500)[amenity=restaurant][cuisine~"fish|seafood",i][name];nwr(around:10000,%s)[amenity=restaurant][cuisine~"fish",i][name];)->.f;'
            'nwr(around:15000,%s)[leisure=ice_rink]->.i;'
            '.l out tags center qt 300;out count;.n out tags center qt 200;out count;.r out tags center qt 120;out count;.f out tags center qt 80;out count;.i out tags center qt 60;out count;'
            '(.l;.n;.r;.f;.i;)->.v;nwr(around.v:400)[amenity=parking]->.p;.p out tags center qt 800;') % (c, c, c, c, AM, c, AM, c, c)

def pos(x):
    if 'lat' in x: return x['lat'], x['lon']
    c = x.get('center') or {}
    return c.get('lat'), c.get('lon')

def venues(t):
    if time.time() > DEADLINE: return None
    la, lo = t['la'], t['lo']
    j = overpass(q_town(la, lo) if t['k'] == 'town' else q_water(la, lo), t['id'])
    if not j: return None
    els = j.get('elements', [])
    # the "out" statements come in a fixed order; a count element separates the first set from the rest - rebuild sets by order of appearance
    groups, cur = [], []
    for x in els:
        if x.get('type') == 'count': groups.append(cur); cur = []; continue
        cur.append(x)
    groups.append(cur)
    flat = [x for g in groups for x in g]
    names = ('sea', 'beach', 'lake', 'fish', 'beach', 'ice') if t['k'] == 'town' else ('lake', 'lake', 'river', 'fish', 'ice')
    park = groups[len(names)] if len(groups) > len(names) else []
    out, seen = [], set()
    def add(x, w):
        key = (x['type'], x['id'])
        if key in seen: return
        tg = x.get('tags', {}); la2, lo2 = pos(x)
        if la2 is None or not tg.get('name') or tg.get('amenity') == 'parking': return
        seen.add(key)
        pk = None
        for p in park:
            pla, plo = pos(p)
            if pla is None: continue
            d = km(la2, lo2, pla, plo) * 1000
            if d <= 400 and (pk is None or d < pk[0]): pk = (d, p.get('tags', {}))
        cu = tg.get('cuisine', '').lower()
        rec = {'o': x['type'][0] + str(x['id']), 'n': tg['name'][:90], 'a': tg.get('amenity') or tg.get('leisure', ''), 'la': round(la2, 5), 'lo': round(lo2, 5),
               'w': w, 'd': round(km(la, lo, la2, lo2), 2), 'fish': any(s in cu for s in ('fish', 'seafood', 'oyster'))}
        for k in KEEP:
            if tg.get(k): rec[k] = tg[k][:160]
        if pk: rec['pk'] = {'m': int(pk[0]), 'n': pk[1].get('name', '')[:60], 'fee': pk[1].get('fee', ''), 'cap': pk[1].get('capacity', ''), 'acc': pk[1].get('access', '')}
        out.append(rec)
    for g, w in zip(groups, names):
        for x in g: add(x, w)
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
