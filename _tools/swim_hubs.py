"""24.9.78 – "Where to swim in <city>": one page per city for the question people actually type into Google.
Every lake bath, beach, river swim, pool and thermal bath within 15 km from DipMapper's directory (OpenStreetMap, ODbL),
every official EU bathing water nearby with its latest class (EEA), on one map, with the facts that decide a swim
(free or paid, lifeguard, showers, toilets, step-free) and a short portrait written from those facts.
Cities: the 185 town guides plus every city of 100,000+ people (GeoNames, CC BY) with at least 8 places to swim.
Writes swim/<city>.html, swim/index.html and the map data sx/sw/<city>.json; idempotent.
Usage: python3 _tools/swim_hubs.py [repo]"""
import collections, glob, html, json, math, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
P = lambda *a: os.path.join(R, *a)
sys.path.insert(0, P('_tools'))
E = lambda s: html.escape(str(s), quote=True)
KIND = {'swim': ('bathing place', 'bathing places', 'swim', '#0891b2'), 'pool': ('pool', 'pools', 'wave', '#1e66f5'), 'thermal': ('thermal bath', 'thermal baths', 'spa', '#a35a14'),
        'waterpark': ('water park', 'water parks', 'sparkle', '#e8590c'), 'eea': ('official bathing water', 'official bathing waters', 'shield', '#15803d')}
CLS = {'E': ('excellent', '#15803d'), 'G': ('good', '#4d9b2f'), 'S': ('sufficient', '#c08a00'), 'P': ('poor', '#c92a2a')}
WT = {'c': 'sea', 'l': 'lake', 'r': 'river', 't': 'lagoon'}
def km(a, b, c, d):
    q = math.pi / 180; x = math.sin((c - a) * q / 2); y = math.sin((d - b) * q / 2)
    return 12742 * math.asin(math.sqrt(x * x + math.cos(a * q) * math.cos(c * q) * y * y))
def slug(s):
    import unicodedata
    s = unicodedata.normalize('NFKD', s.replace('ß', 'ss')).encode('ascii', 'ignore').decode()
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', s.lower())).strip('-')[:50]
def fk(d): return ('%d m' % (round(d * 10) * 100 or 100)) if d < 1 else '%.1f km' % d
def hist(c):  # latest season first: 'EEEG' -> 'excellent 3 seasons running, good before'
    if not c: return 'not yet classed'
    w = {'E': 'excellent', 'G': 'good', 'S': 'sufficient', 'P': 'poor'}; n = len(c) - len(c.lstrip(c[0]))
    t = '%s %s' % (w.get(c[0], 'not classed'), ('in each of the last %d seasons' % n) if n > 1 else 'last season')
    return t + ((', %s before' % w.get(c[n], '')) if n < len(c) and c[n] in w else '')
def ic(n): return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg>' % n
def run(rad=15, cap=960):
    import curate_osm as CO
    try: cu = json.load(open(P('water', 'cur', 'curated.json'), encoding='utf8'))
    except Exception as e: print('swim hubs: no directory –', e); return []
    F = cu['fields']; L = [dict(zip(F, x)) for x in cu['p'] if x[1] in KIND]
    G = collections.defaultdict(list)
    for r in L: G[(int(r['lat'] // .25), int(r['lon'] // .25))].append(r)
    BW = collections.defaultdict(list)
    for f in glob.glob(P('water', 'w_*.json')):
        try:
            for p in json.load(open(f, encoding='utf8'))['p']: BW[(int(p[0] // .25), int(p[1] // .25))].append(p)
        except Exception: pass
    def near(la, lo, grid):
        k = (int(la // .25), int(lo // .25)); out = []
        for dk in (-1, 0, 1):
            for dl in (-1, 0, 1):
                for r in grid.get((k[0] + dk, k[1] + dl), ()):
                    a, b = (r['lat'], r['lon']) if isinstance(r, dict) else (r[0], r[1])
                    d = km(la, lo, a, b)
                    if d <= rad: out.append((d, r))
        return sorted(out, key=lambda z: z[0])
    # the cities: town guides first, then big cities
    C = []
    try:
        for t in json.load(open(P('near-index.json'), encoding='utf8'))['towns']: C.append((t[1], t[2], t[3], t[4], '/' + t[0]))
    except Exception: pass
    try:
        import skyglow; skyglow._load(); import geonamescache
        for c in sorted(geonamescache.GeonamesCache().get_cities().values(), key=lambda c: -c['population']):
            if c['population'] < 100000: break
            C.append((c['name'], c['countrycode'], c['latitude'], c['longitude'], None))
    except Exception as e: print('swim hubs: big cities skipped –', str(e)[:80])
    old = {re.sub(r'\.html$', '', os.path.basename(f)) for f in glob.glob(P('*.html')) if '<title>Where to Swim in' in open(f, encoding='utf8', errors='ignore').read(800 * 1000)}
    head, tail = CO.shell(); seen = {}; pages = []; legacy = []
    live = {os.path.basename(f)[:-5] for f in glob.glob(P('swim', '*.html'))} - {'index'}
    os.makedirs(P('swim'), exist_ok=True); os.makedirs(P('sx', 'sw'), exist_ok=True)
    for name, cc, la, lo, guide in C:
        if len(pages) >= cap and slug(name) not in live: continue
        s = slug(name)
        if s in old and s not in seen:  # 25.0: the hand-written city guides (Zurich, Meilen, Palma …) are listed in the index too
            seen[s] = (la, lo); k = len(near(la, lo, G)) + len(near(la, lo, BW))
            cn = CO.CN_FIX.get(CO.country_name(cc), CO.country_name(cc)) if hasattr(CO, 'country_name') else cc
            legacy.append((s, name, cn, k, '/' + s)); continue
        if not s or s in seen or s in old or (s not in live and any(km(la, lo, a, b) < 12 for a, b in seen.values())): continue  # 25.0: a published city page never disappears because a neighbour was added
        pl = near(la, lo, G); bw = near(la, lo, BW)
        if len(pl) + len(bw) < 8: continue
        seen[s] = (la, lo)
        cnt = collections.Counter(r['kind'] for d, r in pl)
        cls = collections.Counter((p[5] or '?')[0] for d, p in bw)
        free = [r for d, r in pl if r['kind'] == 'swim' and 'f' not in (r['flags'] or '')]
        life = [r for d, r in pl if 'l' in (r['flags'] or '')]
        wt = collections.Counter(WT.get(p[4], 'water') for d, p in bw)
        cn = CO.CN_FIX.get(CO.country_name(cc), CO.country_name(cc)) if hasattr(CO, 'country_name') else cc
        parts = ['%d %s' % (n, KIND[k][0] if n == 1 else KIND[k][1]) for k, n in cnt.most_common()]
        lede = 'Within %d km of %s there are %s%s.' % (rad, E(name), ', '.join(parts[:-1]) + (' and ' if len(parts) > 1 else '') + parts[-1] if parts else 'no mapped swim places', (', plus %d official bathing waters tested every summer' % len(bw)) if bw else '')
        por = []
        if bw:
            ex = cls.get('E', 0)
            por.append('Of the %d official bathing waters around %s, %d were rated excellent in the latest EU season%s – mostly %s.' % (len(bw), E(name), ex, (' and %d poor' % cls['P']) if cls.get('P') else '', ' and '.join('%s water' % k for k, _ in wt.most_common(2))))
            b0 = next((p for d, p in bw if (p[5] or '')[:1] == 'E'), None)
            if b0: por.append('The closest excellent one is %s, %s from the centre.' % (E(b0[2].title()), fk(next(d for d, p in bw if p is b0))))
        if free: por.append('%d bathing places are mapped as free to use – %s among them.' % (len(free), E(', '.join(r['name'] for r in free[:2]))))
        if life: por.append('%d have a lifeguard in season.' % len(life))
        if cnt.get('thermal'): por.append('For cold days there %s %d thermal %s.' % ('is' if cnt['thermal'] == 1 else 'are', cnt['thermal'], 'bath' if cnt['thermal'] == 1 else 'baths'))
        por.append('The live map shows today’s water temperature, waves and wind for each of them.')
        # map data (same format as the directory maps)
        pts = [[r['name'], r['lat'], r['lon'], r['url'], r['kind'], KIND[r['kind']][0], None, (r['cc'] or '').lower(), r['town'], None, None, None] for d, r in pl[:400]]
        pts += [[p[2].title(), p[0], p[1], '/official-bathing-waters', 'eea', 'Official bathing water · %s' % CLS.get((p[5] or '?')[0], ('not yet classed', ''))[0], None, (p[3] or '').lower(), '', None, None, None] for d, p in bw[:300]]
        cats = [[k, KIND[k][1].capitalize(), KIND[k][2], KIND[k][3]] for k in KIND if any(x[4] == k for x in pts)]
        json.dump({'pts': pts, 'cats': cats, 'ic': 'swim', 'col': '#0891b2'}, open(P('sx', 'sw', s + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
        mp = '<section class="dmTabMap" data-src="/sx/sw/%s.json" aria-label="Map: where to swim in %s"><div class="tmHd"><h2>%s Every place to swim on one map</h2><p>Tap a dot for its card – lake baths, beaches, river swims, pools and the official bathing waters.</p></div><div class="tmMap" role="region" aria-label="Map: where to swim in %s"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>' % (s, E(name), ic('map'), E(name))
        def card(d, r):
            fl = r['flags'] or ''
            chips = [x for x, k in (('free', 'f' not in fl and r['kind'] == 'swim'), ('lifeguard', 'l' in fl), ('showers', 's' in fl), ('toilets', 't' in fl), ('step-free', 'w' in fl)) if k]
            return '<li><a href="%s"><span class="swK" style="--c:%s">%s</span><b>%s</b><small>%s · %s%s</small>%s</a></li>' % (E(r['url']), KIND[r['kind']][3], ic(KIND[r['kind']][2]), E(r['name']), KIND[r['kind']][0], fk(d), (' · ' + E(r['town'])) if r['town'] and r['town'] != name else '', ('<span class="swC">%s</span>' % ''.join('<i>%s</i>' % c for c in chips)) if chips else '')
        best = sorted(pl, key=lambda z: (-(z[1]['facts'] or 0), z[0]))[:12]
        bwl = ''.join('<li><span class="swQ" style="--c:%s">%s</span><b>%s</b><small>%s water · %s · %s</small></li>' % (CLS.get((p[5] or '?')[0], ('', '#6c7a7e'))[1], E(CLS.get((p[5] or '?')[0], ('?', ''))[0]), E(p[2].title()), WT.get(p[4], 'bathing'), fk(d), E(hist(p[5]))) for d, p in bw[:12])
        faq = [('Where can you swim in %s?' % name, re.sub('<[^>]+>', '', lede) + ' The map on this page shows every one of them.'),
               ('Is the water clean in %s?' % name, (re.sub('<[^>]+>', '', por[0]) if bw else 'There is no official EU bathing water within %d km; check local signs and the live map.' % rad)),
               ('Where can you swim for free in %s?' % name, ('%d bathing places are mapped as free, for example %s.' % (len(free), ', '.join(r['name'] for r in free[:3]))) if free else 'Most mapped places charge a fee or do not say; the cards show what is known.')]
        body = ('<p class="crumb"><a href="/">DipMapper</a> › <a href="/swim/">Where to swim</a> › %s</p><h1>Where to swim in %s</h1>' % (E(name), E(name)) + mp +
                '<p class="lede">%s</p><section class="khS swP"><h2>%s Swimming in %s at a glance</h2><p>%s</p>%s</section>' % (lede, ic('book'), E(name), ' '.join(por), ('<p><a href="%s">The full town guide to %s →</a></p>' % (E(guide), E(name))) if guide else '') +
                '<section class="khS"><h2>%s The best-documented places to swim</h2><ul class="swL">%s</ul></section>' % (ic('swim'), ''.join(card(d, r) for d, r in best)) +
                (('<section class="khS"><h2>%s Official bathing waters and their quality</h2><p>Tested by the authorities every bathing season and classed under the EU Bathing Water Directive; latest season first.</p><ul class="swB">%s</ul><p><a href="/official-bathing-waters">All 22,289 official bathing waters →</a></p></section>' % (ic('shield'), bwl)) if bwl else '') +
                '<section class="khS swF"><h2>%s Questions</h2>%s</section>' % (ic('drop'), ''.join('<h3>%s</h3><p>%s</p>' % (E(q), E(a)) for q, a in faq)) +
                (('<p class="cvLk"><a href="/curated/swim/%s">%s Every bathing place in %s</a></p>' % (CO.slug(cn), ic('swim'), E(cn))) if cn and os.path.exists(os.path.join(R, 'curated', 'swim', CO.slug(cn) + '.html')) else '') +
                '<p class="src">Places: OpenStreetMap contributors (ODbL) · bathing-water classes: European Environment Agency · refreshed nightly. <a href="/spots?lat=%.4f&amp;lon=%.4f&amp;act=swim">Live water temperature and conditions →</a></p>' % (la, lo))
        title = ('Where to swim in %s – %d lake baths, beaches and pools' % (name, len(pl) + len(bw))) if len('Where to swim in %s – %d lake baths, beaches and pools' % (name, len(pl) + len(bw))) <= 68 else ('Where to swim in %s – %d places' % (name, len(pl) + len(bw)))
        desc = ('%d places to swim in and around %s on one map%s – free or paid, lifeguards, showers and today’s water temperature.' % (len(pl) + len(bw), name, (', %d official bathing waters with their EU quality class' % len(bw)) if bw else ''))[:168]
        ld = [{'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Where to swim in ' + name, 'numberOfItems': len(best), 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': r['name'], 'url': 'https://dipmapper.com' + r['url']} for i, (d, r) in enumerate(best)]},
              {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}]
        CO.page('swim/%s.html' % s, title, desc, body, ld[0])
        p_ = P('swim', s + '.html'); h = open(p_, encoding='utf8').read().replace('</head>', '<script type="application/ld+json">%s</script></head>' % json.dumps(ld[1], ensure_ascii=False).replace('</', '<\\/'), 1)
        open(p_, 'w', encoding='utf8').write(h)
        pages.append((s, name, cn, len(pl) + len(bw), guide))
    for o in sorted(old - {x[0] for x in legacy}):  # 25.0: hand-written guides that are not a big city (Meilen, Rhodes …)
        t = open(P(o + '.html'), encoding='utf8', errors='ignore').read()
        m = re.search(r'<title>Where to Swim in ([^<|–-]+)', t); g = re.search(r'"latitude":\s*(-?[\d.]+),\s*"longitude":\s*(-?[\d.]+)', t) or re.search(r'data-la="(-?[\d.]+)" data-lo="(-?[\d.]+)"', t)
        c = re.search(r'"addressCountry":\s*"([A-Z]{2})"', t)
        if not (m and g): continue
        la, lo = float(g.group(1)), float(g.group(2)); cc = c.group(1) if c else ''
        cn = (CO.CN_FIX.get(CO.country_name(cc), CO.country_name(cc)) if hasattr(CO, 'country_name') and cc else '') or 'More cities'
        seen[o] = (la, lo)
        legacy.append((o, m.group(1).strip(), cn, len(near(la, lo, G)) + len(near(la, lo, BW)), '/' + o))
    # 25.0: the index opens with a world map of every swim city – size of the dot = places to swim
    wp = [[n, seen[x][0], seen[x][1], ('/swim/' + x) if g is None or not g.startswith('/' + x) else g, 'big' if k >= 50 else ('mid' if k >= 20 else 'swim'), '%d places to swim · %s' % (k, cn), None, '', cn, None, None, None]
          for (x, n, cn, k, g) in [(a_[0], a_[1], a_[2], a_[3], None) for a_ in pages] + [(b_[0], b_[1], b_[2], b_[3], b_[4]) for b_ in legacy] if x in seen]
    wc = [['big', '50+ places to swim', 'swim', '#0e7490'], ['mid', '20–49 places', 'swim', '#0891b2'], ['swim', '8–19 places', 'swim', '#67c6d8']]
    json.dump({'pts': wp, 'cats': [c for c in wc if any(x[4] == c[0] for x in wp)], 'ic': 'swim', 'col': '#0891b2'}, open(P('sx', 'sw', 'index.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    wmap = '<section class="dmTabMap" data-src="/sx/sw/index.json" aria-label="Map: where to swim, city by city"><div class="tmHd"><h2>%s Every swim city on one map</h2><p>Tap a city for its page: lake baths, beaches, river swims, pools and the official bathing waters with their latest class.</p></div><div class="tmMap" role="region" aria-label="Map of the swim cities"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>' % ic('map')
    # index, by country
    byc = collections.defaultdict(list)
    for s, n, cn, k, g in pages: byc[cn].append(('/swim/' + s, n, k))
    for s, n, cn, k, g in legacy: byc[cn].append((g, n, k))
    idx = ''.join('<section class="khS"><h2>%s</h2><div class="cuT">%s</div></section>' % (E(cn), ''.join('<a href="%s"><i style="--c:#0891b2">%s</i><span><b>%s</b><small>%d places to swim</small></span></a>' % (s, ic('swim'), E(n), k) for s, n, k in sorted(L_, key=lambda z: -z[2]))) for cn, L_ in sorted(byc.items(), key=lambda z: -sum(x[2] for x in z[1])))
    CO.page('swim/index.html', 'Where to swim – %d cities, every lake bath, beach and pool' % (len(pages) + len(legacy)), ('Where to swim in %d cities worldwide: lake baths, beaches, river swims, pools and official bathing waters with their quality, on one map per city.' % (len(pages) + len(legacy)))[:168],
            '<p class="crumb"><a href="/">DipMapper</a> › Where to swim</p><h1>Where to swim: %d cities</h1><p class="lede">Pick a city: every place to swim within 15 km, the official bathing waters with their latest class, and the facts that decide a swim.</p>%s%s' % (len(pages) + len(legacy), wmap, idx),
            {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Where to swim'})
    keep = {s + '.html' for s, *_ in pages} | {'index.html'}
    for f in os.listdir(P('swim')):
        if f.endswith('.html') and f not in keep: os.remove(P('swim', f))
    for f in os.listdir(P('sx', 'sw')):
        if f.endswith('.json') and f[:-5] + '.html' not in keep: os.remove(P('sx', 'sw', f))
    ch = ['swim', 'sx']
    for s_, n, cn, k, g in pages:   # each town guide links its swim page – and the swim page links back
        if not g: continue
        q = P(g.lstrip('/') + '.html')
        if not os.path.exists(q): continue
        t = open(q, encoding='utf8').read(); o = t
        blk = '<!--dmSwimHub--><p class="cvLk"><a href="/swim/%s">%s Where to swim in %s: all %d places on one map, with water quality</a></p><!--/dmSwimHub-->' % (s_, ic('swim'), E(n), k)
        t = re.sub(r'<!--dmSwimHub-->.*?<!--/dmSwimHub-->', '', t, flags=re.S); t = t.replace('</main>', blk + '</main>', 1)
        if t != o: open(q, 'w', encoding='utf8').write(t); ch.append(os.path.relpath(q, R))
    for cn, L_ in byc.items():   # each country page of the directory names its swim cities
        q = P('curated', CO.slug(cn) + '.html')
        if not os.path.exists(q): continue
        t = open(q, encoding='utf8').read(); o = t
        blk = '<!--dmSwimC--><section class="khS"><h2>%s Where to swim in %s, city by city</h2><div class="cuT">%s</div></section><!--/dmSwimC-->' % (ic('swim'), E(cn), ''.join('<a href="%s"><i style="--c:#0891b2">%s</i><span><b>%s</b><small>%d places to swim</small></span></a>' % (s_, ic('swim'), E(n_), k_) for s_, n_, k_ in sorted(L_, key=lambda z: -z[2])[:12]))
        t = re.sub(r'<!--dmSwimC-->.*?<!--/dmSwimC-->', '', t, flags=re.S); t = t.replace('</main>', blk + '</main>', 1)
        if t != o: open(q, 'w', encoding='utf8').write(t); ch.append(os.path.relpath(q, R))
    q = P('llms.txt')
    if os.path.exists(q):
        lt = re.sub(r'\n- \[Where to swim\]\(https://dipmapper\.com/swim/\)[^\n]*\n', '\n', open(q, encoding='utf8').read())
        open(q, 'w', encoding='utf8').write(lt.rstrip('\n') + '\n'); open(q, 'a', encoding='utf8').write('\n- [Where to swim](https://dipmapper.com/swim/): %d cities, each with every lake bath, beach, river swim and pool within 15 km and the official bathing waters with their EU quality class.\n' % (len(pages) + len(legacy))); ch.append('llms.txt')
    print('swim hubs: %d cities' % len(pages))
    return ch
if __name__ == '__main__': run()
