"""DipMapper 24.9.44 – destination guides on the country pages.

Every country page of the directory (curated/<country>.html) and of the experiences (water-experiences-<country>.html)
opens with one guide that draws on all catalogues at once – experiences, highlights, beach towns, wind and wave spots,
directory places, events, hazard zones and airports – instead of one catalogue each:
  story · best of the country by theme · when to go (month by month) · getting around · know before · ready-made combinations.
Editorial introductions are hand-written for the main countries; elsewhere the opening is built from the country's own places.
Idempotent (marker <!--rg-->). Usage: python3 _tools/region_build.py [repo]"""
import datetime as dt, glob, html, json, math, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
sys.path.insert(0, os.path.join(R, '_tools'))
import dossier as DS
E = lambda s: html.escape(str(s), quote=True)
MN = DS.MN; MS = DS.MS
def ic(n): return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg>' % n
INTRO = {
 'CH': ['Switzerland swims in its rivers. On summer evenings half of Basel drifts down the Rhine with its clothes in a waterproof fish-shaped bag, Bern floats the fast green Aare from Eichholz to the Marzili, and Zurich meets at the old railway viaduct of the Letten. The lakes do the rest: wooden lake baths on stilts, paddle steamers between Lucerne and Flüelen, a funicular down to the turquoise Caumasee and glacier water at Oeschinensee that rarely reaches 15 °C.',
        'Winter belongs to the thermal baths – Vals in its quartzite, Bad Ragaz, Leukerbad under the cliffs – and to the lake baths that stay open with fondue. The water is officially tested all season, so the question is rarely whether you can swim, only where the current carries you.'],
 'IT': ['Italy has two water lives. Along 7,500 km of coast it is the beach club with its rows of umbrellas, the free spiaggia libera next door, a Spritz at seven and frittura in a paper cone. Inland it is the great lakes – Garda, Como, Maggiore – with ferries between villa towns and swims off stone platforms.',
        'The exceptional places are smaller: Cala Goloritzé below its limestone needle, the Grotta Azzurra when the swell allows, the hot cascades of Saturnia and Bagni San Filippo, and the Venetian lagoon seen from the slow vaporetto. August is full everywhere; June and September give the same water with half the people.'],
 'ES': ['Spain’s coast runs from Atlantic surf in the Basque Country to Mediterranean coves in the Balearics and volcanic beaches in the Canaries, and each has its own season. The Balearic calas are at their clearest in June and September; Galicia’s Cathedral Beach can only be walked at low tide; Tarifa belongs to the kites when the Levante blows.',
        'Eat where the boats come in – espetos grilled on the sand in Málaga, a paella for two at lunch – and leave the hottest hours for the shade. Inland reservoirs and river pools make cooler summer swims than most visitors expect.'],
 'GR': ['Greece is islands first: more than 200 inhabited ones, each with its own beaches, ferries and winds. The Ionian side is green with water like glass – Navagio, Porto Katsiki, Myrtos – the Aegean is brighter, rockier and windier, with the Meltemi blowing in July and August.',
        'Swim from rocks as much as from sand, ride the slow ferries instead of planes, and time boat trips for the morning before the wind rises. Milos’ white cliffs, the Santorini caldera and the warm lake at Vouliagmeni near Athens are the classics; the quiet bays in between are why people return.'],
 'HR': ['Croatia is a coast of a thousand islands, stone towns and water so clear that boats seem to float above the seabed. Ferries and fast catamarans link the islands; the Blue Cave of Biševo glows best in late morning, Zlatni Rat changes shape with the wind and the lakes of Plitvice spill from terrace to terrace.',
        'Pebbles rather than sand, black risotto rather than pizza, and early starts in July and August when the old towns fill up.'],
 'PT': ['Portugal faces the Atlantic, and the ocean sets the rules: cool water, big swells, great surf and the light that photographers come for. The Algarve’s golden cliffs and sea caves at Benagil, the long beaches of the Alentejo and the surf towns of Ericeira and Peniche are the mainland’s classics.',
        'The Azores add whales, volcanic hot springs and crater lakes; Madeira its natural lava pools. Grilled sardines in June, a cataplana on any evening.'],
 'DE': ['Germany has more lakes than most people expect and two very different seas. The North Sea is tides, mudflats you can walk at low water and the wide beaches of Sylt; the Baltic is calmer, with white chalk cliffs on Rügen, beach chairs and piers.',
        'Inland, Bavaria’s lakes – Königssee with its silent electric boats, Eibsee under the Zugspitze – and the river waves of Munich’s Eisbach give the country its summer. Thermal baths take over in winter.'],
 'FR': ['France has three coasts and a mountain range of lakes. The Atlantic means surf and dunes, from the Pilat to Hossegor; Brittany and Normandy tides that move the shoreline by kilometres; the Mediterranean means calanques, rocky coves and the Riviera.',
        'Inland, Annecy and the Gorges du Verdon are the jewels. Eat oysters at Arcachon, mussels in Normandy, bouillabaisse in Marseille – and plan around August, when France itself goes on holiday.'],
 'TH': ['Thailand has two coasts on different calendars. The Andaman side – Phuket, Krabi, Koh Lanta, the Similans – is calm and clear from November to April and stormy in the southwest monsoon; the Gulf islands – Koh Samui, Koh Phangan, Koh Tao – are best from February to September.',
        'Limestone towers, sea kayaks gliding into hidden lagoons, whale sharks at Richelieu Rock and grilled fish on the beach in the evening. Pick the coast by the month, not the other way round.'],
 'AU': ['Australia is a continent of beaches – more than 10,000 – and the Great Barrier Reef, the largest living structure on Earth. The north is tropical with a stinger season from November to May; the south has cold, clear water, surf and sea lions.',
        'Swim between the flags, respect the rips, and add the wildlife: humpbacks along the east coast in winter, whale sharks at Ningaloo from March to July, penguins at Phillip Island every evening.'],
 'GB': ['Britain’s water is cold, wild and endlessly varied: chalk arches on the Jurassic Coast, Cornish coves, Scotland’s white beaches that look tropical until you touch the sea, and a wild-swimming culture in lakes, rivers and tidal pools.',
        'Seabird cliffs fill with puffins from May to July, seals pup on the islands in autumn, and every harbour has its fish and chips. Bring a wetsuit, or simply bravery.'],
}
THEMES = [('swim', 'Swim', 'wave', '#0891b2'), ('nature', 'Water landscapes', 'leaf', '#15803d'), ('boat', 'On the water', 'boat', '#ea580c'),
          ('dive', 'Under the water', 'mask', '#4338ca'), ('sea', 'Wildlife', 'whale', '#db2777'), ('warm', 'Warm water', 'spa', '#a35a14')]
CATS = {'warm': ['Thermal bath', 'Hot spring', 'Sauna & swim', 'Geysers'], 'nature': ['Waterfall', 'Lagoon', 'Fjord', 'Cave swimming', 'Glow-worm boat', 'Mountain lake', 'Ice trek', 'Fountains'],
        'boat': ['Kayaking', 'Rafting', 'Scenic cruise', 'Ferry', 'Boat trip', 'Island boat trip', 'Boat rental', 'Kayak rental', 'Jet ski', 'Wind sports', 'Culinary cruise', 'Conservation paddle', 'River tubing'],
        'swim': ['Beach', 'Drive-on beach', 'Swimming', 'Pool', 'Water park', 'Surf park', 'Surfing'],
        'dive': ['Diving', 'Snorkelling', 'Snorkelling trip', 'Wreck dive', 'Snorkel trail', 'Underwater art', 'Glass-bottom boat', 'Underwater heritage', 'Submarine'],
        'sea': ['Whale watching', 'Seal watching', 'Dolphin watching', 'Seabirds', 'Marine wildlife', 'Wildlife boat trip', 'Turtle watching', 'Shore wildlife', 'Shark watch', 'Seal centre', 'Bioluminescence', 'Salmon leap', 'Aquarium', 'Penguin watching', 'Polar bear watching', 'Flamingos']}
def cat(a):
    for k, v in CATS.items():
        if a in v: return k
    return 'swim'
def months(m): return [i + 1 for i in range(12) if (m or 0) >> i & 1]
FULL = {}
def first(s, pid=None):
    t = FULL.get(pid) or (s or '')
    parts = re.split(r'(?<=[.!?])\s', t.replace('…', '').strip())
    out = parts[0]
    if not re.search(r'[.!?]$', out): return (t[:160].rsplit(' ', 1)[0] + ' …') if t else ''
    return out
def card(p, col):
    ms = months(p.get('m'))
    strip = '<span class="hlM" aria-label="Good months">%s</span>' % ''.join('<i class="%s">%s</i>' % ('on' if i + 1 in ms else '', MN[i][0]) for i in range(12)) if ms else ''
    return ('<article class="hlC rgC" id="rg-%s" data-pn="%s" data-la="%.4f" data-lo="%.4f" style="--c:%s"><div class="hlH"><div><h3><a href="%s">%s</a></h3><small>%s · %s</small></div></div>%s<p>%s</p><p class="hlL"></p></article>') % (
        E(p['id']), E(p['n']), p['la'], p['lo'], col, E(p.get('u') or '/spots?lat=%s&lon=%s&name=%s' % (p['la'], p['lo'], p['n'].replace(' ', '%20'))), E(p['n']), E(p.get('sub') or ''), E(p['a']), strip, E(first(p.get('w'), p['id'])))
def combos(L, cname):
    """Two ready-made weekends: a strong anchor and the best complementary places within 60 km."""
    L = sorted(L, key=lambda p: -(p.get('s') or 0)); out = []; used = set()
    for a in L:
        if a['id'] in used or any(DS.km(a['la'], a['lo'], b[0]['la'], b[0]['lo']) < 150 for b in out): continue
        near = sorted(((DS.km(a['la'], a['lo'], p['la'], p['lo']), p) for p in L if p is not a and p['id'] not in used), key=lambda t: t[0])
        pick, cs = [], {cat(a['a'])}
        for d, p in near:
            if d > 60: break
            if cat(p['a']) not in cs: pick.append((d, p)); cs.add(cat(p['a']))
            if len(pick) == 3: break
        if len(pick) >= 2:
            out.append((a, pick)); used.update([a['id']] + [p['id'] for _, p in pick])
        if len(out) == 2: break
    html_ = []
    for a, pick in out:
        items = [[a['n'], a.get('u') or '', a['la'], a['lo']]] + [[p['n'], p.get('u') or '', p['la'], p['lo']] for _, p in pick]
        span = max(d for d, _ in pick)
        both = set(months(a.get('m')))
        for _, p in pick: both &= set(months(p.get('m'))) if p.get('m') else both
        html_.append('<div class="rgP"><h3>%s A few days around %s</h3><p>%s – then %s. Everything lies within %s of each other in a straight line%s.</p><p><button type="button" class="dsrTrip" data-trip-items="%s">%sSave all %d to a list</button></p></div>' % (
            ic('route'), E(a.get('sub') or a['n']), E(a['n']), ', '.join('%s (%s, %s away)' % (E(p['n']), E(p['a'].lower()), DS.fk(d)) for d, p in pick), DS.fk(span),
            ('; all of it is in season in ' + DS.mlist(sorted(both))) if both and len(both) < 12 else '', E(json.dumps(items, ensure_ascii=False, separators=(',', ':'))), ic('heart'), len(items)))
    return ''.join(html_)
def guide(cc, cname, D, page_has_map):
    L = [p for p in D.places if (p.get('cc') or '').upper() == cc and p.get('la') is not None]
    if len(L) < 3: return ''
    towns = [t for t in D.towns if t[2] == cc]
    spots = []
    for f in glob.glob(os.path.join(R, 'spot', '*.html')):
        s = open(f, encoding='utf8').read(4000)
        if '/flags/%s.png' % cc.lower() in s:
            t = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S); spots.append(('/spot/' + os.path.basename(f)[:-5], html.unescape(re.sub(r'<[^>]+>', '', t.group(1))).strip() if t else os.path.basename(f)))
    cur = [r for r in D.cur.values() if (r[5] or '').upper() == cc]
    by = {}
    for p in L: by.setdefault(cat(p['a']), []).append(p)
    # story
    paras = INTRO.get(cc)
    if not paras:
        top = sorted(L, key=lambda p: -(p.get('s') or 0))[:4]
        k = sorted(by.items(), key=lambda t: -len(t[1]))
        paras = ['%s by the water: %s.' % (cname, '; '.join('%s – %s' % ({'swim': 'swimming', 'nature': 'water landscapes', 'boat': 'time on boats and paddles', 'dive': 'snorkelling and diving', 'sea': 'wildlife', 'warm': 'warm springs'}[c], ', '.join(p['n'] for p in sorted(v, key=lambda p: -(p.get('s') or 0))[:3])) for c, v in k[:3])),
                 'The strongest places here are %s.' % ', '.join(E(p['n']) for p in top)]
    # month bars
    cnt = [sum(1 for p in L if p.get('m') and p['m'] >> i & 1) for i in range(12)]; mx = max(cnt) or 1; best = [i for i, c in enumerate(cnt) if c == mx]
    ev = [e for e in D.events if (e.get('cc') or '').upper() == cc and e.get('from')]
    bars = ''.join('<i style="--h:%d%%" class="%s" title="%s: %d places in season"><em>%s</em><b>%d</b></i>' % (round(100 * c / mx), 'b' if i in best else '', MN[i], c, MS[i][0], c) for i, c in enumerate(cnt))
    evs = ''.join('<li><a href="/events#ev-%s">%s</a><small>%s</small></li>' % (E(e['id']), E(e['n']), dt.date.fromisoformat(e['from']).strftime('%-d %b %Y')) for e in ev[:4])
    # practical
    air = sorted([a for a in D.air if a[4] == cc and a[6]], key=lambda a: a[0])[:5]
    ferr = sum(1 for r in cur if r[1] == 'ferry')
    hz = []
    for h in D.haz:
        n = sum(1 for p in L if any(b[0] <= p['la'] <= b[2] and b[1] <= p['lo'] <= b[3] for b in h[2]))
        if n: hz.append((h, n))
    # best of rows
    rows = []
    for key, lab, ico, col in THEMES:
        v = sorted(by.get(key, []), key=lambda p: (-((p.get('s') or 0) + (15 if p['id'].startswith('x-') else 0)), p['n']))[:4]
        if not v: continue
        rows.append('<section class="rgT"><h3 style="--c:%s">%s%s <small>%d in %s</small></h3><div class="hlG">%s</div></section>' % (col, ic(ico), lab, len(by.get(key, [])), E(cname), ''.join(card(p, col) for p in v)))
    mapb = ''
    if not page_has_map:
        pts = [[p['n'], p['la'], p['lo'], p.get('u') or '#', cat(p['a']), p['a'], months(p.get('m'))] for p in L]
        j = json.dumps({'cats': [[k, l, c, i] for k, l, i, c in THEMES if by.get(k)], 'pts': pts}, ensure_ascii=False, separators=(',', ':'))
        os.makedirs(os.path.join(R, 'sx', 'rg'), exist_ok=True)
        open(os.path.join(R, 'sx', 'rg', cc.lower() + '.json'), 'w', encoding='utf8').write(j)
        mapb = '<section class="dmTabMap" data-src="/sx/rg/%s.json" aria-label="Map of %s"><div class="tmHd"><h2>%s Everything in %s on one map</h2><p>Tap a dot for a preview.</p></div><div class="tmMap" role="region" aria-label="Map of %s"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>' % (cc.lower(), E(cname), ic('map'), E(cname), E(cname))
    kp = '<div class="rgK"><p><b>%d</b><span>experiences and highlights</span></p><p><b>%d</b><span>places in the directory</span></p>%s%s<p><b>%s</b><span>month with the most in season</span></p></div>' % (
        len(L), len(cur), ('<p><b>%d</b><span>beach-town guides</span></p>' % len(towns)) if towns else '', ('<p><b>%d</b><span>wind and wave spots</span></p>' % len(spots)) if spots else '', MS[best[0]])
    prac = []
    if air: prac.append('<li><b>Airports with the most connections</b><span>%s</span></li>' % E(', '.join('%s (%s)' % (a[0], a[1]) for a in air)))
    fslug = 'ferry-' + re.sub(r'[^a-z]+', '-', cname.lower())
    if ferr and os.path.exists(os.path.join(R, 'curated', fslug + '.html')): prac.append('<li><b>Ferries and boat piers</b><span>%d mapped – boats are often the nicest way between places here; see the <a href="/curated/ferry-%s">piers and departures</a>.</span></li>' % (ferr, E(re.sub(r'[^a-z]+', '-', cname.lower()))))
    if towns: prac.append('<li><b>Where to base yourself</b><span>%s</span></li>' % ', '.join('<a href="/%s">%s</a>' % (E(t[0]), E(t[1])) for t in towns[:8]))
    if spots: prac.append('<li><b>Wind and waves</b><span>%s</span></li>' % ', '.join('<a href="%s">%s</a>' % (E(u), E(n)) for u, n in spots[:6]))
    know = ''.join('<li><b>%s</b><span>%s Season: %s. %d of the places above lie in this zone. <a href="%s" target="_blank" rel="noopener nofollow">%s</a></span></li>' % (E(h[1]), E(h[5]), E(DS.mlist(h[3])), n, E(h[7]), E(h[6])) for h, n in hz[:4])
    sl = re.sub(r'[^a-z]+', '-', cname.lower())
    body = ('<section class="rgG" data-dm-section="Overview"><div class="rgS">%s</div>%s%s'
            '<h2 class="rgH">%s The best of %s</h2>%s'
            '<div class="rgTw"><section class="rgW"><h2 class="rgH">%s When to go</h2><p>How many of the places above are in season, month by month%s.</p><span class="rgBars" aria-hidden="true">%s</span>%s</section>'
            '<section class="rgW"><h2 class="rgH">%s Getting around</h2><ul class="rgL">%s</ul></section></div>'
            '%s%s'
            '<p class="rgAll">%s</p></section><!--rg-->') % (
        ''.join('<p>%s</p>' % (x if '<' in x else E(x)) for x in paras), kp, mapb,
        ic('star'), E(cname), ''.join(rows),
        ic('calendar'), ' – the busiest is %s' % MN[best[0]], bars, ('<h3>Events</h3><ul class="dsrL">%s</ul>' % evs) if evs else '',
        ic('compass'), ''.join(prac) or '<li><span>Use the map above and each place’s own guide for access.</span></li>',
        ('<section class="rgW"><h2 class="rgH">%s Know before you go</h2><ul class="rgL">%s</ul></section>' % (ic('shield'), know)) if know else '',
        ('<section class="rgW"><h2 class="rgH">%s Ready-made combinations</h2>%s</section>' % (ic('route'), combos(L, cname))) if len(L) >= 4 else '',
        ' · '.join(x for x in [('<a href="/water-experiences-%s">All experiences in %s</a>' % (E(sl), E(cname))) if os.path.exists(os.path.join(R, 'water-experiences-%s.html' % sl)) else '', ('<a href="/curated/%s">All directory places in %s</a>' % (E(sl), E(cname))) if os.path.exists(os.path.join(R, 'curated', sl + '.html')) else ''] if x))
    return body
def home_dest(D, names):
    """Home page: “Plan by country” becomes destination cards – flag, how much there is, the three strongest places, best month."""
    f = os.path.join(R, 'index.html')
    if not os.path.exists(f): return 0
    s = open(f, encoding='utf8').read()
    m = re.search(r'(Plan by country</h2>(?:(?!<h2).)*?)(<div class="(?:hLinks|rgDest)">(?:(?!<div).)*?</div>)', s, re.S)
    if not m: return 0
    cards = []
    for b, cc in sorted(names.items(), key=lambda t: -sum(1 for p in D.places if (p.get('cc') or '').upper() == t[1])):
        L = [p for p in D.places if (p.get('cc') or '').upper() == cc]
        if not L: continue
        top = sorted(L, key=lambda p: -((p.get('s') or 0) + (15 if p['id'].startswith('x-') else 0)))[:3]
        cnt = [sum(1 for p in L if p.get('m') and p['m'] >> i & 1) for i in range(12)]; mx = max(cnt) or 1
        cards.append('<a class="rgD" href="/water-experiences-%s"><span class="rgDh"><img class="fl" loading="lazy" src="/flags/%s.png" width="20" height="15" alt=""><b>%s</b><small>%d places</small></span><span class="rgDt">%s</span><span class="rgDm" aria-hidden="true">%s</span></a>' % (
            E(b), cc.lower(), E(b.replace('-', ' ').title().replace(' And ', ' and ')), len(L), E(' · '.join(p['n'] for p in top)), ''.join('<i style="--h:%d%%"></i>' % round(100 * c / mx) for c in cnt)))
    s = s[:m.start(2)] + '<div class="rgDest">%s</div>' % ''.join(cards) + s[m.end(2):]
    s = s.replace('Plan by country</h2>', 'Plan by country</h2><p>Every country opens as a guide: the story, the best places by theme, when to go, getting around and ready-made combinations.</p>', 1) if 'Every country opens as a guide' not in s else s
    open(f, 'w', encoding='utf8').write(s); return len(cards)
def run():
    DS.D = DS.Data(); D = DS.D; n = 0
    try:
        for x in json.load(open(os.path.join(R, 'picks.json'), encoding='utf8')): FULL[x['id']] = x.get('w') or ''
    except Exception: pass
    names = {}
    for f in glob.glob(os.path.join(R, 'water-experiences-*.html')):
        s = open(f, encoding='utf8').read(6000)
        m = re.search(r'/flags/([a-z]{2})\.png', open(f, encoding='utf8').read())
        if m: names[os.path.basename(f)[len('water-experiences-'):-5]] = m.group(1).upper()
    cur_cc = {}
    for r in D.cur.values():
        b = r[8].split('#')[0].split('/')[-1]; cur_cc.setdefault(r[5].upper(), set()).add(b)
    targets = []
    for f in glob.glob(os.path.join(R, 'curated', '*.html')):
        b = os.path.basename(f)[:-5]
        cc = next((c for c, v in cur_cc.items() if any(x.endswith('-' + b) or x.endswith('-' + b + '-2') for x in v)), None) or names.get(b)
        if cc: targets.append((f, cc, b))
    for b, cc in names.items(): targets.append((os.path.join(R, 'water-experiences-%s.html' % b), cc, b))
    for f, cc, b in targets:
        if not os.path.exists(f): continue
        s = open(f, encoding='utf8').read()
        s = re.sub(r'<section class="rgG".*?</section><!--rg-->', '', s, flags=re.S)
        cname = b.replace('-', ' ').title().replace(' And ', ' and ')
        has_map = 'class="dmTabMap"' in s
        g = guide(cc, cname, D, has_map)
        if not g: open(f, 'w', encoding='utf8').write(s); continue
        m = re.search(r'<section class="dmTabMap".*?</section>', s, re.S) if has_map else None
        if m: pos = m.end()
        else:
            mm = re.search(r'<main[^>]*>(\s*<div class="(?:dmWideW|wrap)">)?', s); pos = mm.end() if mm else -1
        if pos < 0: continue
        s = s[:pos] + g + s[pos:]
        open(f, 'w', encoding='utf8').write(s); n += 1
    h = home_dest(D, names)
    print('regions: %d country pages carry a destination guide; %d destination cards on the home page' % (n, h)); return n
if __name__ == '__main__': run()
