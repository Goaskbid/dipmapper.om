"""DipMapper nature index: islands, waterfalls, lakes, wetlands, hot springs, reserves, beaches and lighthouses from Wikidata (CC0),
stored as small map tiles (water/nx/<lat>_<lon>.json, 5 degree squares) so the nature explorer answers instantly instead of
waiting for a live Wikidata query. Built a share at a time by the daily refresh (time budget per night), then refreshed once a year.
Polite: one query at a time, identifying User-Agent, pauses, a query that times out is split into smaller strips and retried.
Keeps places with at least one Wikipedia article or a photo; the page still asks Wikidata live in the background for the rest.
Usage: python3 _tools/nature_index.py [minutes]"""
import json, os, re, sys, time, math, urllib.request, urllib.parse
OUT = 'water/nx'; STATE = os.path.join(OUT, 'state.json')
def tile_path(t): return os.path.join(OUT, t.split('_')[0], t + '.json')
def list_tiles():
    out = set()
    for dp, dn, fn in os.walk(OUT):
        for f in fn:
            if f.endswith('.json') and f not in ('state.json', 'index.json') and re.match(r'^-?\d+_-?\d+\.json$', f): out.add(f[:-5])
    return sorted(out)
def migrate():
    # move every flat tile into its latitude folder (run once by the release; harmless afterwards)
    n = 0
    for f in os.listdir(OUT):
        if re.match(r'^-?\d+_-?\d+\.json$', f):
            t = f[:-5]; p = tile_path(t); os.makedirs(os.path.dirname(p), exist_ok=True); os.replace(os.path.join(OUT, f), p); n += 1
    return n
UA = 'DipMapperNatureIndex/1.0 (https://dipmapper.com; info@dipmapper.com) python-urllib'
CLS = ['Q23442', 'Q34038', 'Q23397', 'Q131681', 'Q170321', 'Q187223', 'Q177380', 'Q179049', 'Q46169', 'Q40080', 'Q39715']
EP = 'https://query.wikidata.org/sparql'
def q(c, w, e):
    return ('SELECT ?item ?loc ?img ?area ?lab ?sl WHERE { ?item wdt:P31 wd:%s ; wdt:P625 ?loc ; wikibase:sitelinks ?sl . '
            'OPTIONAL { ?item wdt:P18 ?img } OPTIONAL { ?item wdt:P2046 ?area } '
            'OPTIONAL { ?item rdfs:label ?lab FILTER(LANG(?lab) = "en") } '
            'BIND(geof:longitude(?loc) AS ?lo) FILTER(?lo >= %s && ?lo < %s) FILTER(?sl > 0 || BOUND(?img)) }') % (c, w, e)
def ask(sparql):
    r = urllib.request.Request(EP, data=urllib.parse.urlencode({'query': sparql, 'format': 'json'}).encode(),
                               headers={'User-Agent': UA, 'Accept': 'application/sparql-results+json', 'Content-Type': 'application/x-www-form-urlencoded'})
    return json.load(urllib.request.urlopen(r, timeout=75))['results']['bindings']
def rows(b, c):
    out = {}
    for x in b:
        try:
            qid = x['item']['value'].rsplit('/', 1)[1]
            p = x['loc']['value'];
            if not p.startswith('Point('): continue
            lo, la = map(float, p[6:-1].split())
        except Exception: continue
        if qid in out: continue
        n = x.get('lab', {}).get('value', '')
        if not n: continue
        img = x.get('img', {}).get('value', '')
        img = urllib.parse.unquote(img.rsplit('/', 1)[1]).replace('_', ' ') if img else ''
        ar = x.get('area', {}).get('value', '')
        try: ar = round(float(ar), 2) if ar else ''
        except Exception: ar = ''
        out[qid] = [qid, c, round(la, 4), round(lo, 4), n, img, ar]
    return list(out.values())
def tile(la, lo): return '%d_%d' % (math.floor(la / 5) * 5, math.floor(lo / 5) * 5)
def main(minutes=15):
    os.makedirs(OUT, exist_ok=True); t0 = time.time()
    st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    if st.get('complete') and time.time() - st.get('finished', 0) < 365 * 864e2: print('nature index: complete, next refresh in a year'); return
    if st.get('complete'): st = {}  # annual refresh: start a fresh round, the old tiles stay online until replaced
    todo = st.get('todo') or [[c, -180, 180] for c in CLS]
    st.setdefault('rows', 0); st.setdefault('started', time.time())
    buf = {}
    while todo and time.time() - t0 < minutes * 60:
        c, w, e = todo[0]
        try:
            b = ask(q(c, w, e)); rs = rows(b, c)
            for r in rs: buf.setdefault(tile(r[2], r[3]), []).append(r)
            st['rows'] += len(rs); todo.pop(0); print('nature index:', c, w, e, len(rs), 'places')
        except Exception as ex:
            todo.pop(0)
            if e - w > 7.5:   # too big for one answer: split into four strips and try again later in this run
                s = (e - w) / 4.0; todo[0:0] = [[c, w + i * s, w + (i + 1) * s] for i in range(4)]
                print('nature index: split', c, w, e, str(ex)[:60])
            else:
                todo.append([c, w, e]); st['fails'] = st.get('fails', 0) + 1; print('nature index: retry later', c, w, e, str(ex)[:60])
                if st['fails'] > 40: print('nature index: Wikidata keeps failing, stopping for tonight'); break
        time.sleep(3)
    # merge into the tiles: a new round replaces each class's places in the strips it has finished
    for t, rs in buf.items():
        # 24.9.16: one sub-folder per 5-degree latitude band (water/nx/<lat>/<lat>_<lon>.json) keeps every folder far below
        # GitHub's 1,000-entry listing limit; an old flat tile is read once and then removed
        p = tile_path(t); flat = os.path.join(OUT, t + '.json')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        src = p if os.path.exists(p) else flat if os.path.exists(flat) else None
        old = json.load(open(src, encoding='utf8')) if src else []
        if os.path.exists(flat) and flat != p: os.remove(flat)
        have = {r[0] for r in rs}
        merged = [r for r in old if r[0] not in have] + rs
        json.dump(merged, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    st['todo'] = todo
    if not todo: st['complete'] = True; st['finished'] = time.time()
    json.dump(st, open(STATE, 'w'), separators=(',', ':'))
    tiles = list_tiles()
    json.dump({'at': time.strftime('%Y-%m-%d'), 'deg': 5, 'sub': 'lat', 'tiles': tiles, 'complete': bool(st.get('complete')), 'licence': 'Wikidata CC0'},
              open(os.path.join(OUT, 'index.json'), 'w'), separators=(',', ':'))
    print('nature index: %d tiles, %d strips left' % (len(tiles), len(todo)))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--migrate':
        n = migrate(); ix = os.path.join(OUT, 'index.json'); j = json.load(open(ix)) if os.path.exists(ix) else {}
        j.update({'sub': 'lat', 'tiles': list_tiles()}); json.dump(j, open(ix, 'w'), separators=(',', ':')); print('nature index: moved', n, 'tiles into latitude folders')
    else: main(float(sys.argv[1]) if len(sys.argv) > 1 else 15)
