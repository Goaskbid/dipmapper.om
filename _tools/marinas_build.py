"""DipMapper 24.9.63 – marinas of the world: hub page, map points and a marina file for the live map's Sail mode.

Sources: the offline OpenStreetMap preload (water/pre – leisure=marina with its tags) and the world layer (water/world, class
marina). Writes sx/m-marinas.json (map points), water/marinas.json (facts per marina) and marinas.html. Idempotent.
Data © OpenStreetMap contributors, ODbL. Usage: python3 _tools/marinas_build.py [repo]"""
import glob, html, json, math, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
P = lambda *a: os.path.join(R, *a)
E = lambda s: html.escape(str(s), quote=True)
def ic(n): return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg>' % n
FAC = [('electricity', 'shore power'), ('power_supply', 'shore power'), ('drinking_water', 'fresh water'), ('water', 'fresh water'), ('fuel', 'fuel'),
       ('fuel:diesel', 'fuel'), ('toilets', 'toilets'), ('shower', 'showers'), ('sanitary_dump_station', 'pump-out'), ('crane', 'crane'), ('boat_repair', 'repairs'),
       ('internet_access', 'Wi-Fi')]
def facts(t):
    y = lambda k: t.get(k) if t.get(k) and t.get(k) != 'no' else ''
    f = []
    for k, lab in FAC:
        if y(k) and lab not in f and not (k == 'water' and t.get('water') in ('lake', 'river', 'sea', 'pond', 'reservoir', 'lagoon')): f.append(lab)
    return f
def num(v):
    m = re.match(r'^\s*(\d{1,5})\s*$', str(v or '')); return int(m.group(1)) if m else 0
def region(src): return str(src or '').replace('-', ' ').title()
def run():
    M = {}
    for f in glob.glob(P('water', 'pre', '*', '*.json')):
        try: d = json.load(open(f, encoding='utf8'))
        except Exception: continue
        for e in d.get('e', []):
            t = e[4]
            if t.get('leisure') != 'marina': continue
            n = (t.get('name:en') or t.get('name') or '').strip()
            if not n or len(n) > 90: continue
            k = (n.lower(), round(e[2], 2), round(e[3], 2))
            M[k] = {'n': n, 'la': round(e[2], 5), 'lo': round(e[3], 5), 't': t, 'r': region(e[5] if len(e) > 5 else '')}
    for f in glob.glob(P('water', 'world', '*', '*.json')):
        if f.endswith('index.json'): continue
        try: d = json.load(open(f, encoding='utf8'))
        except Exception: continue
        for r in d.get('e', []):
            if r[0] != 'marina' or not r[1]: continue
            k = (str(r[1]).lower(), round(r[2], 2), round(r[3], 2))
            if k not in M: M[k] = {'n': r[1], 'la': round(r[2], 5), 'lo': round(r[3], 5), 't': {}, 'r': '', 'town': r[6] if len(r) > 6 else ''}
    rows = sorted(M.values(), key=lambda m: (-num(m['t'].get('capacity')), m['n']))
    for i, m in enumerate(rows):
        t = m['t']; m['id'] = 'mar%d' % i   # 24.9.70: 'm0'… clashed with ids on the Sail page, so sail spots showed marina details
        m['cap'] = num(t.get('capacity')); m['cap'] = m['cap'] if m['cap'] <= 5000 else 0; m['vis'] = num(t.get('capacity:visitors')); m['f'] = facts(t)
        m['web'] = t.get('website') or t.get('contact:website') or ''
        m['wiki'] = t.get('wikipedia') or ''
        m['op'] = t.get('operator') or ''
        m['city'] = t.get('addr:city') or m.get('town') or ''
        m['k'] = 'big' if m['cap'] >= 300 else 'fac' if (m['f'] or m['cap']) else 'm'
    cats = [['big', 'Large marina (300+ berths)', '#1e40af', 'ship'], ['fac', 'Marina with facilities mapped', '#0b6e7f', 'ship'], ['m', 'Marina or boat harbour', '#64748b', 'ship']]
    os.makedirs(P('sx'), exist_ok=True)
    json.dump([{k: m[k] for k in ('n', 'la', 'lo', 'cap', 'vis', 'f', 'web', 'wiki', 'op', 'city', 'r')} for m in rows], open(P('water', 'marinas.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    known = [m for m in rows if m['cap'] or m['wiki'] or len(m['f']) >= 2][:400]
    import dmchart, collections
    cc = collections.Counter()
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import rgload; rg = rgload.load()
        for m, g in zip(rows, rg.search([(m['la'], m['lo']) for m in rows], mode=1)):
            m['cc'] = g['cc']; cc[g['cc']] += 1
            m['r'] = g.get('admin1') or ''   # 24.9.70: the real region, not the name of the data extract ('Alps' for Saint-Raphael)
            if not m['city']: m['city'] = g.get('name') or ''
    except Exception: pass
    CN = {'US': 'United States', 'GB': 'United Kingdom', 'FR': 'France', 'IT': 'Italy', 'ES': 'Spain', 'DE': 'Germany', 'NL': 'Netherlands', 'GR': 'Greece', 'HR': 'Croatia', 'SE': 'Sweden', 'NO': 'Norway', 'DK': 'Denmark', 'FI': 'Finland', 'CH': 'Switzerland', 'AT': 'Austria', 'PT': 'Portugal', 'TR': 'Turkey', 'AU': 'Australia', 'NZ': 'New Zealand', 'CA': 'Canada', 'BR': 'Brazil', 'JP': 'Japan', 'PL': 'Poland', 'BE': 'Belgium', 'IE': 'Ireland', 'MX': 'Mexico', 'AR': 'Argentina', 'CL': 'Chile', 'ZA': 'South Africa', 'TH': 'Thailand', 'ID': 'Indonesia', 'PH': 'Philippines', 'MY': 'Malaysia', 'EE': 'Estonia', 'LV': 'Latvia', 'LT': 'Lithuania', 'ME': 'Montenegro', 'SI': 'Slovenia', 'MT': 'Malta', 'CY': 'Cyprus', 'RU': 'Russia', 'UA': 'Ukraine', 'CN': 'China', 'IN': 'India', 'KR': 'South Korea', 'AE': 'United Arab Emirates', 'EG': 'Egypt', 'MA': 'Morocco', 'TN': 'Tunisia'}
    def ptxt(m):
        b = []
        if m['cap']: b.append('%s berths%s' % (format(m['cap'], ','), (' (%d for visitors)' % m['vis']) if m['vis'] else ''))
        if m['f']: b.append(', '.join(m['f']))
        if m['op']: b.append('run by ' + m['op'])
        t = ' · '.join(b)
        return t[:1].upper() + t[1:]
    pts = [[m['n'], m['la'], m['lo'], '#' + m['id'] if (m['cap'] or m['wiki'] or len(m['f']) >= 2) else '#', m['k'], dict((c[0], c[1]) for c in cats)[m['k']], [], (m.get('cc') or '').lower(),
            ' · '.join(x for x in dict.fromkeys((m['city'], m['r'], CN.get(m.get('cc', ''), ''))) if x), None, ptxt(m)] for m in rows]
    # 24.9.73: where marinas gather, the water is good for sailing and boating – every cluster of 4+ harbours within ~20 km
    # becomes a 'sailing and boating water' on the map (switched on by default on the Sail page) and a card on both pages
    import collections as _c
    G = _c.defaultdict(list)
    for m in rows: G[(round(m['la'] / .18), round(m['lo'] / .25))].append(m)
    waters, used = [], set()
    for k in sorted(G, key=lambda k: -len(G[k])):
        if k in used: continue
        grp = [m for dk in (-1, 0, 1) for dl in (-1, 0, 1) if (k[0] + dk, k[1] + dl) not in used for m in G.get((k[0] + dk, k[1] + dl), [])]
        if len(grp) < 4: continue
        for dk in (-1, 0, 1):
            for dl in (-1, 0, 1): used.add((k[0] + dk, k[1] + dl))
        la = sum(m['la'] for m in grp) / len(grp); lo = sum(m['lo'] for m in grp) / len(grp)
        towns = _c.Counter(m['city'] for m in grp if m.get('city'))
        big = max(grp, key=lambda m: m['cap'])
        berths = sum(m['cap'] for m in grp)
        name = (towns.most_common(1)[0][0] if towns else big['n'])
        waters.append({'n': name, 'la': round(la, 4), 'lo': round(lo, 4), 'k': len(grp), 'b': berths, 'big': big, 'r': big.get('r', ''), 'cc': big.get('cc', ''),
                       'towns': [t for t, _ in towns.most_common(4)], 'grp': grp})
    waters.sort(key=lambda w: (-w['k'], -w['b']))
    for i, w in enumerate(waters): w['id'] = 'sw%d' % i
    def wtxt(w):
        t = '%d marinas and boat harbours in an area about 60 km across' % w['k']
        if w['b']: t += ', at least %s berths' % format(w['b'], ',')
        if w['big']['cap']: t += '; the largest is %s (%s berths)' % (w['big']['n'], format(w['big']['cap'], ','))
        return t + '. Harbours this close together mean sheltered, well-served water for sailing and boating.'
    cats.append(['sw', 'Sailing and boating water (4+ marinas)', '#0e7490', 'ship', 'on'])
    pts += [['Sailing and boating around ' + w['n'], w['la'], w['lo'], '#' + w['id'], 'sw', 'Sailing and boating water', [], (w['cc'] or '').lower(),
             ' · '.join(x for x in dict.fromkeys((', '.join(w['towns'][:3]), w['r'], CN.get(w['cc'], ''))) if x), None, wtxt(w)] for w in waters]
    json.dump({'cats': cats, 'ic': 'ship', 'col': '#1e40af', 'pts': pts}, open(P('sx', 'm-marinas.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    # 24.9.78: each sailing water reads like a guidebook entry – a portrait, the harbours to call with their contacts and
    # services (fuel, chandlery, boatyard, showers), and what is ashore (a table by the water, a bed, a slipway, boat hire),
    # with the place itself from space instead of a stock photo
    try:
        _cu = json.load(open(P('water', 'cur', 'curated.json'), encoding='utf8')); _F = _cu['fields']; CU = [dict(zip(_F, x)) for x in _cu['p']]
    except Exception: CU = []
    CG = _c.defaultdict(list)
    for r in CU: CG[(int(r['lat'] // .5), int(r['lon'] // .5))].append(r)
    def kmx(a, b, c, d):
        q = math.pi / 180; x = math.sin((c - a) * q / 2); y = math.sin((d - b) * q / 2)
        return 12742 * math.asin(math.sqrt(x * x + math.cos(a * q) * math.cos(c * q) * y * y))
    def near(la, lo, kinds, rad=25, n=2):
        L = []
        for dk in (-1, 0, 1):
            for dl in (-1, 0, 1):
                for r in CG.get((int(la // .5) + dk, int(lo // .5) + dl), []):
                    if r['kind'] in kinds:
                        d = kmx(la, lo, r['lat'], r['lon'])
                        if d <= rad: L.append((d, r))
        L.sort(key=lambda z: (-(z[1].get('facts') or 0) if z[0] < 5 else 0, z[0]))
        return L[:n]
    SC = {'fuel_station': 'fuel', 'chandler': 'chandlery', 'boatyard': 'boatyard', 'boat_hoist': 'boat hoist', 'slipway': 'slipway', 'sailmaker': 'sailmaker', 'pump-out': 'pump-out', 'showers': 'showers', 'toilets': 'toilets', 'electricity': 'shore power', 'water_tap': 'fresh water', 'visitors_berth': 'visitor berths', 'refuse_bin': 'waste', 'laundrette': 'laundry'}
    def serv(m):
        t = m['t']; f = list(m['f'])
        for x in re.split(r'[;,]', t.get('seamark:small_craft_facility:category', '') or ''):
            lab = SC.get(x.strip())
            if lab and lab not in f: f.append(lab)
        return f
    def fkm(d): return ('%d m' % (round(d * 10) * 100 or 100)) if d < 1 else '%.1f km' % d if d < 10 else '%d km' % round(d)
    def sat(la, lo, z=14):
        n = 2 ** z; x = (lo + 180) / 360 * n; r = math.radians(la); y = (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n
        tx, ty = int(x), int(y); fx, fy = (x - tx) * 256, (y - ty) * 256
        im = ''.join('<img src="https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/%d/%d/%d.jpg" alt="" loading="lazy" decoding="async" style="left:%dpx;top:%dpx">' % (z, (ty + dy) % n, (tx + dx) % n, (dx + 1) * 256, (dy + 1) * 256) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        return '<div class="g3Sat"><div class="g3SatT" style="transform:translate(calc(-%dpx + 50%%),calc(-%dpx + 50%%))">%s</div><i class="g3SatP"></i><a class="g3SatC" href="https://s2maps.eu" target="_blank" rel="noopener">Sentinel-2 cloudless by EOX · CC BY 4.0</a></div>' % (round(256 + fx), round(256 + fy), im)
    def wcard(w, rank):
        grp = w.get('grp') or [w['big']]
        top = sorted(grp, key=lambda m: (-m['cap'], -len(m['f'])))[:3]
        where = ', '.join(w['towns'][:3]) or w['n']
        allf = _c.Counter(x for m in grp for x in serv(m))
        fuel = [m for m in grp if 'fuel' in serv(m)]
        port = ('Around %s lie %d marinas and boat harbours%s – one of the %s harbour areas we know. ' % (E(where), w['k'], (' with at least %s berths' % format(w['b'], ',')) if w['b'] else '', 'ten busiest' if rank < 10 else 'sixty busiest')
                + ('The biggest is %s%s%s. ' % (E(w['big']['n']), (' with %s berths' % format(w['big']['cap'], ',')) if w['big']['cap'] else '', (', run by %s' % E(w['big']['op'])) if w['big']['op'] else ''))
                + (('Fuel is mapped at %s. ' % E(', '.join(m['n'] for m in fuel[:2]))) if fuel else 'No fuel berth is mapped – fill up before you leave, or ask the harbour master. ')
                + (('Across the area the harbours offer %s. ' % ', '.join(k for k, _ in allf.most_common(5))) if allf else '')
                + 'Harbours this close together mean sheltered water, short hops between ports and somewhere to run to when the wind turns.')
        hb = []
        for m in top:
            t = m['t']; ph = t.get('phone') or t.get('contact:phone') or ''; em = t.get('email') or t.get('contact:email') or ''
            bits = []
            if m['cap']: bits.append('%s berths%s' % (format(m['cap'], ','), (', %d for visitors' % m['vis']) if m['vis'] else ''))
            sv = serv(m)
            if sv: bits.append(', '.join(sv[:5]))
            lk = []
            if ph: lk.append('<a href="tel:%s">%s %s</a>' % (E(re.sub(r'[^+\d]', '', ph.split(';')[0])), ic('phone'), E(ph.split(';')[0])))
            if m['web'] and re.match(r'^https?://', m['web']): lk.append('<a href="%s" target="_blank" rel="noopener nofollow">%s Website</a>' % (E(m['web']), ic('link')))
            if em and '@' in em: lk.append('<a href="mailto:%s">%s E-mail</a>' % (E(em.split(';')[0]), ic('mail')))
            lk.append('<a href="https://www.google.com/maps/dir/?api=1&amp;destination=%s,%s" target="_blank" rel="noopener">%s Route</a>' % (m['la'], m['lo'], ic('compass')))
            hb.append('<li><b>%s</b>%s<span class="mrWk">%s</span></li>' % (E(m['n']), ('<small>%s</small>' % E(' · '.join(bits))) if bits else '', ''.join(lk)))
        ash = []
        for kinds, lab, icn in ((('water-eat', 'fish-food'), 'Eat by the water', 'bowl'), (('water-bar',), 'A drink at the harbour', 'sunrise'), (('water-stay',), 'Stay', 'city'), (('shop',), 'Chandlery and water-sports shop', 'bag'), (('slipway',), 'Slipway', 'ship'), (('boat-rental', 'sailing'), 'Boat hire and sailing schools', 'boat')):
            L = near(w['la'], w['lo'], set(kinds))
            if L: ash.append('<li>%s<span><b>%s</b>%s</span></li>' % (ic(icn), lab, ' · '.join('<a href="%s">%s</a> <small>%s</small>' % (E(r['url']), E(r['name']), fkm(d)) for d, r in L)))
        return ('<article class="hlC mrC mrW mrW2" id="%s" data-la="%s" data-lo="%s" data-nocv="1"><figure class="mrWp">%s</figure><div class="mrWb"><h3>Sailing and boating around %s</h3><small class="kind">Sailing water%s</small>'
                '<p class="mrWt">%s</p><ul class="mrF"><li>%s<b>%d</b> marinas and harbours</li>%s</ul>%s%s'
                '<p class="mrL"><a href="/spots?lat=%s&amp;lon=%s&amp;act=boat">%s Live wind and the boating map</a></p></div></article>') % (
            w['id'], w['la'], w['lo'], sat(w['big']['la'], w['big']['lo']), E(w['n']), (' · ' + E(' · '.join(x for x in (w['r'], CN.get(w['cc'], '')) if x))) if (w['r'] or w['cc']) else '', port, ic('ship'), w['k'],
            ('<li>%s<b>%s</b> berths recorded</li>' % (ic('check'), format(w['b'], ','))) if w['b'] else '',
            ('<h4>Harbours to call</h4><ul class="mrH">%s</ul>' % ''.join(hb)) if hb else '', ('<h4>Ashore</h4><ul class="mrA">%s</ul>' % ''.join(ash)) if ash else '', w['la'], w['lo'], ic('map'))
    swblk = ('<section class="mrWaters" id="sailing-waters"><h2>%s Sailing and boating waters: %d areas where the harbours are</h2>'
             '<p>Where four or more marinas sit within one area about 60 km across, the water is sheltered, served and sailed. These are the %d busiest harbour areas we know, each with its marinas, berths and the largest harbour.</p>'
             '<div class="enList mrList">%s</div></section>') % (ic('ship'), len(waters), min(len(waters), 60), ''.join(wcard(w, i) for i, w in enumerate(waters[:60]))) if waters else ''
    charts = ''
    if cc: charts += dmchart.box('Marinas by country', dmchart.ranked([(CN.get(k, k), v) for k, v in cc.most_common(12)], 'Marinas by country', n=12), 'Marinas and boat harbours on the map, by country.')
    bigr = [(m['n'], m['cap']) for m in rows if m['cap']][:12]
    if bigr: charts += dmchart.box('The largest marinas by berths', dmchart.ranked(bigr, 'Largest marinas by berths', n=12, color='#1e40af'), 'Berths as recorded in OpenStreetMap.')
    charts = '<div class="dmChRow">%s</div>' % charts if charts else ''
    def card(m):
        L = []
        if m['cap']: L.append('<li>%s<b>%s</b> berths%s</li>' % (ic('ship'), format(m['cap'], ','), (', %d for visiting boats' % m['vis']) if m['vis'] else ''))
        if m['f']: L.append('<li>%s%s</li>' % (ic('check'), E(', '.join(m['f'])).capitalize()))
        if m['op']: L.append('<li>%sRun by %s</li>' % (ic('shield'), E(m['op'])))
        lk = []
        if m['web'] and re.match(r'^https?://', m['web']): lk.append('<a href="%s" target="_blank" rel="noopener nofollow">%s Website</a>' % (E(m['web']), ic('link')))
        if m['wiki'] and ':' in m['wiki']:
            lg, ti = m['wiki'].split(':', 1); lk.append('<a href="https://%s.wikipedia.org/wiki/%s" target="_blank" rel="noopener">%s Wikipedia</a>' % (E(lg), E(ti.replace(' ', '_')), ic('book')))
        lk.append('<a href="/spots?lat=%s&amp;lon=%s&amp;name=%s">%s Live map</a>' % (m['la'], m['lo'], E(m['n']).replace(' ', '%20'), ic('map')))
        sub = ' · '.join(x for x in dict.fromkeys((m['city'], m['r'], CN.get(m.get('cc', ''), ''))) if x)
        return ('<article class="hlC mrC" id="%s" data-la="%s" data-lo="%s"><h3>%s</h3><small class="kind">Marina%s</small><ul class="mrF">%s</ul><p class="mrL">%s'
                '<button type="button" class="dmTrip dsrTrip" data-trip-items="%s">%s Add to my trip</button></p></article>') % (
            m['id'], m['la'], m['lo'], E(m['n']), (' · ' + E(sub)) if sub else '', ''.join(L), ''.join(lk),
            E(json.dumps([[m['n'], '/marinas#' + m['id'], m['la'], m['lo']]], ensure_ascii=False)), ic('suitcase'))
    s = open(P('night-sky.html'), encoding='utf8').read()
    i = s.find('<main'); j = s.find('</main>') + 7; head, foot = s[:i], s[j:]
    title = 'Marinas of the world: berths, guest berths, facilities and harbour rules | DipMapper'
    desc = '%s marinas and boat harbours on one map – berths, guest berths, shore power, fuel and showers where they are mapped, and the rules for arriving by boat, including Swiss lakes and Lake Constance.' % format(len(rows), ',')
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title), head, flags=re.S)
    for pat, val in ((r'(<meta name="description" content=")[^"]*', desc), (r'(<meta property="og:title" content=")[^"]*', title), (r'(<meta property="og:description" content=")[^"]*', desc),
                     (r'(<meta name="twitter:title" content=")[^"]*', title), (r'(<meta name="twitter:description" content=")[^"]*', desc)):
        head = re.sub(pat, lambda mm: mm.group(1) + E(val), head, count=1)
    head = head.replace('https://dipmapper.com/night-sky"', 'https://dipmapper.com/marinas"')
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
    head = re.sub(r'<section class="thero.*?</section>', lambda _m: '<section class="thero dmPH dmPHx" data-heroph="marina sailing boats harbour|yacht harbour lake|marina sunset"><div class="wrap"><nav class="dmCrumb" aria-label="Breadcrumb"><a href="/">DipMapper</a> › <a href="/sailing-explorer">Sail</a> › Marinas</nav><p class="eyebrow">DipMapper</p><h1>Marinas of the world</h1><p class="lede">Where to berth, what the harbour offers and the rules for arriving by boat – from the big Mediterranean marinas to the small harbours of the Swiss lakes.</p></div></section>', head, count=1, flags=re.S)
    ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Marinas of the world', 'numberOfItems': len(known),
          'itemListElement': [{'@type': 'ListItem', 'position': n + 1, 'name': m['n'], 'url': 'https://dipmapper.com/marinas#' + m['id']} for n, m in enumerate(known[:100])]}
    head = head.replace('</head>', '<script type="application/ld+json">%s</script></head>' % json.dumps(ld, ensure_ascii=False), 1)
    nb = sum(1 for m in rows if m['k'] == 'big'); nf = sum(1 for m in rows if m['f'])
    guide = ('<section class="enIntro"><h2>%s Arriving by boat: how marinas work</h2>'
             '<p>Most marinas let their berths by the year, and in popular waters – the Swiss lakes, the Côte d\'Azur, the Balearics, the Solent – permanent berths come with waiting lists that run for years. Visiting boats are a different business: almost every harbour keeps a few guest berths, usually marked with a green sign or a green board on the pontoon, and the harbour master allocates them on arrival or by radio. In the Mediterranean and in big marinas call ahead, by phone or on VHF (channel 9 is common in French and Spanish marinas, channel 80 in the UK); in small lake harbours you simply tie up at a free guest berth and report to the office.</p>'
             '<h3>Mooring styles</h3><p>Northern Europe and the lakes moor alongside pontoons or between posts; the Mediterranean moors stern-to, with a laid line (lazy line) picked up from the quay or with your own anchor. Fenders on both sides, lines ready before you enter, and enter at walking pace – wash in a harbour is the commonest cause of complaints.</p>'
             '<h3>What to expect to pay and find</h3><p>Guest fees are charged by boat length (sometimes by length times beam) per night, usually including water and electricity; showers often take tokens or a code. Fuel docks are less common than people expect – many lake harbours have none, so the map marks fuel where it is recorded.</p>'
             '<h3>Switzerland and Lake Constance</h3><p>On Swiss lakes a licence is needed for sailing boats with more than 15 m² of sail (category D) and for motor boats over 6 kW (category A); boats are registered and carry a cantonal plate. The 150 m inner shore zone may be crossed only by the shortest way to land, swimming is not allowed in harbours and their entrances, and the orange storm-warning lights mean caution at 40 flashes a minute and storm at 90. Lake Constance has its own navigation rules: a Lake Constance licence is needed for motor boats over 4.4 kW and sailing boats over 12 m² of sail.</p>'
             '<p class="skC">Facilities, berth numbers and operators come from OpenStreetMap (© OpenStreetMap contributors, ODbL) and are shown only where they are recorded; check with the harbour before you rely on them.</p></section>') % ic('ship')
    main = ('<main id="main" class="shell article dmWideM"><div class="dmWideW">'
            '<section class="dmTabMap" data-src="/sx/m-marinas.json" aria-label="Map of marinas"><div class="tmHd"><h2>%s Marinas and boat harbours</h2><p>Tap a marina for its card; blue ones have 300 berths or more.</p></div><div class="tmMap" role="region" aria-label="Map of marinas"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>'
            ''
            ''
            '<p class="enLead">%s marinas and boat harbours – %s large ones with 300 berths or more, %s with their facilities mapped. Tap any marina on the map or in the list for its card: berths, guest berths, shore power, fuel, showers and who runs them. On the live map, choose <b>Sail</b> to see marinas, sailing schools and slipways around you.</p>'
            '%s<details class="mrAll" open><summary>%s All %s marina cards – berths, facilities, operators</summary><div class="enList mrList">%s</div></details>%s%s</div></main>') % (ic('map'), format(len(rows), ','), format(nb, ','), format(nf, ','), swblk, ic('ship'), len(known), ''.join(card(m) for m in known), charts, guide)
    open(P('marinas.html'), 'w', encoding='utf8').write(head + main + foot)
    # the Sail tab (sailing-explorer) gets every marina on its own map, the biggest ones, and the way into the marina guide
    sx = P('sailing-explorer.html')
    if os.path.exists(sx):
        t = open(sx, encoding='utf8').read(); t = re.sub(r'<!--dm-mar-->.*?<!--/dm-mar-->', '', t, flags=re.S)
        big = [m for m in rows if m['cap']][:8]
        blk = ('<!--dm-mar--><section class="tbox w dmMar" id="marinas"><h2>%s Marinas and harbours: %s on the map</h2>'
               '<p>Every marina and boat harbour we know, with berths, guest berths, shore power, fuel and showers where they are recorded – and the rules for arriving by boat. Switch on <b>marinas</b> in the map above – one map for sailing spots and harbours.</p>'
               '%s<details class="mrAll" open><summary>%s The %d largest marinas as cards</summary><div class="mrList">%s</div></details>%s<p class="mrMore"><a class="dmMiniB" href="/marinas">%s All marinas, facilities and harbour rules</a></p></section><!--/dm-mar-->') % (
            ic('ship'), format(len(rows), ','), swblk, ic('ship'), len(big), ''.join(card(m) for m in big), charts, ic('arrow'))
        t = re.sub(r'<section class="dmTabMap" data-src="/sx/m-marinas.json".*?</section>', '', t, flags=re.S)   # the old second map
        t = re.sub(r'(<section class="dmTabMap" data-src="[^"]+")(?: data-src2="[^"]*")?', r'\1 data-src2="/sx/m-marinas.json"', t, count=1)
        i = t.find('id="where"'); m2 = re.search(r'<section class="dmTabMap.*?</section>', t, re.S)
        k = m2.end() if m2 else t.find('</main>')
        t = t[:k] + blk + t[k:]
        open(sx, 'w', encoding='utf8').write(t)
    print('marinas: %d on the map, %d cards' % (len(rows), len(known)))
if __name__ == '__main__': run()
