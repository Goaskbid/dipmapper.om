"""DipMapper 24.9.48 – count reconciliation: headline numbers about the pick catalogue are taken from picks.json itself,
so the hero, the fact chips and the chart captions can never contradict each other again (the Rankings page said
1,000 picks in 123 countries above chips saying 605 picks in 87 countries). Usage: python3 _tools/count_sync.py [repo]"""
import json, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
def run():
    try: P = json.load(open(os.path.join(R, 'picks.json'), encoding='utf8'))
    except Exception: return []
    n, c = len(P), len({(p.get('cc') or p.get('c')) for p in P if p.get('cc') or p.get('c')})
    f = os.path.join(R, 'rankings.html')
    if not os.path.exists(f): return []
    s = open(f, encoding='utf8').read(); s0 = s
    s = re.sub(r'[\d,]+ hand-written picks in \d+ countries', '%s hand-written picks in %d countries' % (format(n, ','), c), s)
    s = re.sub(r'<li><b>[\d,]+</b> picks</li><li><b>\d+</b> countries</li>', '<li><b>%s</b> picks</li><li><b>%d</b> countries</li>' % (format(n, ','), c), s)
    s = re.sub(r'<p>[\d,]+ mapped picks in \d+ countries\. Hover or tap a bar or dot for details\.</p>',
               '<p>All %s picks in %d countries are on the map; the season charts count the places that have a season (year-round places are left out). Hover or tap a bar or dot for details.</p>' % (format(n, ','), c), s)
    k = 0; ch = []
    if s != s0: open(f, 'w', encoding='utf8').write(s); k += 1; ch.append(f)
    # topic lists ("24 hand-picked diving experiences in 123 countries"): count the countries of the page's own list
    by = {}
    for p in P: by.setdefault(p.get('n', '').strip().lower(), p.get('c'))
    import glob
    for f in glob.glob(os.path.join(R, '*.html')):
        s = open(f, encoding='utf8').read()
        if 'hand-picked' not in s: continue
        m = re.search(r'"@type": ?"ItemList".*?"itemListElement": ?(\[.*?\])\s*\}', s, re.S)
        if not m: continue
        names = re.findall(r'"name": ?"((?:[^"\\]|\\.)*)"', m.group(1))
        cs = {by[x.strip().lower()] for x in names if by.get(x.strip().lower())}
        if not cs: continue
        ni = re.search(r'"numberOfItems": ?(\d+)', s); ni = int(ni.group(1)) if ni else len(names)
        def fix(g):
            num = int(g.group(1).replace(',', ''))
            if num >= n and ni < n: num = ni
            if num >= n: return '%s hand-picked %s in %d countries' % (format(n, ','), g.group(2), c)
            return '%s hand-picked %s in %d %s' % (format(num, ','), g.group(2), len(cs), 'country' if len(cs) == 1 else 'countries')
        s2 = re.sub(r'(\d[\d,]*) hand-picked ([^<"]{0,60}?) in \d+ countries', fix, s)
        if s2 != s: open(f, 'w', encoding='utf8').write(s2); k += 1; ch.append(f)
    s = None
    for f in glob.glob(os.path.join(R, '*.html')):
        t = open(f, encoding='utf8').read()
        t2 = re.sub(r'1,000 (hand-picked water experiences|picks|in) in \d+ countries', lambda g: '1,000 %s in %d countries' % (g.group(1), c), t)
        t2 = re.sub(r'1,000 in \d+ countries', '1,000 in %d countries' % c, t2)
        if t2 != t: open(f, 'w', encoding='utf8').write(t2); k += 1; ch.append(f)
    print('count_sync: %d pages reconciled (%d picks in %d countries)' % (k, n, c)); return [os.path.relpath(x, R) for x in ch]

KEYS = {}
def facts():
    """One fact source: counts.json. The countable values are recomputed from the files themselves, then the facts table,
    facts.json and the press captions are written from the registry – so press, facts and capability pages cannot drift."""
    import datetime, glob
    rp = os.path.join(R, 'counts.json')
    try: REG = json.load(open(rp, encoding='utf8'))
    except Exception: return []
    C = REG['counts']; ch = []
    try:
        P = json.load(open(os.path.join(R, 'picks.json'), encoding='utf8'))
        calc = {'experiences': len(P), 'experience_countries': len({p.get('cc') or p.get('c') for p in P}),
                'experience_guides': len(glob.glob(os.path.join(R, 'pick-*.html'))) + len(glob.glob(os.path.join(R, 'pick', '*.html'))),
                'experience_records': len(glob.glob(os.path.join(R, 'p', 'pick-*.html'))),
                'towns': len(glob.glob(os.path.join(R, 'town-*.html'))),
                'fish_profiles': len([f for f in glob.glob(os.path.join(R, 'fish', '*.html')) if not f.endswith('index.html')]),
                'species_guides': len(glob.glob(os.path.join(R, 'wildlife-species-*.html')))}
        calc['experience_detail_pages'] = calc['experience_guides'] + calc['experience_records']
        for k, v in calc.items():
            if k in C and v and C[k]['value'] != v: C[k]['value'] = v; ch.append('counts.json')
    except Exception: pass
    if ch:
        REG['generated'] = datetime.date.today().isoformat()
        open(rp, 'w', encoding='utf8').write(json.dumps(REG, ensure_ascii=False, indent=1) + '\n')
    val = lambda k: C[k]['value']
    f = os.path.join(R, 'facts.html')
    if os.path.exists(f):
        s = open(f, encoding='utf8').read()
        def cell(m):
            k = re.sub(r'[^a-z]+', '_', m.group(1).lower()).strip('_')
            return m.group(0) if k not in C else '<tr><td>%s</td><td class="fNum">%s</td>' % (m.group(1), format(val(k), ','))
        s2 = re.sub(r'<tr><td>([^<]+)</td><td class="fNum">[^<]*</td>', cell, s)
        if s2 != s: open(f, 'w', encoding='utf8').write(s2); ch.append('facts.html')
    f = os.path.join(R, 'facts.json')
    try:
        F = json.load(open(f, encoding='utf8')); F0 = json.dumps(F, sort_keys=True)
        F.update({'places': val('experiences'), 'countries': val('experience_countries'), 'beach_towns': val('towns'), 'sea_life_seasons': val('sealife_seasons'),
                  'house_reef_hotels_listed': val('house_reef_hotels'), 'fishing_countries': val('licence_countries') + 1})
        F.setdefault('notes', {})['fishing_countries'] = 'Switzerland (lakes and cantonal rules) plus %d country guides' % val('licence_countries')
        F['notes']['source'] = 'All counts come from https://dipmapper.com/counts.json, the single registry the site is built from.'
        if json.dumps(F, sort_keys=True) != F0:
            F['generated'] = REG.get('generated', F.get('generated')); json.dump(F, open(f, 'w', encoding='utf8'), ensure_ascii=False, indent=1); ch.append('facts.json')
    except Exception: pass
    f = os.path.join(R, 'press.html')
    if os.path.exists(f):
        s = open(f, encoding='utf8').read()
        s2 = re.sub(r'Fishing: \d[\d,]* waters on the map, ', 'Fishing: every fishing water on one map, ', s)
        s2 = re.sub(r'Islands worth the crossing – \d+ islands chosen and written', 'Islands worth the crossing – chosen and written', s2)
        if s2 != s: open(f, 'w', encoding='utf8').write(s2); ch.append('press.html')
    print('count_sync facts: %s' % (', '.join(sorted(set(ch))) or 'all consistent')); return sorted(set(ch))

if __name__ == '__main__': run(); facts()
