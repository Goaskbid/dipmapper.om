"""24.9.78 – experiences whose map position is only a rough one (a country or island centre, one point shared by places
that are not the same, a single decimal) are placed where they really are. The name is looked up in OpenStreetMap
(Nominatim, ODbL; one request every 1.2 s, at most 60 a night, with the usage policy's User-Agent); a result is taken
only when it lies in the same country and within 250 km of the old point. Fixed points are kept in
_tools/picks-geo.json (with the OSM object as source) and applied to picks.json, so a place is looked up once.
Usage: python3 _tools/pick_geofix.py [repo] [--offline]"""
import json, math, os, re, sys, time, urllib.parse, urllib.request, collections
R = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
P = lambda *a: os.path.join(R, *a)
UA = 'DipMapper/1.0 (+https://dipmapper.com; info@dipmapper.com)'
KNOWN = {  # checked by hand against OpenStreetMap
    'snorkel-daymaniyat': (23.8530, 58.1010, 'OSM: Ad Dimaniyat Islands nature reserve'),
}
DROP = r'(?i)\b(snorkel(?:l?ing)?|boat|trip|tour|tours|cruise|cruises|dive|diving|kayak(?:ing)?|paddle|paddling|swim(?:ming)?|whale|watching|safari|rafting|raft|day|from|with|and|the|half-day|full-day|sightseeing|ferry|rental|hire|by|on|lake|sea|river)\b'
def km(a, b, c, d):
    p = math.pi / 180; x = math.sin((c - a) * p / 2); y = math.sin((d - b) * p / 2)
    return 12742 * math.asin(math.sqrt(x * x + math.cos(a * p) * math.cos(c * p) * y * y))
def rough(x, shared):
    la, lo = x.get('la'), x.get('lo')
    if la is None or lo is None: return False
    dec = lambda v: len(str(v).split('.')[1]) if '.' in str(v) else 0
    return (dec(la) <= 1 and dec(lo) <= 1) or shared[(la, lo)] > 1
def query(q, cc):
    u = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode({'q': q, 'format': 'jsonv2', 'limit': 3, 'countrycodes': cc.lower(), 'accept-language': 'en'})
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=25) as r: return json.load(r)
def run(offline=False, cap=60):
    picks = json.load(open(P('picks.json'), encoding='utf8'))
    gp = P('_tools', 'picks-geo.json'); G = json.load(open(gp, encoding='utf8')) if os.path.exists(gp) else {}
    for k, (la, lo, src) in KNOWN.items(): G.setdefault(k, {'la': la, 'lo': lo, 'src': src})
    shared = collections.Counter((x.get('la'), x.get('lo')) for x in picks)
    todo = [x for x in picks if x['id'] not in G and x.get('cc') and rough(x, shared)]
    n = 0
    for x in todo if not offline else []:
        if n >= cap: break
        core = re.sub(r'\s+', ' ', re.sub(DROP, ' ', re.sub(r'[,()–-]', ' ', x['n']))).strip()
        if len(core) < 3: G[x['id']] = {'skip': 'name too generic'}; continue
        try: res = query(core, x['cc'])
        except Exception as e: print('geofix: lookup stopped –', str(e)[:80]); break
        n += 1; time.sleep(1.2)
        # only real features (an island, reef, bay, beach, park, attraction …) – never a town centre or an admin area, which would be no better
        ok = [r for r in res if km(x['la'], x['lo'], float(r['lat']), float(r['lon'])) <= 250 and r.get('category') != 'boundary'
              and not (r.get('category') == 'place' and r.get('type') in ('city', 'town', 'village', 'suburb', 'hamlet', 'state', 'country', 'county', 'region', 'municipality', 'neighbourhood', 'quarter'))]
        if ok: r = ok[0]; G[x['id']] = {'la': round(float(r['lat']), 5), 'lo': round(float(r['lon']), 5), 'src': 'OSM %s %s: %s' % (r.get('osm_type'), r.get('osm_id'), r.get('display_name', '')[:80])}
        else: G[x['id']] = {'skip': 'no match within 250 km', 'at': time.strftime('%Y-%m-%d')}
    ch = 0
    for x in picks:
        g = G.get(x['id'])
        if g and 'la' in g and (x.get('la'), x.get('lo')) != (g['la'], g['lo']): x['la'], x['lo'] = g['la'], g['lo']; ch += 1
    json.dump(G, open(gp, 'w', encoding='utf8'), ensure_ascii=False, indent=0, sort_keys=True)
    if ch: json.dump(picks, open(P('picks.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('geofix: %d rough positions, %d looked up tonight, %d moved' % (len(todo), n, ch))
    return ['picks.json', '_tools/picks-geo.json'] if ch or n else []
if __name__ == '__main__': run('--offline' in sys.argv)
