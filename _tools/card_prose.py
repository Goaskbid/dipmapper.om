"""DipMapper 24.9.41 – longer, useful card texts. Every card on the site that points to one of the 1,000 curated experiences
(/pick-…) gets a second paragraph: when it is at its best and what that means this month, where it is, and two practical
pieces of advice for that kind of experience, picked per place from larger pools so neighbouring cards differ. Facts come only
from picks.json; the advice is general and true for the kind of experience. Idempotent (paragraph marked data-cp).
Usage: python3 _tools/card_prose.py [repo]"""
import datetime as dt, glob, html, json, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
sys.path.insert(0, os.path.join(R, '_tools'))
from curate_osm import KTIP
from atlas_prose import TIPS
E = lambda s: html.escape(str(s), quote=False)
MN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
EXTRA = {
 'aquarium': ['Feeding times are the liveliest moments – check the day’s schedule at the entrance and plan the visit around one.', 'Weekday mornings outside school holidays are the quietest; rainy weekends are the busiest.', 'Tunnels and big tanks look best from a few steps back, where you see the whole shoal move.', 'Many aquariums run conservation and rescue programmes; the talks behind the scenes are often worth the small extra fee.', 'Flash photography stresses animals and bounces off the glass – switch it off.', 'Allow two to three hours; most visitors underestimate how long they stay at the jellyfish.', 'Online tickets are often cheaper and skip the queue.', 'Touch pools are for gentle hands only – wet two fingers, never lift an animal.'],
 'wildlife': ['Animals keep their own schedule: a good operator tells you honestly what was seen in the last days.', 'Bring binoculars and a windproof layer – it is always colder on the water than on the quay.', 'Calm seas mean better sightings and fewer seasick passengers; morning trips are often smoother.', 'Responsible boats keep their distance and switch engines to neutral near animals; choose an operator that follows the local code.', 'Sit low and near the middle of the boat if you get seasick, and keep your eyes on the horizon.', 'A telephoto lens or phone zoom helps, but the best moments are often the ones you simply watch.', 'Many trips offer a free second go if nothing is seen – ask before you book.', 'Respect closed areas during breeding seasons; a few metres matter to a nesting bird or a resting seal.'],
 'glass': ['Sit on the shaded side of the glass – reflections from the sun make the view much harder.', 'Calm, sunny days give the clearest view; after storms the water is often cloudy.', 'Some boats add a short snorkel stop – bring swimwear just in case.', 'Children love it: no swimming needed, and the fish come right under your feet.']}
def pool(a):
    a = (a or '').lower()
    if 'aquarium' in a: return EXTRA['aquarium']
    if any(w in a for w in ('whale', 'seal', 'dolphin', 'seabird', 'wildlife', 'turtle', 'shark', 'bird', 'salmon', 'biolumin')): return EXTRA['wildlife']
    if 'glass' in a: return EXTRA['glass']
    if 'waterfall' in a: return TIPS['waterfall']
    if 'lagoon' in a: return TIPS['lagoon']
    if 'fjord' in a: return TIPS['fjord']
    if 'snorkel' in a or 'div' in a or 'wreck' in a: return KTIP['dive-site']
    if 'kayak' in a or 'raft' in a or 'paddle' in a or 'canoe' in a: return KTIP['paddle-row']
    if 'water park' in a or 'surf park' in a: return KTIP['waterpark']
    if 'thermal' in a or 'sauna' in a or 'hot spring' in a or 'onsen' in a: return KTIP['thermal']
    if 'cruise' in a or 'ferry' in a or 'boat' in a: return KTIP['ferry']
    if 'surf' in a: return KTIP['surf']
    if 'wind' in a or 'kite' in a: return KTIP['kite-wind']
    if 'ice' in a: return KTIP['ice']
    return KTIP['swim']
def h(s):
    v = 0
    for c in s: v = (v * 31 + ord(c)) & 0xffffffff
    return v
def months(se):
    se = (se or '').lower()
    if 'all year' in se or 'year-round' in se or 'year round' in se: return list(range(12))
    out = []
    for i, m in enumerate(MN):
        if m.lower()[:3] in se: out.append(i)
    if len(out) == 2 and re.search(r'(?i)\b%s\w*\s*(to|–|-)\s*%s' % (MN[out[0]][:3], MN[out[1]][:3]), se):
        a, b = out; out = list(range(a, b + 1)) if a <= b else list(range(a, 12)) + list(range(0, b + 1))
    return out
USED = set()   # 24.9.70: a tip appears once per page – never the same advice on every card
def story(p):
    # 24.9.70: only what the card does not already show. The month chips and the place line carry season and location,
    # so those sentences are gone; general advice appears once per page at most.
    k = h(p['id']); L = [t for t in pool(p.get('a')) if t not in USED]
    if L:
        t = L[k % len(L)]; USED.add(t); return t
    return ''
def story_old(p):
    k = h(p['id']); L = pool(p.get('a')); out = []
    ms = months(p.get('se')); now = dt.date.today().month - 1
    if len(ms) == 12: out.append(['It works all year round, so it fits any trip.', 'Any month will do – this one does not depend on a season.'][k % 2])
    elif ms:
        S = set(ms); starts = [m for m in ms if (m - 1) % 12 not in S]
        if len(starts) == 1:
            a = starts[0]; b = a
            while (b + 1) % 12 in S: b = (b + 1) % 12
            rng = MN[a] + (' to ' + MN[b] if b != a else '')
        else: rng = ', '.join(MN[m] for m in ms[:-1]) + ' and ' + MN[ms[-1]]
        out.append(['The best months are %s.' % rng, 'It is at its best from %s.' % rng, 'Plan for %s – that is when it shines.' % rng][k % 3] if ' to ' in rng else 'The best months are %s.' % rng)
    where = p.get('ar') or p.get('g')
    if where and p.get('c') and p.get('c') not in where: where += ', ' + p['c']
    if where: out.append(['You will find it in %s.' % where, 'It lies in %s.' % where][(k >> 4) % 2])
    if L:
        k2 = h(p['id'][::-1] + str(p.get('la'))); a = k2 % len(L); b = (a + 1 + (k2 >> 9) % max(1, len(L) - 1)) % len(L)
        W = lambda t: set(re.findall(r'[a-z]{5,}', t.lower()))
        for i in range(len(L)):
            c = (b + i) % len(L)
            if c != a and len(W(L[a]) & W(L[c])) < 2: b = c; break
        out.append(L[a])
        if b != a: out.append(L[b])
    return ' '.join(out)
RANKF = {'ranking-thermal-bath-countries': lambda a: any(w in a.lower() for w in ('thermal', 'sauna', 'hot spring', 'onsen')),
         'ranking-aquarium-countries': lambda a: 'aquarium' in a.lower(),
         'ranking-wildlife-trip-countries': lambda a: any(w in a.lower() for w in ('whale', 'seal', 'dolphin', 'bird', 'wildlife', 'turtle', 'shark', 'salmon')),
         'ranking-water-nature-by-country': lambda a: any(w in a.lower() for w in ('waterfall', 'lagoon', 'fjord', 'lake', 'cave')),
         'ranking-countries-most-water-experiences': lambda a: True}
def run():
    P = {p['id']: p for p in json.load(open(os.path.join(R, 'picks.json'), encoding='utf8')) if p.get('id')}
    pages = cards = 0
    for f in glob.glob(os.path.join(R, '*.html')) + glob.glob(os.path.join(R, '*', '*.html')) + glob.glob(os.path.join(R, 'curated', '*', '*.html')):
        rel = os.path.relpath(f, R)
        if rel.startswith(('_tools', 'sx', 'vendor', 'pick', 'p' + os.sep)): continue
        s0 = s = open(f, encoding='utf8').read()
        USED.clear(); s = re.sub(r'<p class="dmMore" data-cp="1">.*?</p>', '', s, flags=re.S)
        if '/pick-' not in s and not os.path.basename(rel).startswith('ranking-'): continue
        def sub(m):
            nonlocal cards
            art = m.group(0)
            if 'data-cp="1"' in art: return art
            if 'dsrV' in art or 'class="dsr' in art or re.match(r'<article class="(spot cuS|hlC|ehC|evC|tpC)', art): return art   # 24.9.43: links in plan rows are not the card's own experience
            mm = re.search(r'href="/(?:p/)?pick-([a-z0-9-]+)"', art)
            p = P.get(mm.group(1)) if mm else None
            if not p: return art
            t = story(p)
            if not t: return art
            cards += 1
            return art[:-10] + '<p class="dmMore" data-cp="1">%s</p></article>' % E(t)
        s = re.sub(r'<article\b(?:(?!</article>).)*?href="/(?:p/)?pick-[a-z0-9-]+"(?:(?!</article>).)*</article>', sub, s, flags=re.S)
        def sub_li(m):   # country pages: <li class="card"> – the paragraph goes right after the short "why" line
            nonlocal cards
            li = m.group(0)
            if 'data-cp="1"' in li: return li
            mm = re.search(r'href="/(?:p/)?pick-([a-z0-9-]+)"', li); p = P.get(mm.group(1)) if mm else None
            if not p: return li
            t = story(p); k = li.find('</p>', li.find('class="why"'))
            if not t or k < 0: return li
            cards += 1
            return li[:k + 4] + '<p class="dmMore" data-cp="1">%s</p>' % E(t) + li[k + 4:]
        s = re.sub(r'<li class="card"(?:(?!</li>).)*?</li>', sub_li, s, flags=re.S)
        # ranking pages: each country bar names its best places of that kind
        if os.path.basename(rel).startswith('ranking-'):
            flt = RANKF.get(os.path.basename(rel)[:-5])
            if flt:
                byc = {}
                for q in sorted(P.values(), key=lambda q: -(q.get('s') or 0)):
                    if flt(q.get('a', '')): byc.setdefault(q.get('c', ''), []).append(q)
                s = re.sub(r'<small class="rkX">.*?</small>', '', s)
                def bar(m):
                    nonlocal cards
                    L = byc.get(html.unescape(m.group(2)), [])[:3]
                    if not L: return m.group(0)
                    cards += 1
                    return m.group(1) + m.group(2) + '<small class="rkX">%s</small>' % E(', '.join(q['n'] for q in L))
                s = re.sub(r'(<span class="rkL"><img class="rkF"[^>]*>)([^<]+)', bar, s)
        if s != s0: open(f, 'w', encoding='utf8').write(s); pages += 1
    print('card prose: %d cards on %d pages got a second paragraph' % (cards, pages)); return cards
if __name__ == '__main__': run()
