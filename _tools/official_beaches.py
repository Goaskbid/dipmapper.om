"""DipMapper: official beach programmes outside Europe, collected once a week by the daily refresh (Mondays, or when no data yet).
Sources (public, open):
  US – EPA BEACH Act beaches (watersgeo.epa.gov, ArcGIS REST service 'OWRAD_NP21/BEACH_NP21'): every beach that a state, territory or
       tribe monitors under the BEACH Act, with its name and state. Public domain (US federal data).
  AU – NSW Beachwatch (Department of Climate Change, Energy, the Environment and Water): monitored swimming sites with the latest
       water-quality rating (1–4) and the daily pollution forecast. CC BY.
Writes water/og/<lat2>_<lon2>.json  {"src": {...}, "p": [[lat, lon, name, cc, source, rating, url], ...]}  (2° tiles, like the EU data)
and water/og/index.json. Polite: one request at a time, identifying User-Agent, pauses; a failing source keeps its last data and is
reported in water/source-health.json by the daily job. Usage: python3 _tools/official_beaches.py [force]"""
import json, os, sys, time, math, urllib.request, urllib.parse
OUT = 'water/og'
UA = 'DipMapperOfficialBeaches/1.0 (https://dipmapper.com; info@dipmapper.com) python-urllib'
def get(url, data=None, timeout=60):
    r = urllib.request.Request(url, data=data, headers={'User-Agent': UA, 'Accept': 'application/json'})
    return json.load(urllib.request.urlopen(r, timeout=timeout))
EPA_BASES = [  # 24.9.18: the old WATERS map service stopped listing its layers; EPA's hosted BEACON feature service comes first
    'https://services.arcgis.com/cJ9YHowT8TU7DUyn/ArcGIS/rest/services/epa_beaches_program/FeatureServer',
    'https://watersgeo.epa.gov/arcgis/rest/services/OWRAD_NP21/BEACH_NP21/MapServer']
def epa():
    meta = {}; base = None; errs = []
    for b in EPA_BASES:
        try:
            m = get(b + '?f=json')
            if m.get('layers'): meta, base = m, b; break
            errs.append('%s: %s' % (b.split('/services/')[-1], str(m.get('error', {}).get('message', 'no layers'))[:60]))
        except Exception as e: errs.append('%s: %s' % (b.split('/services/')[-1], str(e)[:60]))
    if not base: raise RuntimeError('no EPA beach service answered with layers – ' + '; '.join(errs))
    lay = None
    # prefer the layer named like "Beaches" over monitoring stations, county or state boundaries
    ordered = sorted(meta.get('layers', []), key=lambda l: (0 if 'beach' in l.get('name', '').lower() else 1, 'station' in l.get('name', '').lower()))
    meta = dict(meta, layers=ordered)
    for l in meta.get('layers', []):   # pick the point layer of beaches
        lm = get('%s/%d?f=json' % (base, l['id'])); time.sleep(1)
        if lm.get('geometryType') in ('esriGeometryPoint', 'esriGeometryPolyline', 'esriGeometryPolygon') and 'beach' in (l.get('name', '') + lm.get('name', '')).lower() and 'station' not in l.get('name', '').lower():
            lay = lm; lay['id'] = l['id']; break
    if not lay:  # no point layer: use line or polygon layers and their first vertex
        l = meta['layers'][0]; lay = get('%s/%d?f=json' % (base, l['id'])); lay['id'] = l['id']
    fields = [f['name'] for f in lay.get('fields', [])]
    def pick(*names):
        for n in names:
            for f in fields:
                if f.lower() == n.lower(): return f
        for n in names:
            for f in fields:
                if n.lower() in f.lower(): return f
        return None
    fn, fs, fid = pick('BEACH_NAME', 'NAME'), pick('STATE_CODE', 'STATE'), pick('BEACH_ID', 'SOURCE_FEATUREID')
    step = min(1000, int(lay.get('maxRecordCount') or 1000)); off = 0; out = []
    while True:
        q = urllib.parse.urlencode({'where': '1=1', 'outFields': ','.join(x for x in (fn, fs, fid) if x) or '*', 'returnGeometry': 'true', 'outSR': '4326',
                                    'f': 'json', 'resultOffset': off, 'resultRecordCount': step})
        j = get('%s/%d/query?%s' % (base, lay['id'], q)); fs_ = j.get('features', [])
        for f in fs_:
            g = f.get('geometry') or {}; a = f.get('attributes') or {}
            if 'x' in g: lo, la = g['x'], g['y']
            elif g.get('paths'): lo, la = g['paths'][0][0][:2]
            elif g.get('rings'): lo, la = g['rings'][0][0][:2]
            else: continue
            n = str(a.get(fn) or '').strip()
            if not n or not (-90 <= la <= 90 and -180 <= lo <= 180): continue
            out.append([round(la, 5), round(lo, 5), n.title() if n.isupper() else n, 'US', 'epa', str(a.get(fs) or ''), 'https://beacon.epa.gov/'])
        if len(fs_) < step and not j.get('exceededTransferLimit'): break
        off += step; time.sleep(1.5)
        if off > 30000: break
    return out
def nsw():
    j = get('https://api.beachwatch.nsw.gov.au/public/sites/geojson')
    out = []
    for f in j.get('features', []):
        p = f.get('properties') or {}; c = (f.get('geometry') or {}).get('coordinates') or []
        if len(c) < 2: continue
        n = p.get('siteName') or p.get('name') or ''
        r = p.get('latestResultRating') or p.get('latest_result_rating') or ''
        if n: out.append([round(c[1], 5), round(c[0], 5), n, 'AU', 'nsw', str(r), 'https://www.beachwatch.nsw.gov.au/'])
    return out
SOURCES = {'epa': (epa, 'US EPA BEACH Act beaches (public domain)'), 'nsw': (nsw, 'NSW Beachwatch (CC BY)')}
def main(force=False):
    os.makedirs(OUT, exist_ok=True); ixp = os.path.join(OUT, 'index.json')
    ix = json.load(open(ixp)) if os.path.exists(ixp) else {'tiles': [], 'src': {}}
    if not force and ix.get('tiles') and time.gmtime().tm_wday != 0: print('official beaches: weekly on Mondays'); return {}
    got, health = {}, {}
    for k, (fn, label) in SOURCES.items():
        try:
            rows = fn(); got[k] = rows; health[k] = len(rows); print('official beaches:', label, len(rows), 'sites')
        except Exception as e:
            health[k] = 'failed: %s' % str(e)[:80]; print('official beaches:', label, 'failed', str(e)[:120])
        time.sleep(2)
    if not got: return health
    # merge: a source that failed keeps its old rows
    old = {}
    for t in ix.get('tiles', []):
        try:
            for r in json.load(open(os.path.join(OUT, t + '.json'))).get('p', []): old.setdefault(r[4], []).append(r)
        except Exception: pass
    for k in old:
        if k not in got: got[k] = old[k]
    tiles = {}
    for rows in got.values():
        for r in rows: tiles.setdefault('%d_%d' % (math.floor(r[0] / 2) * 2, math.floor(r[1] / 2) * 2), []).append(r)
    for f in os.listdir(OUT):
        if f.endswith('.json') and f != 'index.json': os.remove(os.path.join(OUT, f))
    for t, rows in tiles.items():
        json.dump({'p': rows}, open(os.path.join(OUT, t + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    json.dump({'at': time.strftime('%Y-%m-%d'), 'deg': 2, 'tiles': sorted(tiles), 'src': {k: SOURCES[k][1] for k in got}, 'health': health},
              open(ixp, 'w'), separators=(',', ':'))
    print('official beaches: %d tiles' % len(tiles)); return health
if __name__ == '__main__': main(len(sys.argv) > 1)
