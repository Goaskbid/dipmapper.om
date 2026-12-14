"""DipMapper daily refresh (GitHub Actions, workflow "Daily refresh").
Also each night, inside the same job: photos found in advance (_tools/photo_bake.py, 20 min) and the nature index (_tools/nature_index.py, 15 min).
First run (or after a long outage): the complete sweep of all towns, lakes and rivers plus the open place data (about an hour).
Every other day, about 20 minutes: a rotating share of the data, so everything is re-checked many times a year without heavy runs.
1. Waterfront venues for 24 areas a day (oldest first, all six continents): restaurants, bars, cafés, ice rinks with hours and parking ->
   water/osm/<lat>_<lon>.json, shown on the swim map's "Eat & drink" layer (index: water/osm/index.json). All 576 areas are refreshed about once a month.
2. Source health: one tiny request to every data source the site depends on -> water/source-health.json (status, last good date).
   A failing source never deletes data: the last good files stay online; after seven failures in a row the register marks the
   source "needs replacement".
Polite: identifying User-Agent, one request at a time per server, pauses, hard deadlines inside the job limit."""
import json, os, sys, time, subprocess, urllib.request
T0 = time.time()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collect2 as C
try:  # 24.9.20: Ramsar sites and certified Dark Sky Places for the Wetlands and Dark Sky explorers (Wikidata, CC0)
    import explorer_data
    explorer_data.main()
    if os.environ.get('GITHUB_ACTIONS'): subprocess.run(['git', 'add', '--', 'water/ramsar.json', 'water/darksky.json', 'water/wetlands.json'], stderr=subprocess.DEVNULL)
except Exception as e: print('explorer data: skipped tonight -', str(e)[:100])
try:  # 24.9.25: photos, context and monthly climate for every curated explorer spot (our own copy)
    import explorer_enrich
    explorer_enrich.main(600)
    if os.environ.get('GITHUB_ACTIONS'): subprocess.run(['git', 'add', '--', 'water/xs/guide-enrich.json'], stderr=subprocess.DEVNULL)
except Exception as e: print('explorer enrich: skipped tonight -', str(e)[:100])
try:  # 24.9.20: country point files for the lead maps on country, fishing and bathing-water pages
    import country_points
    country_points.main('.')
    if os.environ.get('GITHUB_ACTIONS'): subprocess.run(['git', 'add', '--', 'water/cc', 'water/xs/wet.json'], stderr=subprocess.DEVNULL)
except Exception as e: print('country points: skipped tonight -', str(e)[:100])
try:  # 24.9.18: live disaster alerts (GDACS, UN/EC – tropical cyclones, quakes, tsunamis, floods, volcanoes) as the fallback the swim map reads when GDACS itself is unreachable
    req = urllib.request.Request('https://www.gdacs.org/gdacsapi/api/events/geteventlist/MAP?eventlist=TC;EQ;TS;FL;VO', headers={'User-Agent': 'DipMapper/1.0 (+https://dipmapper.com/about)'})
    j = json.load(urllib.request.urlopen(req, timeout=60))
    if isinstance(j, dict) and isinstance(j.get('features'), list):
        json.dump({'type': 'FeatureCollection', 'at': time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()), 'features': j['features']}, open('water/alerts.json', 'w'), separators=(',', ':'))
        if os.environ.get('GITHUB_ACTIONS'): subprocess.run(['git', 'add', '--', 'water/alerts.json'])
except Exception as e: print('alerts: GDACS not reachable tonight -', str(e)[:100])
try:  # 24.9.17: preload first (28 minutes at most) so the busy public map servers are never the only source
    import preload
    preload.main(28)
    if os.environ.get('GITHUB_ACTIONS'): subprocess.run(['git', 'add', '--', 'water/pre', 'water/xs'])
except Exception as e: print('preload: skipped tonight -', str(e)[:120])
T0 = time.time()
C.DEADLINE = time.time() + 18 * 60
OUT = 'water/osm'; os.makedirs(OUT, exist_ok=True)
targets = json.load(open('_tools/crawl-targets.json', encoding='utf8'))
def path(t): return os.path.join(OUT, '%.2f_%.2f.json' % (t['la'], t['lo']))
def age(t): p = path(t); return os.path.getmtime(p) if os.path.exists(p) else 0
def el(v):
    tg = {k: v[k] for k in C.KEEP if k in v}; tg['name'] = v['n']
    if v.get('a') == 'ice_rink': tg['leisure'] = 'ice_rink'
    else: tg['amenity'] = v.get('a', '')
    if v.get('pk'): tg['dm:parking'] = '%s m%s' % (v['pk']['m'], (' · ' + v['pk']['n']) if v['pk'].get('n') else '') + (' · fee' if v['pk'].get('fee') == 'yes' else ' · free' if v['pk'].get('fee') == 'no' else '')
    tg['dm:water'] = v.get('w', '')
    return {'type': {'n': 'node', 'w': 'way', 'r': 'relation'}.get(v['o'][0], 'node'), 'id': int(v['o'][1:]), 'lat': v['la'], 'lon': v['lo'], 'tags': tg}
FULL = len([f for f in os.listdir(OUT) if f.endswith('.json')]) < 100
BY = {}
if FULL:
    import runpy, gzip, base64
    runpy.run_path('_tools/collect2.py', run_name='__main__')
    res = json.loads(gzip.decompress(base64.b64decode(json.load(open('data-collect2.json'))['gz'])))
    BY = {a['id']: a for a in res.get('venues', [])}
done = 0
for t in (targets if FULL else sorted(targets, key=age)[:24]):
    if not FULL and time.time() > C.DEADLINE: break
    r = BY.get(t['id']) if FULL else C.venues(t)
    if not r: print('venues: no answer for', t['id'], '- the last good file stays online'); continue
    v = r['v']
    if not v and os.path.exists(path(t)): print('venues: empty answer for', t['id'], '- keeping the last good file'); continue
    food = [x for x in v if x.get('a') in ('restaurant', 'bar', 'cafe', 'pub', 'biergarten', 'ice_cream')]
    out = {'at': time.strftime('%Y-%m-%d'), 'area': t['id'], 'licence': 'OpenStreetMap contributors, ODbL 1.0',
           'bars': [el(x) for x in food if x.get('a') in ('bar', 'pub', 'biergarten') or x.get('w') == 'beach'][:80],
           'food': [el(x) for x in food][:120], 'fish': [el(x) for x in food if x.get('fish')][:80],
           'ice': [el(x) for x in v if x.get('a') == 'ice_rink'][:30]}
    json.dump(out, open(path(t), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); done += 1
print('venues refreshed:', done, 'areas;', C.DIAG[:5])
try:  # 24.8: restaurants and bars live on the swim map ("Eat & drink" layer), which reads this index of the venue files
    ks = sorted(f[:-5] for f in os.listdir(OUT) if f.endswith('.json') and f[0] in '-0123456789')
    json.dump({'at': time.strftime('%Y-%m-%d'), 'k': ks}, open(os.path.join(OUT, 'index.json'), 'w'), separators=(',', ':'))
    print('venue index:', len(ks), 'areas')
except Exception as e: print('venue index not written:', e)
def left(cap):  # minutes this step may use, always inside the 90-minute job limit
    return max(0, min(cap, (T0 + 78 * 60 - time.time()) / 60))
try:
    import photo_bake; m = left(20)
    if m > 3: photo_bake.main(m)  # photos found in advance: hero and card pictures show at once
except Exception as e: print('photos not checked:', e)
try:
    import official_beaches
    if left(10) > 4: official_beaches.main(not os.path.exists('water/og/index.json'))  # official beach programmes outside Europe, weekly
except Exception as e: print('official beaches not collected:', e)
try:
    import nature_index; m = left(15)
    if m > 3: nature_index.main(m)  # nature explorer answers at once from the index
except Exception as e: print('nature index not built:', e)
SRC = {
 'MET Norway forecast': 'https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=46.5&lon=6.6',
 'MET Norway ocean': 'https://api.met.no/weatherapi/oceanforecast/2.0/complete?lat=60.10&lon=5.00',
 'NOAA CoastWatch ERDDAP (sea temperature)': 'https://coastwatch.pfeg.noaa.gov/erddap/info/jplMURSST41/index.json',
 'PacIOOS ERDDAP (waves)': 'https://pae-paha.pacioos.hawaii.edu/erddap/info/index.json?itemsPerPage=1',
 'Environment Agency flood monitoring': 'https://environment.data.gov.uk/flood-monitoring/id/stations?_limit=1',
 'PEGELONLINE': 'https://www.pegelonline.wsv.de/webservices/rest-api/v2/stations.json?limit=1',
 'USGS water services': 'https://waterservices.usgs.gov/nwis/iv/?format=json&sites=12113390&parameterCd=00065',
 'OpenStreetMap Overpass': 'https://overpass-api.de/api/status',
 'Wikidata query service': 'https://query.wikidata.org/sparql?query=ASK%7B%7D&format=json',
 'Wikimedia Commons API': 'https://commons.wikimedia.org/w/api.php?action=query&meta=siteinfo&format=json',
 'NASA POWER climate': 'https://power.larc.nasa.gov/api/system/manager/parameters?community=RE&temporal=climatology',
 'OpenFreeMap tiles': 'https://tiles.openfreemap.org/styles/liberty',
}
reg_p = 'water/source-health.json'
reg = json.load(open(reg_p)) if os.path.exists(reg_p) else {}
for name, u in SRC.items():
    ok, code = False, ''
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': C.UA}), timeout=30); code = r.status; ok = 200 <= r.status < 300
    except Exception as e: code = str(e)[:80]
    e = reg.get(name, {}); e['checked'] = time.strftime('%Y-%m-%d'); e['status'] = 'ok' if ok else 'failing'; e['detail'] = str(code)
    if ok: e['last_ok'] = e['checked']; e['fails_in_a_row'] = 0
    else: e['fails_in_a_row'] = e.get('fails_in_a_row', 0) + 1
    e['needs_replacement'] = e['fails_in_a_row'] >= 7
    reg[name] = e; time.sleep(1)
json.dump(reg, open(reg_p, 'w'), indent=1)
print('source health:', {k: v['status'] for k, v in reg.items()})
try:  # 24.9.15: the world base (water/wb) follows the latest Wikidata collection and picks every night
    subprocess.run([sys.executable, '_tools/world_base.py', '.'], timeout=300)
except Exception as e: print('world base not rebuilt:', e)
if os.environ.get('GITHUB_ACTIONS'):
    subprocess.run(['git', 'add', '--', 'water/wb', 'water/photos', 'water/nx', 'water/og', 'water/index.json'])
