"""25.2.1: a ranked experience gets its own page once its Baedeker chapter is written (_tools/chapters/pick-<id>.html) –
never before, so no thin page is published. The page is a shell in the same design as the other experience pages
(template: pick-beach-anakena.html); the nightly tools then fill it: dossier.py (plan your visit), onto_panel.py
(the ontology: what is around, what combines), chapters.py (the Baedeker chapter). Idempotent: existing pages are left alone."""
import html, json, os, re
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
E = lambda s: html.escape(str(s), quote=True)
TPL = 'pick-beach-anakena.html'
MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
def ic(n): return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg>' % n
def first_sentences(t, n=150):
    out = ''
    for s in re.split(r'(?<=[.!?])\s+', t.strip()):
        if len(out) + len(s) > n and out: break
        out = (out + ' ' + s).strip()
    return out
def months_str(ms):
    if not ms: return ''
    return '%s–%s' % (MN[ms[0] - 1], MN[ms[-1] - 1]) if ms == list(range(ms[0], ms[-1] + 1)) and len(ms) > 1 else ', '.join(MN[m - 1] for m in ms)
def build(x, tpl):
    pid, n, a, c, cc = x['id'], x['n'], x['a'], x['c'], (x.get('cc') or '').lower()
    la, lo = round(float(x['la']), 3), round(float(x['lo']), 3); url = '/pick-' + pid; full = 'https://dipmapper.com' + url
    ms = x.get('m') or []; w = x.get('w') or ''; lede = first_sentences(w, 260)
    title = '%s: when to go &amp; how | DipMapper' % E(n)
    desc = E(('%s in %s: %s' % (n, c, first_sentences(w, 120)))[:158].rsplit(' ', 1)[0] + '…')
    s = tpl
    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, s, count=1, flags=re.S)
    for pat, val in ((r'(<meta name="description" content=")[^"]*', desc), (r'(<meta property="og:description" content=")[^"]*', desc),
                     (r'(<meta property="og:title" content=")[^"]*', title), (r'(<link rel="canonical" href=")[^"]*', full), (r'(<meta property="og:url" content=")[^"]*', full),
                     (r'(<meta name="twitter:title" content=")[^"]*', title), (r'(<meta name="twitter:description" content=")[^"]*', desc)):
        s = re.sub(pat, lambda m, v=val: m.group(1) + v, s, count=1)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
    ld = [{'@context': 'https://schema.org', '@type': 'TouristAttraction', 'name': n, 'description': lede, 'url': full,
           'geo': {'@type': 'GeoCoordinates', 'latitude': la, 'longitude': lo}, 'address': {'@type': 'PostalAddress', 'addressRegion': x.get('ar') or '', 'addressCountry': cc.upper()}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': 'https://dipmapper.com/'},
           {'@type': 'ListItem', 'position': 2, 'name': 'Top 200 water experiences', 'item': 'https://dipmapper.com/top-water-experiences'}, {'@type': 'ListItem', 'position': 3, 'name': n, 'item': full}]}]
    s = s.replace('</head>', ''.join('<script type="application/ld+json">%s</script>' % json.dumps(j, ensure_ascii=False).replace('</', '<\\/') for j in ld) + '</head>', 1)
    fl = '<img class="fl" src="/flags/%s.png" width="20" height="15" alt="" loading="lazy"> ' % cc if cc and os.path.exists(os.path.join(R, 'flags', cc + '.png')) else ''
    hero = ('<section class="thero dmPH dmPHx"><div class="wrap"><nav class="dmCrumb" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/top-water-experiences">Top 200 water experiences</a> › <span>%s</span></nav>'
            '<p class="eyebrow">%s · %s%s</p><h1>%s</h1><button type="button" class="svB" data-sv="p:%s" data-n="%s" data-u="%s" data-la="%s" data-lo="%s" aria-pressed="false">%s<span>Save to my list</span></button></div></section>'
            % (E(n), E(a), fl, E(c), E(n), E(pid), E(n), url, la, lo, ic('star')))
    s = re.sub(r'<section class="thero.*?</section>', hero.replace('\\', '\\\\'), s, count=1, flags=re.S)
    facts = '<dt>Activity</dt><dd>%s</dd><dt>Country</dt><dd>%s%s</dd>' % (E(a), fl, E(c))
    if ms: facts += '<dt>Listed months</dt><dd>%s</dd>' % E(months_str(ms))
    elif x.get('se'): facts += '<dt>Season</dt><dd>%s</dd>' % E(x['se'])
    if x.get('u'): facts += '<dt>Official information</dt><dd><a href="%s" target="_blank" rel="noopener">%s</a></dd>' % (E(x['u']), E(re.sub(r'^https?://(www\.)?', '', x['u']).split('/')[0]))
    main = ('<main class="shell article" id="main"><div class="dmRot" hidden data-name="%s" data-la="%s" data-lo="%s" data-hero="1"></div><div class="dmSpHero" data-wp="%s"></div>'
            '<p class="lede">%s</p><div class="dmTripBar"></div><dl class="dmFacts" data-ms="%s" data-la="%s" data-lo="%s">%s</dl>'
            '<section class="dmMini" data-la="%s" data-lo="%s" data-z="13" data-name="%s"><div class="dmMiniMap" role="img" aria-label="Map of %s"></div><p class="dmMiniBar">'
            '<a class="dmMiniB" href="/spots?lat=%s&amp;lon=%s&amp;name=%s">%s Show on the big map</a><a class="dmMiniB" href="https://www.google.com/maps/dir/?api=1&amp;destination=%s,%s" target="_blank" rel="noopener">%s Directions</a></p></section>'
            '<section class="dmPlan88"></section><!--dmOnto--><!--/dmOnto--><!--dm-chapter--><!--/dm-chapter--></main>'
            % (E(n), la, lo, E(n), E(lede), ','.join(map(str, ms)), la, lo, facts, la, lo, E(n), E(n), la, lo, E(n).replace(' ', '%20'), ic('map'), la, lo, ic('route')))
    s = re.sub(r'<main\b.*?</main>', main.replace('\\', '\\\\'), s, count=1, flags=re.S)
    s = re.sub(r'<meta name="robots" content="[^"]*">', '', s)
    return s
def run():
    P = json.load(open(os.path.join(R, 'picks.json'), encoding='utf8'))
    tp = os.path.join(R, TPL)
    if not os.path.exists(tp): print('pick pages: template missing'); return []
    tpl = open(tp, encoding='utf8').read(); out = []
    for x in P:
        pid = x.get('id', '')
        if not re.fullmatch(r'[a-z0-9-]+', pid): continue
        if os.path.exists(os.path.join(R, 'pick-%s.html' % pid)) or os.path.exists(os.path.join(R, 'p', 'pick-%s.html' % pid)): continue
        if not os.path.exists(os.path.join(R, '_tools', 'chapters', 'pick-%s.html' % pid)): continue   # Baedeker first, then the page
        if not all(x.get(k) not in (None, '') for k in ('n', 'a', 'c', 'la', 'lo', 'w')): continue
        f = 'pick-%s.html' % pid; open(os.path.join(R, f), 'w', encoding='utf8').write(build(x, tpl)); out.append(f)
    print('pick pages: %d new' % len(out)); return out
if __name__ == '__main__': run()
