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
    sw = swn = dv = mr = th = tot = 0
    for f in glob.glob(os.path.join(R, 'water', 'pre', '*', '*.json')):
        for e in (J(os.path.relpath(f, R), {}) or {}).get('e', []):
            t = e[4]; tot += 1; cells['w'].add((int(e[2] // 2), int(e[3] // 2)))
            if t.get('natural') == 'beach' or t.get('leisure') in ('bathing_place', 'swimming_area', 'beach_resort'):
                sw += 1
                if t.get('name'): swn += 1
            if 'scuba_diving' in t.get('sport', '') or t.get('amenity') == 'dive_centre' or t.get('shop') == 'scuba_diving': dv += 1
            if t.get('leisure') == 'marina': mr += 1
            if t.get('natural') == 'hot_spring' or t.get('amenity') == 'public_bath': th += 1
    m.update({'swim_named': swn, 'swim_places': sw, 'dive_places': dv, 'marinas': mr, 'thermal': th, 'water_places': tot})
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
    cur = __import__('curjson').load(os.path.join(R, 'water', 'cur', 'curated.json'), {}) or {}
    m['directory'] = len(cur.get('p', [])); m['directory_countries'] = len({p[5] for p in cur.get('p', []) if len(p) > 5 and p[5]})
    c = (J('counts.json', {}) or {}).get('counts', {})
    for k in ('experiences', 'experience_countries', 'towns', 'licence_countries', 'islands', 'sealife_seasons'): m[k] = (c.get(k) or {}).get('value', 0)
    m['webcams'] = 0
    for f in glob.glob(os.path.join(R, 'water', 'webcams', 't_*.json')): m['webcams'] += len((J(os.path.relpath(f, R), {}) or {}).get('c', []))
    m['on_map'] = m['eu_bathing'] + m['water_places'] + m['world']
    return m, cells

def dots(cells):
    out = ''
    for k, col, w in (('w', '#3fb8ac', 1.6), ('b', '#6fb7ff', 1.6), ('e', '#ffb05a', 1.3)):
        d = ''.join('M%d %dh0' % (lo * 2 + 1, -(la * 2 + 1)) for la, lo in sorted(cells[k]))
        if d: out += '<path d="%s" stroke="%s" stroke-width="%s" stroke-linecap="round" fill="none" opacity=".9"/>' % (d, col, w)
    return out

def fmt(n): return format(int(n), ',')
MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
def dlab(d): return '%d %s' % (int(d[8:]), MON[int(d[5:7]) - 1])
def charts(H):
    """24.9.53: progress charts, one line per measure, read from the nightly history (backfilled from the repository's own history)."""
    S = [('on_map', 'Places on the map', '#0b8a80'), ('pages', 'Pages published', '#1d6fd6'), ('directory', 'Places with a written directory entry', '#e8590c'), ('experiences', 'Ranked water experiences', '#7048e8')]
    out = ''
    for k, title, col in S:
        P = [(h['d'], h[k]) for h in H if h.get(k)]
        clean = []
        for d, v in P:   # a day whose data was briefly missing is left out, not drawn as a drop
            if clean and v < 0.6 * clean[-1][1]: continue
            clean.append((d, v))
        if len(clean) < 2: continue
        import datetime
        t0 = datetime.date.fromisoformat(clean[0][0]); t1 = datetime.date.fromisoformat(clean[-1][0]); span = max(1, (t1 - t0).days)
        hi = max(v for _, v in clean); W, Hh = 560, 150
        X = lambda d: 58 + (datetime.date.fromisoformat(d) - t0).days / span * (W - 90)
        Y = lambda v: 10 + (1 - v / hi) * (Hh - 40)
        pts = ' '.join('%.1f,%.1f' % (X(d), Y(v)) for d, v in clean)
        area = 'M%.1f,%.1f L%s L%.1f,%.1f Z' % (X(clean[0][0]), Y(0), pts.replace(' ', ' L'), X(clean[-1][0]), Y(0))
        grid = ''.join('<line x1="58" x2="%d" y1="%.1f" y2="%.1f" stroke="#e3ecea"/><text x="52" y="%.1f" text-anchor="end">%s</text>' % (W - 30, Y(hi * f), Y(hi * f), Y(hi * f) + 4, fmt(hi * f) if hi * f >= 1000 or f == 0 else fmt(hi * f)) for f in (0, .5, 1))
        xl = ''.join('<text x="%.1f" y="%d" text-anchor="middle">%s</text>' % (X(d), Hh - 8, dlab(d)) for d in (clean[0][0], clean[len(clean) // 2][0], clean[-1][0]))
        out += ('<figure class="pgC"><figcaption><b>%s</b><span>%s now · %s on %s</span></figcaption><svg viewBox="0 0 %d %d" role="img" aria-label="%s, %s to %s">%s'
                '<path d="%s" fill="%s" opacity=".12"/><polyline points="%s" fill="none" stroke="%s" stroke-width="2.5" stroke-linejoin="round"/><circle cx="%.1f" cy="%.1f" r="4" fill="%s"/>%s</svg></figure>') % (
            E(title), fmt(clean[-1][1]), fmt(clean[0][1]), dlab(clean[0][0]), W, Hh, E(title), dlab(clean[0][0]), dlab(clean[-1][0]), grid, area, col, pts, col, X(clean[-1][0]), Y(clean[-1][1]), col, xl)
    ms = []
    for k, title, steps in (('on_map', 'places on the map', (25000, 50000, 75000, 100000, 150000, 200000)), ('pages', 'pages published', (500, 1000, 2000, 3000, 5000)),
                            ('directory', 'directory entries', (5000, 10000, 20000)), ('experiences', 'ranked experiences', (500, 1000, 2000)), ('eu_bathing', 'official EU bathing waters on the map', (22000,))):
        for st in steps:
            hit = next((h['d'] for h in H if (h.get(k) or 0) >= st), None)
            if hit: ms.append((hit, '%s %s' % (fmt(st) if k != 'eu_bathing' else 'All', title)))
    ms = sorted(set(ms), reverse=True)[:10]
    mil = '<ol class="pgM">' + ''.join('<li><time>%s</time>%s</li>' % (dlab(d), E(t)) for d, t in ms) + '</ol>' if ms else ''
    return '<div class="pgW">%s</div>%s' % (out, mil)

def parts():
    """24.9.53: the coverage sections, merged into /benchmark (owner, 23 Dec 10:08). Keeps one line of totals per day."""
    m, cells = measure(); L = J('_tools/coverage-leaders.json', {'rows': []})
    hp = os.path.join(R, '_tools', 'coverage-history.json'); H = J('_tools/coverage-history.json', []) or []
    day = time.strftime('%Y-%m-%d')
    try: pages = open(os.path.join(R, 'sitemap.xml'), encoding='utf8').read().count('<loc>')
    except Exception: pages = None
    row = {'d': day, 'on_map': m['on_map'], 'world': m['world'], 'directory': m['directory'], 'water_places': m['water_places'], 'eu_bathing': m['eu_bathing'], 'experiences': m['experiences']}
    if pages: row['pages'] = pages
    H = [h for h in H if h.get('d') != day] + [row]; H = sorted(H, key=lambda h: h['d'])[-500:]
    json.dump(H, open(hp, 'w'), separators=(',', ':'))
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
    grow = charts(H)
    mapsvg = ('<svg viewBox="-180 -90 360 160" class="cvMap" role="img" aria-label="Where DipMapper has data: water places, official bathing waters and places to eat, stay and explore">'
              '<image href="/img/land-110m.svg" x="-180" y="-90" width="360" height="180" opacity=".35"/>%s</svg>') % dots(cells)
    return {'m': m, 'day': day, 'rows': rows, 'grow': grow, 'map': mapsvg}

def build():
    """/coverage now lives inside /benchmark: the old address forwards there (it was live in 24.9.53)."""
    p = os.path.join(R, 'coverage.html')
    s = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Coverage – now part of How DipMapper compares</title><meta name="robots" content="noindex,follow">'
         '<link rel="canonical" href="https://dipmapper.com/benchmark"><meta http-equiv="refresh" content="0; url=/benchmark#categories"><meta name="viewport" content="width=device-width,initial-scale=1">'
         '<script>location.replace("/benchmark#categories")</script></head><body><p><a href="/benchmark#categories">Coverage is now part of How DipMapper compares</a></p></body></html>')
    out = []
    if not (os.path.exists(p) and open(p, encoding='utf8').read() == s): open(p, 'w', encoding='utf8').write(s); out.append('coverage.html')
    for f in ('press.html', 'facts.html', 'about.html'):   # the separate coverage links give way to the one benchmark link
        q = os.path.join(R, f)
        if not os.path.exists(q): continue
        t = open(q, encoding='utf8').read(); o = t; t = re.sub(r'<!--dmCov-->.*?<!--/dmCov-->', '', t, flags=re.S)
        if t != o: open(q, 'w', encoding='utf8').write(t); out.append(f)
    q = os.path.join(R, 'llms.txt')
    if os.path.exists(q):
        t = open(q, encoding='utf8').read(); o = t
        t = re.sub(r'\n## Coverage\n- \[Coverage\]\(https://dipmapper.com/coverage\)[^\n]*\n', '\n', t)
        if t != o: open(q, 'w', encoding='utf8').write(t); out.append('llms.txt')
    return out

def run():
    try: return build()
    except Exception as e: print('coverage: not built -', str(e)[:120]); return []
if __name__ == '__main__': run()
