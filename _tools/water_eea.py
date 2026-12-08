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
    NEW = OUT.rstrip('/') + '.new'
    if os.path.isdir(NEW):
        import shutil; shutil.rmtree(NEW)
    os.makedirs(NEW)
    yl = [years[c] for c in cols]
    for k, ps in tiles.items():
        ps.sort()
        json.dump({'y': yl, 'p': ps}, open(os.path.join(NEW, 'w_%s.json' % k), 'w'), separators=(',', ':'), ensure_ascii=False)
    cnt = {}
    for r in rows:
        cnt[r[5][:1]] = cnt.get(r[5][:1], 0) + 1
    json.dump({'source': 'European Environment Agency (EEA); bathing water data and coordinates: Member States authorities',
               'licence': 'CC BY 4.0', 'service': url, 'season': yl[0], 'years': yl, 'tile_deg': TILE, 'sites': len(rows),
               'by_class': cnt, 'tiles': sorted(tiles), 'updated': time.strftime('%Y-%m-%d')},
              open(os.path.join(NEW, 'index.json'), 'w'), indent=0)
    import shutil
    OLD = OUT.rstrip('/') + '.old'
    if os.path.isdir(OLD): shutil.rmtree(OLD)
    if os.path.isdir(OUT): os.rename(OUT, OLD)
    os.rename(NEW, OUT)
    if os.path.isdir(OLD): shutil.rmtree(OLD)
    print('tiles', len(tiles), 'by class', cnt)


if __name__ == '__main__':
    main()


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
        if time.time() - _T0 > 24 * 60: print('osm lists: time budget reached, rest next week'); break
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
