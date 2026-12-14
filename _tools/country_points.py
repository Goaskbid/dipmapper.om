"""Country point files for the lead maps on country, fishing and bathing-water pages: water/cc/<cc>.json
[lat, lon, kind, name, detail] – kind b = official EU bathing water (detail = latest class letter), p = known water place from the
world base (detail = type), x = curated experience (detail = page). Built from files already in the repo; run after world_base.
Usage: python3 _tools/country_points.py [repo]"""
import json, glob, os, sys, collections
def main(R='.'):
    P = collections.defaultdict(dict)
    for f in glob.glob(os.path.join(R, 'water/w_*.json')):
        for p in json.load(open(f, encoding='utf8')).get('p', []):
            if len(p) > 5 and p[3]: P[p[3].lower()][(round(p[0], 4), round(p[1], 4))] = [round(p[0], 4), round(p[1], 4), 'b', p[2][:60].title() if p[2].isupper() else p[2][:60], (p[5] or '')[:1]]
    for f in glob.glob(os.path.join(R, 'water/wb/*.json')):
        if f.endswith('index.json'): continue
        for p in json.load(open(f, encoding='utf8')).get('p', []):
            if p[3]: P[p[3].lower()].setdefault((round(p[0], 4), round(p[1], 4)), [round(p[0], 4), round(p[1], 4), 'p', p[2][:60], p[5] or p[4] or ''])
    for p in json.load(open(os.path.join(R, 'picks.json'), encoding='utf8')):
        if p.get('cc') and isinstance(p.get('la'), (int, float)): P[p['cc'].lower()][(round(p['la'], 4), round(p['lo'], 4))] = [round(p['la'], 4), round(p['lo'], 4), 'x', p['n'][:70], p.get('pg') or '']
    os.makedirs(os.path.join(R, 'water/cc'), exist_ok=True)
    eu = []
    for cc, d in P.items():
        rows = sorted(d.values()); eu += [r for r in rows if r[2] == 'b']
        json.dump({'cc': cc, 'p': rows}, open(os.path.join(R, 'water/cc/%s.json' % cc), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    xs = sorted(r for d in P.values() for r in d.values() if r[2] == 'x')
    json.dump({'cc': 'x', 'p': xs}, open(os.path.join(R, 'water/cc/x.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    json.dump({'cc': 'eu', 'p': sorted(eu)}, open(os.path.join(R, 'water/cc/eu.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('country points: %d countries, %d EU bathing waters' % (len(P), len(eu)))
    wetland_points(R)

def wetland_points(R='.'):
    """Every wetland and lagoon in the nature index (Wikidata, CC0) as one small file, so the Wetlands explorer opens on a full world map."""
    out = []
    for f in glob.glob(os.path.join(R, 'water/nx/*/*.json')):
        try: rows = json.load(open(f, encoding='utf8'))
        except Exception: continue
        for r in rows:
            if r[1] in ('Q170321', 'Q187223'): out.append([r[0], round(r[2], 4), round(r[3], 4), 'w' if r[1] == 'Q170321' else 'l', r[4][:60], r[5] or '', r[6] if r[6] != '' else None])
    if len(out) < 1000: print('wetland points: too few (%d) - kept the previous file' % len(out)); return
    os.makedirs(os.path.join(R, 'water/xs'), exist_ok=True)
    json.dump({'source': 'Wikidata (CC0)', 'fields': ['qid', 'lat', 'lon', 'kind', 'name', 'image', 'area_km2'], 'p': sorted(out)}, open(os.path.join(R, 'water/xs/wet.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('wetland points: %d' % len(out))
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else '.')
