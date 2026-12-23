"""Photos for curated places (24.9.38). A place in the directory that OpenStreetMap links to Wikidata gets that item's
main photo (Wikidata P18, a Wikimedia Commons file). The page shows it through Special:FilePath; the browser credit
guard and the nightly credit bake add author and licence or remove the photo if its licence does not allow our use.
Writes water/cur/photos.json {qid: file}. Weekly; small batches; keeps the last good result when Wikidata is busy."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from status_check import _post
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(R, 'water', 'cur', 'photos.json')
def run(force=False):
    try: old = json.load(open(OUT))
    except Exception: old = {'at': '', 'p': {}}
    if not force and old.get('at') and time.time() - time.mktime(time.strptime(old['at'], '%Y-%m-%d')) < 7 * 86400: return {'photos': len(old['p']), 'skipped': True}
    q = set()
    import glob
    for f in glob.glob(os.path.join(R, 'water', 'pre', '*', '*.json')) + glob.glob(os.path.join(R, 'water', 'cur', 'world-*.json')):
        try: es = json.load(open(f)).get('e', [])
        except Exception: continue
        for e in es:
            t = e[4] if len(e) > 4 and isinstance(e[4], dict) else (e[3] if len(e) > 3 and isinstance(e[3], dict) else {})
            w = str(t.get('wikidata', '')).split(';')[0].strip()
            if w.startswith('Q') and w[1:].isdigit(): q.add(w)
    for f in glob.glob(os.path.join(R, 'water', 'world', '*', '*.json')):  # 24.9.53: photos for the world layer too
        try:
            for r in json.load(open(f, encoding='utf8')).get('e', []):
                if len(r) > 12 and str(r[12]).startswith('Q'): q.add(r[12])
        except Exception: pass
    q = sorted(q); P = dict(old.get('p', {}))
    for i in range(0, len(q), 150):
        part = q[i:i + 150]
        try:
            j = _post('SELECT ?i ?img WHERE { VALUES ?i { %s } ?i wdt:P18 ?img }' % ' '.join('wd:' + x for x in part))
        except Exception as e:
            print('curated photos: Wikidata busy, keeping the last result –', str(e)[:60]); break
        for b in j['results']['bindings']:
            P[b['i']['value'].rsplit('/', 1)[1]] = b['img']['value'].rsplit('/', 1)[1]
        time.sleep(2)
    json.dump({'at': time.strftime('%Y-%m-%d'), 'licence': 'File names from Wikidata (CC0); photos credited from Wikimedia Commons', 'p': P}, open(OUT, 'w'), separators=(',', ':'))
    print('curated photos: %d of %d linked items have a photo' % (len(P), len(q)))
    return {'photos': len(P)}
if __name__ == '__main__': run(True)
