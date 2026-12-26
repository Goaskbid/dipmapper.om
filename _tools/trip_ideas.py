"""DipMapper 24.9.63 – trip ideas that come from real overlaps, per destination.

For every town page: what can you combine, and in which month? Only things we hold with a place and a season are used:
  * wildlife watching places within 150 km (Sea Life register, wildlife-data.js – seasons with sources),
  * in-water encounters within 300 km (water/encounters.json),
  * sky events at this exact place in the next 12 months and its Milky Way and aurora seasons (water/sky/sky.json).
A month is suggested only where at least two different experiences overlap. Nothing is invented: no hotel, no price, no promise.
Renders "When it all comes together" between <!--dm-ideas--> markers. Idempotent. Usage: python3 _tools/trip_ideas.py [repo]"""
import datetime as dt, html, json, math, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
P = lambda *a: os.path.join(R, *a)
E = lambda s: html.escape(str(s), quote=True)
MF = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
def ic(n): return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg>' % n
def km(a, b, c, d):
    p = math.pi / 180; x = math.sin((c - a) * p / 2); y = math.sin((d - b) * p / 2)
    return 12742 * math.asin(math.sqrt(x * x + math.cos(a * p) * math.cos(c * p) * y * y))
GIC = {'Whales': 'whale', 'Dolphins': 'dolphin', 'Seals': 'seal', 'Sharks': 'shark', 'Turtles': 'turtle', 'Birds': 'bird', 'Fish': 'fish'}

def load_watch():
    s = open(P('wildlife-data.js'), encoding='utf8').read()
    j = json.loads(s[s.find('{'):s.rfind('}') + 1])
    out = []
    for e in j.get('encounters', []):
        if e.get('lat') is None or not e.get('months'): continue
        g = e.get('group') or ''
        out.append({'n': e['title'], 'la': e['lat'], 'lo': e['lon'], 'mo': set(e['months']), 'k': 'watch', 'ic': next((v for k, v in GIC.items() if k.lower() in g.lower()), 'binoculars'),
                    'u': '/wildlife-calendar#' + e['id'], 'why': e.get('season_text') or ''})
    return out

def run():
    towns = json.load(open(P('water', 'kg', 'towns.json'), encoding='utf8'))
    watch = load_watch()
    enc = json.load(open(P('water', 'encounters.json'), encoding='utf8'))['items']
    sky = json.load(open(P('water', 'sky', 'sky.json'), encoding='utf8'))['towns']
    today = dt.date.today()
    ch = []; n_ideas = 0
    for k, t in towns.items():
        f = P(k + '.html')
        if t.get('la') is None or not os.path.exists(f): continue
        la, lo = t['la'], t['lo']; items = []
        for w in watch:
            d = km(la, lo, w['la'], w['lo'])
            if d <= 150: items.append(dict(w, d=d))
        for e in enc:
            if not e['cc'] or not e['months'] or e['flag'] in ('restricted', 'captive'): continue
            d = km(la, lo, e['la'], e['lo'])
            if d <= 300: items.append({'n': e['name'], 'la': e['la'], 'lo': e['lo'], 'mo': set(e['months']), 'k': 'enc', 'ic': 'mask', 'u': '/wildlife-encounters#' + e['id'], 'd': d, 'why': ''})
        s = sky.get(k) or {}
        for ev in s.get('events', []):
            if not ev.get('hi'): continue
            dd = dt.date.fromisoformat(ev['d'][:10])
            if (dd - today).days > 366: continue
            items.append({'n': ev['txt'].split(' – ')[0] + ' (%d %s)' % (dd.day, MF[dd.month - 1][:3]), 'la': la, 'lo': lo, 'mo': {dd.month}, 'k': 'sky', 'ic': 'moon', 'u': '/%s#night-sky-here' % k, 'd': 0, 'why': '', 'once': dd.year})
        if s.get('mw'): items.append({'n': 'Milky Way core season', 'la': la, 'lo': lo, 'mo': set(s['mw']), 'k': 'sky', 'ic': 'star', 'u': '/%s#night-sky-here' % k, 'd': 0, 'why': ''})
        if s.get('aurora') in ('frequent', 'regular'):
            items.append({'n': 'Aurora season', 'la': la, 'lo': lo, 'mo': {9, 10, 11, 12, 1, 2, 3} if la >= 0 else {3, 4, 5, 6, 7, 8, 9}, 'k': 'sky', 'ic': 'sparkle', 'u': '/%s#night-sky-here' % k, 'd': 0, 'why': ''})
        # de-duplicate by name, keep nearest
        seen = {}
        for it in sorted(items, key=lambda x: x['d']):
            seen.setdefault(it['n'].lower(), it)
        items = list(seen.values())
        score = []
        for m in range(1, 13):
            av = [it for it in items if m in it['mo']]
            kinds = len({it['k'] for it in av})
            if len(av) >= 2 and (kinds >= 2 or len(av) >= 3): score.append((kinds * 10 + len(av), m, av))
        score.sort(key=lambda x: (-x[0], (x[1] - today.month) % 12))
        blk = ''
        if score:
            best = score[:2]; n_ideas += 1
            cards = []
            for _, m, av in best:
                av = sorted(av, key=lambda x: ({'enc': 0, 'watch': 1, 'sky': 2}[x['k']], x['d']))[:7]
                li = ''.join('<li>%s <a href="%s">%s</a>%s</li>' % (ic(it['ic']), E(it['u']), E(it['n']), (' <small>%d km</small>' % round(it['d'])) if it['d'] >= 5 else '') for it in av)
                trip = json.dumps([[it['n'], it['u'], it['la'], it['lo']] for it in av], ensure_ascii=False)
                kinds = sorted({it['k'] for it in av})
                lead = {('enc', 'sky', 'watch'): 'animals in the water, wildlife from shore and the night sky in one trip',
                        ('enc', 'sky'): 'time in the water with wild animals by day, the night sky after dark',
                        ('enc', 'watch'): 'in-water encounters and wildlife watching in the same weeks',
                        ('sky', 'watch'): 'wildlife by day and a sky event at night',
                        ('enc',): 'several in-water encounters within reach', ('watch',): 'several wildlife seasons at once', ('sky',): 'a string of sky events'}.get(tuple(kinds), '')
                cards.append('<article class="idC"><h3>%s %s <small>%s</small></h3><ul>%s</ul><p class="hlL"><button type="button" class="dmTrip dsrTrip" data-trip-items="%s">%s Put all of it in my trip</button></p></article>' % (ic('calendar'), MF[m - 1], E(lead), li, E(trip), ic('plus')))
            blk = ('<!--dm-ideas--><section class="tbox w dmIdeas" id="trip-ideas" data-dm-section="Overview"><h2><span class="dmI">%s</span>When it all comes together: trip ideas for %s</h2>'
                   '<p>The months when several experiences around %s overlap – wildlife seasons, encounters in the water and the sky above. Built from the seasons and dates on each linked page; animals are wild and skies can be cloudy.</p>'
                   '<div class="idG">%s</div></section><!--/dm-ideas-->') % (ic('suitcase'), E(t['name']), E(t['name']), ''.join(cards))
        s0 = open(f, encoding='utf8').read()
        s1 = re.sub(r'<!--dm-ideas-->.*?<!--/dm-ideas-->', '', s0, flags=re.S)
        if blk:
            m = re.search(r'<!--dm-enc-->|<!--dm-sky-->|<section class="tbox w dmNearby"|</main>', s1)
            if m: s1 = s1[:m.start()] + blk + s1[m.start():]
        if s1 != s0: open(f, 'w', encoding='utf8').write(s1); ch.append(k + '.html')
    print('trip ideas: %d towns with ideas, %d files' % (n_ideas, len(ch)))
    return ch

if __name__ == '__main__':
    run()
