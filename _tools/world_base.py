"""DipMapper world base: every search on the swim map, anywhere on earth, starts from places DipMapper already holds –
no map server needed. Built from data-collect2.json (Wikidata, CC0: beaches, coves, hot springs, waterfalls, lagoons) and the
curated picks (picks.json). Output: water/wb/<lat5>_<lon5>.json (5-degree tiles, well under GitHub's 1,000-files-per-folder view)
plus water/wb/index.json. Rerun after data-collect2.json or picks.json change."""
import json, gzip, base64, os, re, math, collections, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = os.path.join(R, 'water/wb'); os.makedirs(OUT, exist_ok=True)
d = json.load(open(os.path.join(R, 'data-collect2.json')))
wd = json.loads(gzip.decompress(base64.b64decode(d['gz']))).get('wd', {})
KIND = {'beach': 'beach', 'cove': 'beach', 'hot-spring': 'thermal', 'waterfall': 'wild', 'lagoon': 'wild'}
BADD = re.compile(r'\b(neighbou?rhood|district|municipality|village|town|city|suburb|human settlement|station|railway|hotel|airport|harbou?r|port|military|naval|park and ride|street|resort town|commune|census)\b', re.I)
T = collections.defaultdict(list); seen = set(); n = 0
def key(la, lo): return '%d_%d' % (math.floor(la / 5) * 5, math.floor(lo / 5) * 5)
for cls, kind in KIND.items():
    for r in wd.get(cls, {}).get('rows', []):
        q, name, la, lo, cc, img, sl, wp, desc = r
        if not name or name.startswith('Q') or (cls in ('beach', 'cove', 'lagoon') and BADD.search(desc or '')): continue
        k = (round(la, 3), round(lo, 3))
        if k in seen: continue
        seen.add(k); T[key(la, lo)].append([round(la, 5), round(lo, 5), name, cc, kind, cls, img or '', sl, wp or '', (desc or '')[:90]]); n += 1
SW = re.compile(r'beach|swim|bath|spring|lagoon|pool|cenote|snorkel|waterfall|water park|sauna', re.I)
for p in json.load(open(os.path.join(R, 'picks.json'))):
    if not SW.search(p.get('a', '')) or not isinstance(p.get('la'), (int, float)): continue
    kind = 'thermal' if re.search('thermal|spring|sauna', p['a'], re.I) else 'pool' if re.search('water park', p['a'], re.I) else 'beach' if re.search('beach', p['a'], re.I) else 'wild'
    T[key(p['la'], p['lo'])].append([p['la'], p['lo'], p['n'], p.get('cc', ''), kind, 'pick', '', 50, '', p.get('a', ''), p['id']]); n += 1
def kmd(a, b, c, d):
    x = math.sin(math.radians(c - a) / 2); y = math.sin(math.radians(d - b) / 2); return 12742 * math.asin(math.sqrt(x * x + math.cos(math.radians(a)) * math.cos(math.radians(c)) * y * y))
def nn(x): return re.sub(r'\b(beach|playa|praia|pantai|plage|spiaggia|strand|the)\b|[^a-z0-9]', '', x.lower())
n = 0
for k, v in T.items():  # one place, one row: curated picks win over Wikidata rows within 0.8 km; the same name within 2 km counts once
    keep = []
    for r in sorted(v, key=lambda r: (r[5] != 'pick', -r[7])):
        if any((q[5] == 'pick' and r[5] != 'pick' and kmd(r[0], r[1], q[0], q[1]) < 0.8) or (nn(q[2]) == nn(r[2]) and kmd(r[0], r[1], q[0], q[1]) < 2) for q in keep): continue
        keep.append(r)
    T[k] = keep; n += len(keep)
for f in os.listdir(OUT):
    if f.endswith('.json'): os.remove(os.path.join(OUT, f))
for k, v in T.items():
    v.sort(key=lambda r: -r[7])
    json.dump({'licence': 'Wikidata CC0; curated picks © DipMapper', 'p': v}, open(os.path.join(OUT, k + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
json.dump({'tile_deg': 5, 'places': n, 'k': sorted(T)}, open(os.path.join(OUT, 'index.json'), 'w'), separators=(',', ':'))
print('world base:', n, 'places in', len(T), 'tiles')
