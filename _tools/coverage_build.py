"""DipMapper coverage page (24.9.53): how far DipMapper reaches, category by category, next to the published figures
of the category leaders. DipMapper's numbers are counted from the site's own data on every nightly run; the leaders'
figures come from _tools/coverage-leaders.json, each with its source and the day it was checked. Writes coverage.html,
keeps one line of totals per day in _tools/coverage-history.json (for the growth chart) and is idempotent.
Usage: python3 _tools/coverage_build.py [repo]"""
import glob, html, json, os, re, sys, time
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
E = lambda s: html.escape(str(s), quote=True)
I = lambda n: '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg>' % n
def J(p, d=None):
    try: return json.load(open(os.path.join(R, p), encoding='utf8'))
    except Exception: return d

def measure():
    m = {}; cells = {'w': set(), 'b': set(), 'e': set()}
    m['eu_bathing'] = 0
    for f in glob.glob(os.path.join(R, 'water', 'w_*.json')):
        for p in (J(os.path.relpath(f, R), {}) or {}).get('p', []):
            m['eu_bathing'] += 1
            try: cells['b'].add((int(p[0] // 2), int(p[1] // 2)) if isinstance(p, list) else (int(p['la'] // 2), int(p['lo'] // 2)))
            except Exception: pass
    sw = dv = mr = th = tot = 0
    for f in glob.glob(os.path.join(R, 'water', 'pre', '*', '*.json')):
        for e in (J(os.path.relpath(f, R), {}) or {}).get('e', []):
            t = e[4]; tot += 1; cells['w'].add((int(e[2] // 2), int(e[3] // 2)))
            if t.get('natural') == 'beach' or t.get('leisure') in ('bathing_place', 'swimming_area', 'beach_resort'): sw += 1
            if 'scuba_diving' in t.get('sport', '') or t.get('amenity') == 'dive_centre' or t.get('shop') == 'scuba_diving': dv += 1
            if t.get('leisure') == 'marina': mr += 1
            if t.get('natural') == 'hot_spring' or t.get('amenity') == 'public_bath': th += 1
    m.update({'swim_places': sw, 'dive_places': dv, 'marinas': mr, 'thermal': th, 'water_places': tot})
    for k, f in (('surf', 'surf'), ('kite', 'kite'), ('windsurf', 'wind'), ('sail', 'sail')):
        d = J('water/xs/%s.json' % f, [])
        m[k] = len(d.get('p', d.get('pts', [])) if isinstance(d, dict) else d)
    m['wind'] = m['kite'] + m['windsurf']
    wi = J('water/world/index.json', {}) or {}
    grp = {c[0]: c[1] for c in wi.get('classes', [])}
    m['world'] = wi.get('total', 0); m['world_classes'] = len(wi.get('classes', []))
    m['world_eat'] = sum(n for c, n in (wi.get('counts') or {}).items() if grp.get(c) in ('eat', 'drink'))
    for f in glob.glob(os.path.join(R, 'water', 'world', '*', '*.json')):
        for r in (J(os.path.relpath(f, R), {}) or {}).get('e', []): cells['e'].add((int(r[2] // 2), int(r[3] // 2)))
    cur = J('water/cur/curated.json', {}) or {}
    m['directory'] = len(cur.get('p', [])); m['directory_countries'] = len({p[5] for p in cur.get('p', []) if len(p) > 5 and p[5]})
    c = (J('counts.json', {}) or {}).get('counts', {})
    for k in ('experiences', 'experience_countries', 'towns', 'licence_countries', 'islands', 'sealife_seasons'): m[k] = (c.get(k) or {}).get('value', 0)
    m['on_map'] = m['eu_bathing'] + m['water_places'] + m['world']
    return m, cells

def dots(cells):
    out = ''
    for k, col, w in (('w', '#3fb8ac', 1.6), ('b', '#6fb7ff', 1.6), ('e', '#ffb05a', 1.3)):
        d = ''.join('M%d %dh0' % (lo * 2 + 1, -(la * 2 + 1)) for la, lo in sorted(cells[k]))
        if d: out += '<path d="%s" stroke="%s" stroke-width="%s" stroke-linecap="round" fill="none" opacity=".9"/>' % (d, col, w)
    return out

def fmt(n): return format(int(n), ',')
def build():
    m, cells = measure(); L = J('_tools/coverage-leaders.json', {'rows': []})
    hp = os.path.join(R, '_tools', 'coverage-history.json'); H = J('_tools/coverage-history.json', []) or []
    day = time.strftime('%Y-%m-%d')
    row = {'d': day, 'on_map': m['on_map'], 'world': m['world'], 'directory': m['directory']}
    H = [h for h in H if h.get('d') != day] + [row]; H = H[-400:]
    json.dump(H, open(hp, 'w'), separators=(',', ':'))
    tpl = os.path.join(R, 'about.html')
    if not os.path.exists(tpl): return []
    s = open(tpl, encoding='utf8').read()
    title = 'DipMapper coverage – how far the map reaches, measured every night'
    desc = '%s places on the map: %s official EU bathing waters, %s water places and %s places to eat, stay and explore – next to the published figures of the category leaders.' % (fmt(m['on_map']), fmt(m['eu_bathing']), fmt(m['water_places']), fmt(m['world']))
    for a, b in ((r'<title>.*?</title>', '<title>%s</title>' % E(title)), (r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % E(desc)),
                 (r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="https://dipmapper.com/coverage">'), (r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % E(title)),
                 (r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % E(desc)), (r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="https://dipmapper.com/coverage">')):
        s = re.sub(a, b.replace('\\', '\\\\'), s, count=1, flags=re.S)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
    ds = {'@context': 'https://schema.org', '@type': 'Dataset', 'name': 'DipMapper coverage', 'description': desc, 'url': 'https://dipmapper.com/coverage', 'dateModified': day,
          'creator': {'@type': 'Organization', 'name': 'DipMapper', 'url': 'https://dipmapper.com/'}, 'license': 'https://opendatacommons.org/licenses/odbl/1-0/',
          'variableMeasured': [{'@type': 'PropertyValue', 'name': k, 'value': v} for k, v in (('places on the map', m['on_map']), ('EU bathing waters', m['eu_bathing']), ('water places', m['water_places']), ('places to eat, stay and explore', m['world']))]}
    s = s.replace('</head>', '<script type="application/ld+json">%s</script></head>' % json.dumps(ds, ensure_ascii=False), 1)
    tiles = ''.join('<p><b>%s</b><span>%s</span></p>' % (fmt(v), E(t)) for v, t in (
        (m['on_map'], 'places on the map'), (m['eu_bathing'], 'official EU bathing waters, all of them'), (m['experiences'], 'ranked water experiences in %d countries' % m['experience_countries']),
        (m['directory'], 'places with a written entry in the directory'), (m['world_classes'], 'kinds of place the nightly pass looks for')))
    rows = ''
    for r in L['rows']:
        ours = m.get(r['ours'], 0); lead = r.get('figure') or 0
        if lead:
            pct = ours / lead * 100; w1 = min(100, ours / max(ours, lead) * 100); w2 = min(100, lead / max(ours, lead) * 100)
            verdict = ('Ahead' if pct > 105 else 'Level' if pct >= 95 else 'Behind') + ' · %s%%' % (fmt(round(pct)) if pct >= 1 else '<1')
            bars = ('<div class="cvB"><i style="width:%.1f%%"></i><span>DipMapper · %s</span></div><div class="cvB cvL"><i style="width:%.1f%%"></i><span>%s · %s</span></div>' % (w1, fmt(ours), w2, E(r['leader']), fmt(lead)))
            src = '<p class="cvS">%s: %s %s – <a href="%s" target="_blank" rel="noopener nofollow">source</a>, checked %s.</p>' % (E(r['leader']), fmt(lead), E(r['label']), E(r['url']), E(r['checked']))
        else:
            verdict = 'Live'; bars = '<div class="cvB"><i style="width:100%%"></i><span>DipMapper · %s checked in advance + every mapped one in view</span></div>' % fmt(ours); src = ''
        cls = 'up' if verdict.startswith(('Ahead', 'Live', 'Level')) else 'dn'
        rows += ('<article class="cvR"><header>%s<h3>%s</h3><em class="cvV %s">%s</em></header><p class="cvO"><b>%s</b> %s</p>%s<p>%s</p>%s</article>'
                 % (I(r['icon']), E(r['area']), cls, verdict, fmt(ours), E(r['ours_label']), bars, E(r['read']), src))
    # growth line
    pts = [h['on_map'] for h in H]; svg = ''
    if len(pts) >= 2:
        lo, hi = min(pts), max(pts); rng = (hi - lo) or 1
        xy = ' '.join('%.1f,%.1f' % (i / (len(pts) - 1) * 600, 110 - (v - lo) / rng * 100) for i, v in enumerate(pts))
        svg = '<svg viewBox="0 -5 600 125" class="cvG" role="img" aria-label="Places on the map, night by night"><polyline points="%s" fill="none" stroke="#0b6e7f" stroke-width="3"/></svg>' % xy
    grow = svg or '<p class="cvS">The growth line starts with the first nights of measuring (since %s).</p>' % E(H[0]['d'])
    main = ('<main class="shell" id="main"><nav class="dmCrumb" aria-label="Breadcrumb"><a href="/">Home</a> › <span>Coverage</span></nav>'
            '<section class="cvHero"><svg viewBox="-180 -90 360 160" class="cvMap" role="img" aria-label="Where DipMapper has data: water places, official bathing waters and places to eat, stay and explore">'
            '<image href="/img/land-110m.svg" x="-180" y="-90" width="360" height="180" opacity=".35"/>%s</svg>'
            '<div class="cvHx"><span class="vdK">Coverage · measured %s</span><h1>How far DipMapper reaches</h1><p class="lede">Counted from the site’s own data every night, and set next to the figures the leaders of each category publish themselves. Where a leader is ahead, it says so.</p>'
            '<p class="cvKey"><i style="--c:#3fb8ac"></i>Water places <i style="--c:#6fb7ff"></i>Official bathing waters <i style="--c:#ffb05a"></i>Eat, stay and explore</p></div></section>'
            '<div class="cvT">%s</div>'
            '<h2>Category by category</h2><div class="cvRs">%s</div>'
            '<h2>Growing night by night</h2>%s<p class="cvS">%s places on the map tonight. The nightly pass reads OpenStreetMap region by region against DipMapper’s list of %d kinds of place, links each one to the nearest beach, pier or town, and adds what is new.</p>'
            '<h2>How this is counted</h2><p>DipMapper’s figures are the places in the files the site serves: the official bathing waters reported to the European Environment Agency, the water places and the places to eat, stay and explore read from OpenStreetMap (© OpenStreetMap contributors, ODbL), and the hand-checked experiences and directory entries. A leader’s figure is quoted as that company or body publishes it, with the link and the day it was checked; the categories do not always measure the same thing, and each row says how they differ. Nothing here is an estimate.</p>'
            '<p class="vdUp">Updated %s · <a href="/facts">Facts and figures</a> · <a href="/video">Video tour</a> · <a href="/press">Press</a></p></main>') % (
        dots(cells), day, tiles, rows, grow, fmt(m['on_map']), m['world_classes'], day)
    i = s.find('<main'); j = s.find('</main>') + 7
    s = s[:i] + main + s[j:]
    s = re.sub(r'<section class="thero[^"]*"[^>]*>.*?</section>', '', s, count=1, flags=re.S)  # the about page's own hero and lede do not belong here
    ch = links()
    p = os.path.join(R, 'coverage.html')
    if os.path.exists(p) and open(p, encoding='utf8').read() == s: return ch
    open(p, 'w', encoding='utf8').write(s); print('coverage: %s places on the map' % fmt(m['on_map'])); return ['coverage.html', '_tools/coverage-history.json'] + ch

def links():
    """One link to the coverage page from the press kit, facts, about and llms.txt (idempotent, between markers)."""
    out = []
    blk = '<!--dmCov--><p class="cvLk"><a href="/coverage">%s Coverage: how far DipMapper reaches, next to the category leaders</a></p><!--/dmCov-->' % I('chart')
    for f in ('press.html', 'facts.html', 'about.html'):
        p = os.path.join(R, f)
        if not os.path.exists(p): continue
        s = open(p, encoding='utf8').read(); o = s
        if '<!--dmCov-->' in s: s = re.sub(r'<!--dmCov-->.*?<!--/dmCov-->', blk, s, flags=re.S)
        else: s = s.replace('</main>', blk + '</main>', 1)
        if s != o: open(p, 'w', encoding='utf8').write(s); out.append(f)
    p = os.path.join(R, 'llms.txt')
    if os.path.exists(p):
        s = open(p, encoding='utf8').read()
        if '/coverage' not in s:
            open(p, 'a', encoding='utf8').write('\n## Coverage\n- [Coverage](https://dipmapper.com/coverage): how many places DipMapper holds per category, counted every night, next to the published figures of the category leaders (EEA, Blue Flag, PADI, Surf-Forecast, Windfinder) with sources.\n'); out.append('llms.txt')
    return out

def run():
    try: return build()
    except Exception as e: print('coverage: not built -', str(e)[:120]); return []
if __name__ == '__main__': run()
