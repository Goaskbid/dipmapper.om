"""Worldwide kite, windsurf and surf points (24.9.30). The nightly preload grows region by region, so the explorers
had only 50 kite and 50 windsurf points. Once a week per sport (one sport per night) this asks Overpass for every OpenStreetMap object tagged with the
sport worldwide (one query per sport, tag-indexed, 180 s timeout) and merges the result into water/xs/<kind>.json.
Bounded: three requests a week; answers carrying a 'remark' (incomplete) are ignored; the file is never shrunk."""
import json, os, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = 'DipMapper/1.0 (+https://dipmapper.com/about; info@dipmapper.com)'
Q = {'kite': 'nwr[sport~"kitesurfing|kiteboarding|kite"]', 'wind': 'nwr[sport~"windsurfing|wingfoil"]', 'surf': 'nwr[sport~"(^|;)surfing"]',
     'sail': 'nwr[sport~"sailing"]'}  # 24.9.31: sailing clubs/schools worldwide too (the preload only grows region by region)
def ask(stmt):
    body = urllib.parse.urlencode({'data': '[out:json][timeout:180];%s;out center tags 20000;' % stmt}).encode()
    for url in ('https://overpass.kumi.systems/api/interpreter', 'https://overpass-api.de/api/interpreter'):
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request(url, data=body, headers={'User-Agent': UA}), timeout=200))
            if not j.get('remark'): return j.get('elements', [])
        except Exception as e: print('sport points', url, str(e)[:80])
    return None
def run(force=False):
    st = os.path.join(ROOT, '_tools', 'sport-points-state.json')
    s = json.load(open(st)) if os.path.exists(st) else {}
    due = [k for k in Q if force or time.time() - s.get(k, 0) > 6.5 * 86400]
    if not due: print('sport points: weekly, not due'); return {'due': False}
    res = {}
    first = [k for k in due if k not in s]  # 24.9.31: sports never fetched are all caught up in the first night, then one per night
    for k in (first or due[:1]) if not force else due:
        stmt = Q[k]
        es = ask(stmt)
        if es is None: res[k] = 'failed'; continue
        path = os.path.join(ROOT, 'water', 'xs', k + '.json')
        d = json.load(open(path)) if os.path.exists(path) else {'licence': 'OpenStreetMap contributors, ODbL', 'p': []}
        rows = {r[4] if len(r) > 4 else '%s,%s' % (r[0], r[1]): r for r in d['p']}; before = len(rows)
        for e in es:
            t = e.get('tags', {}); la = e.get('lat') or (e.get('center') or {}).get('lat'); lo = e.get('lon') or (e.get('center') or {}).get('lon')
            if la is None or lo is None: continue
            c = 'm' if t.get('leisure') == 'marina' else 's' if t.get('leisure') == 'slipway' else 'c' if t.get('club') or t.get('amenity') == 'school' or t.get('school') else 'r' if t.get('shop') or t.get('rental') else 'p'
            rid = e['type'][0] + str(e['id']); rows.setdefault(rid, [round(la, 4), round(lo, 4), c, (t.get('name') or '')[:60], rid])
        d['p'] = sorted(rows.values()); d['at'] = time.strftime('%Y-%m-%d')
        json.dump(d, open(path, 'w'), ensure_ascii=False, separators=(',', ':')); res[k] = '%d -> %d' % (before, len(rows)); s[k] = time.time()
        time.sleep(10)
    s['last'] = res; json.dump(s, open(st, 'w'))
    print('sport points', res); return {'due': True, 'res': res}
if __name__ == '__main__': run(True)
