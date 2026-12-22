"""DipMapper 24.9.48 – hand-written introductions on the hub pages: a kicker, a title, a short live fact line bound to the page's own
map records, and four knowledge cards with icons. Text lives in intro_texts.py; idempotent between <!--dmIntro--> markers.
Usage: python3 _tools/intro_build.py [repo]"""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from intro_texts import T
R = sys.argv[1] if len(sys.argv) > 1 else '.'
E = lambda s: html.escape(str(s), quote=False)
RX = re.compile(r'<!--dmIntro-->.*?<!--/dmIntro-->', re.S)

def facts(s):
    m = re.search(r'<section class="dmTabMap[^"]*" data-src="([^"]+)"', s)
    if not m: return ''
    try: d = json.load(open(os.path.join(R, m.group(1).lstrip('/').split('?')[0]), encoding='utf8'))
    except Exception: return ''
    pts = d.get('pts') or []
    if not pts: return ''
    cc = {p[7] for p in pts if len(p) > 7 and p[7]}
    mo = [p[6] for p in pts if len(p) > 6 and p[6]]
    out = ['<b>%s</b> on the map' % format(len(pts), ',')]
    if cc: out.append('<b>%d</b> %s' % (len(cc), 'country' if len(cc) == 1 else 'countries'))
    if mo: out.append('<b>%d</b> with a known best season' % len(mo))
    return '<p class="inF">' + ' · '.join(out) + '</p>'

def block(f, s):
    k, t, cards = T[f]
    c = ''.join('<article class="inC"><span class="inI"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg></span><h3>%s</h3><p>%s</p></article>' % (i, E(h), E(p)) for i, h, p in cards)
    return ('<!--dmIntro--><section class="dmIntro" aria-label="%s"><div class="inH"><span class="inK">%s</span><h2>%s</h2>%s</div><div class="inG">%s</div></section><!--/dmIntro-->'
            % (E(t), E(k), E(t), facts(s), c))

def run():
    n = 0
    for f in T:
        p = os.path.join(R, f)
        if not os.path.exists(p): continue
        s = open(p, encoding='utf8').read(); s0 = s
        s = RX.sub('', s)
        b = block(f, s)
        m = re.search(r'<section class="dmTabMap.*?</section>', s, re.S)
        if m:
            at = m.end()
            n2 = re.match(r'\s*<nav class="dmPlSw".*?</nav>', s[at:], re.S)
            if n2: at += n2.end()
        else:
            mm = re.search(r'<main[^>]*>', s)
            if not mm: continue
            at = mm.end()
        s = s[:at] + b + s[at:]
        if s != s0: open(p, 'w', encoding='utf8').write(s); n += 1
    # one breadcrumb per page: where a hero carries the generic crumb and the section crumb (Home › Places › …), keep the latter
    import glob
    for p in glob.glob(os.path.join(R, '*.html')):
        s = open(p, encoding='utf8').read()
        if s.count('class="dmCrumb"') < 2: continue
        s2 = re.sub(r'<nav class="dmCrumb" aria-label="Breadcrumb">(?:(?!</nav>).)*</nav>(?=(?:(?!</section>).)*<nav class="dmCrumb")', '', s, count=1, flags=re.S)
        if s2 != s: open(p, 'w', encoding='utf8').write(s2); n += 1
    # beach towns: festivals of a month listed once (towns merged), eight shown, the rest one tap away
    p = os.path.join(R, 'waterfront-towns.html')
    if os.path.exists(p):
        s = open(p, encoding='utf8').read(); s0 = s
        def month(m):
            body = m.group(2)
            if 't63More' in body: return m.group(0)
            items = re.findall(r'<li>(.*?)</li>', body, re.S); seen = {}; order = []
            for it in items:
                nm = re.search(r'<b>(.*?)</b>', it); nm = nm.group(1) if nm else it
                if nm in seen:
                    t = re.search(r'<small>([^<·]*)', it); t = t.group(1).strip() if t else ''
                    if t: seen[nm] = re.sub(r'<small>([^<·]*)', lambda g: '<small>' + g.group(1).rstrip() + ' · ' + t + ' ', seen[nm], count=1)
                    continue
                seen[nm] = it; order.append(nm)
            li = ['<li>%s</li>' % seen[k] for k in order]
            if len(li) > 8: li = li[:8] + ['<li class="t63More"><details><summary>%d more festivals this month</summary><ul>%s</ul></details></li>' % (len(li) - 8, ''.join(li[8:]))]
            return '<ul class="t63FM" data-m="%s" hidden>%s</ul>' % (m.group(1), ''.join(li))
        s = re.sub(r'<ul class="t63FM" data-m="(\d+)" hidden>(.*?)</ul>(?!</details>)', month, s, flags=re.S)
        if s != s0: open(p, 'w', encoding='utf8').write(s); n += 1
    n += hub_cards()
    print('intro_build: %d hub pages' % n); return n

ICK = [('sup-|kayak|raft', 'kayak'), ('boat|sail|ferry|cruise', 'boat'), ('div|scuba|snorkel', 'mask'), ('surf|kite', 'surf'), ('zurich|meilen|lake', 'drop'),
       ('whale', 'whale'), ('aquari', 'fish'), ('thermal|sauna|warm', 'spa'), ('beach|swim', 'beach'), ('park', 'swim'), ('visa', 'suitcase'), ('month|season|calendar', 'calendar'),
       ('town|rhodes|miami|rostock|palma', 'city'), ('', 'star')]
def hub_cards():
    """Guides that the old home page listed as pills now live as described cards on their hub (/guides/, /rankings), so the
    home page can show one tile per hub without any page losing its way in."""
    try: M = json.load(open(os.path.join(R, '_tools', 'home-moved.json'), encoding='utf8'))
    except Exception: return 0
    k = 0
    for key, hub, title, lead in (('guides', 'guides/index.html', 'Town, lake and sport guides', 'Hand-written guides for single towns, lakes and sports – where to swim, rent, learn and eat.'),
                                  ('rankings', 'rankings.html', 'More lists and seasons', 'Ranked lists by activity and the season guides that go with them.')):
        p = os.path.join(R, hub)
        if not os.path.exists(p): continue
        s = open(p, encoding='utf8').read(); s0 = s
        s = re.sub(r'<!--dmHubC-->.*?<!--/dmHubC-->', '', s, flags=re.S)
        have = set(re.findall(r'href="(/[^"#?]*)"', s))
        cards = []
        for u, t in M.get(key, []):
            if u in have or u.rstrip('/') in have: continue
            f = os.path.join(R, u.strip('/') + '.html')
            if not os.path.exists(f): continue
            d = re.search(r'<meta name="description" content="([^"]*)"', open(f, encoding='utf8').read())
            d = html.unescape(d.group(1)) if d else ''
            d = d.split('. ')[0].rstrip('.') + '.' if d else ''
            if len(d) > 150: d = d[:147].rsplit(' ', 1)[0] + ' …'
            t = html.unescape(t).replace('→', '').strip()
            icn = next(i for kk, i in ICK if re.search(kk, (u + ' ' + t).lower()))
            cards.append('<a class="hbC" href="%s"><span class="inI"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg></span><b>%s</b><small>%s</small></a>' % (E(u), icn, E(t), E(d)))
        if cards:
            blk = '<!--dmHubC--><section class="dmIntro dmHubC" aria-label="%s"><div class="inH"><h2>%s</h2><p class="inF">%s</p></div><div class="hbG">%s</div></section><!--/dmHubC-->' % (E(title), E(title), E(lead), ''.join(cards))
            at = s.rfind('<section class="khS dmFb"')
            if at < 0: at = s.rfind('</main>')
            if at > 0: s = s[:at] + blk + s[at:]
        if s != s0: open(p, 'w', encoding='utf8').write(s); k += 1
    return k

if __name__ == '__main__': run()
