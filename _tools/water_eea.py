#!/usr/bin/env python3
import time as _tm0
_T0 = _tm0.time()  # 24.0: start time, keeps the weekly run inside its limit
"""DipMapper official bathing-water quality (EU Bathing Water Directive).

Source: European Environment Agency, bathing water data and coordinates from
Member States authorities. Licence CC BY 4.0. Fetched from the EEA ArcGIS REST
service that backs the EEA bathing-water viewer, then cut into small static
tiles so visitors' browsers never contact a third party.

Usage: python3 water_eea.py OUT_DIR [BASE_URL ...]
"""
import json, os, re, sys, time, urllib.parse, urllib.request

BASES = sys.argv[2:] or ['https://marine.discomap.eea.europa.eu/arcgis/rest/services',
                         'https://water.discomap.eea.europa.eu/arcgis/rest/services']
OUT = sys.argv[1] if len(sys.argv) > 1 else 'water'
UA = {'User-Agent': 'dipmapper.com water-quality sync (contact via dipmapper.com/imprint.html)'}
TILE = 2  # degrees


def get(url, params=None, tries=5):
    if params:
        url += ('&' if '?' in url else '?') + urllib.parse.urlencode(params)
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                j = json.loads(r.read().decode('utf8'))
            if isinstance(j, dict) and 'error' in j:
                raise RuntimeError('service error: %s' % j['error'])
            return j
        except Exception as e:  # network hiccups: back off politely
            last = e
            time.sleep(5 * (i + 1))
    raise RuntimeError('failed %s: %s' % (url[:160], last))


def find_service():
    for base in BASES:
        try:
            j = get(base + '/BathingWater', {'f': 'json'})
        except Exception as e:
            print('folder unavailable on', base, e)
            continue
        cands = []
        for s in j.get('services', []):
            m = re.search(r'BathingWater_Dyna_WM_(\d{4})$', s.get('name', ''))
            if m and s.get('type') == 'MapServer':
                cands.append((int(m.group(1)), base + '/' + s['name'] + '/MapServer'))
        for yr, url in sorted(cands, reverse=True):
            try:
                ms = get(url, {'f': 'json'})
            except Exception as e:
                print('skip', url, e)
                continue
            lid = None
            for L in ms.get('layers', []):
                if 'point' in L.get('name', '').lower() and 'quality' in L.get('name', '').lower():
                    lid = L['id']
                    break
            if lid is None:
                continue
            return yr, url, lid
    raise RuntimeError('no BathingWater_Dyna_WM_YYYY service found')


LET = {'excellent': 'E', 'good': 'G', 'sufficient': 'S', 'poor': 'P', 'not classified': 'N'}


def letter(v, seen):
    v = (v or '').strip()
    seen[v] = seen.get(v, 0) + 1
    return LET.get(v.lower(), '-' if not v else 'N')


def main():
    try:
        yr, url, lid = find_service()
    except RuntimeError as e:
        old = os.path.join(OUT, 'index.json')
        if os.path.exists(old):
            when = time.strftime('%Y-%m-%d', time.gmtime(os.path.getmtime(old)))
            try:
                when = json.load(open(old, encoding='utf8')).get('updated') or when
            except Exception:
                pass
            print('EEA bathing-water service unreachable (%s) - the published data stays online unchanged; the next scheduled run tries again.' % e)
            return
        raise
    print('service', url, 'layer', lid, 'season', yr)
    lay = get('%s/%d' % (url, lid), {'f': 'json'})
    years = {}
    for f in lay.get('fields', []):
        if f['name'].startswith('qualityStatus') and re.fullmatch(r'\d{4}', str(f.get('alias', ''))):
            years[f['name']] = int(f['alias'])
    cols = sorted(years, key=lambda k: -years[k])[:4]
    if not cols:
        raise RuntimeError('no quality fields with year aliases')
    ids = get('%s/%d/query' % (url, lid), {'where': '1=1', 'returnIdsOnly': 'true', 'f': 'json'}).get('objectIds') or []
    print('sites listed', len(ids))
    if len(ids) < 5000:
        raise RuntimeError('implausibly few sites: %d' % len(ids))
    out = ['bathingWaterName', 'countryCode', 'bwWaterCategory', 'latitude', 'longitude', 'bwProfileLink', 'bathingWaterIdentifier'] + cols
    rows, seen, got, bad = [], {}, 0, 0
    ids.sort()
    for i in range(0, len(ids), 400):
        j = get('%s/%d/query' % (url, lid), {'objectIds': ','.join(map(str, ids[i:i + 400])), 'outFields': ','.join(out),
                                             'returnGeometry': 'false', 'f': 'json'})
        for ft in j.get('features', []):
            got += 1
            a = ft.get('attributes', {})
            la, lo = a.get('latitude'), a.get('longitude')
            if la is None or lo is None or not (-90 <= la <= 90 and -180 <= lo <= 180):
                bad += 1
                continue
            cat = (a.get('bwWaterCategory') or '').lower()
            link = a.get('bwProfileLink') or ''
            if not link.startswith('https://'):
                link = ''
            rows.append([round(la, 5), round(lo, 5), (a.get('bathingWaterName') or '').strip()[:90], (a.get('countryCode') or '')[:2],
                         'c' if 'coast' in cat or 'transit' in cat else 'r' if 'river' in cat else 'l' if 'lake' in cat else '',
                         ''.join(letter(a.get(c), seen) for c in cols), link[:300], (a.get('bathingWaterIdentifier') or '')[:40]])
        time.sleep(float(os.environ.get("WQ_SLEEP","0.4")))
    print('sites fetched', len(rows), 'values', seen)
    if got < len(ids):
        raise RuntimeError('the service returned %d of %d listed sites - nothing published' % (got, len(ids)))
    if bad > 0.01 * len(ids):
        raise RuntimeError('%d of %d sites without valid coordinates - nothing published' % (bad, len(ids)))
    print('sites without valid coordinates (left out):', bad)
    try:
        prev = json.load(open(os.path.join(OUT, 'index.json'), encoding='utf8')).get('sites') or 0
    except Exception:
        prev = 0
    if prev and len(rows) < 0.95 * prev:
        raise RuntimeError('only %d sites against %d published last time - nothing published' % (len(rows), prev))
    tiles = {}
    for r in rows:
        k = '%d_%d' % (int(r[0] // TILE * TILE), int(r[1] // TILE * TILE))
        tiles.setdefault(k, []).append(r)
    # 24.9.47: water/ is shared by every DipMapper dataset (nature, venues, photos, countries, press …).
    # This job owns only its own files – the w_*.json tiles and index.json – and never replaces or empties the folder.
    os.makedirs(OUT, exist_ok=True)
    yl = [years[c] for c in cols]
    keep = set()
    for k, ps in tiles.items():
        ps.sort()
        fn = 'w_%s.json' % k; keep.add(fn)
        tmp = os.path.join(OUT, fn + '.tmp')
        json.dump({'y': yl, 'p': ps}, open(tmp, 'w'), separators=(',', ':'), ensure_ascii=False)
        os.replace(tmp, os.path.join(OUT, fn))
    for fn in os.listdir(OUT):
        if re.match(r'w_-?\d+_-?\d+\.json$', fn) and fn not in keep: os.remove(os.path.join(OUT, fn))
    cnt = {}
    for r in rows:
        cnt[r[5][:1]] = cnt.get(r[5][:1], 0) + 1
    tmp = os.path.join(OUT, 'index.json.tmp')
    json.dump({'source': 'European Environment Agency (EEA); bathing water data and coordinates: Member States authorities',
               'licence': 'CC BY 4.0', 'service': url, 'season': yl[0], 'years': yl, 'tile_deg': TILE, 'sites': len(rows),
               'by_class': cnt, 'tiles': sorted(tiles), 'updated': time.strftime('%Y-%m-%d')},
              open(tmp, 'w'), indent=0)
    os.replace(tmp, os.path.join(OUT, 'index.json'))
    print('tiles', len(tiles), 'by class', cnt)


if __name__ == '__main__':
    try:
        main()
    except Exception:
        import traceback; traceback.print_exc()  # 24.1: the town lists and photo checks still run


# ---- 24.0: weekly fish-restaurant, waterfront and beach-bar lists for every beach town (OpenStreetMap, ODbL) ----
def osm_lists(out='water/osm'):
    import json, os, time, urllib.request, urllib.parse
    try:
        towns = json.load(open('plan-index.json', encoding='utf8'))['towns']
    except Exception as e:
        print('osm lists: no town index', e); return
    os.makedirs(out, exist_ok=True)
    A = lambda r, la, lo: '(around:%d,%s,%s)' % (r, la, lo)
    def q(la, lo):
        b = A(6000, la, lo); f = A(8000, la, lo); w = A(2500, la, lo)
        return ('[out:json][timeout:60];('
                'nwr%s[amenity~"^(bar|cafe|restaurant|pub|biergarten)$"][name~"beach|plage|strand|playa|spiaggia|praia|lido|chiringuito|plaj|paralia|seebad|badi|strandbad|beach club",i];nwr%s[leisure=beach_resort][name];'
                'nwr%s[amenity~"^(restaurant|fast_food)$"][cuisine~"seafood|fish|oyster",i][name];'
                'nwr%s[amenity~"^(restaurant|bar|cafe)$"][name~"lake|lac|lago|see|sea|mare|meer|port|porto|harbour|harbor|hafen|haven|marina|quai|quay|kai|ufer|shore|beach|plage|strand|playa|spiaggia|praia|bay|baia|bahia|pier|jetty|fisch|fish|poisson|pesce|pescado|peixe|ocean|island|isla|isola|lido",i];'
                ');out center 120;') % (b, b, f, w)
    ok = 0
    # oldest (or missing) files first, and stop well inside the workflow's 30-minute limit; the rest follow next week
    age = lambda t: os.path.getmtime(os.path.join(out, '%.2f_%.2f.json' % (t['la'], t['lo']))) if isinstance(t.get('la'), (int, float)) and isinstance(t.get('lo'), (int, float)) and os.path.exists(os.path.join(out, '%.2f_%.2f.json' % (t['la'], t['lo']))) else 0
    towns = sorted(towns, key=age)
    for t in towns:
        if time.time() - _T0 > 13 * 60: print('osm lists: time budget reached, rest next week'); break
        la, lo = t.get('la'), t.get('lo')
        if not isinstance(la, (int, float)) or not isinstance(lo, (int, float)): continue
        key = '%.2f_%.2f' % (la, lo)
        for host in ('https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter'):
            try:
                req = urllib.request.Request(host, data=urllib.parse.urlencode({'data': q(la, lo)}).encode(), headers={'User-Agent': 'DipMapper weekly town lists (dipmapper.com)'})
                j = json.load(urllib.request.urlopen(req, timeout=90))
                el = [x for x in j.get('elements', []) if x.get('tags', {}).get('name')]
                bars, food, fish = [], [], []
                for x in el:
                    tg = x['tags']; nm = tg['name'].lower(); am = tg.get('amenity', ''); cu = tg.get('cuisine', '').lower()
                    if tg.get('leisure') == 'beach_resort' or any(w in nm for w in ('beach', 'plage', 'strand', 'playa', 'spiaggia', 'praia', 'lido', 'chiringuito', 'badi', 'seebad')): bars.append(x)
                    if any(w in cu for w in ('seafood', 'fish', 'oyster')): fish.append(x); food.append(x)
                    elif am in ('restaurant', 'bar', 'cafe'): food.append(x)
                json.dump({'at': time.strftime('%Y-%m-%d'), 'bars': bars[:60], 'food': food[:80], 'fish': fish[:60]}, open(os.path.join(out, key + '.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
                ok += 1; break
            except Exception as e:
                print('osm list', t.get('id'), host, e); time.sleep(5)
        time.sleep(2)
    print('osm town lists written:', ok, 'of', len(towns))


if __name__ == '__main__':
    try:
        osm_lists()
    except Exception as e:
        print('osm lists failed', e)


# ---- 24.1: photos checked in advance (Wikimedia Commons) – licence, size, shape, distance to the place and name are checked here, weekly ----
def photo_audit(out='water/photos', budget_min=26):
    import json, os, time, math, re, unicodedata, urllib.request, urllib.parse, html
    try: T = json.load(open('_tools/photo-targets.json', encoding='utf8'))
    except Exception as e: print('photo audit: no target list', e); return
    os.makedirs(out, exist_ok=True)
    API = 'https://commons.wikimedia.org/w/api.php'
    UA = {'User-Agent': 'DipMapperPhotoCheck/1.0 (https://dipmapper.com; weekly licence and location check)'}
    BAD = re.compile(r'map|karte|carte|mapa|logo|icon|flag|coat[_ ]of[_ ]arms|wappen|diagram|chart|graph|plan\b|sign|schild|poster|stamp|coin|banknote|document|scan|text|screenshot|drawing|painting|engraving|lithograph|postcard|svg|pdf|tif|museum[_ ]specimen|skeleton|dead|cadaver|portrait|selfie|crowd|protest|police|accident|fire|flood[_ ]damage', re.I)
    LIC = re.compile(r'^(cc[- ]by(-sa)?[- ]\d(\.\d)?|cc0|public domain|pd)', re.I)
    fold = lambda s: ''.join(c for c in unicodedata.normalize('NFKD', s.lower()) if not unicodedata.combining(c))
    STOP = set('the and of on in at la le les el los las de del di da do dos das der die das und an a au aux beach lake river sea bay island isla isola ile plage playa spiaggia praia strand see lac lago mer mar pool baths bath falls park national cove'.split())
    def km(a, b, c, d):
        r = math.pi / 180; x = (d - b) * r * math.cos((a + c) / 2 * r); y = (c - a) * r; return 6371 * math.hypot(x, y)
    def api(params):
        params.update({'action': 'query', 'format': 'json', 'prop': 'imageinfo|coordinates', 'iiprop': 'url|size|mime|extmetadata', 'iiurlwidth': '1280', 'maxlag': '5'})
        req = urllib.request.Request(API + '?' + urllib.parse.urlencode(params), headers=UA)
        return json.load(urllib.request.urlopen(req, timeout=40)).get('query', {}).get('pages', {}) or {}
    def plain(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()
    def check(pages, n, la, lo, need_token, maxkm):
        toks = [w for w in re.findall(r'[a-z0-9]{4,}', fold(n)) if w not in STOP]
        res = []
        for p in pages.values():
            ii = (p.get('imageinfo') or [{}])[0]; md = ii.get('extmetadata') or {}; title = p.get('title', '')
            if ii.get('mime') != 'image/jpeg' or (ii.get('width') or 0) < 1200 or (ii.get('width') or 0) < 1.2 * (ii.get('height') or 1): continue
            if BAD.search(title) or not ii.get('thumburl') or 'upload.wikimedia.org' not in ii.get('thumburl', ''): continue
            lic = plain((md.get('LicenseShortName') or {}).get('value'))
            if not LIC.match(lic): continue
            co = (p.get('coordinates') or [{}])[0]
            d = km(la, lo, co['lat'], co['lon']) if la is not None and 'lat' in co else None
            if d is not None and d > maxkm: continue
            hit = sum(1 for w in toks if w in fold(title))
            if need_token and toks and not hit: continue
            if la is not None and d is None and not hit: continue
            res.append((-(hit * 2 + (1 if d is not None and d < 1 else 0)), title, {'s': ii['thumburl'], 'p': ii.get('descriptionurl'), 'a': plain((md.get('Artist') or {}).get('value'))[:90] or 'Wikimedia Commons', 'l': lic, 'u': plain((md.get('LicenseUrl') or {}).get('value')), 't': title}))
        res.sort(key=lambda x: x[0]); out2, seen = [], set()
        for _, t, r in res:
            if t not in seen: seen.add(t); out2.append(r)
        return out2
    files = {}
    def bucket(la, lo, k=''):   # 24.6.2: places without coordinates go to 128 small files, as the page expects
        if la is not None: return '%d_%d' % (math.floor(la / 10) * 10, math.floor(lo / 10) * 10)
        h = 0; b = k.encode('utf-16-le')
        for i in range(0, len(b), 2): h = (h * 31 + (b[i] | b[i + 1] << 8)) & 0xffffffff
        return 'nogeo-%d' % (h % 128)
    def load(b):
        if b not in files:
            try: files[b] = json.load(open(os.path.join(out, b + '.json'), encoding='utf8'))
            except Exception: files[b] = {}
        return files[b]
    todo = sorted(T, key=lambda kv: (load(bucket(kv[1][1], kv[1][2], kv[0])).get(kv[0], {}).get('at', ''), kv[0]))
    done = 0; t0 = time.time()
    for k, (n, la, lo) in todo:
        if time.time() - _T0 > budget_min * 60 or time.time() - t0 > (budget_min - 2) * 60: print('photo audit: time budget reached, rest next week'); break
        try:
            r = check(api({'generator': 'search', 'gsrnamespace': '6', 'gsrlimit': '20', 'gsrsearch': 'filetype:bitmap "%s"' % n}), n, la, lo, True, 15)
            if len(r) < 3 and la is not None:
                time.sleep(0.6)
                r += [x for x in check(api({'generator': 'geosearch', 'ggsnamespace': '6', 'ggslimit': '30', 'ggsradius': '2000', 'ggscoord': '%s|%s' % (la, lo)}), n, la, lo, False, 2.5) if x['s'] not in {y['s'] for y in r}]
            load(bucket(la, lo, k))[k] = {'at': time.strftime('%Y-%m-%d'), 'r': r[:4]}; done += 1
        except Exception as e:
            print('photo audit', n, e); time.sleep(5)
        time.sleep(0.6)
    for b, d in files.items():
        json.dump(d, open(os.path.join(out, b + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    try:   # the page only asks for area files that exist – listed in water/index.json
        ix = json.load(open('water/index.json', encoding='utf8'))
        ix['photos'] = sorted(f[:-5] for f in os.listdir(out) if f.endswith('.json'))
        json.dump(ix, open('water/index.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    except Exception as e: print('photo audit: index not updated', e)
    have = sum(1 for d in files.values() for v in d.values() if v.get('r'))
    print('photo audit: %d places checked this run, %d of %d with checked photos so far' % (done, have, len(T)))


# ---- 24.2: open place data from Wikidata (CC0) – beaches, waterfalls, hot springs, lagoons, fjords and lakes with a Wikipedia article,
# their coordinates, country, a Commons photo and the number of Wikipedia language versions (used as a transparent popularity measure) ----
def wd_harvest(out='water/wd'):
    import json, os, time, urllib.request, urllib.parse
    os.makedirs(out, exist_ok=True)
    CLS = {'beach': ('Q40080', 3), 'waterfall': ('Q34038', 3), 'hot-spring': ('Q177380', 2), 'lagoon': ('Q187223', 3), 'fjord': ('Q45776', 3), 'lake': ('Q23397', 8)}
    UA = {'User-Agent': 'DipMapperOpenData/1.0 (https://dipmapper.com; weekly open-data refresh)', 'Accept': 'application/sparql-results+json'}
    for name, (q, mins) in CLS.items():
        sp = ('SELECT ?i ?l ?lat ?lon ?cc ?img ?sl ?wp WHERE { ?i wdt:P31 wd:%s; wikibase:sitelinks ?sl. FILTER(?sl >= %d) '
              '?i p:P625/psv:P625 [wikibase:geoLatitude ?lat; wikibase:geoLongitude ?lon]. '
              'OPTIONAL { ?i wdt:P17 ?c. ?c wdt:P297 ?cc } OPTIONAL { ?i wdt:P18 ?img } '
              'OPTIONAL { ?wp schema:about ?i; schema:isPartOf <https://en.wikipedia.org/> } '
              'OPTIONAL { ?i rdfs:label ?l. FILTER(LANG(?l) = "en") } }') % (q, mins)
        try:
            req = urllib.request.Request('https://query.wikidata.org/sparql?' + urllib.parse.urlencode({'query': sp, 'format': 'json'}), headers=UA)
            rows = json.load(urllib.request.urlopen(req, timeout=120))['results']['bindings']
        except Exception as e:
            print('wikidata', name, e); time.sleep(5); continue
        seen = {}
        for b in rows:
            qid = b['i']['value'].rsplit('/', 1)[-1]
            if qid in seen: continue
            try: la, lo = round(float(b['lat']['value']), 5), round(float(b['lon']['value']), 5)
            except Exception: continue
            seen[qid] = [qid, b.get('l', {}).get('value', ''), la, lo, b.get('cc', {}).get('value', ''), urllib.parse.unquote(b.get('img', {}).get('value', '').rsplit('/', 1)[-1]), int(b['sl']['value']), b.get('wp', {}).get('value', '').rsplit('/', 1)[-1]]
        data = sorted(seen.values(), key=lambda r: -r[6])
        json.dump({'class': q, 'name': name, 'licence': 'CC0 (Wikidata)', 'at': time.strftime('%Y-%m-%d'), 'rows': data}, open(os.path.join(out, name + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
        print('wikidata %s: %d places' % (name, len(data)))
        time.sleep(3)


if __name__ == '__main__':
    try:
        wd_harvest()
    except Exception as e:
        print('wikidata harvest failed', e)
    photo_audit()
