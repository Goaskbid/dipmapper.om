"""DipMapper 24.9.48 – the home page below the map, rebuilt as one clear journey (idempotent; runs after every tool that
writes into index.html):
  map  →  eight photo doors into the product (one per area, with live counts)
       →  this month: best picks, wildlife in season
       →  exceptional worldwide: a photo mosaic of the highlights
       →  beach towns, destinations by country
       →  plan and stay safe (trips, events, night sky, danger zones, today, butler)
       →  learn (guides, know-how)
       →  more (daily puzzle, passport, why DipMapper)
The old "eight places" block is replaced by the photo doors (same links); the 23 ranking/season link pills and the guide link
pills become single tiles that open the full rankings and guide pages – nothing is lost, nothing is a link list.
Usage: python3 _tools/home_v2.py [repo]"""
import html, json, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
P = os.path.join(R, 'index.html')
E = lambda s: html.escape(str(s), quote=True)
def ic(n): return '<svg class="ic" aria-hidden="true" focusable="false"><use href="/icons.svg#i-%s"/></svg>' % n

def cnt(k):
    try: return json.load(open(os.path.join(R, 'counts.json')))['counts'][k]['value']
    except Exception: return None
def fmt(n): return '{:,}'.format(n) if isinstance(n, int) else ''

DOORS = [  # href, title, count, count label, line, icon, colour, photo search
    ('/spots', 'Live map', 22000, 'official bathing waters', 'Swim spots, beaches and lakes around you – water quality, weather and the way there, live.', 'pin', '#087a74', 'lake swimming summer|turquoise beach swimmers|lido lake'),
    ('/explore', 'Things to do', cnt('experiences'), 'curated experiences', 'Boat trips, reefs, thermal baths, water parks and rafting – ranked, with the month to go.', 'star', '#c2410c', 'boat trip turquoise bay|glass bottom boat|kayak sea cave'),
    ('/waterfront-towns', 'Places', cnt('towns'), 'beach towns', 'Where to stay by the water – beaches, food, prices, festivals and who to call.', 'city', '#f08c00', 'beach town harbour|mediterranean seaside town|colourful harbour houses'),
    ('/wildlife-calendar', 'Sea life', cnt('species_guides'), 'animal guides', 'Whales, dolphins, seals, turtles and coral spawning – where and in which month.', 'whale', '#1864ab', 'humpback whale breaching|sea turtle swimming|grey seal pup'),
    ('/diving', 'Diving & snorkelling', cnt('dive_spots'), 'dive regions', 'Reefs, wrecks and walls with the best months, what you will see and the rules.', 'mask', '#5b21b6', 'coral reef diver|snorkeling reef fish|shipwreck diver'),
    ('/fishing', 'Fishing', cnt('fishing_waters'), 'fishing waters', 'What bites where, closed seasons, licences and the fish – recognised at a glance.', 'fish', '#15803d', 'fly fishing river|angler lake sunrise|trout river'),
    ('/water-sports-explorer', 'Sail, kite & surf', None, 'live wind and swell', 'Spots, schools and rental with ten years of wind history and a score for today.', 'surf', '#ea580c', 'kitesurfing|surfer wave|sailing regatta'),
    ('/wetlands-explorer', 'Wetlands & night sky', None, 'Ramsar sites and dark skies', 'Marshes, mangroves and lagoons with their birds – and the darkest places to see the Milky Way.', 'leaf', '#0f766e', 'wetland birds reeds|mangrove forest water|milky way lake'),
]

def doors():
    tiles = []
    for href, t, n, lab, line, icn, col, q in DOORS:
        num = ('<span class="hdN">%s</span><span class="hdL">%s</span>' % (fmt(n), E(lab))) if n else '<span class="hdL">%s</span>' % E(lab)
        tiles.append('<a class="hdT" href="%s" style="--c:%s" data-phq="%s"><span class="hdP" aria-hidden="true"></span><span class="hdI">%s</span><span class="hdB"><b>%s</b>%s<small>%s</small></span></a>' % (href, col, E(q), ic(icn), E(t), num, E(line)))
    return ('<div class="hBand" id="go"><div class="h2wrap"><section class="hSec hDoors"><div class="hSecH"><h2>Where to next?</h2><p>Two ways in: the live map (the dark green door) shows what is around you right now – swim spots, weather, water quality; the other seven doors open the hand-picked guides. Each one starts on a map.</p></div>'
            '<nav class="hdG" aria-label="DipMapper areas">%s</nav></section></div></div>' % ''.join(tiles))

def exceptional():
    try: H = json.load(open(os.path.join(R, 'home-index.json'), encoding='utf8'))['p']
    except Exception: return ''
    xs = [p for p in H if str(p.get('id', '')).startswith('x-') and p.get('u')]
    xs.sort(key=lambda p: -(p.get('s') or 0))
    pick, seen_a, seen_c = [], set(), set()
    for p in xs:   # variety: no two of the same kind or the same country
        if p.get('a') in seen_a or p.get('cc') in seen_c: continue
        pick.append(p); seen_a.add(p.get('a')); seen_c.add(p.get('cc'))
        if len(pick) >= 7: break
    if len(pick) < 4: return ''
    cards = []
    for i, p in enumerate(pick):
        w = re.sub(r'\s+', ' ', p.get('w') or '').rstrip('…')
        w = re.match(r'(.{40,200}?[.!?])(\s|$)', w); w = w.group(1) if w else (p.get('w') or '')[:180]
        cards.append('<a class="hxC%s" href="%s" data-phq="%s" data-la="%s" data-lo="%s"><span class="hdP" aria-hidden="true"></span><span class="hxB"><small><img src="/flags/%s.png" alt="" width="18" height="13"> %s · %s</small><b>%s</b><span>%s</span></span></a>' % (
            ' hxBig' if i == 0 else '', E(p['u']), E(p['n']), p['la'], p['lo'], (p.get('cc') or '').lower(), E(p.get('sub') or ''), E(p.get('a') or ''), E(p['n']), E(w)))
    return ('<div class="hBand alt" id="exceptional"><div class="h2wrap"><section class="hSec hX7"><div class="hSecH"><h2>Exceptional, worldwide</h2><p>Seven places that are worth the journey on their own – each a different kind of water and a different country.</p>'
            '<a class="hSecA" href="/highlights">All %d highlights %s</a></div><div class="hxG">%s</div></section></div></div>' % (len(xs), ic('arrow'), ''.join(cards)))

def band(s, bid):
    m = re.search(r'<div class="hBand[^"]*" id="%s">' % re.escape(bid), s)
    if not m: return None, s
    nxt = re.search(r'<div class="hBand[^"]*" id="[a-z]+">|<div class="hGrp" id="grp[A-Za-z]+">|<div class="h2wrap"><p class="hFootX"|<!--home-v2-end-->', s[m.end():])
    end = m.end() + nxt.start() if nxt else len(s)
    return s[m.start():end], s[:m.start()] + s[end:]

def group(gid, kicker, title):
    return '<div class="hGrp" id="%s"><div class="h2wrap"><p class="hGrpK">%s</p><p class="hGrpT">%s</p></div></div>' % (gid, E(kicker), E(title))

def tiles_from_pills(sec, title, href, icn, line):
    links = re.findall(r'<a[^>]+href="(/[^"]+)"[^>]*>(.*?)</a>', sec, re.S)
    n = len(links)
    links = [(u, re.sub(r'<[^>]+>', '', t).strip()) for u, t in links]
    links = [(u, t) for u, t in links if t and '→' not in t and not t.lower().startswith('all ')]
    ex = ', '.join(t for u, t in links[:3])
    return '<a class="hMini" href="%s">%s<b>%s</b><small>%s</small><span>%s%s</span></a>' % (href, ic(icn), E(title), E(line), E(('%d in all – e.g. ' % n) if n else ''), E(ex))

def near_d(sec):
    if not sec: return ''
    return '<details class="hNearD"><summary><span>%s</span><b>The 24 picks closest to you</b><small>Share your location or move the map – they re-sort by distance.</small></summary>%s</details>' % (ic('locate'), sec)

def run():
    s = open(P, encoding='utf8').read()
    start = s.find('<div class="hBand" id="go">')
    if start < 0: start = s.find('<div class="hGrp" id="grpDiscover">')
    if start < 0: print('home_v2: discover group not found'); return 0
    # the end of the home blocks: just before the footer wrap after "about"
    endm = re.search(r'<!--home-v2-end-->', s)
    if endm: end = endm.start()
    else:
        ab = re.search(r'<div class="hBand[^"]*" id="about">', s)
        if not ab: print('home_v2: about band not found'); return 0
        e2 = s.find('</section></div></div>', ab.end())
        if e2 < 0: print('home_v2: end of about band not found'); return 0
        end = e2 + len('</section></div></div>')
    body = s[start:end]
    nd = re.search(r'<details class="hNearD".*?</details>', body, re.S)
    src = nd.group(0) if nd else body
    near = re.search(r'<section class="hNear" id="near">.*?</section>\s*(?=<div class="hBand|<div class="hGrp|<details|</details>|$)', src, re.S)
    nearsec = near.group(0) if near else ''
    if nd: body = body.replace(nd.group(0), '')
    elif near: body = body.replace(near.group(0), '')
    B = {}
    for bid in ('go', 'picks', 'countries', 'sealife', 'exceptional', 'towns', 'plantrip', 'today', 'butler', 'guides', 'knowhow', 'swimguides', 'areas', 'daily', 'about', 'learnx'):
        b, body = band(body, bid); B[bid] = b

    # the ranking/season pills inside "countries" become one tile in Learn
    rk = ''
    if B.get('countries'):
        m = re.search(r'<section class="hSec">\s*<div class="hSecH">\s*(?:<div>)?\s*<h2[^>]*>(?:<svg[^>]*><use[^>]*/></svg>)?\s*Rankings and seasons.*?</section>', B['countries'], re.S)
        if m:
            rk = tiles_from_pills(m.group(0), 'Rankings and seasons', '/rankings', 'chart', 'Cleanest water, best months, record places – ranked from open data.')
            B['countries'] = B['countries'].replace(m.group(0), '')
    sg = ''
    if B.get('swimguides'):
        sg = tiles_from_pills(B['swimguides'], 'Swim and water-sports guides', '/guides/', 'book', 'Town by town: swim spots, prices, opening times and rental.')
    learnx = B.get('learnx') if (B.get('learnx') and not rk and not sg) else '<div class="hBand" id="learnx"><div class="h2wrap"><section class="hSec hMiniS"><div class="hMiniG">%s%s<a class="hMini" href="/water-know-how">%s<b>Water know-how</b><small>Rip currents, cold water, stings, algae – short and practical.</small><span>Read before you go in.</span></a><a class="hMini" href="/browse">%s<b>Everything A–Z</b><small>Every place, guide and ranking on one page.</small><span>For the ones who know what they want.</span></a></div></section></div></div>' % (rk, sg, ic('shield'), ic('list'))
    order = [doors(), group('grpDiscover', 'This month', 'What is at its best right now – picks for this month and the animals that are around.'),
             B.get('picks') or '', near_d(nearsec), B.get('sealife') or '', exceptional(),
             group('grpPlaces', 'Destinations', 'Where to stay by the water, and every country as a guide.'), B.get('towns') or '', B.get('countries') or '',
             group('grpPlan', 'Plan and stay safe', 'Collect ideas into a trip, check today at the water and know the risks.'), B.get('plantrip') or '', B.get('today') or '', B.get('butler') or '',
             group('grpLearn', 'Learn', 'Guides by place and season, and the know-how that keeps a water day safe.'), B.get('guides') or '', B.get('knowhow') or '', learnx,
             group('grpMore', 'Every day', 'A puzzle, a place and fresh season picks – and why DipMapper exists.'), B.get('daily') or '', B.get('about') or '']
    # drop the old group headers left in body
    rest = re.sub(r'<div class="hGrp" id="grp[A-Za-z]+"><div class="h2wrap">.*?</div></div>', '', body, flags=re.S).strip()
    new = ''.join(order) + rest + '<!--home-v2-end-->'
    t = s[:start] + new + s[end + (len('<!--home-v2-end-->') if endm else 0):]
    if t != s: open(P, 'w', encoding='utf8').write(t)
    print('home_v2: %d bands in order, %d leftover chars' % (sum(1 for x in order if x), len(rest)))
    return 1
if __name__ == '__main__': run()
