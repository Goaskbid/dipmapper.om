"""DipMapper 24.9.48 – the Water Atlas opens on a world map: the four best-documented places of every kind in every
country (from the atlas pages' own map data), one colour and icon per kind, with search, list and map in sync through
the discovery shell. Idempotent; writes sx/m-atlasworld-<hash>.json.  Usage: python3 _tools/atlas_map.py [repo]"""
import glob, hashlib, html, json, os, re, sys, unicodedata
R = sys.argv[1] if len(sys.argv) > 1 else '.'
KINDS = [('beach', 'Beaches', '#0e7490', 'beach'), ('waterfall', 'Waterfalls', '#2563eb', 'river'), ('lagoon', 'Lagoons', '#0d9488', 'wave'),
         ('lighthouse', 'Lighthouses', '#b45309', 'flag'), ('reservoir', 'Reservoirs', '#4f46e5', 'drop'), ('bay', 'Bays', '#0369a1', 'boat'),
         ('island', 'Islands', '#15803d', 'palm'), ('fjord', 'Fjords', '#334155', 'ship'), ('spring', 'Springs', '#0891b2', 'drop'),
         ('cove', 'Coves', '#be185d', 'beach'), ('marina', 'Marinas', '#7c3aed', 'boat'), ('hot-spring', 'Hot springs', '#dc2626', 'spa')]
SING = {'beach': 'beach', 'waterfall': 'waterfall', 'lagoon': 'lagoon', 'lighthouse': 'lighthouse', 'reservoir': 'reservoir', 'bay': 'bay', 'island': 'island',
        'fjord': 'fjord', 'spring': 'spring', 'cove': 'cove', 'marina': 'marina', 'hot-spring': 'hot spring'}
PER = 4
slug = lambda s: re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).strip('-')
def run():
    try: CC = {slug(v): k.lower() for k, v in json.load(open(os.path.join(R, 'water/kg/cc-names.json'), encoding='utf8')).items()}
    except Exception: CC = {}
    CC.update({'united-states': 'us', 'united-kingdom': 'gb', 'south-korea': 'kr', 'russia': 'ru', 'vietnam': 'vn', 'czechia': 'cz', 'turkiye': 'tr', 'turkey': 'tr', 'iran': 'ir',
               'syria': 'sy', 'laos': 'la', 'bolivia': 'bo', 'venezuela': 've', 'tanzania': 'tz', 'taiwan': 'tw', 'moldova': 'md', 'north-korea': 'kp', 'micronesia': 'fm',
               'democratic-republic-of-the-congo': 'cd', 'republic-of-the-congo': 'cg', 'ivory-coast': 'ci', 'cape-verde': 'cv', 'brunei': 'bn', 'palestine': 'ps', 'kosovo': 'xk', 'dr-congo': 'cd', 'saint-helena': 'sh', 'sint-maarten': 'sx', 'falkland-islands': 'fk', 'south-georgia': 'gs'})
    pts = []
    for k, lab, col, ic in KINDS:
        for f in sorted(glob.glob(os.path.join(R, 'atlas', k + '-*.html'))):
            ctry = os.path.basename(f)[len(k) + 1:-5]
            if k == 'spring' and ctry.startswith('hot'): continue
            s = open(f, encoding='utf8').read()
            m = re.search(r'<section class="dmTabMap[^"]*" data-src="([^"]+)"', s)
            if not m: continue
            try: d = json.load(open(os.path.join(R, m.group(1).lstrip('/')), encoding='utf8'))
            except Exception: continue
            name = ctry.replace('-', ' ').title().replace(' And ', ' and ').replace(' Of ', ' of ').replace(' The ', ' the ')
            for i, p in enumerate((d.get('pts') or [])[:PER]):
                if p[1] is None: continue
                pts.append([p[0], round(p[1], 4), round(p[2], 4), '/atlas/%s-%s%s' % (k, ctry, p[3] if str(p[3]).startswith('#') else ''), k,
                            '#%d %s in %s' % (i + 1, SING[k], name), None, CC.get(ctry, ''), name])
    if not pts: print('atlas_map: no atlas data'); return 0
    body = json.dumps({'cats': [[k, lab, col, ic] for k, lab, col, ic in KINDS], 'ic': 'globe', 'col': '#0e7490', 'pts': pts}, ensure_ascii=False, separators=(',', ':'))
    src = '/sx/m-atlasworld-%s.json' % hashlib.md5(body.encode()).hexdigest()[:10]
    for old in glob.glob(os.path.join(R, 'sx', 'm-atlasworld-*.json')):
        if not old.endswith(src.split('/')[-1]): os.remove(old)
    open(os.path.join(R, src.lstrip('/')), 'w', encoding='utf8').write(body)
    p = os.path.join(R, 'water-atlas.html'); s = open(p, encoding='utf8').read(); s0 = s
    nc = len({x[8] for x in pts})
    sec = ('<!--dmAtlasMap--><section class="dmTabMap" data-src="%s" aria-label="World map of the water atlas"><div class="tmHd"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-globe"/></svg> The atlas on one map</h2>'
           '<p>The %s best-documented places – the top %d of every kind in each of %d countries. Switch kinds on and off, search a name or a country, tap a result to fly there.</p></div>'
           '<div class="tmMap" role="region" aria-label="World map of the water atlas"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section><!--/dmAtlasMap-->') % (src, format(len(pts), ','), PER, nc)
    s = re.sub(r'<!--dmAtlasMap-->.*?<!--/dmAtlasMap-->', '', s, flags=re.S)
    s = re.sub(r'(<main[^>]*>)', lambda m: m.group(1) + sec, s, count=1)
    if s != s0: open(p, 'w', encoding='utf8').write(s)
    print('atlas_map: %d places, %d countries' % (len(pts), nc)); wetlands(); return 1

def wetlands():
    """The wetlands explorer opens on every Ramsar wetland of international importance worldwide – searchable by name or
    country, listed beside the map, tap to fly in. The live-conditions map further down stays as it was."""
    try: d = json.load(open(os.path.join(R, 'water', 'ramsar.json'), encoding='utf8'))
    except Exception: return 0
    F = d['fields']; rows = [dict(zip(F, p)) for p in d['p']]
    try: CN = {k.lower(): v for k, v in json.load(open(os.path.join(R, 'water/kg/cc-names.json'), encoding='utf8')).items()}
    except Exception: CN = {}
    pts = []
    for r in rows:
        if r['lat'] is None or r['lon'] is None: continue
        a = r.get('area_km2')
        size = ('%s km²' % (format(round(a), ',') if a >= 10 else ('%.1f' % a))) if isinstance(a, (int, float)) and a > 0 else ''
        cat = 'big' if isinstance(a, (int, float)) and a >= 500 else 'mid' if isinstance(a, (int, float)) and a >= 20 else 'small'
        pts.append([r['name'], round(r['lat'], 4), round(r['lon'], 4), '/spots?lat=%.5f&lon=%.5f&name=%s' % (r['lat'], r['lon'], __import__('urllib.parse').parse.quote(r['name'])),
                    cat, 'Ramsar wetland' + (' · ' + size if size else ''), None, (r.get('cc') or '').lower(), CN.get((r.get('cc') or '').lower(), '')])
    if not pts: return 0
    cats = [['big', 'Large (500 km² and more)', '#166534', 'leaf'], ['mid', 'Medium (20–500 km²)', '#4d7c0f', 'leaf'], ['small', 'Small (under 20 km²)', '#65a30d', 'leaf']]
    body = json.dumps({'cats': cats, 'ic': 'leaf', 'col': '#4d7c0f', 'pts': pts}, ensure_ascii=False, separators=(',', ':'))
    src = '/sx/m-ramsar-%s.json' % hashlib.md5(body.encode()).hexdigest()[:10]
    for old in glob.glob(os.path.join(R, 'sx', 'm-ramsar-*.json')):
        if not old.endswith(src.split('/')[-1]): os.remove(old)
    open(os.path.join(R, src.lstrip('/')), 'w', encoding='utf8').write(body)
    p = os.path.join(R, 'wetlands-explorer.html'); s = open(p, encoding='utf8').read(); s0 = s
    nc = len({x[7] for x in pts if x[7]})
    sec = ('<!--dmWetMap--><section class="dmTabMap" data-src="%s" aria-label="World map of Ramsar wetlands"><div class="tmHd"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-globe"/></svg> Every Ramsar wetland in the world</h2>'
           '<p>%s wetlands of international importance in %d countries. Search a name or a country, switch sizes on and off, tap a result to fly there.</p></div>'
           '<div class="tmMap" role="region" aria-label="World map of Ramsar wetlands"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section><!--/dmWetMap-->') % (src, format(len(pts), ','), nc)
    s = re.sub(r'<!--dmWetMap-->.*?<!--/dmWetMap-->', '', s, flags=re.S)
    s = re.sub(r'(<main[^>]*>)', lambda m: m.group(1) + sec, s, count=1)
    if s != s0: open(p, 'w', encoding='utf8').write(s)
    print('atlas_map: %d Ramsar wetlands in %d countries' % (len(pts), nc)); return 1

if __name__ == '__main__': run()
