"""DipMapper knowledge graph (24.9.35) – the ontology with its instances.
water-ontology.json defines the classes and relations; this job fills them with real instances from DipMapper's own data
and links them: places, activities, towns, countries, regions, wildlife spots, protected wetlands, official bathing waters,
curated experiences, spot guides and species. Output:
  water/kg/index.json   – class and relation counts, multi-activity destinations, coverage per country (used by the ontology page)
  water/kg/towns.json   – per town guide: activities within 25 km with counts and nearest examples, wildlife, wetlands, water quality
and a "What you can do around here" block on every town guide, rebuilt nightly. Facts only, nothing invented.
Usage: python3 _tools/knowledge_graph.py [root]"""
import json, os, re, sys, glob, math, html, time, collections
R = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and __name__ == '__main__' else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = lambda s: html.escape(str(s), quote=True)
TODAY = time.strftime('%Y-%m-%d')
MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
ACT = {  # activity class -> (label, icon, colour) ; place kinds map onto activities
    'diving': ('Diving and snorkelling', 'coral', '#be185d'), 'boating': ('Boat hire', 'ship', '#1e40af'), 'sailing': ('Sailing', 'boat', '#1d4ed8'),
    'paddling': ('Canoe, kayak, SUP and rowing', 'kayak', '#0f766e'), 'surfing': ('Surfing', 'surf', '#0369a1'), 'wind': ('Kite, windsurf and wing', 'wind', '#c2410c'),
    'wake': ('Wakeboard and water-ski', 'wave', '#7c3aed'), 'swimming': ('Swimming', 'swim', '#0b6e7f'), 'gear': ('Gear and shops', 'bag', '#b45309'), 'harbour': ('Marinas', 'ship', '#334155'),
    'pools': ('Pools and water parks', 'swim', '#0891b2'), 'thermal': ('Thermal baths and hot springs', 'spa', '#b45309'), 'ice': ('Ice skating', 'snow', '#0e7490'), 'boats': ('Ferries and boat ramps', 'ship', '#475569'), 'eat': ('Fish restaurants and waterfront bars', 'bowl', '#0e7490')}
KIND2ACT = {'dive-centre': 'diving', 'dive-site': 'diving', 'boat-rental': 'boating', 'sailing': 'sailing', 'paddle-row': 'paddling', 'surf': 'surfing',
            'kite-wind': 'wind', 'wake': 'wake', 'swim': 'swimming', 'shop': 'gear', 'marina': 'harbour', 'pool': 'pools', 'waterpark': 'pools', 'thermal': 'thermal', 'ice': 'ice', 'ferry': 'boats', 'slipway': 'boats', 'fish-food': 'eat', 'water-bar': 'eat'}
QUAL = {'E': 'excellent', 'G': 'good', 'S': 'sufficient', 'P': 'poor'}
def km(a, b, c, d):
    p = math.pi / 180; x = math.sin((c - a) * p / 2); y = math.sin((d - b) * p / 2)
    return 12742 * math.asin(math.sqrt(x * x + math.cos(a * p) * math.cos(c * p) * y * y))
class Grid:
    def __init__(self, pts, la, lo, cell=0.5):
        self.c, self.la, self.lo, self.g = cell, la, lo, collections.defaultdict(list)
        for p in pts:
            try: self.g[(int(p[la] // cell), int(p[lo] // cell))].append(p)
            except Exception: pass
    def near(self, a, b, maxkm):
        r = int(maxkm / 111 / self.c / max(0.2, math.cos(math.radians(a)))) + 1; out = []
        for i in range(-r, r + 1):
            for j in range(-r, r + 1):
                for p in self.g.get((int(a // self.c) + i, int(b // self.c) + j), []):
                    d = km(a, b, p[self.la], p[self.lo])
                    if d <= maxkm: out.append((d, p))
        return sorted(out, key=lambda z: z[0])
def J(p, d=None):
    try: return json.load(open(os.path.join(R, p), encoding='utf8'))
    except Exception: return d
def run():
    cur = (__import__('curjson').load(os.path.join(R, 'water', 'cur', 'curated.json')) or {'p': []})['p']
    NI = J('near-index.json', {}); towns = NI.get('towns', []); wild = NI.get('wild', [])
    ram = (J('water/ramsar.json') or {'p': []})['p']; picks = J('picks.json', []) or []
    wet = (J('water/xs/wet.json') or {'p': []})['p']
    guides = []
    for k in ('sail', 'kite', 'wind', 'surf'):
        g = J('water/xs/guide-%s.json' % k)
        if g: guides += [[r[0], r[1], r[2], r[3], k] for r in g['p']]
    fish = glob.glob(os.path.join(R, 'fish', '*.html'))
    eea_n = 0; eea = {}
    for f in glob.glob(os.path.join(R, 'water', 'cc', '*.json')):
        try: b = [p for p in json.load(open(f))['p'] if p[2] == 'b']
        except Exception: continue
        eea[os.path.basename(f)[:-5]] = b; eea_n += len(b)
    eg = Grid([p for L in eea.values() for p in L], 0, 1, 0.25)
    cg = Grid(cur, 3, 4, 0.25); wg = Grid(wild, 2, 3, 1.0); rg = Grid(ram, 2, 3, 1.0); pg = Grid([p for p in picks if isinstance(p.get('la'), (int, float))], 'la', 'lo', 1.0)
    # relation counts across the graph
    rel = collections.Counter(); cls = collections.Counter()
    cls['Place (curated, OpenStreetMap)'] = len(cur); cls['Water feature (atlas, Wikidata)'] = len(wet); cls['Town / destination'] = len(towns)
    cls['Wildlife spot'] = len(wild); cls['Protected wetland (Ramsar)'] = len(ram); cls['Official bathing water (EEA)'] = eea_n
    cls['Curated experience'] = len(picks); cls['Spot guide (sail, kite, wind, surf)'] = len(guides); cls['Species'] = len(fish)
    HL = [x for x in (J('home-index.json', {}) or {}).get('p', []) if str(x.get('id', '')).startswith('x-') and isinstance(x.get('la'), (int, float))]
    EV = [e for e in (J('water/events.json', {}) or {}).get('e', []) if isinstance(e.get('la'), (int, float))]
    hg = Grid(HL, 'la', 'lo', 1.0); evg = Grid(EV, 'la', 'lo', 1.0)
    cls['Highlight (hand-picked)'] = len(HL); cls['Water event'] = len(EV)
    rel['highlight – located in – country'] += len(HL); rel['highlight – offers activity – activity'] += len(HL)
    rel['event – takes place in – country'] += len(EV); rel['event – about – activity'] += len(EV)
    cls['Country'] = len({p[5] for p in cur} | {t[2].lower() for t in towns}); cls['Activity'] = len(ACT)
    for p in cur:
        rel['place – offers activity – activity'] += 1; rel['place – located in – country'] += 1
        if p[7]: rel['place – located in – region'] += 1
        rel['place – has facility – facility'] += len(p[11])
    town_out = {}; dest = []
    for t in towns:
        la, lo = t[3], t[4]; near = cg.near(la, lo, 25)
        by = collections.defaultdict(list)
        for d, p in near: by[KIND2ACT.get(p[1], 'swimming')].append((d, p))
        acts = {a: {'n': len(v), 'ex': [[p[2], p[8], round(d, 1)] for d, p in v[:3]]} for a, v in by.items()}
        rel['town – has nearby place – place'] += len(near); rel['town – offers activity – activity'] += len(acts)
        w = [[x[0], round(d), x[4] or [], x[6] or ''] for d, x in wg.near(la, lo, 60)[:3]]
        r = [[x[1], round(d)] for d, x in rg.near(la, lo, 40)[:2]]
        b = [x for d, x in eg.near(la, lo, 15)]
        q = collections.Counter(x[4] for x in b if x[4] in QUAL)
        ex = [[x['n'], x.get('a', ''), round(d)] for d, x in pg.near(la, lo, 60)[:3]]
        rel['town – near wildlife spot – wildlife spot'] += len(w); rel['town – near protected wetland – wetland'] += len(r); rel['town – near curated experience – experience'] += len(ex)
        hl = [[x['n'], x.get('a', ''), round(d)] for d, x in hg.near(la, lo, 80)[:2]]
        ev = [[x['n'], x.get('from', ''), x.get('to', ''), x.get('usual', ''), round(d)] for d, x in evg.near(la, lo, 60)[:2]]
        rel['town – near highlight – highlight'] += len(hl); rel['town – hosts or is near – event'] += len(ev)
        town_out[t[0]] = {'name': t[1], 'cc': t[2], 'la': la, 'lo': lo, 'acts': acts, 'wild': w, 'ramsar': r, 'bw': dict(q), 'exp': ex, 'hl': hl, 'ev': ev}
        if len(acts) >= 4: dest.append([t[0], t[1], t[2], len(acts), len(near)])
    for p in picks: rel['experience – offers activity – activity'] += 1
    dest.sort(key=lambda z: (-z[3], -z[4]))
    os.makedirs(os.path.join(R, 'water', 'kg'), exist_ok=True)
    cc = collections.Counter(p[5] for p in cur)
    idx = {'built': TODAY, 'classes': dict(cls), 'relations': dict(rel), 'instances': sum(cls.values()), 'links': sum(rel.values()),
           'multi_activity_destinations': dest[:30], 'places_by_country': dict(cc.most_common()), 'activities': {k: v[0] for k, v in ACT.items()}}
    json.dump(idx, open(os.path.join(R, 'water', 'kg', 'index.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    json.dump(town_out, open(os.path.join(R, 'water', 'kg', 'towns.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    # town guides: "What you can do around here"
    ch = 0
    for slug, o in town_out.items():
        f = os.path.join(R, slug + '.html')
        if not os.path.exists(f): continue
        h = open(f, encoding='utf8').read(); h0 = h
        h = re.sub(r'<section class="kgT".*?</section><!--/kgT-->', '', h, flags=re.S)
        tiles = ''.join('<a href="%s" style="--c:%s"><i><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg></i><span><b>%s</b><small>%d within 25 km · nearest: %s, %s km</small></span></a>' % (
            E(v['ex'][0][1]), ACT[a][2], ACT[a][1], E(ACT[a][0]), v['n'], E(v['ex'][0][0]), v['ex'][0][2]) for a, v in sorted(o['acts'].items(), key=lambda z: -z[1]['n']))
        extra = []
        if o['bw']:
            tot = sum(o['bw'].values()); extra.append('%d official bathing waters within 15 km – %s.' % (tot, ', '.join('%d %s' % (n, QUAL[k]) for k, n in sorted(o['bw'].items(), key=lambda z: 'EGSP'.index(z[0])))))
        for w in o['wild'][:2]:
            extra.append('Wildlife: %s, %d km away%s.' % (w[0], w[1], (', best in ' + ', '.join(MN[m - 1] for m in w[2][:3])) if w[2] else ''))
        for r in o['ramsar'][:1]: extra.append('Protected wetland: %s, %d km away (Ramsar).' % (r[0], r[1]))
        for x in o['exp'][:2]: extra.append('Experience nearby: %s%s, %d km.' % (x[0], (' (' + x[1] + ')') if x[1] else '', x[2]))
        if not tiles and not extra:
            if h != h0: open(f, 'w', encoding='utf8').write(h); ch += 1
            continue
        n_act = len(o['acts'])
        lead = town_story(o, slug); extra = []   # 24.9.39: a written paragraph instead of a list of facts
        sec = ('<section class="kgT" aria-label="What you can do around here"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-compass"/></svg> What you can do around here</h2>'
               '<p>%s</p>%s%s<p><a class="kgCta" href="/destinations">Compare destinations for your activities</a> <a class="kgCta" href="/graph?id=t:%s">See everything linked to this town</a></p><p class="kgS">From DipMapper\'s water knowledge graph: places from OpenStreetMap (ODbL), bathing-water classes from the EEA, wetlands from the Ramsar list. Updated %s.</p></section><!--/kgT-->') % (
            E(lead), ('<div class="kgG">%s</div>' % tiles) if tiles else '', ('<ul class="kgL">%s</ul>' % ''.join('<li>%s</li>' % E(x) for x in extra)) if extra else '', E(slug), TODAY)
        mi = h.find('<main'); fb = h.find('<section class="khS dmFb"', mi if mi >= 0 else 0)  # 24.9.38: always inside main, before the feedback box (was placed above the hero)
        h = (h[:fb] + sec + h[fb:]) if fb > mi >= 0 else h.replace('</main>', sec + '</main>', 1)
        if h != h0: open(f, 'w', encoding='utf8').write(h); ch += 1
    print('knowledge graph: %d instances, %d links, %d multi-activity destinations, %d town guides updated' % (idx['instances'], idx['links'], len(dest), ch))
    return idx
PHR = {  # how each activity is introduced – several wordings, picked per town so pages do not repeat each other
 'swimming': ['{n} places to swim lie within 25 km; the nearest, {x}, is {d} from the centre.', 'Swimmers are spoilt: {n} bathing spots within 25 km, starting with {x} just {d} away.'],
 'diving': ['Divers find {n} centres and dive sites nearby – {x} is the closest, {d} away.', 'Under water, {n} dive centres and sites wait within 25 km; {x} is {d} from town.'],
 'boating': ['Boats can be hired at {n} places, the nearest at {x} ({d}).', 'Want your own boat for a day? {x}, {d} away, is one of {n} rental points.'],
 'sailing': ['Sailors have {n} clubs and schools around, {x} the nearest at {d}.', '{x}, {d} away, is the closest of {n} sailing bases.'],
 'paddling': ['Paddlers and rowers start from {n} bases, {x} the closest ({d}).', 'For kayak, SUP or canoe there are {n} bases; {x} is {d} away.'],
 'surfing': ['Surfers have {n} spots and schools within reach – {x} is {d} away.', 'The nearest surf spot or school, {x}, is {d} away – one of {n}.'],
 'wind': ['Kiters and windsurfers launch from {n} spots; {x} is the nearest at {d}.', '{x}, {d} away, is the closest of {n} kite and windsurf spots.'],
 'wake': ['Wakeboard and water-ski: {n} places, {x} the nearest ({d}).', 'Behind a boat or on a cable: {x}, {d} away, is one of {n}.'],
 'pools': ['On colder days {n} pools and water parks help out – {x} is {d} away.', 'Rain? {x}, {d} away, is one of {n} pools and water parks.'],
 'thermal': ['Warm water is close too: {x}, {d} away, one of {n} thermal baths and hot springs.', '{n} thermal baths and hot springs lie within reach; {x} is the nearest ({d}).'],
 'ice': ['In winter, {n} rinks and ice places – {x} is {d} away.', 'Skates? {x}, {d} away, is one of {n} ice places.'],
 'harbour': ['{n} marinas and harbours line the shore; {x} is {d} away.', 'Boats berth at {n} marinas nearby, the closest {x} ({d}).'],
 'boats': ['Ferries and boat ramps: {n}, the nearest {x} ({d}).', '{x}, {d} away, is one of {n} piers and ramps.'],
 'gear': ['Gear and repairs: {n} water-sports shops, {x} the nearest ({d}).', 'Forgot something? {x}, {d} away, is one of {n} shops for water gear.'],
 'eat': ['After the water, {n} fish restaurants and waterfront bars – {x} is {d} away.', 'For dinner by the water, {x} ({d}) is one of {n} places.']}
def town_story(o, slug):
    h = 0
    for c in slug: h = (h * 31 + ord(c)) & 0xffffffff
    def dist(km): km = float(km); return ('%d m' % round(km * 1000)) if km < 1 else ('%.1f km' % km if km < 10 else '%d km' % round(km))
    acts = sorted(o['acts'].items(), key=lambda z: -z[1]['n'])
    out = []
    if len(acts) > 1: out.append(['%s is a place for %s.', 'Around %s the water offers %s.'][h % 2] % (o['name'], ', '.join(ACT[a][0].lower() for a, _ in acts[:3]) + (' and more' if len(acts) > 3 else '')))
    for i, (a, v) in enumerate(acts[:4]):
        t = PHR.get(a); 
        if not t: continue
        out.append(t[(h + i) % len(t)].format(n=v['n'], x=v['ex'][0][0], d=dist(v['ex'][0][2])))
    if o['bw']:
        tot = sum(o['bw'].values()); ex = o['bw'].get('E', 0); share = ex * 100 // max(tot, 1)
        out.append(('The sea and lakes are clean here: %d of %d official bathing waters within 15 km were rated excellent.' % (ex, tot)) if share >= 70 else
                   ('Water quality is mixed: of %d official bathing waters within 15 km, %d were rated excellent – check the class of your beach on the map.' % (tot, ex)))
    for w in o['wild'][:1]:
        out.append('Wildlife season: %s, %d km away%s.' % (w[0], w[1], (', best in ' + ', '.join(MN[m - 1] for m in w[2][:3])) if w[2] else ''))
    for r in o['ramsar'][:1]: out.append('%s, a protected wetland of international importance, is %d km away.' % (r[0], r[1]))
    for x in o['exp'][:1]: out.append('Worth the trip: %s%s, %s.' % (x[0], (' (' + x[1].lower() + ')') if x[1] else '', 'in town' if x[2] < 2 else '%d km away' % x[2]))
    seen = {w for x in o['exp'][:1] for w in re.findall(r'[a-z]{4,}', x[0].lower())}
    for x in o.get('hl', [])[:2]:
        if len(seen & set(re.findall(r'[a-z]{4,}', x[0].lower()))) >= 2: continue
        far = ('in town' if x[2] < 2 else '%d km away' % x[2])
        out.append(['Highlight within reach: %s (%s), %s.', 'Not to miss: %s – %s, %s.'][h % 2] % (x[0], x[1].lower(), far)); break
    for x in o.get('ev', [])[:1]:
        def _d(a, b):
            import datetime as _dt
            A = _dt.date.fromisoformat(a); B = _dt.date.fromisoformat(b or a); M = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
            if A == B: return '%d %s %d' % (A.day, M[A.month - 1], A.year)
            return ('%d–%d %s %d' % (A.day, B.day, M[A.month - 1], A.year)) if A.month == B.month else ('%d %s – %d %s %d' % (A.day, M[A.month - 1], B.day, M[B.month - 1], B.year))
        when = _d(x[1], x[2]) if x[1] else (x[3] or 'dates to follow')
        out.append('On the calendar: %s, %s%s.' % (x[0], when, (' – %d km away' % x[4]) if x[4] >= 2 else ' – right here'))
    import html as _h
    return ' '.join((lambda t: t[:1].upper() + t[1:])(_h.unescape(x)) for x in out)
def render_ontology_page(idx):
    """The ontology page shows the graph as it is today (counts of instances and links), rebuilt nightly."""
    f = os.path.join(R, 'water-ontology.html'); h = open(f, encoding='utf8').read()
    h = re.sub(r'<section class="kgO".*?</section><!--/kgO-->', '', h, flags=re.S)
    mx = max(idx['classes'].values()) or 1
    bars = ''.join('<li><span>%s</span><i style="width:%.1f%%"></i><b>%s</b></li>' % (E(k), max(2, 100 * math.log10(v + 1) / math.log10(mx + 1)), format(v, ',')) for k, v in sorted(idx['classes'].items(), key=lambda z: -z[1]))
    rels = ''.join('<li><span>%s</span><b>%s</b></li>' % (E(k), format(v, ',')) for k, v in sorted(idx['relations'].items(), key=lambda z: -z[1]))
    dst = ''.join('<a href="/%s"><b>%s</b><small>%d activity classes · %d places within 25 km</small></a>' % (E(s), E(n), a, p) for s, n, c, a, p in idx['multi_activity_destinations'][:12])
    sec = ('<section class="kgO" id="graph"><h2><svg class="ic" aria-hidden="true" focusable="false"><use href="/icons.svg#i-sparkle"/></svg> The graph today</h2>'
           '<p>The ontology is not a diagram: it is filled every night with %s instances joined by %s links – places, towns, wildlife, wetlands, bathing waters, experiences and species, each tied to the activities it offers and the places around it.</p>'
           '<h3>Instances by class</h3><ul class="kgB">%s</ul><h3>Links by relation</h3><ul class="kgR">%s</ul>%s<p><a class="kgCta" href="/destinations">Ask the graph: where can I do all my activities?</a> <a class="kgCta" href="/graph">Explore the links of any place</a></p><p class="kgS">Rebuilt %s · data: water/kg/index.json</p></section><!--/kgO-->') % (
        format(idx['instances'], ','), format(idx['links'], ','), bars, rels, ('<h3>Destinations with the most water activities</h3><div class="kgD">%s</div>' % dst) if dst else '', idx['built'])
    h = h.replace('<h2 id="machine-readable">', sec + '<h2 id="machine-readable">', 1)
    open(f, 'w', encoding='utf8').write(h)
def render_finder(idx):
    """/destinations: ask the graph – pick activities and a month, get the towns where they come together."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import curate_osm
    curate_osm.R = R
    acts = ''.join('<button type="button" class="dfA" data-a="%s" aria-pressed="false" style="--c:%s"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg>%s</button>' % (k, v[2], v[1], E(v[0])) for k, v in ACT.items() if k != 'gear')
    mon = ''.join('<option value="%d">%s</option>' % (i + 1, m) for i, m in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']))
    body = ('<p class="crumb"><a href="/">DipMapper</a> › <a href="/water-ontology">Water ontology</a> › Destination finder</p><h1>Where can I do it all?</h1>'
            '<section class="dmTabMap" data-src="/water/kg/finder-map.json" aria-label="Map of destinations"><div class="tmHd"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-map"/></svg> Destinations on the map</h2><p>Every town guide, coloured by how many water activities are within 25 km.</p></div><div class="tmMap" role="region" aria-label="Map of destinations"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>'
            '<section class="dfP"><h2>What do you want to do?</h2><div class="dfAs">%s</div><label class="dfM">When <select id="dfMon">%s</select></label><p id="dfN" class="dfN" aria-live="polite">Pick one or more activities.</p><div id="dfR" class="dfR"></div></section>'
            '<section class="khS"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-book"/></svg> How the finder thinks</h2><p>It reads DipMapper\'s water knowledge graph: %s places, towns, wildlife spots, wetlands, bathing waters and experiences joined by %s links. A town matches when places for each activity you chose lie within 25 km. It ranks towns by how many of your activities are covered, then by how much there is of each, and adds wildlife that is in season in the month you pick, official bathing-water results and protected wetlands. Places come from OpenStreetMap (ODbL), water quality from the European Environment Agency.</p></section>'
            '<script src="/dm-finder.js" defer></script>') % (acts, mon, format(idx['instances'], ','), format(idx['links'], ','))
    curate_osm.page('destinations.html', 'Destination finder – where can I do all my water activities?', 'Pick diving, sailing, surfing, paddling or swimming and a month: DipMapper shows the towns where your activities come together, with wildlife in season and water quality.', body,
                    {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': 'DipMapper destination finder', 'applicationCategory': 'TravelApplication', 'operatingSystem': 'Any', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'CHF'}})
    T = json.load(open(os.path.join(R, 'water', 'kg', 'towns.json'), encoding='utf8'))
    cols = ['#94a3b8', '#0ea5b7', '#0b6e7f', '#1d4ed8', '#7c3aed']
    pts = [[o['name'], o['la'], o['lo'], '/' + s, 'n%d' % min(4, len(o['acts'])), '%d activities' % len(o['acts'])] for s, o in T.items() if 'la' in o]
    json.dump({'pts': pts, 'cats': [['n%d' % i, ['No curated places yet', '1 activity', '2 activities', '3 activities', '4 or more'][i], cols[i], 'pin'] for i in range(5)], 'ic': 'compass', 'col': '#0b6e7f'},
              open(os.path.join(R, 'water', 'kg', 'finder-map.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
def render_graph(idx):
    """/graph: link analysis over the whole graph – pick any place, town, wildlife spot, wetland or experience and see what it is tied to."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import curate_osm
    curate_osm.R = R
    cur = (__import__('curjson').load(os.path.join(R, 'water', 'cur', 'curated.json')) or {'p': []})['p']; NI = J('near-index.json', {}); picks = J('picks.json', []) or []
    ram = (J('water/ramsar.json') or {'p': []})['p']
    N = []
    for t in NI.get('towns', []): N.append(['t:' + t[0], 'T', t[1], t[3], t[4], '/' + t[0], 'Town guide', t[2].lower()])
    for p in cur: N.append(['p:' + p[0], 'P', p[2], p[3], p[4], p[8], curate_osm.CAT.get(p[1], ('', p[1]))[1], p[5], KIND2ACT.get(p[1], '')])
    for w in NI.get('wild', []): N.append(['w:' + w[0][:40], 'W', w[0], w[2], w[3], w[6] or '/wildlife-calendar', w[5] or 'Wildlife', w[1].lower() if w[1] else '', w[4] or []])
    for r in ram: N.append(['r:' + str(r[0]), 'R', r[1], r[2], r[3], '', 'Ramsar wetland', str(r[4]).lower() if len(r) > 4 else ''])
    for x in (J('home-index.json', {}) or {}).get('p', []):
        if str(x.get('id', '')).startswith('x-') and isinstance(x.get('la'), (int, float)): N.append(['h:' + x['id'][2:], 'H', x['n'], x['la'], x['lo'], '/highlights#hl-' + x['id'][2:], x.get('a', 'Highlight'), str(x.get('cc', '')).lower()])
    for e in (J('water/events.json', {}) or {}).get('e', []):
        if isinstance(e.get('la'), (int, float)): N.append(['e:' + e['id'], 'E', e['n'], e['la'], e['lo'], '/events#ev-' + e['id'], (e.get('from') or e.get('usual', ''))[:40], e.get('cc', '')])
    for x in picks:
        if isinstance(x.get('la'), (int, float)): N.append(['x:' + x['id'], 'X', x['n'], x['la'], x['lo'], '/pick/' + x['id'] if os.path.exists(os.path.join(R, 'pick', x['id'] + '.html')) else '/explore', x.get('a', 'Experience'), ''])
    # 24.9.37: atlas water features (Wikidata, CC0) and spot guides join the graph, so every object on the site has a node
    for f in glob.glob(os.path.join(R, 'atlas', '*.html')):
        pg = os.path.basename(f)[:-5]; kind = pg.split('-')[0].replace('_', ' ').capitalize()
        for m in re.finditer(r'<article class="atC" id="([^"]+)">(.*?)</article>', open(f, encoding='utf8').read(), re.S):
            nm = re.search(r'<h3>(?:<span>\d+</span>)?(.*?)</h3>', m.group(2)); ll = re.search(r'destination=(-?[\d.]+),(-?[\d.]+)', m.group(2))
            if nm and ll: N.append(['a:%s.%s' % (pg, m.group(1)), 'A', re.sub(r'<[^>]+>', '', nm.group(1)).strip()[:80], round(float(ll.group(1)), 4), round(float(ll.group(2)), 4)])  # url and kind are derived in the browser
    for f in glob.glob(os.path.join(R, 'spot', '*.html')):
        h = open(f, encoding='utf8').read(); m = re.search(r'data-la="(-?[\d.]+)" data-lo="(-?[\d.]+)"', h); t = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
        if m and t: N.append(['s:' + os.path.basename(f)[:-5], 'S', re.sub(r'<[^>]+>', '', t.group(1)).strip()[:80], float(m.group(1)), float(m.group(2)), '/spot/' + os.path.basename(f)[:-5], {'kite': 'Kite spot guide', 'wind': 'Windsurf spot guide', 'surf': 'Surf spot guide', 'sail': 'Sailing spot guide'}.get(os.path.basename(f).split('-')[0], 'Spot guide'), ''])
    N.sort(key=lambda n: n[1] == 'P')   # 25.0.3: towns, wildlife, wetlands first; places follow in parts under 12 MB
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import curjson
    curjson.save(os.path.join(R, 'water', 'kg', 'graph.json'), {'built': TODAY, 'licence': 'Places: OpenStreetMap contributors (ODbL); wetlands: Ramsar; towns, experiences, wildlife: DipMapper', 'n': N}, 'n')
    body = ('<p class="crumb"><a href="/">DipMapper</a> › <a href="/water-ontology">Water ontology</a> › Link explorer</p><h1>Everything is connected</h1>'
            '<section class="gxW"><div class="gxS"><label for="gxQ">Start from any place</label><input id="gxQ" type="search" placeholder="A town, beach, dive centre, wetland, whale trip …" autocomplete="off"><div id="gxL" class="gxL" role="listbox"></div></div>'
            '<div id="gxV" class="gxV" aria-live="polite"><p class="gxH">Type a name – for example Biarritz, Lake Garda or Silvaplana. DipMapper draws the place at the centre and everything its knowledge graph ties to it around it: the activities on offer, places within reach, wildlife and its season, protected wetlands, official water quality and the nearest town guide. Tap any dot to move there.</p></div></section>'
            '<section class="khS"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-book"/></svg> How the links are made</h2><p>The explorer reads the same graph as the destination finder: %s things joined by %s links, rebuilt every night. Links are spatial and typed – a place offers an activity, lies in a region, is near a town guide, sits beside a protected wetland, shares a stretch of coast with other places, or is within reach of a wildlife spot in its season. Distances are straight lines; opening hours, prices and rules come from the place itself and can change, so the operator\'s own page always wins.</p></section>'
            '<script src="/dm-graph.js?v=000000000000" defer></script>') % (format(idx['instances'], ','), format(idx['links'], ','))
    curate_osm.page('graph.html', 'Link explorer – what every water place is connected to', 'Pick any town, beach, dive centre, wetland or wildlife trip and see everything DipMapper links to it: activities, places within reach, wildlife seasons and water quality.', body,
                    {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': 'DipMapper link explorer', 'applicationCategory': 'TravelApplication', 'operatingSystem': 'Any', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'CHF'}})
_run0 = run
def run():
    idx = _run0()
    for fn in (render_ontology_page, render_finder, render_graph):
        try: fn(idx)
        except Exception as e: print('knowledge graph: %s skipped -' % fn.__name__, str(e)[:80])
    return idx
if __name__ == '__main__': run()
