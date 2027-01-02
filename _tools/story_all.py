"""DipMapper 24.9.46 – a Baedeker of water: every page that describes something (a place, a country, a list, a species,
an activity, a risk or a topic) opens with a long, readable story built from the ontology. Every named thing in the story
is linked to its own page – places, towns, species, fish, waters, hazard zones – so the story is a walk through the graph,
not a link list. Facts only: from the page itself, our catalogue and open data (OurAirports, OSM, Wikidata, EEA, World Bank).
Idempotent – the story section is rebuilt on every run.  Usage: python3 _tools/story_all.py [repo]"""
import glob, html, json, math, os, re, subprocess, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dossier as DS
R = DS.R
E = lambda s: html.escape(str(s), quote=True)
TX = DS._txt
MN, MS = DS.MN, DS.MS
SKIP = re.compile(r'^(404|terms|privacy|impressum|imprint|legal|cookies?|saved|trips|compare|spots|browse|tour|embed-|google|offline|search|app|sitemap|animal-game|contact|press|about-data)')
SKIPREL = {'index.html'}
HZK = {'storm': 'storm seasons', 'tsunami': 'tsunami coasts', 'shark': 'shark-incident regions', 'algae': 'algae, red tide and sargassum', 'croc': 'crocodile country'}

def H(s):
    h = 0
    for c in s: h = (h * 31 + ord(c)) & 0xffffffff
    return h
def alt(seed, *opts): return opts[H(seed) % len(opts)]
def join(xs):
    xs = [x for x in xs if x]
    return '' if not xs else xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]
def first_sentence(t, mx=260):
    t = re.sub(r'\s+', ' ', (t or '').replace('…', '')).strip()
    m = re.match(r'(.{25,}?[.!?])(\s|$)', t)
    s = m.group(1) if m else t
    return s if len(s) <= mx else s[:mx].rsplit(' ', 1)[0] + '.'
def low1(s): return s[:1].lower() + s[1:] if s and not s[:2].isupper() else s

class Onto:
    """The link layer: every entity we have a page for, by name, with its place on the globe."""
    def __init__(o):
        D = DS.D
        o.places = D.places
        o.towns = []
        for k, n, cc, la, lo in D.towns:
            if os.path.exists(os.path.join(R, k + '.html')): o.towns.append((k, n, cc, la, lo))
        o.townG = DS.Grid(o.towns, lambda t: (t[3], t[4]))
        try:
            w = json.loads(subprocess.check_output(['node', '-e', "global.window={};require(process.argv[1]);process.stdout.write(JSON.stringify(window.DM_WILDLIFE))", os.path.abspath(os.path.join(R, 'wildlife-data.js'))]))
        except Exception: w = {'species': [], 'encounters': []}
        o.species = {s['id']: s for s in w.get('species', []) if os.path.exists(os.path.join(R, 'wildlife-species-%s.html' % s['id']))}
        o.enc = [e for e in w.get('encounters', []) if e.get('lat') is not None and e.get('months')]
        o.encG = DS.Grid(o.enc, lambda e: (e['lat'], e['lon']))
        o.fish = {}
        for f in glob.glob(os.path.join(R, 'fish', '*.html')):
            b = os.path.basename(f)[:-5]
            if b == 'index': continue
            m = re.search(r'<h1[^>]*>(.*?)</h1>', open(f, encoding='utf8').read(), re.S)
            if m: o.fish[b] = TX(m.group(1))
        o.waters = []
        for f in glob.glob(os.path.join(R, 'waters', '*.html')):
            s = open(f, encoding='utf8').read()
            m = re.search(r'data-name="([^"]+)" data-la="([-\d.]+)" data-lo="([-\d.]+)"', s)
            if m: o.waters.append(('/waters/' + os.path.basename(f)[:-5], html.unescape(m.group(1)), float(m.group(2)), float(m.group(3))))
        o.watG = DS.Grid(o.waters, lambda w: (w[2], w[3]))
        o.cname = {}
        for k, n, cc, la, lo in D.towns: pass
        o.ccname = json.load(open(os.path.join(R, 'water/kg/cc-names.json'))) if os.path.exists(os.path.join(R, 'water/kg/cc-names.json')) else {}
    def a(o, name, url): return '<a href="%s">%s</a>' % (E(url), E(name)) if url else E(name)
    def place(o, p): return o.a(p['n'], p.get('u') or '/spots?lat=%s&lon=%s&name=%s' % (p['la'], p['lo'], p['n'].replace(' ', '%20')))
    def town_near(o, la, lo, r=25):
        t = o.townG.near(la, lo, r, 1)
        return t[0] if t else None
    def tlink(o, t): return o.a(t[1][1], '/' + t[1][0])

def centroid(pts):
    la = sum(p[0] for p in pts) / len(pts); lo = sum(p[1] for p in pts) / len(pts)
    return la, lo
def spread(pts):
    if len(pts) < 2: return 0
    la, lo = centroid(pts)
    return max(DS.km(la, lo, a, b) for a, b in pts)

# ---------- shared paragraphs, all with links into the graph ----------
def best_air(la, lo, r=300):
    D = DS.D; a = D.airG.near(la, lo, r, 12)
    if not a: return None
    big = [x for x in a if x[1][6]]
    if a[0][1][6] or not big or big[0][0] > a[0][0] * 1.6 + 60: return a[0]
    return big[0]
def p_arrival_wide(O, pts, seed, P=None):
    D = DS.D; c = collections.Counter(); ex = {}
    for a, b in pts[:400]:
        t = O.townG.near(a, b, 40, 1)
        if t: c[t[0][1][0]] += 1; ex[t[0][1][0]] = t[0][1]
    out = []; used = set()
    for k, _ in c.most_common(6):
        t = ex[k]; ap = [x for x in [best_air(t[3], t[4], 250)] if x]
        if not ap or ap[0][1][1] in used: continue
        used.add(ap[0][1][1]); out.append('%s (%s) for %s, %s away' % (ap[0][1][0], ap[0][1][1], O.tlink((0, t)), DS.fk(ap[0][0])))
        if len(out) >= 3: break
    if len(out) < 2 and P:
        out = []; used = set()
        for x in [y for y in P if y[2]][:12]:
            ap = [z for z in [best_air(x[0], x[1])] if z]
            if not ap or ap[0][1][1] in used: continue
            used.add(ap[0][1][1]); out.append('%s (%s) for %s, %s away' % (ap[0][1][0], ap[0][1][1], E(x[2]), DS.fk(ap[0][0])))
            if len(out) >= 3: break
    return ('This is a big area, so the airport depends on where you go: %s.' % join(out)) if len(out) > 1 else ''
def p_arrival(O, la, lo, rad, seed, what):
    D = DS.D; ap = [x for x in D.airG.near(la, lo, max(150, rad + 120), 20) if x[1][6]][:3] or D.airG.near(la, lo, max(150, rad + 120), 2)
    if not ap: return ''
    a0 = ap[0]
    s = alt(seed, 'Most visitors to %s arrive through %s (%s)' % (what, a0[1][0], a0[1][1]), 'The usual gateway to %s is %s (%s)' % (what, a0[1][0], a0[1][1]), 'For %s, the airport most people fly into is %s (%s)' % (what, a0[1][0], a0[1][1]))
    s += ', %s from the centre of it' % DS.fk(a0[0]) if a0[0] > 3 else ', right at its centre'
    if len(ap) > 1: s += '; %s (%s) at %s is the alternative' % (ap[1][1][0], ap[1][1][1], DS.fk(ap[1][0]))
    return s + '.'
def p_towns(O, pts, seed):
    c = collections.Counter(); ex = {}
    for la, lo in pts[:400]:
        t = O.townG.near(la, lo, 30, 1)
        if t: c[t[0][1][0]] += 1; ex[t[0][1][0]] = t[0]
    if not c: return ''
    top = [ex[k] for k, _ in c.most_common(4)]
    return alt(seed, 'Our town guides that serve as bases here are %s.', 'Good bases with a full town guide are %s.', 'To stay, the towns we describe in detail are %s.') % join([O.tlink(t) for t in top])
def p_water(O, pts, seed):
    D = DS.D; cnt = collections.Counter(); seen = set(); best = []
    for la, lo in pts[:60]:
        for r, ys in D.bw(la, lo):
            k = (round(r[0], 3), round(r[1], 3))
            if k in seen or DS.km(la, lo, r[0], r[1]) > 15: continue
            seen.add(k)
            if r[5]: cnt[r[5][0]] += 1
    bits = []
    n = sum(cnt.values())
    if n >= 3: bits.append('%d officially tested bathing waters lie within 15 km of the places here, and %d%% of them were rated excellent last season%s.' % (n, round(100 * cnt['E'] / n), (' – only %d %s poor' % (cnt['P'], 'was' if cnt['P'] == 1 else 'were')) if cnt['P'] else ''))
    nx = []; nseen = set()
    for la, lo in pts[:25]:
        for d, x in D.nx(la, lo, 12):
            if x[4].lower() in nseen: continue
            nseen.add(x[4].lower()); nx.append(x)
    kinds = collections.defaultdict(list)
    for x in nx: kinds[DS.NXT.get(x[1], ('', ''))[1]].append(x[4])
    parts = ['%s such as %s' % (k, join(v[:2])) for k, v in sorted(kinds.items(), key=lambda kv: -len(kv[1])) if k and len(v) >= 1][:3]
    if parts: bits.append(alt(seed, 'Around them the map is full of water: %s.', 'The landscape around adds %s.', 'Nearby nature includes %s.') % join(parts))
    return ' '.join(bits)
def p_activities(O, pts, seed, skip=()):
    D = DS.D; got = {}; byk = collections.defaultdict(list)
    for la, lo in pts[:120]:
        for d, p in D.plG.near(la, lo, 40, 12):
            if p['id'] in got or p.get('u') in skip or p['n'] in skip: continue
            got[p['id']] = p; byk[p['a']].append(p)
    if not byk: return ''
    ks = sorted(byk.items(), key=lambda kv: -len(kv[1]))[:5]
    s = alt(seed, 'On and by the water you can do more than one thing here: ', 'The activities around read like a menu: ', 'Beyond the obvious there is plenty to do: ')
    s += join(['%s (for example %s)' % (low1(k) if len(v) == 1 else '%d × %s' % (len(v), low1(k)), O.place(v[0])) for k, v in ks]) + '.'
    return s
def p_wildlife(O, pts, seed, rkm=150):
    got = {}
    for la, lo in pts[:80]:
        for d, e in O.encG.near(la, lo, rkm, 6):
            got.setdefault(re.split(r'[ :]', e['title'])[0] + '|' + ','.join(e.get('species_ids', [])), e)
    if not got: return ''
    es = list(got.values())[:4]; out = []
    for e in es:
        sp = [O.species[i] for i in e.get('species_ids', []) if i in O.species]
        nm = join([O.a(x['name'], '/wildlife-species-' + x['id']) for x in sp]) or E(e.get('group', 'wildlife'))
        out.append('%s at %s (%s)' % (nm, E(e['title'].split(':')[0]), DS.mlist(e['months'])))
    return alt(seed, 'Wildlife is part of the trip: ', 'Animals set the calendar too: ', 'Keep the binoculars handy: ') + join(out) + '.'
def p_fishwaters(O, pts, seed):
    got = {}
    for la, lo in pts[:60]:
        for d, w in O.watG.near(la, lo, 60, 3): got.setdefault(w[0], w)
    if not got: return ''
    ws = list(got.values())[:4]
    return alt(seed, 'Anglers have their own map here: %s.', 'For fishing, the waters we describe are %s.') % join([O.a(w[1], w[0]) for w in ws])
def p_day(O, pts, cc, seed, me=''):
    """A day here, put together from real names and times: something for the morning, a lunch, an afternoon place, sunset and the evening."""
    D = DS.D
    c = collections.Counter(); ex = {}
    for a, b in pts[:400]:
        t = O.townG.near(a, b, 30, 1)
        if t: c[t[0][1][0]] += 1; ex[t[0][1][0]] = t[0][1]
    base = ex[c.most_common(1)[0][0]] if c else None
    la, lo = (base[3], base[4]) if base else centroid(pts)
    if not cc: cc = D.cc(la, lo)
    near = [p for d, p in D.plG.near(la, lo, 25, 12) if not (me and (p['n'].lower() in me.lower() or me.lower() in p['n'].lower()))]   # 24.9.78: never the page's own place
    if len(near) < 2: return ''
    mo = [p for p in near if re.search(r'(?i)swim|beach|snorkel|dive|kayak|paddl|sup|surf|kite|boat|rafting|lido', p['a'])]
    af = [p for p in near if p not in mo[:1] and re.search(r'(?i)cruise|ferry|thermal|spa|waterfall|aquarium|whale|seal|bird|wildlife|museum|lake|park', p['a'])]
    m1 = (mo or near)[0]; cand = [p for p in af + near if p['n'] != m1['n']]
    if not cand: return ''
    a1 = cand[0]
    tz = D.tzof(la, lo); mon = DS.dt.date.today().month; st = DS.sun_times(la, lo, tz, mon)[1]
    dish = D.food['dish'].get(cc or '') or []
    v = None
    for a, b in pts[:20]:
        vv = D.venG.near(a, b, 4, 1)
        if vv: v = vv[0][1]; break
    lunch = ('lunch on %s%s' % (DS.pick(seed, dish), (' at %s' % O.a(v['t']['name'], D.vpage.get(v['k']))) if v else '')) if dish else (('lunch at %s' % O.a(v['t']['name'], D.vpage.get(v['k']))) if v else 'a long lunch by the water')
    s = (('Based in %s, ' % O.tlink((0, base))) if base else '') + alt(seed, 'start the morning at %s, while the water is calm and the light is soft; ', 'begin early with %s – mornings are calmer and emptier; ', 'spend the first hours at %s; ') % O.place(m1)
    s = s[0].upper() + s[1:]
    s += lunch + '; '
    s += alt(seed, 'in the afternoon go on to %s', 'then give the afternoon to %s', 'after lunch, %s') % O.place(a1)
    indoor = re.search(r'(?i)thermal|spa\b|aquarium|museum|water ?park|indoor|pool|bath', a1['a'] + ' ' + a1['n'])  # 24.9.78: no sunset inside a water park
    if st and indoor: s += alt(seed, ' – it is indoors, so the weather does not matter; step outside to the shore for sunset at about %s.', ', warm whatever the weather, then out to the water for sunset at about %s.', '; come out in time for sunset on the shore at about %s.') % st
    elif st: s += alt(seed, ', and be back by the water for sunset at about %s.', ' – sunset this month is around %s, worth timing.', '; the sun goes down around %s.') % st
    else: s += '.'
    return s
def p_risks(O, pts, seed):
    hz = {}
    for la, lo in pts[:200]:
        for h in DS.hz_for(la, lo): hz.setdefault(h[1], h)
    if not hz: return alt(seed, 'Our seasonal hazard register – storm seasons, tsunami coasts, shark-incident regions, algae blooms, crocodile country – has no entry for these places. That is not a live all-clear: check the national weather service for current warnings, and take the usual care with currents, cold water and sun.', 'No seasonal hazard from our register – storm season, tsunami coast, shark-incident region, algae zone or crocodile country – is listed for these places. It is no live all-clear: current warnings come from the national weather service, and the everyday risks remain – currents, cold water, sun and alcohol.')
    out = []
    for h in list(hz.values())[:3]:
        pk = [m for m in h[4]] if len(h) > 4 else []
        out.append('%s (%s%s)' % (O.a(h[1], '/danger-zones#' + h[0]), DS.mlist(h[3]), ', peak ' + DS.mlist(pk) if pk and len(pk) < len(h[3]) else ''))
    return alt(seed, 'Know the risks before you go: ', 'The sea has its seasons of temper here: ', 'Plan around these: ') + join(out) + '. ' + first_sentence(list(hz.values())[0][5])
def p_eat(O, cc, pts, seed):
    D = DS.D; bits = []
    dish = D.food['dish'].get(cc or '') or []; drink = D.food['drink'].get(cc or '') or []
    if dish: bits.append(alt(seed, 'At the table by the water the classic is %s', 'The dish to order by the water is %s', 'Waterside menus in this country revolve around %s') % DS.pick(seed, dish) + (', with %s to drink' % (drink if isinstance(drink, str) else DS.pick(seed, drink, 1)) if drink else '') + '.')
    v = []; seen = set()
    for la, lo in pts[:40]:
        for d, x in D.venG.near(la, lo, 3, 2):
            if x['k'] in seen: continue
            seen.add(x['k']); v.append(x)
    if v:
        names = []
        for x in v[:3]:
            u = D.vpage.get(x['k'])
            names.append(O.a(x['t']['name'], u) if u else E(x['t']['name']))
        bits.append('Fish restaurants and waterfront bars we list close by include %s.' % join(names))
    pl = D.price.get(cc or '')
    if pl: bits.append('Prices run at about %d%% of the US level (World Bank, %s).' % (pl[0], pl[1]))
    return ' '.join(bits)
def p_seasons(O, pts, la, lo, seed, months=None):
    D = DS.D; bits = []
    ms = months or []
    if not ms:
        c = collections.Counter()
        for a, b in pts[:120]:
            for d, p in D.plG.near(a, b, 30, 6):
                for i in range(12):
                    if (p.get('m') or 0) >> i & 1: c[i + 1] += 1
        if c:
            top = max(c.values()); ms = [m for m in range(1, 13) if c[m] >= top * .75]
    if ms and len(ms) < 12: bits.append(alt(seed, 'Most of what is described here is at its best in %s.', 'The strongest months are %s.', 'Come in %s for the best of it.') % DS.mlist(ms))
    tz = D.tzof(la, lo); su, sw = DS.sun_times(la, lo, tz, 6), DS.sun_times(la, lo, tz, 12)
    if su[1] and sw[1]: bits.append('The sun sets around %s at midsummer and %s at midwinter, local time.' % ((su if la >= 0 else sw)[1], (sw if la >= 0 else su)[1]))
    ev = []
    for a, b in pts[:40]:
        for d, e in D.evG.near(a, b, 80, 2):
            if e.get('from') and e['n'] not in [x['n'] for x in ev]: ev.append(e)
    if ev: bits.append('On the water calendar: %s.' % join(['%s (%s)' % (E(e['n']), DS.dt.date.fromisoformat(e['from']).strftime('%-d %B')) for e in ev[:3]]))
    mw = DS.milky_way_months(la)
    try:
        import skyglow; _lv = skyglow.level(la, lo)[0]
    except Exception: _lv = 'dark'
    if mw and abs(la) < 60 and _lv != 'bright': bits.append('On clear, dark nights the Milky Way core shows from %s%s.' % (DS.mlist(mw), ', best from a shore away from the lights' if _lv == 'some' else ''))
    return ' '.join(bits)
def p_beyond(O, pts, seed, skip=()):
    D = DS.D; la, lo = centroid(pts); out = []
    for d, p in D.plG.near(la, lo, 250, 60):
        if p.get('u') in skip or not p.get('u', '').startswith('/hl/') and not p.get('u', '').startswith('/pick'): continue
        if d < 2: continue
        out.append((d, p))
        if len(out) >= 3: break
    if not out: return ''
    return ' '.join('%s – %s, %s away: %s' % (O.place(p), E(low1(p['a'])), DS.fk(d), E(first_sentence(D.full.get(p['id']) or p.get('w') or ''))) for d, p in out)

TABSEC = {'wildlife-calendar.html': 'Calendar', 'diving.html': 'When & what'}
CUR = ['']
def section(title, paras, src=''):
    body = ''.join('<p><b class="dsrLead">%s.</b> %s</p>' % (E(h), t) for h, t in paras if t)
    return ('<section class="dsr dsrSt" data-dm-section="' + TABSEC.get(CUR[0], 'Overview') + '"><h2>%sThe story of %s</h2><div class="dsrB dsr-story">%s</div>'
            '<p class="dsrSrc">A portrait built from our catalogue and open data – airports from OurAirports, places from OpenStreetMap contributors (ODbL), nature from Wikidata (CC0), bathing-water classes from the EEA, prices from the World Bank, hazard seasons from the official sources on the danger-zones page. Every underlined name opens its own page.%s</p></section><!--/dsrst-->') % (DS.ic('book'), E(title), body, src)

def pts_of(s, page):
    """All coordinates the page is about: its map file, its cards, or its own position."""
    pts = []
    m = re.search(r'class="dmTabMap" data-src="([^"]+)"', s)
    if m:
        try:
            j = json.load(open(os.path.join(R, m.group(1).lstrip('/').split('?')[0]), encoding='utf8'))
            for p in j.get('pts', []):
                if isinstance(p, list) and len(p) > 2 and isinstance(p[1], (int, float)): pts.append((p[1], p[2], p[0], p[3] if len(p) > 3 else ''))
        except Exception: pass
    if not pts:
        for a, b in re.findall(r'data-la="(-?[\d.]+)"[^>]*data-lo="(-?[\d.]+)"', s)[:300]:
            pts.append((float(a), float(b), '', ''))
    if not pts:
        m = re.search(r'data-cc="([a-z]{2})"', s)
        if m: pts = [(p['la'], p['lo'], p['n'], p.get('u', '')) for p in DS.D.places if (p.get('cc') or '').lower() == m.group(1)][:200]
    if not pts:
        ids = set(re.findall(r'href="/(?:p/)?pick-([a-z0-9-]+)"', s)) | set(re.findall(r'href="/hl/([a-z0-9-]+)"', s))
        for p in DS.D.places:
            if p['id'] in ids or p['id'].replace('x-', '') in ids or (p.get('u') or '').split('/')[-1] in ids: pts.append((p['la'], p['lo'], p['n'], p.get('u', '')))
    return pts
def cc_of(s):
    c = collections.Counter(re.findall(r'/flags/([a-z]{2})\.png', s))
    m = re.search(r'data-cc="([a-z]{2})"', s)
    if m: return m.group(1).upper()
    return c.most_common(1)[0][0].upper() if c else None

def collection_story(O, f, s, title):
    P = pts_of(s, f)
    if not P: return None
    pts = [(a, b) for a, b, *_ in P]
    la, lo = centroid(pts); rad = spread(pts); cc = cc_of(s); seed = f
    lede = TX((re.search(r'<p class="(?:lede|wIntro)">(.*?)</p>', s, re.S) or [None, ''])[1]) if re.search(r'<p class="(?:lede|wIntro)">(.*?)</p>', s, re.S) else TX((re.search(r'<meta name="description" content="([^"]*)"', s) or [None, ''])[1])
    named = [x for x in P if x[2]][:6]
    paras = []
    if rad > 3000:
        t = topic_story(O, f, s, title, P)
        if t: return t
    intro = first_sentence(lede, 400) if lede else ''
    far = ''
    if len(pts) > 1 and rad > 30:
        n_ = max(P, key=lambda x: x[0]); s_ = min(P, key=lambda x: x[0])
        if n_[2] and s_[2] and n_[2] != s_[2]: far = ' They reach from %s in the north to %s in the south, about %s apart.' % (E(n_[2]), E(s_[2]), DS.fk(DS.km(n_[0], n_[1], s_[0], s_[1])))
    paras.append(('The setting', E(intro) + far + (' ' + p_towns(O, pts, seed) if p_towns(O, pts, seed) else '')))
    paras.append(('Getting there', (p_arrival_wide(O, pts, seed, P) if rad > 250 else '') or E(p_arrival(O, la, lo, rad, seed, 'these places'))))
    paras.append(('A day here', p_day(O, pts, cc, seed)))
    hi = []
    for x in named[:3]:
        u = x[3] if x[3] and x[3][:1] in '/#' else ''
        a = re.search(r'id="%s"[^>]*>.*?<p[^>]*>(.*?)</p>' % re.escape(u.split('#')[-1]), s, re.S) if u and '#' in u else None
        t = first_sentence(TX(a.group(1))) if a else ''
        if t and t.lower().startswith(x[2].lower()[:12]): t = ''
        if not t:
            hp = next((p for p in DS.D.places if p['n'] == x[2]), None)
            t = first_sentence(DS.D.full.get(hp['id']) or hp.get('w') or '') if hp else ''
        hi.append('%s%s' % (O.a(x[2], u or None), (' – ' + E(low1(t.rstrip('.')))) if t and len(t) > 30 else ''))
    if hi: paras.append(('The highlights', alt(seed, 'Start with ', 'The first names to know are ', 'If you only see three, make it ') + '; '.join(hi) + '.'))
    paras.append(('The water', p_water(O, pts, seed)))
    paras.append(('Activities', p_activities(O, pts, seed)))
    paras.append(('Wildlife', p_wildlife(O, pts, seed)))
    if not re.search(r'fish', f): paras.append(('Fishing', p_fishwaters(O, pts, seed)))
    paras.append(('Eating and evenings', p_eat(O, cc, pts, seed)))
    paras.append(('Seasons', p_seasons(O, pts, la, lo, seed)))
    paras.append(('Risks', p_risks(O, pts, seed)))
    paras.append(('Beyond', p_beyond(O, pts, seed, {x[3] for x in P})))
    return section(title, paras)

def species_story(O, f, s, title):
    seed = f; paras = []
    sid = os.path.basename(f)[:-5].replace('wildlife-species-', '')
    if f.startswith('wildlife-species-') and sid in O.species:
        sp = O.species[sid]
        es = [e for e in O.enc if sid in e.get('species_ids', [])]
        paras.append(('Portrait', E(' '.join(x for x in [sp.get('ecology'), sp.get('field_cue')] if x))))
        if es:
            pl = []
            for e in es[:6]:
                t = O.town_near(e['lat'], e['lon'], 40)
                pl.append('%s in %s (%s%s)' % (E(e['title'].split(':')[0]), E(e.get('country', '')), DS.mlist(e['months']), (', base: ' + O.tlink(t)) if t else ''))
            paras.append(('Where and when', 'We know %d places with a published season for it: %s.' % (len(es), join(pl))))
            pts = [(e['lat'], e['lon']) for e in es]
            paras.append(('On the same trip', p_activities(O, pts, seed)))
            paras.append(('Risks', p_risks(O, pts, seed)))
            mo = DS.dt.date.today().month
            now = [e for e in es if mo in e['months']]
            if now: paras.append(('Best bet this month', 'In %s you have the best chance at %s.' % (MN[mo - 1], join([E(e['title'].split(':')[0]) + ' in ' + E(e.get('country', '')) for e in now[:3]]))))
            else:
                nxt = min(es, key=lambda e: min(((m - mo) % 12) for m in e['months']))
                paras.append(('Best bet this month', 'Not in %s – the next window opens at %s (%s).' % (MN[mo - 1], E(nxt['title'].split(':')[0]), DS.mlist(nxt['months']))))
            e0 = max(es, key=lambda e: len(e['months']))
            paras.append(('Getting there', E(p_arrival(O, e0['lat'], e0['lon'], 0, seed, e0['title'].split(':')[0]))))
            nb = {}
            for e in es:
                for d, x in O.encG.near(e['lat'], e['lon'], 80, 8):
                    for i in x.get('species_ids', []):
                        if i != sid and i in O.species: nb[i] = O.species[i]
            if nb: paras.append(('Neighbours', 'At the same places you can also meet %s.' % join([O.a(x['name'], '/wildlife-species-' + x['id']) for x in list(nb.values())[:5]])))
        if sp.get('conservation_note'): paras.append(('Status', E(sp['conservation_note'])))
        if sp.get('watching'): paras.append(('Watching well', E(sp['watching'])))
        other = [x for k, x in O.species.items() if x.get('group') == sp.get('group') and k != sid][:4]
        if other: paras.append(('Relatives', 'In the same group: %s.' % join([O.a(x['name'], '/wildlife-species-' + x['id']) for x in other])))
        return section(title, paras)
    # fish species
    intro = TX((re.search(r'<p class="wIntro">(.*?)</p>', s, re.S) or [None, ''])[1])
    if intro: paras.append(('Portrait', E(intro)))
    secs = re.findall(r'<h2[^>]*>(?:\s*<svg.*?</svg>)?(.*?)</h2>(.*?)(?=<h2|</article>)', s, re.S)
    secs = [('', h, b) for h, b in secs]
    for sidh, h, body in secs:
        ps = [TX(x) for x in re.findall(r'<p[^>]*>(.*?)</p>', body, re.S) if len(TX(x)) > 60][:2]
        li = [TX(x) for x in re.findall(r'<li[^>]*>(.*?)</li>', body, re.S) if 3 < len(TX(x)) < 90][:5]
        dd = ['%s %s' % (TX(a).rstrip(':'), TX(b)) for a, b in re.findall(r'<(?:dt|b)[^>]*>([^<]{3,30}:?)</(?:dt|b)>\s*(?:<dd[^>]*>)?([^<]{8,140})', body)][:3]
        if re.search(r'(?i)recognis', TX(h)) and li: ps = ['How to tell it: %s.' % '; '.join(li)]
        elif re.search(r'(?i)method|bait', TX(h)) and dd: ps = ['How it is caught – %s.' % '; '.join(low1(x) for x in dd)]
        elif re.search(r'(?i)handling|release', TX(h)) and li and not ps: ps = ['; '.join(li) + '.']
        if not ps: continue
        hh = TX(h)
        ps = [' '.join(x for x in re.split(r'(?<=[.!?])\s+', p) if 'DipMapper' not in x and not re.match(r'(?i)(figures|typical months|source)', x)) for p in ps]
        ps = [p for p in ps if p]
        if ps and re.search(r'(?i)recognis|when|method|bait|closed|rules|habitat|life|weather|handling', hh) and not re.search(r'(?i)question|fact', hh): paras.append((hh, E(' '.join(first_sentence(p, 320) for p in ps))))
        if len(paras) > 7: break
    wat = re.findall(r'href="(/waters/[a-z0-9-]+)"[^>]*>([^<]+)</a>', s)
    if wat:
        seenw = []; [seenw.append(x) for x in wat if x not in seenw]
        paras.append(('Where to catch it', 'Waters we describe where it bites: %s.' % join([O.a(TX(n), u) for u, n in seenw[:6]])))
        pts = [(w[2], w[3]) for w in O.waters if w[0] in {u for u, n in seenw[:20]}]
        if pts:
            paras.append(('Around those waters', p_activities(O, pts, seed)))
            paras.append(('Risks', p_risks(O, pts, seed)))
    sim = []
    for u, n_ in re.findall(r'href="(/fish/[a-z0-9-]+)"[^>]*>([^<]{3,50})</a>', s):
        if u != '/' + f[:-5] and (u, n_) not in sim and u != '/fish/': sim.append((u, n_))
    if sim: paras.append(('Relatives', 'Fish you may meet in the same places: %s.' % join([O.a(TX(n_), u) for u, n_ in sim[:5]])))
    cps = []
    for u in re.findall(r'href="(/fishing-[a-z-]+)"', s):
        if u not in cps: cps.append(u)
    if cps: paras.append(('Country rules', 'Licences, closed seasons and size limits are set country by country: %s.' % join([O.a(u.split('fishing-')[1].replace('-', ' ').title(), u) for u in cps[:6]])))
    return section(title, paras) if len(paras) >= 2 else None

def point_story(O, f, s, title, la, lo, name):
    pts = [(la, lo)]; seed = f; cc = cc_of(s)
    lede = TX((re.search(r'<p class="wIntro">(.*?)</p>', s, re.S) or re.search(r'<p class="lede">(.*?)</p>', s, re.S) or [None, ''])[1])
    t = O.town_near(la, lo, 40)
    paras = [('The setting', E(lede) + ((' The nearest town with our guide is %s, %s away.' % (O.tlink(t), DS.fk(t[0]))) if t else ''))]
    fl = []
    for u, nmx in re.findall(r'href="(/fish/[a-z0-9-]+)"[^>]*>([^<]{3,60})</a>', s):
        if (u, nmx) not in fl: fl.append((u, nmx))
    if fl: paras.append(('Fish here', alt(seed, 'The fish that bring anglers here: %s – each with its own guide to recognising it, the right bait and the closed season.', 'What bites here: %s. Every species has a page on how to tell it apart and when it is protected.') % join([O.a(TX(n_), u) for u, n_ in fl[:6]])))
    rl = [TX(x) for x in re.findall(r'<p[^>]*>(.*?)</p>', (re.search(r'id="(?:h-)?rules".*?(?=<h2|$)', s, re.S) or [''])[0][:6000], re.S) if len(TX(x)) > 50][:2]
    if rl: paras.append(('Rules', E(' '.join(first_sentence(x, 300) for x in rl))))
    paras.append(('Getting there', E(p_arrival(O, la, lo, 0, seed, name))))
    paras.append(('A day here', p_day(O, pts, cc, seed, name)))
    paras.append(('The water', p_water(O, pts, seed)))
    paras.append(('Activities', p_activities(O, pts, seed)))
    paras.append(('Wildlife', p_wildlife(O, pts, seed)))
    paras.append(('Eating and evenings', p_eat(O, cc, pts, seed)))
    paras.append(('Seasons', p_seasons(O, pts, la, lo, seed)))
    paras.append(('Risks', p_risks(O, pts, seed)))
    paras.append(('Beyond', p_beyond(O, pts, seed)))
    return section(title, paras)

def topic_story(O, f, s, title, P=None):
    """Know-how, activity and risk pages: the topic told through the places, seasons and risks it touches."""
    seed = f; body = re.sub(r'<(script|style|svg|nav|header|footer)[^>]*>.*?</\1>', ' ', s, flags=re.S)
    lede = TX((re.search(r'<p class="(?:lede|lead|wIntro)">(.*?)</p>', body, re.S) or [None, ''])[1]) or TX((re.search(r'<meta name="description" content="([^"]*)"', s) or [None, ''])[1])
    words = [w for w in re.findall(r'[a-z]{4,}', (os.path.basename(f)[:-5] + ' ' + title).lower()) if w not in ('best', 'guide', 'with', 'what', 'where', 'when', 'water', 'your', 'from', 'more', 'world', 'experiences', 'discoveries', 'places', 'this', 'that', 'month', 'months')]
    stem = lambda w: w[:5]
    SYN = {'rip': 'beach surf', 'curre': 'beach surf', 'jelly': 'beach snorkel', 'sting': 'beach snorkel', 'algae': 'lake swim', 'green': 'lake swim', 'cold': 'sauna winter lake', 'thund': 'sail lake boat', 'storm': 'sail beach', 'lake': 'lake', 'safet': 'beach lake swim', 'clean': 'lake paddl', 'drain': 'lake paddl', 'tide': 'tidal beach', 'tidal': 'tidal pool', 'sand': 'beach', 'beach': 'beach', 'snork': 'snorkel', 'scuba': 'dive', 'water': '', 'sauna': 'sauna', 'fount': 'fountain', 'salmo': 'salmon', 'marin': 'seal rescue', 'rescu': 'rescue'}
    ws = {stem(w) for w in words}
    for w in list(ws):
        if w in SYN: ws |= {stem(x) for x in SYN[w].split()}
    rel = [p for p in DS.D.places if ws and any(stem(x) in ws for x in re.findall(r'[a-z]{4,}', (p['a'] + ' ' + p['n']).lower()))]
    if P:
        ids = {x[3] for x in P if x[3]}; nm = {x[2] for x in P}
        rel = [p for p in DS.D.places if p.get('u') in ids or p['n'] in nm] or rel
    rel.sort(key=lambda p: -(p.get('s') or 0))
    if not lede:
        mm = re.search(r'<main.*', body, re.S)
        lede = next((TX(x) for x in re.findall(r'<p[^>]*>(.*?)</p>', mm.group(0) if mm else body, re.S) if len(TX(x)) > 80), '')
    paras = [('What it is about', E(lede))]
    links = []
    mainx = re.sub(r'<(nav|footer|header)[^>]*>.*?</\1>|<div class="dmPlSw".*?</div>|<section class="dsr[ "].*?</section>', ' ', s[max(0, s.find('<main')):], flags=re.S)
    for u, t in re.findall(r'<a[^>]+href="(/[a-z0-9/-]+)"[^>]*>(.*?)</a>', mainx, re.S):
        t = TX(re.sub(r'<small.*?</small>|<svg.*?</svg>', ' ', t, flags=re.S))
        if not 6 <= len(t) <= 70: continue
        if u not in [x[0] for x in links] and not re.match(r'/(spots|saved|trips|terms|privacy|about)', u): links.append((u, TX(t)))
    if len(links) >= 4: paras.append(('Inside', alt(seed, 'From here the guide branches out into ', 'The threads to follow from here: ', 'It opens the door to ') + join([O.a(t, u) for u, t in links[:8]]) + '.'))
    hs = [TX(h) for h in re.findall(r'<h2[^>]*>(.*?)</h2>', body, re.S)][:8]
    hs = [h for h in hs if h and not re.search(r'(?i)on the map|sources|faq|questions|related|more|was this right|story of|how we choose', h)]
    if hs: paras.append(('On this page', 'The page walks through %s.' % join([E(h) for h in hs[:6]])))
    if rel:
        top = rel[:4]
        paras.append(('Where it happens', alt(seed, 'The places where this is at its best include ', 'You find it at its best at ', 'Our strongest examples are ') + '; '.join('%s in %s – %s' % (O.place(p), E(p.get('sub') or O.ccname.get(p.get('cc'), '') or p.get('cc') or ''), E(first_sentence(DS.D.full.get(p['id']) or p.get('w') or '', 200).rstrip('.'))) for p in top) + '.'))
        cc = collections.Counter(p['cc'] for p in rel if p.get('cc'))
        if len(cc) > 2: paras.append(('Around the world', 'Our catalogue holds %d of them, spread over %d countries; most are in %s.' % (len(rel), len(cc), join([E(O.ccname.get(k, k)) for k, _ in cc.most_common(3)]))))
        c = collections.Counter()
        for p in rel:
            for i in range(12):
                if (p.get('m') or 0) >> i & 1: c[i + 1] += 1
        if c:
            mx = max(c.values()); ms = [m for m in range(1, 13) if c[m] >= mx * .8]
            nh = [m for m in ms if m in (4, 5, 6, 7, 8, 9)]
            if len(ms) < 12: paras.append(('Seasons', 'Across all of them the peak months are %s%s.' % (DS.mlist(ms), '' if len(nh) == len(ms) else ' – in the southern hemisphere and the tropics the calendar turns around')))
        pts = [(p['la'], p['lo']) for p in top]
        paras.append(('Wildlife', p_wildlife(O, pts, seed, 120)))
        paras.append(('Risks', p_risks(O, pts, seed)))
    if not rel:
        hz = [h for h in DS.D.haz if any(w[:5] in (h[1] + ' ' + h[0]).lower() for w in words)] or (DS.D.haz if re.search(r'(?i)risk|danger|safety|warn', title + f) else [])
        if hz: paras.append(('Risks by season', 'Our register follows %d hazard seasons worldwide, for example %s.' % (len(hz), join(['%s (%s)' % (O.a(h[1], '/danger-zones#' + h[0]), DS.mlist(h[3])) for h in hz[:4]]))))
    return section(title, paras) if len([p for p in paras if p[1]]) >= 2 else None

def insert(s, sec):
    s = re.sub(r'<section class="dsr dsrSt".*?</section><!--/dsrst-->', '', s, flags=re.S)
    for pat in (r'<section class="dmTabMap".*?</section>', r'<section class="dmLead".*?</section>', r'<p class="(?:lede|wIntro)">.*?</p>', r'<section class="dmExplain">.*?</section>', r'<section class="rkS?".*?</section>'):
        m = re.search(pat, s, re.S)
        if m: return s[:m.end()] + sec + s[m.end():]
    m = re.search(r'<main[^>]*>', s)
    if not m: return None
    h = re.search(r'</h1>.*?</(?:p|div)>', s[m.end():], re.S)
    at = m.end() + (h.end() if h and h.start() < 6000 else 0)
    return s[:at] + sec + s[at:]

def run():
    if DS.D is None: DS.D = DS.Data()
    O = Onto(); n = collections.Counter()
    files = sorted(glob.glob(os.path.join(R, '*.html')) + glob.glob(os.path.join(R, '*', '*.html')) + glob.glob(os.path.join(R, 'curated', '*', '*.html')))
    for f in files:
        rel = os.path.relpath(f, R).replace(os.sep, '/')
        if rel.startswith(('_tools/', 'hl/', 'pick/', 'spot/', 'p/')) or re.match(r'(pick|town)-', rel) or SKIP.match(os.path.basename(rel)) or rel in SKIPREL: continue
        s0 = open(f, encoding='utf8').read()
        if 'noindex' in s0[:3000] or ('dsr-story' in s0 and 'dsrSt' not in s0): continue
        s = re.sub(r'<section class="dsr dsrSt".*?</section><!--/dsrst-->', '', s0, flags=re.S)   # never feed a story back into itself
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
        if not h1: continue
        title = re.split(r' [–:|] ', TX(h1.group(1)))[0][:80]; CUR[0] = rel
        sec = None
        # 24.9.47: a story only where it is bound to one real entity (a fishing water, a species). Collection, list and
        # topic pages had stories built from whatever map or links the page carried – the counts did not match the
        # page's own records (e.g. "7 of them in 4 countries" on a page of 185 towns). Those stories are removed until
        # each page type has an introduction written for its subject.
        if not (rel.startswith('waters/') or rel.startswith('fish/') or rel.startswith('wildlife-species-')) or rel.endswith('index.html'):
            if s != s0: open(f, 'w', encoding='utf8').write(s); n['removed'] += 1
            continue
        try:
            if (rel.startswith('fish/') and not rel.endswith('index.html')) or rel.startswith('wildlife-species-'): sec = species_story(O, rel, s, title); k = 'species'
            elif rel.startswith('waters/') and not rel.endswith('index.html'):
                m = re.search(r'data-name="([^"]+)" data-la="([-\d.]+)" data-lo="([-\d.]+)"', s)
                sec = point_story(O, rel, s, title, float(m.group(2)), float(m.group(3)), html.unescape(m.group(1))) if m else None; k = 'waters'
            else:
                sec = collection_story(O, rel, s, title); k = rel.split('/')[0] + '/' if '/' in rel else 'lists'
                if not sec: sec = topic_story(O, rel, s, title); k = 'topics'
        except Exception as e:
            print('story:', rel, str(e)[:100]); continue
        if not sec: continue
        t = insert(s, sec)
        if t:
            n[k] += 1
            if t != s0: open(f, 'w', encoding='utf8').write(t)
    print('stories: %d pages (%s)' % (sum(n.values()), ', '.join('%s %d' % kv for kv in n.most_common())))
    return sum(n.values())
if __name__ == '__main__': run()
