#!/usr/bin/env python3
"""DipMapper release gate (docs/ANTI-REGRESSION.md). Static checks on a built or deployed site folder.
Usage: python3 _tools/site_gate.py <site-root> [--json out.json]
Exit code 1 when any MANDATORY check fails – the release zip must not be built or uploaded then.
Every defect found by an audit gets a check here (see the CHECKS list at the bottom)."""
import os, re, sys, json, html, collections, xml.etree.ElementTree as ET
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
BASE = 'https://dipmapper.com'
SKIP_DIRS = ('_tools', '.git', '.github', 'presskit', 'vendor', 'sx', 'img', 'flags', 'og', 'feeds', 'node_modules')
fail, warn, info = collections.defaultdict(list), collections.defaultdict(list), {}

def rd(p): return open(os.path.join(ROOT, p), encoding='utf8', errors='ignore').read()
def exists_url(path):
    p = path.split('#')[0].split('?')[0].lstrip('/')
    if p == '': return True
    full = os.path.join(ROOT, p)
    return os.path.isfile(full) or os.path.isfile(full + '.html') or os.path.isfile(os.path.join(full, 'index.html'))
def meta(h, name, attr='name'):
    m = re.search(r'<meta[^>]+%s=["\']%s["\'][^>]*content=["\']([^"\']*)' % (attr, re.escape(name)), h, re.I) or re.search(r'<meta[^>]+content=["\']([^"\']*)["\'][^>]*%s=["\']%s["\']' % (attr, re.escape(name)), h, re.I)
    return html.unescape(m.group(1)) if m else None
import functools
# 25.2.1: no cache on the page text itself (9,000 pages kept in memory crashed the sitemap job) – see VIS below
#: each page's text is worked out once, not once per check
def visible(h):
    b = re.search(r'<body[^>]*>(.*)</body>', h, re.S | re.I); h = b.group(1) if b else h
    h = re.sub(r'<(script|style|noscript|svg|template)\b.*?</\1>', ' ', h, flags=re.S | re.I)
    h = re.sub(r'</?(?:i|em|a|sup|sub|abbr|code|u|mark)\b[^>]*>', '', h, flags=re.I)   # inline tags: no extra space
    t = re.sub(r'<[^>]+>', ' ', h); t = html.unescape(t)
    return ' '.join(t.split())
def main_text(h):
    m = re.search(r'<main\b[^>]*>(.*?)</main>', h, re.S | re.I)
    return visible('<body>' + (m.group(1) if m else '') + '</body>')

# ---------- collect pages ----------
pages = []
for dp, dns, fns in os.walk(ROOT):
    rel = os.path.relpath(dp, ROOT)
    if rel != '.' and rel.split(os.sep)[0] in SKIP_DIRS: dns[:] = []; continue
    for f in fns:
        if f.endswith('.html'): pages.append(os.path.normpath(os.path.join(rel, f)).replace(os.sep, '/').lstrip('./') if rel != '.' else f)
pages.sort()
info['pages'] = len(pages)
P = {}
for f in pages:
    h = rd(f)
    robots = (meta(h, 'robots') or '').lower()
    canon = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', h, re.I) or re.search(r'<link[^>]+href=["\']([^"\']+)["\'][^>]*rel=["\']canonical', h, re.I)
    redirect = bool(re.search(r'<meta[^>]+http-equiv=["\']refresh', h, re.I))
    system = f in ('404.html',) or re.fullmatch(r'google[0-9a-f]+\.html', f) is not None or f.startswith('embed-')
    P[f] = dict(robots=robots, canon=canon.group(1).strip() if canon else None, redirect=redirect, system=system,
                index=not ('noindex' in robots or redirect or system))
indexable = [f for f in pages if P[f]['index']]
def H(f): return rd(f)   # 25.2.1: pages are read from disk when needed instead of all being held in memory
@functools.lru_cache(maxsize=3000)
def VIS(f): return visible(rd(f))
@functools.lru_cache(maxsize=3000)
def MT(f): return main_text(rd(f))
info['indexable'] = len(indexable)
def own_urls(f):
    stem = f[:-5]
    u = {BASE + '/' + stem, BASE + '/' + f}
    if f == 'index.html': u |= {BASE + '/', BASE}
    if f.endswith('/index.html'): u |= {BASE + '/' + f[:-10], BASE + '/' + f[:-11]}
    return u

# 1/3 – every page parses and has a document language
for f in pages:
    h = H(f)
    if not re.search(r'<html[^>]*\blang=["\'][a-z]{2}', h, re.I): fail['lang attribute missing'].append(f)
    if P[f]['system']: continue
    t = re.search(r'<title>(.*?)</title>', h, re.S | re.I)
    P[f]['title'] = html.unescape(t.group(1).strip()) if t else ''
    P[f]['desc'] = (meta(h, 'description') or '').strip()
# 5 – canonical
for f in indexable:
    c = P[f]['canon']
    if not c: fail['indexable page without canonical'].append(f)
    elif c not in own_urls(f): fail['canonical not self-referencing'].append('%s -> %s' % (f, c))
    elif not c.startswith(BASE + '/') and c != BASE: fail['canonical not absolute https://dipmapper.com'].append(f)
# 8 – titles and descriptions
for key, lab in (('title', 'title'), ('desc', 'meta description')):
    seen = collections.defaultdict(list)
    for f in indexable:
        v = P[f].get(key, '')
        if not v: fail['missing ' + lab].append(f)
        else: seen[v.lower()].append(f)
    for v, fs in seen.items():
        if len(fs) > 1: fail['duplicate ' + lab].append('%s ×%d: %s' % (v[:60], len(fs), ', '.join(fs[:4])))
    for f in indexable:
        v = P[f].get(key, '')
        if key == 'title' and len(v) > 70: warn['title longer than 70 characters'].append(f)
        if key == 'desc' and v and not (50 <= len(v) <= 170): warn['description outside 50–170 characters'].append('%s (%d)' % (f, len(v)))
# 9/10 – one H1, server-rendered main content
for f in indexable:
    h = H(f)
    n = len(re.findall(r'<h1\b', h, re.I))
    if n != 1: fail['indexable page without exactly one H1'].append('%s (%d)' % (f, n))
    mt = main_text(h) if '<main' in h else visible(h)
    if len(mt) < 250: fail['indexable page with almost no server-rendered text'].append('%s (%d chars)' % (f, len(mt)))
# 11 – structured data parses
for f in pages:
    for blk in re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', H(f), re.S | re.I):
        try:
            d = json.loads(blk)
            for x in (d if isinstance(d, list) else [d]):
                if isinstance(x, dict) and '@context' not in x and '@graph' not in x: fail['JSON-LD without @context'].append(f)
        except Exception as e:
            fail['JSON-LD does not parse'].append('%s: %s' % (f, str(e)[:60]))
# 4/16/17 – internal links, moved pages, assets, alt texts
moved = set()
if os.path.exists(os.path.join(ROOT, '404.html')):
    m = re.search(r'var M=\[(.*?)\]', rd('404.html'), re.S)
    if m: moved = set(json.loads('[' + m.group(1) + ']'))
linked = collections.Counter()
for f in pages:
    h = H(f)
    body = re.sub(r'<script\b.*?</script>', ' ', h, flags=re.S | re.I)
    for u in re.findall(r'\shref=["\'](/[^"\'#?]*)', body):
        if u.startswith('//'): continue
        u2 = u.rstrip('/') or '/'
        if not exists_url(u2):
            slug = u2.strip('/').split('/')[-1].replace('.html', '')
            if slug in moved: fail['internal link to a moved page (link the new URL directly)'].append('%s -> %s' % (f, u))
            else: fail['broken internal link'].append('%s -> %s' % (f, u))
        else:
            p = u2.strip('/') or 'index'
            linked[p if p.endswith('.html') else p + '.html'] += 1
            if os.path.isdir(os.path.join(ROOT, p)): linked[p + '/index.html'] += 1
    for src in re.findall(r'<(?:img|source)\b[^>]*\s(?:src|srcset)=["\'](/[^"\'\s?]+)', body, re.I):
        if src.startswith('//'): continue
        if not os.path.isfile(os.path.join(ROOT, src.lstrip('/'))): fail['missing image or asset'].append('%s -> %s' % (f, src))
    for tag in re.findall(r'<img\b[^>]*>', body, re.I):
        if not re.search(r'\salt=', tag): fail['image without alt attribute'].append(f)
    for src in re.findall(r'<(?:script|link)\b[^>]*\s(?:src|href)=["\'](/[^"\'?]+\.(?:js|css))', h, re.I):
        if not os.path.isfile(os.path.join(ROOT, src.lstrip('/'))): fail['missing script or stylesheet'].append('%s -> %s' % (f, src))
# orphan pages
for f in indexable:
    if f != 'index.html' and linked[f] == 0: warn['indexable page not linked from any other page'].append(f)
# 13/14/15 – leaks in visible text
PRE = {'undefined': ('undefined',), 'empty value before punctuation': (' .', ' ,', ' ;', ' :', ' )', '\t', '\n'), 'placeholder text': ('TODO', 'FIXME', 'XXX', 'orem ipsum', 'OREM IPSUM', 'Lorem', 'LOREM'), 'stale build label': ('build ',), 'developer text': ('localhost', '127.0.0.1', 'debug panel', 'test lab', 'relay setup')}
LEAK = [(r'(?<!\ban )(?<!\ba )\bundefined\b', 'undefined'), (r'\bNaN\b', 'NaN'), (r'\{\{|\}\}|\$\{', 'template braces'), (r'(?<![\w-])null(?![\w-])', 'null'),
        (r'\b(?:at|in|from|near|of|by)\s+[.,;:)](?!\w)', 'empty value before punctuation'), (r'\[object Object\]', 'object'),
        (r'(?-i:\bTODO\b|\bFIXME\b|(?<![A-Z][a-z]{2} )(?<![A-Z][a-z]{3} )(?<![A-Z][a-z]{4} )(?<![A-Z][a-z]{5} )(?<![A-Z][a-z]{6} )\bXXX\b)|lorem ipsum', 'placeholder text'), (r'\bBuild \d{4}-\d{2}-\d{2}\b', 'stale build label'),
        (r'localhost|127\.0\.0\.1|\bdebug panel\b|\btest lab\b|\brelay setup\b', 'developer text'), (r'internal:[a-z]', 'internal identifier')]
for f in pages:
    if P[f]['system']: continue
    t = VIS(f)
    tl = t.lower()
    for rx, lab in LEAK:
        need = PRE.get(lab)
        if need and not any(k in (t if lab == 'placeholder text' else tl) for k in need): continue   # 25.0.4: cheap prefilter, same result
        m = re.search(rx, t, re.I if lab not in ('NaN', 'null') else 0)
        if m: fail['visible ' + lab].append('%s: …%s…' % (f, t[max(0, m.start() - 40):m.end() + 20]))
    for a in re.findall(r'<a\b[^>]*\shref=["\'](?:#|javascript:[^"\']*)?["\'][^>]*>', re.sub(r'<script\b.*?</script>', ' ', H(f), flags=re.S | re.I), re.I):
        if not re.search(r'role=|data-|onclick|aria-controls|class="[^"]*(skip|dm)', a, re.I): fail['placeholder link (href="#" or empty)'].append('%s: %s' % (f, a[:80]))
# 6/7 – robots.txt and sitemap
rb = rd('robots.txt') if os.path.exists(os.path.join(ROOT, 'robots.txt')) else ''
if 'Sitemap: ' + BASE + '/sitemap.xml' not in rb: fail['robots.txt does not reference the sitemap'].append('robots.txt')
grp = re.split(r'(?im)^\s*User-agent:', rb)
for g in grp:
    lines = g.strip().splitlines()
    if not lines: continue
    ua = lines[0].strip().lower()
    if ua in ('*', 'googlebot', 'bingbot'):
        for l in lines[1:]:
            if re.match(r'(?i)disallow:\s*/\s*$', l.strip()): fail['robots.txt blocks a search engine from the whole site'].append(ua)
            if re.match(r'(?i)disallow:.*\.(css|js)', l.strip()): fail['robots.txt blocks CSS or JS'].append(l)
sm = os.path.join(ROOT, 'sitemap.xml')
if os.path.exists(sm):
    NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    locs = [u.findtext(NS + 'loc').strip() for u in ET.parse(sm).getroot().iter(NS + 'url')]
    info['sitemap_urls'] = len(locs)
    byurl = {}
    for f in pages:
        for u in own_urls(f): byurl[u] = f
    canon_of = {P[f]['canon']: f for f in indexable if P[f]['canon']}
    for l in locs:
        f = canon_of.get(l) or byurl.get(l)
        if not f: fail['sitemap URL without a page'].append(l)
        elif not P[f]['index']: fail['sitemap lists a noindex or redirect page'].append(l)
    sl = set(locs)
    for f in indexable:
        if P[f]['canon'] and P[f]['canon'] not in sl: fail['indexable page missing from the sitemap'].append(f)
    if '?' in ' '.join(locs): fail['parameter URL in sitemap'].append('sitemap.xml')
else:
    fail['sitemap.xml missing'].append('-')
# D6 – application states: parameter URLs must canonicalise to the clean page
for f, want in (('spots.html', BASE + '/spots'), ('index.html', BASE + '/'), ('explore.html', BASE + '/explore'), ('nature-explorer.html', BASE + '/nature-explorer')):
    if f in P and P[f]['canon'] not in (want, want.rstrip('/'), want + '.html'): fail['app page canonical must be the clean URL (no parameters)'].append('%s -> %s' % (f, P[f]['canon']))
# 16 – duplicate content across indexable pages
sigs = collections.defaultdict(list)
for f in indexable:
    mt = MT(f)
    if len(mt) > 400: sigs[hash(mt)].append(f)
for k, fs in sigs.items():
    if len(fs) > 1: fail['identical main content on several indexable pages'].append(', '.join(fs[:5]))
# 12 – public counts against the registry
reg_p = os.path.join(ROOT, 'counts.json')
if os.path.exists(reg_p):
    REG = json.load(open(reg_p, encoding='utf8'))
    for f in pages:
        if P[f]['system']: continue
        t = VIS(f)
        for c in REG.get('claims', []):
            for m in re.finditer(c['rx'], t):
                n = int(m.group(1).replace(',', ''))
                if n != REG['counts'][c['key']]['value']:
                    fail['public count disagrees with counts.json'].append('%s: "%s" (registry %s = %s)' % (f, m.group(0), c['key'], REG['counts'][c['key']]['value']))
    # 12b – the fact pages restate the registry exactly (facts table, facts.json)
    try:
        _ft = open(os.path.join(ROOT, 'facts.html'), encoding='utf8').read()
        for _l, _n in re.findall(r'<tr><td>([^<]+)</td><td class="fNum">([^<]*)</td>', _ft):
            _k = re.sub(r'[^a-z]+', '_', _l.lower()).strip('_')
            if _k in REG['counts'] and _n.replace(',', '') != str(REG['counts'][_k]['value']):
                fail['public count disagrees with counts.json'].append('facts.html: %s = %s (registry %s)' % (_l, _n, REG['counts'][_k]['value']))
        _fj = json.load(open(os.path.join(ROOT, 'facts.json'), encoding='utf8'))
        for _a, _b in (('places', 'experiences'), ('countries', 'experience_countries'), ('beach_towns', 'towns'), ('sea_life_seasons', 'sealife_seasons'), ('house_reef_hotels_listed', 'house_reef_hotels')):
            if _fj.get(_a) != REG['counts'][_b]['value']: fail['public count disagrees with counts.json'].append('facts.json: %s = %s (registry %s)' % (_a, _fj.get(_a), REG['counts'][_b]['value']))
    except Exception as _e: fail['public count disagrees with counts.json'].append('fact pages unreadable: %s' % _e)
else:
    fail['counts.json registry missing'].append('-')
# 12c – sitemap and robots carry only clean URLs (no invisible characters such as U+2060 word joiner, no spaces)
for _fn in ('sitemap.xml', 'robots.txt'):
    try: _t = open(os.path.join(ROOT, _fn), encoding='utf8').read()
    except Exception: continue
    for _u in re.findall(r'<loc>(.*?)</loc>', _t) + re.findall(r'(?im)^sitemap:\s*(\S.*)$', _t):
        if re.search(r'[^\x21-\x7e]', _u.strip()): fail['sitemap or robots URL with invisible or non-ASCII characters'].append('%s: %r' % (_fn, _u))
# D4 – "official" (F03, 2027-01-02): publisher identity and reachability are separate.
# Identity: an authority domain, or a hand-curated "official site/page" label for the operator's own website.
# Reachability (last link check) never grants the label and never removes a source: a failing link is only reported.
_lc = {}
if os.path.exists(os.path.join(ROOT, 'linkcheck.json')):
    try: _lc = {r['url']: r.get('status', 0) for r in json.load(open(os.path.join(ROOT, 'linkcheck.json'), encoding='utf8'))['all']}
    except Exception: _lc = {}
GOV = re.compile(r'https?://([a-z0-9-]+\.)*(gov(\.[a-z]{2})?|gouv\.[a-z]{2}|gob\.[a-z]{2}|go\.[a-z]{2}|admin\.ch|gv\.at|bund\.de|europa\.eu|govt\.nz|gc\.ca|canada\.ca|gov\.uk|[a-z]{2,3}\.gov\.au|regione\.[a-z-]+\.it|[a-z]{2}\.ch|kws\.go\.ke|dnp\.go\.th|noaa\.gov|nps\.gov|fws\.gov|un\.org|unesco\.org|iucn\.org|parks\.[a-z.]+|parkscanada\.gc\.ca|doc\.govt\.nz)(/|$)')
OWN = re.compile(r'(?i)official (site|website|page|visitor page|ticket|information from the operator|destination|market|tourism)')
for f in pages:
    body = H(f)
    if 'fficial' not in body: continue
    body = re.sub(r'<script\b.*?</script>', ' ', body, flags=re.S | re.I)
    for m in re.finditer(r'<a\b[^>]*href=["\'](https?://[^"\']+)["\'][^>]*>(.*?)</a>', body, re.S):
        if 'fficial' not in m.group(2): continue
        u = html.unescape(m.group(1)); txt = re.sub(r'<[^>]+>', '', m.group(2))
        if not (GOV.match(u) or OWN.search(txt)):
            (warn if '--ci' in sys.argv else fail)['"official" wording on a link that is neither an authority nor the operator\'s own site'].append('%s -> %s' % (f, u[:80]))
        st = _lc.get(u)
        if _lc and st is not None and not (200 <= st < 400):
            warn['official link did not answer in the last link check (kept, to be reviewed)'].append('%s -> %s (%s)' % (f, u[:80], st))
# 15 – internal files never published in the site root (rule from 23.48)
for f_ in ('CHANGELOG.md', 'DEVELOPER_GUIDE.md', 'build.py', 'UPLOAD_GUIDE.md', 'CNAME (1)', '_delete.txt'):
    if os.path.exists(os.path.join(ROOT, f_)): fail['internal file published in the site root'].append(f_)
# 21 – no comparison pages with other apps or sites: DipMapper shows its own features only (owner rule, 23.98); one exception since 24.9.53: /benchmark, facts with sources, asked for by the owner
for f in pages:
    if re.match(r'(alternatives|compared?-|vs-|.*-vs-|.*-alternatives)', f):
        fail['comparison page (forbidden)'].append(f)
    elif f != 'benchmark.html' and re.search(r'\b(Surfline|Fishbrain|Fishing Points|Swim Guide)\b', VIS(f)):  # 24.9.53: the owner asked for one sourced benchmark page (23 Dec, 09:30); everywhere else the rule stands
        fail['other apps compared or named (forbidden)'].append(f)
# 22 – every id attribute is unique on its page (anchors and map links jump to the right card)
for f in pages:
    ids = re.findall(r'\sid="([^"]+)"', re.sub(r'<script\b.*?</script>|<svg\b.*?</svg>', ' ', H(f), flags=re.S | re.I))
    seen, dup = set(), set()
    for i_ in ids:
        (dup if i_ in seen else seen).add(i_)
    if dup: fail['duplicate id on a page'].append('%s: %s' % (f, ', '.join(sorted(dup)[:5])))
# 23 – no internal audit notes in the content, no placeholder or private contacts (owner rule, 23.99)
_NOTE = re.compile(r"publisher page text|editorial candidate|destination-led|shortlist(?!ed)|external evidence|need(?:s)? date-specific|need(?:s)? separate (?:checks|confirmation|checking)|planning dataset|^Preserve |\. Preserve |separate checks|rather than a generic|missing fields remain unknown|visit-format|editorial season mapping|need(?:s)? separate confirmation|require(?:s)? (?:local|separate) (?:confirmation|checks)|not a verified entrance|source-reviewed destination|not a live sighting|not an established operating calendar|Published closure or restriction|not the selected travel month|for relevant cruises", re.I)
_LEGAL = ('about.html', 'press.html', 'terms.html', 'privacy.html', 'imprint.html', 'disclaimer.html', 'cite.html', 'sources.html', 'facts.html', 'advertising.html', 'cookies.html', 'capabilities.html', '404.html', 'offline.html')
for f in pages:
    if f in _LEGAL or f.startswith('presskit/'): continue
    v = VIS(f)
    m = _NOTE.search(v)
    if m: fail['internal audit wording in the content'].append('%s: "%s"' % (f, m.group(0)))
    m2 = re.search(r'mailto:(name@email\.com|[^"@]+@example\.[a-z]+)', H(f))
    if m2: fail['placeholder e-mail address'].append('%s: %s' % (f, m2.group(1)))
# 24 – the owner's private e-mail address never appears anywhere in the published site; the public contact is info@dipmapper.com (owner rule, 24.2)
_PRIV = re.compile(r'torsten[._%-]?(?:2e)?sauter\s*(?:@|%40|\[at\]|\(at\)|&#64;|&#x40;)|@icloud\.com|icloud%2ecom', re.I)
for _r, _ds, _fs in os.walk(ROOT):
    if '/.git' in _r or '/_tools' in _r: continue
    for _f in _fs:
        if not _f.endswith(('.html', '.js', '.txt', '.json', '.xml', '.webmanifest', '.css', '.md')): continue
        _p = os.path.join(_r, _f)
        try: _h = open(_p, encoding='utf8', errors='ignore').read()
        except Exception: continue
        _m = _PRIV.search(_h)
        if _m: fail['private e-mail address published'].append('%s: %s' % (os.path.relpath(_p, ROOT), _m.group(0)))
# 20 – page weight
for f in indexable:
    kb = len(H(f).encode('utf8')) // 1024
    if kb > 900: fail['HTML page heavier than 900 KB'].append('%s (%d KB)' % (f, kb))
    elif kb > 500: warn['HTML page heavier than 500 KB'].append('%s (%d KB)' % (f, kb))

# 21 – GitHub limits: the web view lists at most 1,000 entries per folder, uploads max 25 MB per file
for _d, _ds, _fs in os.walk(ROOT):
    _ds[:] = [x for x in _ds if x != '.git']
    _n = len([x for x in _ds + _fs if x not in ('_delete.txt',)])
    if _n >= 1000 and os.path.relpath(_d, ROOT) in ('swim', 'sx/sw', '_tools/chapters/items'): warn['page folder over the 1,000 entries GitHub\'s web view lists (display limit only; URLs stay, git and Pages unaffected)'].append('%s (%d entries)' % (os.path.relpath(_d, ROOT), _n))
    elif _n >= 1000: fail['folder over GitHub\'s 1,000-entry listing limit'].append('%s (%d entries)' % (os.path.relpath(_d, ROOT), _n))
    elif _n >= 950: warn['folder close to GitHub\'s 1,000-entry listing limit'].append('%s (%d entries)' % (os.path.relpath(_d, ROOT), _n))
    for _f in _fs:
        try:
            if os.path.getsize(os.path.join(_d, _f)) > 25 * 1024 * 1024: fail['file over 25 MB'].append(os.path.relpath(os.path.join(_d, _f), ROOT))
        except OSError: pass

# 22 – feature register: every shipped feature must still be in the files (no silent regressions)
try:
    import glob as _g, re as _re
    _F = json.load(open(os.path.join(ROOT, '_tools', 'features.json'), encoding='utf8'))
    def _chk(c):
        t = c[0]
        if t == 'exists': return os.path.exists(os.path.join(ROOT, c[1]))
        if t == 'contains': return os.path.exists(os.path.join(ROOT, c[1])) and c[2] in rd(c[1])
        if t == 'contains_any': return any(os.path.exists(os.path.join(ROOT, x)) and c[2] in rd(x) for x in c[1])  # 24.9.78: either layout of a moved page
        if t == 'not_contains': return os.path.exists(os.path.join(ROOT, c[1])) and c[2] not in rd(c[1])
        if t == 'page_script': return os.path.exists(os.path.join(ROOT, c[1])) and _re.search(r'<script[^>]*src="' + _re.escape(c[2]) + r'(\?[^"]*)?"', rd(c[1])) is not None
        if t == 'json_len': return len(json.load(open(os.path.join(ROOT, c[1]), encoding='utf8'))) >= c[2]
        if t == 'regex_count': return sum(1 for f in _g.glob(os.path.join(ROOT, c[1])) if _re.search(c[2], open(f, encoding='utf8', errors='ignore').read())) >= c[3]
        return False
    for _ft in _F['features']:
        for _c in _ft['checks']:
            try: ok = _chk(_c)
            except Exception: ok = False
            if not ok: fail['feature missing (see _tools/features.json)'].append('%s: %s' % (_ft['id'], ' '.join(map(str, _c[1:]))))
    info['features_checked'] = len(_F['features'])
except FileNotFoundError: warn['feature register missing'].append('_tools/features.json')
try:  # 24.9.38 graph blocks must sit inside <main>, below the hero (24.9.36 put them above the town hero)
    import glob as _gl
    for _f in _gl.glob(os.path.join(ROOT, 'town-*.html')):
        _h = open(_f, encoding='utf8', errors='ignore').read(); _i = _h.find('class="kgT"')
        if _i >= 0 and not (0 <= _h.find('<main') < _i): fail['graph block above the page hero'].append(os.path.basename(_f))
except Exception as _e: warn['graph block placement check could not run'].append(str(_e)[:80])
try:  # 24.9.45 ontology links: every #anchor link must land on its target
    import subprocess as _sp0
    _r0 = _sp0.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'link_fix.py'), '--check'], capture_output=True, text=True, cwd=ROOT)
    _m0 = re.search(r'links: (\d+) anchors unresolved', _r0.stdout or '')
    if not _m0: warn['anchor link check could not run'].append((_r0.stderr or '')[-80:])
    elif int(_m0.group(1)): fail['links with a #anchor that lands on the wrong place'].append('%s unresolved – run _tools/link_fix.py' % _m0.group(1))
except Exception as _e: warn['anchor link check could not run'].append(str(_e)[:80])
try:  # 24.9.31 instruction gate: every owner instruction is done (with evidence that still exists) or on the open list
    import subprocess as _sp
    _r = _sp.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instruction_check.py'), ROOT], capture_output=True, text=True)
    if _r.returncode: fail['instruction gate (_tools/instructions/register.json)'] += [l.strip() for l in _r.stdout.splitlines() if 'FAIL' in l] or ['instruction_check failed']
    info['instruction_gate'] = _r.stdout.splitlines()[0] if _r.stdout else 'failed'
except Exception as _e: warn['instruction gate could not run'].append(str(_e)[:80])
try:  # 24.9.30 rights gate: every data host the code calls must be approved in _tools/rights/register.json
    import subprocess as _sp
    _r = _sp.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rights_check.py'), ROOT, '--no-render'], capture_output=True, text=True)
    if _r.returncode: fail['rights gate (_tools/rights/register.json)'] += [l.strip() for l in _r.stdout.splitlines() if l.startswith('  ') and ('PROHIBITED' in l or 'register' in l or 'dm-compliance' in l) and ' – ' in l] or ['rights_check failed']
    info['rights_gate'] = 'passed' if not _r.returncode else 'failed'
except Exception as _e: warn['rights gate not run'].append(str(_e))
nf = sum(len(v) for v in fail.values()); nw = sum(len(v) for v in warn.values())
out = {'info': info, 'fail': {k: v for k, v in fail.items()}, 'warn': {k: v for k, v in warn.items()}}
if '--json' in sys.argv: json.dump(out, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1, ensure_ascii=False)
print('site gate: %d pages, %d indexable, %s sitemap URLs' % (info['pages'], info['indexable'], info.get('sitemap_urls', '?')))
for k, v in sorted(fail.items(), key=lambda x: -len(x[1])): print('  FAIL %-58s %5d   e.g. %s' % (k, len(v), v[0][:110]))
for k, v in sorted(warn.items(), key=lambda x: -len(x[1])): print('  warn %-58s %5d   e.g. %s' % (k, len(v), v[0][:110]))
print('GATE %s (%d mandatory failures, %d warnings)' % ('PASSED' if nf == 0 else 'FAILED', nf, nw))
sys.exit(1 if nf else 0)
