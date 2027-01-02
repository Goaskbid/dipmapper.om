"""Worldwide kite, windsurf and surf points (24.9.30). The nightly preload grows region by region, so the explorers
had only 50 kite and 50 windsurf points. Once a week per sport (one sport per night) this asks Overpass for every OpenStreetMap object tagged with the
sport worldwide (one query per sport, tag-indexed, 180 s timeout) and merges the result into water/xs/<kind>.json.
Bounded: three requests a week; answers carrying a 'remark' (incomplete) are ignored; the file is never shrunk."""
import re, json, os, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = 'DipMapper/1.0 (+https://dipmapper.com/about; info@dipmapper.com)'
Q = {'kite': 'nwr[sport~"kitesurfing|kiteboarding|kite"];nwr["kitesurfing"~"yes|designated"]', 'wind': 'nwr[sport~"windsurfing|wingfoil|wing_foil|wingsurf"];nwr["windsurfing"~"yes|designated"]',
     # v25.2: every way OpenStreetMap marks a surf break – sport=surfing (also in lists), the surfing key on beaches, and named surf breaks
     'surf': 'nwr[sport~"(^|;)(surfing|surf|bodyboarding)(;|$)"];nwr["surfing"~"yes|designated|surf_spot|beginner|intermediate|advanced|expert"];nwr["surf_spot"];nwr[name~"surf ?(break|spot)",i]',
     'sail': 'nwr[sport~"sailing"]',  # 24.9.31: sailing clubs/schools worldwide too (the preload only grows region by region)
     # 24.9.35: worldwide catalogues for the curated directory (named places only, kept with their facts)
     'dive': 'nwr[amenity=dive_centre][name];nwr[shop=scuba_diving][name];nwr[sport~"scuba_diving|free_diving"][name]',
     'rental': 'nwr[amenity=boat_rental][name]',
     'paddle': 'nwr[sport~"canoe|kayak|stand_up_paddleboarding|rafting"][name]',
     'wake': 'nwr[sport~"water_ski|wakeboard"][name]',
     'warm': 'nwr[leisure=water_park][name];nwr[natural=hot_spring][name];nwr[amenity=public_bath][name]',  # 24.9.36
     'ice': 'nwr[leisure=ice_rink][name]',
     # 24.9.39: more of the world for the curated directory – swimming areas, marinas, ferry piers and boat ramps
     'swimarea': 'nwr[leisure~"^(swimming_area|bathing_place)$"][name]',
     'marina': 'nwr[leisure=marina][name]',
     'ferry': 'nwr[amenity=ferry_terminal][name]',
     'slipway': 'nwr[leisure=slipway][name]',
     'lido': 'nwr[leisure=sports_centre][sport~"swimming"][name]',
     # 24.9.51: the full spectrum – wrecks, fish restaurants, waterfront bars and restaurants, wildlife watching
     'wreck': 'nwr[historic=wreck][name];node["seamark:type"=wreck][name]',
     'seafood': 'nwr[amenity~"^(restaurant|fast_food)$"][cuisine~"seafood|fish|sushi|oyster|lobster",i][name]',
     'waterbar': 'nwr[amenity~"^(bar|pub|cafe|biergarten|restaurant)$"][name~"(beach|plage|playa|praia|spiaggia|strand|lido|marina|harbou?r|hafen|seebad|seeblick|lakeside|seaside|seafront|waterfront|riverside|chiringuito|beach ?club|strandbar|lungomare|am see|au lac|bord de mer|al mare|sul lago)",i]',
     'wildlife': 'nwr[leisure=bird_hide][name];nwr[tourism~"^(attraction|viewpoint)$"][name~"whale|dolphin|seal|sea lion|turtle|manatee|orca|puffin|penguin|wildlife|bird|flamingo|crocodile|otter",i]'}
# 24.9.51: one worldwide question timed out every time ('failed' since November) – ask continent by continent instead
COMPLETE = False
STOP = time.time() + 14 * 60   # 24.9.51: at most 14 minutes a night for all questions
BOXES = [(-60, -180, 15, -30), (15, -180, 85, -30), (-60, -30, 35, 60), (35, -30, 72, 60), (-60, 60, 15, 180), (15, 60, 85, 180)]
XS_KINDS = ('kite', 'wind', 'surf', 'sail')  # these also feed the explorer point files
KEEP = ('name', 'sport', 'amenity', 'leisure', 'shop', 'club', 'natural', 'website', 'contact:website', 'phone', 'contact:phone', 'opening_hours',
        'operator', 'fee', 'description', 'addr:street', 'addr:housenumber', 'addr:city', 'wheelchair', 'supervised', 'lifeguard', 'access',
        'cuisine', 'outdoor_seating', 'historic', 'seamark:type', 'tourism', 'wreck:type', 'wreck:date_sunk', 'seamark:wreck:category', 'reservation',
        'depth', 'maxdepth', 'surface', 'capacity', 'wikipedia', 'wikidata', 'shower', 'toilets', 'drinking_water', 'rental')
def catalogue(k, es):
    """water/cur/world-<k>.json: named places with their facts, for curate_osm (OpenStreetMap, ODbL). Never shrinks on a bad night."""
    path = os.path.join(ROOT, 'water', 'cur', 'world-%s.json' % k); os.makedirs(os.path.dirname(path), exist_ok=True)
    old = json.load(open(path)) if os.path.exists(path) else {'licence': 'OpenStreetMap contributors, ODbL 1.0', 'e': []}
    rows = {e[0]: e for e in old['e']}
    for e in es:
        t = e.get('tags', {}); la = e.get('lat') or (e.get('center') or {}).get('lat'); lo = e.get('lon') or (e.get('center') or {}).get('lon')
        if la is None or lo is None or not t.get('name'): continue
        tt = {x: str(t[x])[:200] for x in KEEP if t.get(x)}
        rows[e['type'][0] + str(e['id'])] = [e['type'][0] + str(e['id']), round(la, 5), round(lo, 5), tt]
    out = {'licence': 'OpenStreetMap contributors, ODbL 1.0', 'at': time.strftime('%Y-%m-%d'), 'e': sorted(rows.values())}
    json.dump(out, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
    return len(rows)
def ask(stmt):
    """All six continental boxes; a box that fails is skipped (the file never shrinks), so one bad server costs little.
    Statements are wrapped in a union – without it only the last statement's result was returned."""
    out, ok = [], 0
    for (s_, w, n, e) in BOXES:
        if time.time() > STOP: print('sport points: time budget used, rest next night'); break
        parts = ''.join('%s(%s,%s,%s,%s);' % (x.strip(), s_, w, n, e) for x in stmt.split(';') if x.strip())
        body = urllib.parse.urlencode({'data': '[out:json][timeout:170];(%s);out center tags 20000;' % parts}).encode()
        for url in ('https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter'):
            try:
                j = json.load(urllib.request.urlopen(urllib.request.Request(url, data=body, headers={'User-Agent': UA}), timeout=190))
                if not j.get('remark'): out += j.get('elements', []); ok += 1; break
            except Exception as x: print('sport points', url, str(x)[:80])
        time.sleep(5)
    global COMPLETE; COMPLETE = ok == len(BOXES)
    return out if ok else None
def run(force=False):
    global STOP; STOP = time.time() + 14 * 60
    st = os.path.join(ROOT, '_tools', 'sport-points-state.json')
    s = json.load(open(st)) if os.path.exists(st) else {}
    due = [k for k in Q if force or time.time() - s.get(k, 0) > (6.5 if k in XS_KINDS else 27) * 86400]  # 24.9.51: catalogues monthly (repository size)
    if not due: print('sport points: weekly, not due'); return {'due': False}
    res = {}
    first = [k for k in due if k not in s][:3]  # catch-up: at most six new queries a night (24.9.39), then one per night
    for k in (first or due[:1]) if not force else due:
        stmt = Q[k]
        es = ask(stmt)
        if es is None: res[k] = 'failed'; continue
        cat = catalogue(k, es)
        if k not in XS_KINDS:
            res[k] = '%d places%s' % (cat, '' if COMPLETE else ' (partial, rest next night)')
            if COMPLETE: s[k] = time.time()
            time.sleep(10); continue
        path = os.path.join(ROOT, 'water', 'xs', k + '.json')
        d = json.load(open(path)) if os.path.exists(path) else {'licence': 'OpenStreetMap contributors, ODbL', 'p': []}
        rows = {r[4] if len(r) > 4 else '%s,%s' % (r[0], r[1]): r for r in d['p']}; before = len(rows)
        for e in es:
            t = e.get('tags', {}); la = e.get('lat') or (e.get('center') or {}).get('lat'); lo = e.get('lon') or (e.get('center') or {}).get('lon')
            if la is None or lo is None: continue
            c = 'm' if t.get('leisure') == 'marina' else 's' if t.get('leisure') == 'slipway' else 'c' if t.get('club') or t.get('amenity') == 'school' or t.get('school') else 'r' if t.get('shop') or t.get('rental') else 'p'
            rid = e['type'][0] + str(e['id']); rows.setdefault(rid, [round(la, 4), round(lo, 4), c, (t.get('name') or '')[:60], rid])
        if k == 'surf':   # 24.9.41: curated river waves and wave pools stay in, mislabelled buildings stay out
            try:
                for n, la, lo, desc, src in json.load(open(os.path.join(ROOT, '_tools', 'curated', 'surf-waves.json'), encoding='utf8'))['p']:
                    rid = 'dmw-' + re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')[:40]; rows[rid] = [la, lo, 'w', n[:60], rid, desc]
            except Exception as x: print('surf waves', x)
            rows = {i: r for i, r in rows.items() if not re.search(r'(?i)freizeitgeb[aä]ude|^building$', r[3] or '')}
        d['p'] = sorted(rows.values(), key=lambda r: (r[0], r[1])); d['at'] = time.strftime('%Y-%m-%d')
        json.dump(d, open(path, 'w'), ensure_ascii=False, separators=(',', ':')); res[k] = '%d -> %d' % (before, len(rows)); s[k] = time.time()
        time.sleep(10)
    s['last'] = res; json.dump(s, open(st, 'w'))
    print('sport points', res); return {'due': True, 'res': res}
if __name__ == '__main__': run(True)
