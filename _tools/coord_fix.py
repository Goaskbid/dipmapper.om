"""DipMapper 24.9.50 – precise positions for catalogue entries that only had an area-level coordinate (one decimal).
Each correction names its source. The tool moves the entry everywhere it is written: picks.json, the dive data file,
the map data files (points with the same name at the old position) and the entry's own page. Idempotent.
Usage: python3 _tools/coord_fix.py [repo]"""
import glob, json, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
# id: (new lat, new lon, source)
FIX = {
 'snorkel-ile-cocos': (-4.31222, 55.86667, 'Wikipedia, Cocos Islands (Seychelles)'),
 'snorkel-sainte-anne': (-4.6167, 55.5, 'Wikipedia, Sainte Anne Marine National Park'),
 'semisub-seychelles': (-4.6167, 55.5, 'Wikipedia, Sainte Anne Marine National Park'),
 'boat-curieuse': (-4.28278, 55.72444, 'OpenStreetMap / Wikidata, Curieuse Island'),
 'snorkel-coindemire': (-19.9333, 57.6167, 'BirdLife Key Biodiversity Areas, Gunner\'s Quoin (Coin de Mire)'),
 'snorkel-palolo': (-13.8225, -171.7612, 'Palolo Deep Marine Reserve, Apia harbour'),
 'swim-aganoa': (-13.767, -172.2859, 'OpenStreetMap / Wikidata, Aganoa Beach'),
 'kayak-milford': (-44.6167, 167.8667, 'OpenStreetMap / Wikidata, Milford Sound'),
 'sauna-ukonlinna': (61.2068, 28.7219, 'EEA bathing-water site Ukonlinna'),
 'swim-piburger': (47.195, 10.8932, 'EEA bathing-water site Piburger See, Strandbad'),
 'beach-conchal': (10.3996, -85.8117, 'OpenStreetMap / Wikidata, Playa Conchal'),
 'v5-tamina': (46.99933, 9.50411, 'OpenStreetMap, Tamina Therme'),
}
def num(v): return ('%.6f' % v).rstrip('0').rstrip('.')
def run():
    pp = os.path.join(R, 'picks.json')
    P = json.load(open(pp, encoding='utf8')); raw = open(pp, encoding='utf8').read()
    old = {p['id']: (p['la'], p['lo'], p['n']) for p in P if p['id'] in FIX}
    changed = []
    for pid, (la0, lo0, name) in old.items():
        la, lo, src = FIX[pid]
        if (la0, lo0) == (la, lo): continue
        o_la, o_lo = str(la0), str(lo0); n_la, n_lo = num(la), num(lo)
        # picks.json (compact or spaced)
        raw = re.sub(r'("id": ?"%s"[^{}]*?"la": ?)%s(, ?"lo": ?)%s(?![\d])' % (re.escape(pid), re.escape(o_la), re.escape(o_lo)), r'\g<1>%s\g<2>%s' % (n_la, n_lo), raw)
        # map data and dive data: points carrying this name at the old position
        nm = json.dumps(name, ensure_ascii=False)[1:-1]
        pat = re.compile(r'(%s"\s*,\s*)%s(\s*,\s*)%s(?![\d])' % (re.escape(nm), re.escape(o_la), re.escape(o_lo)))
        pat2 = re.compile(r'("id": ?"%s"[^{}]*?"la": ?)%s(, ?"lo": ?)%s(?![\d])' % (re.escape(pid), re.escape(o_la), re.escape(o_lo)))
        for f in glob.glob(os.path.join(R, 'sx', '**', '*.js*'), recursive=True):
            s = open(f, encoding='utf8').read()
            if name[:12] not in s and pid not in s: continue
            s2 = pat.sub(lambda m: m.group(1) + n_la + m.group(2) + n_lo, s)
            s2 = pat2.sub(r'\g<1>%s\g<2>%s' % (n_la, n_lo), s2)
            if s2 != s: open(f, 'w', encoding='utf8').write(s2); changed.append(os.path.relpath(f, R))
        # the entry's own page(s)
        for f in [os.path.join(R, 'pick-%s.html' % pid), os.path.join(R, 'pick', '%s.html' % pid), os.path.join(R, 'p', 'pick-%s.html' % pid)]:
            if not os.path.exists(f): continue
            s = open(f, encoding='utf8').read()
            v = lambda x, d: '(?:%s)' % '|'.join(re.escape(y) for y in {num(x), ('%.' + str(d) + 'f') % x})
            s2 = re.sub(r'(?<![\d.])%s(?![\d])(\s*(?:,|&quot;,|" data-lo="|",\s*"longitude":\s*|, |&amp;lon=|&quot;:\s*|,&quot;lo&quot;:)\s*)%s(?![\d])' % (v(la0, 5), v(lo0, 5)),
                        lambda m: n_la + m.group(1) + n_lo, s)
            s2 = re.sub(r'(lat=)%s(&amp;lon=)%s(?![\d])' % (re.escape(o_la), re.escape(o_lo)), r'\g<1>%s\g<2>%s' % (n_la, n_lo), s2)
            s2 = re.sub(r'(&quot;la&quot;:)%s(,&quot;lo&quot;:)%s(?![\d])' % (re.escape(o_la), re.escape(o_lo)), r'\g<1>%s\g<2>%s' % (n_la, n_lo), s2)
            if s2 != s: open(f, 'w', encoding='utf8').write(s2); changed.append(os.path.relpath(f, R))
    if raw != open(pp, encoding='utf8').read(): open(pp, 'w', encoding='utf8').write(raw); changed.append('picks.json')
    print('coord_fix: %d entries checked, %d files changed' % (len(old), len(set(changed)))); return sorted(set(changed))
if __name__ == '__main__': run()
