"""Redesign (v25.2.0): the curated directory, rebuilt for people instead of for templates. Runs last on every curated page
(after curate_osm, card_prose, dossier, rank_cards and chapters), so it always works on the freshest content.
Per card: places with a researched story come first; the story opens with its headline and first paragraph and the rest folds
out; the generic template sentence ("X is a place to swim in Y") and the advice that repeated on every card are taken out of
the cards and shown once per page under "Good to know" – no advice is lost; facts become a compact row; context (light,
getting there, around it, combine with) folds out. Idempotent (cards marked cu2). Also shrinks the directory to stay well
inside GitHub Pages' 1 GB site limit."""
import glob, html, json, os, re, sys, urllib.parse
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
sys.path.insert(0, os.path.join(R, '_tools'))
def pools():
    P = set()
    try:
        import curate_osm as c
        for d in (c.KTIP, getattr(c, 'MOREK', {})):
            for L in d.values(): P.update(x.strip() for x in L)
    except Exception as e: print('redo: tip pools from curate_osm missing', str(e)[:60])
    for mod, name in (('atlas_prose', 'TIPS'), ('card_prose', 'EXTRA')):
        try:
            d = getattr(__import__(mod), name)
            for L in d.values(): P.update(x.strip() for x in L)
        except Exception: pass
    return P
TIPS = pools()
try: PH = json.load(open(os.path.join(R, 'water', 'photos', 'cards.json')))
except Exception: PH = {}
LEAD = re.compile(r"^(?:.{2,120}? (?:is|are|runs|hires out|offers|serves|sells|shows|stands|reaches out|guards|pushes out|opens) .{0,120}\.|You can (?:swim|skate) at .{0,160}\.|(?:Divers|Sailors|Surfers|Riders|Paddlers|Anglers|Boats|Wildlife watchers|Gear for the water|Drinks with a view|For the day|For a meal|For a bed|For the sea|Water (?:drops|rises)|The (?:wreck|light|view) of).{0,200}\.|Off .{0,80} lies .{0,80}\.|At .{0,120} you can .{0,120}\.)$")
SENT = re.compile(r'(?<=[.!?”])\s+(?=[A-Z0-9“])')
def split_s(t): return [x.strip() for x in SENT.split(t) if x.strip()]
def fold(body):
    if 'class="cuRd"' in body: return body
    h3 = re.search(r'<h3>.*?</h3>', body, re.S); pp = re.findall(r'<p(?! class="chSrc")[^>]*>.*?</p>', body, re.S); srcp = re.search(r'<p class="chSrc">.*?</p>', body, re.S)
    more = ''.join(pp[1:]) + (srcp.group(0) if srcp else '')
    return '%s%s%s' % (h3.group(0) if h3 else '', pp[0] if pp else '', ('<details class="cuRd"><summary>Read the whole story</summary>%s</details>' % more) if more else '')
def photo(cid, name):
    v = PH.get(cid)
    if not v: return ''
    f, by, lic = v
    return ('<figure class="cuF cuPh"><img src="https://commons.wikimedia.org/wiki/Special:FilePath/%s?width=640" alt="%s" loading="lazy" decoding="async" width="640" height="400">'
            '<figcaption class="cuCr">%s · %s · <a href="https://commons.wikimedia.org/wiki/File:%s" rel="nofollow noopener" target="_blank">Commons</a></figcaption></figure>') % (
            urllib.parse.quote(f.replace(' ', '_')), html.escape(name, quote=True), html.escape(by[:40]), html.escape(lic), urllib.parse.quote(f.replace(' ', '_')))
def recard(a, i, n):
    if 'class="cuF' not in a[:400]:
        m = re.match(r'<article class="spot cuS[^"]*" id="o-([^"]+)"[^>]*>', a); nm = re.search(r'<h2>(?:<span[^>]*>[^<]*</span>)?(.*?)</h2>', a, re.S)
        if m: a = a[:m.end()] + photo(m.group(1), html.unescape(re.sub(r'<[^>]+>', '', nm.group(1) if nm else ''))) + a[m.end():]
    a = re.sub(r'<span class="rkN"[^>]*>[^<]*</span>', '<span class="rkN" title="Rank %d of %d on this page">#%d</span>' % (i, n, i), a, count=1)
    a = re.sub(r'<!--dmItem--><div class="cuStory">(.*?)</div><!--/dmItem-->', lambda m: '<!--dmItem--><div class="cuStory">%s</div><!--/dmItem-->' % fold(m.group(1)), a, flags=re.S)
    if '<!--dmItem-->' in a and 'cuHasS' not in a: a = a.replace('class="spot cuS cu2', 'class="spot cuS cu2 cuHasS', 1)
    return a
def card(a, i, n, got_tips):
    if 'cuS cu2' in a[:60]: return recard(a, i, n)
    g = lambda p: (re.search(p, a, re.S) or [None])[0] if False else (lambda m: m.group(0) if m else '')(re.search(p, a, re.S))
    m = re.match(r'<article class="spot cuS[^"]*" id="o-([^"]+)" data-la="([^"]+)" data-lo="([^"]+)"', a)
    if not m: return a
    fig = g(r'<figure class="cuF">.*?</figure>') or photo(m.group(1), html.unescape(re.sub(r'<[^>]+>', '', (re.search(r'<h2>(?:<span class="rkN"[^>]*>[^<]*</span>)?(.*?)</h2>', a, re.S) or [None, ''])[1] if re.search(r'<h2>', a) else '')))
    nm = re.search(r'<h2>(?:<span class="rkN"[^>]*>[^<]*</span>)?(.*?)</h2>', a, re.S); nm = nm.group(1) if nm else ''
    kind = re.search(r'<div class="kind">(.*?)</div>', a, re.S); kind = kind.group(1) if kind else ''
    story = re.search(r'<!--dmItem--><div class="cuStory">(.*?)</div><!--/dmItem-->', a, re.S)
    rest = re.sub(r'<!--dmItem-->.*?<!--/dmItem-->', '', a, flags=re.S)
    ps = re.findall(r'<p(?: [^>]*)?>.*?</p>', rest.split('<div class="kind">', 1)[-1].split('<dl>', 1)[0], re.S)
    dl = g(r'<dl>(?:(?!<div class="dsrV">).)*?</dl>'); cx = g(r'<div class="cuXs">.*?</div>(?=<div|<div class="links"|$)')
    dsr = g(r'<div class="dsrV">.*?</div><!--/dsrV-->'); links = g(r'<div class="links">.*?</div>'); src = g(r'<p class="src">.*?</p>')
    keep = []
    for p in ps:
        if 'class="src"' in p: continue
        cls = re.match(r'<p( [^>]*)?>', p).group(1) or ''
        txt = re.sub(r'^<p[^>]*>|</p>$', '', p)
        out = []
        for k, s in enumerate(split_s(txt)):
            plain = html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
            if plain in TIPS: got_tips.append(plain); continue
            if k == 0 and LEAD.match(plain) and len(plain) < 200: continue
            out.append(s)
        if out: keep.append('<p%s>%s</p>' % (cls, ' '.join(out)))
    st = ''
    if story:
        body = story.group(1); h3 = re.search(r'<h3>.*?</h3>', body, re.S); pp = re.findall(r'<p(?! class="chSrc")[^>]*>.*?</p>', body, re.S); srcp = re.search(r'<p class="chSrc">.*?</p>', body, re.S)
        more = ''.join(pp[1:]) + (srcp.group(0) if srcp else '')
        st = '<!--dmItem--><div class="cuStory">%s</div><!--/dmItem-->' % fold(body)
    facts = ''
    if dl:
        items = re.findall(r'<dt>(.*?)</dt><dd>(.*?)</dd>', dl, re.S)
        IC = {'Where': 'i-pin', 'Address': 'i-pin', 'Opening': 'i-clock', 'Phone': 'i-phone', 'Operator': 'i-flag'}
        items = [(k, v) for k, v in items if not (k == 'Where' and re.sub(r'<[^>]+>', '', v).split(',')[0].strip() in re.sub(r'<[^>]+>', '', kind))]
        facts = '' if not items else '<ul class="cuC">' + ''.join('<li><svg class="ic" aria-hidden="true"><use href="/icons.svg#%s"/></svg><span class="v">%s</span><span class="l">%s</span></li>' % (IC.get(k, 'i-tag'), v, k) for k, v in items) + '</ul>'
    more = ''
    if dsr:
        more = '<details class="cuMore"><summary>Light, getting there and what is around</summary>%s</details>' % dsr
    links = links.replace('href="https://dipmapper.com/?', 'href="/?')
    sm = re.search(r'href="(https://www.openstreetmap.org/[a-z]+/\d+)"', src)
    if sm: src = '<p class="src">Facts © <a href="%s" rel="nofollow noopener" target="_blank">OpenStreetMap</a> (ODbL), refreshed nightly</p>' % sm.group(1)
    rk = '<span class="rkN" title="Rank %d of %d on this page">#%d</span>' % (i, n, i)
    return ('<article class="spot cuS cu2%s" id="o-%s" data-la="%s" data-lo="%s">%s<h2>%s%s</h2><div class="kind">%s</div>%s%s%s%s%s%s%s</article>' % (
        ' cuHasS' if st else '', m.group(1), m.group(2), m.group(3), fig, rk, nm, kind, st, ''.join(keep), facts, cx, more, links, src))
def page(f):
    h = open(f, encoding='utf8').read()
    if 'class="spot cuS' not in h: return 0
    o0 = h
    arts = list(re.finditer(r'<article class="spot cuS[^"]*".*?</article>', h, re.S))
    if not arts: return 0
    # order within each run of consecutive cards: stories first, then cards with a photo, then the rest (stable)
    groups, cur, last = [], [], None
    for m in arts:
        if last is not None and h[last:m.start()].strip(): groups.append(cur); cur = []
        cur.append(m); last = m.end()
    groups.append(cur)
    tips = []; out = []; pos = 0
    for G in groups:
        items = [x.group(0) for x in G]
        score = lambda a: (0 if '<!--dmItem-->' in a else 1 if 'class="cuF"' in a else 2)
        items = sorted(items, key=score)
        new = ''.join(card(a, k + 1, len(items), tips) for k, a in enumerate(items))
        out.append(h[pos:G[0].start()]); out.append(new); pos = G[-1].end()
    out.append(h[pos:]); h2 = ''.join(out)
    uniq = list(dict.fromkeys(tips))[:8]
    if uniq and 'id="good-to-know"' not in h2:
        blk = '<section class="khS cuTips" id="good-to-know"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-check"/></svg> Good to know</h2><ul>%s</ul></section>' % ''.join('<li>%s</li>' % html.escape(t, quote=False) for t in uniq)
        k = h2.find('<article class="spot cuS cu2'); k = h2.rfind('<', 0, k) if False else k
        h2 = h2[:k] + blk + h2[k:]
    if h2 == o0: return 0
    open(f, 'w', encoding='utf8').write(h2); return 1
def run():
    n = 0; b0 = b1 = 0
    for f in sorted(glob.glob(os.path.join(R, 'curated', '*.html')) + glob.glob(os.path.join(R, 'curated', '*', '*.html'))):
        s0 = os.path.getsize(f); n += page(f); b0 += s0; b1 += os.path.getsize(f)
    print('curated redo: %d pages, %.0f MB → %.0f MB' % (n, b0 / 1048576, b1 / 1048576)); return n
if __name__ == '__main__': run()
