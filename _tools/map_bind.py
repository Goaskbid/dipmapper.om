"""DipMapper 24.9.48 – bind hub maps to the page's own records, so map, list and counts describe the same things.
  fish-restaurants  : every fish restaurant and waterfront bar on the directory pages (was: the 185 towns)
  house-reef-hotels : every hotel on the page, at the area it sits in (was: 48 area dots)
Points: [name, lat, lon, url, kind-key, kind label, months, country code, area]. Idempotent; runs nightly after the directory.
Usage: python3 _tools/map_bind.py [repo]"""
import glob, hashlib, html, json, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
TX = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()

def write(page, pts, cats, ic, col, title, sub):
    f = os.path.join(R, page)
    if not os.path.exists(f) or not pts: return 0
    js = json.dumps({'cats': cats, 'pts': pts, 'ic': ic, 'col': col}, ensure_ascii=False, separators=(',', ':'))
    h = hashlib.md5(js.encode()).hexdigest()[:10]; mp = 'sx/m-%s-%s.json' % (page[:-5].split('-')[0], h)
    open(os.path.join(R, mp), 'w', encoding='utf8').write(js)
    s = open(f, encoding='utf8').read()
    t = re.sub(r'(<section class="dmTabMap" data-src=")[^"]+(")', r'\g<1>/%s\g<2>' % mp, s, count=1)
    t = re.sub(r'(<section class="dmTabMap"[^>]*>\s*<div class="tmHd"><h2>(?:<svg.*?</svg>\s*)?)[^<]*(</h2>\s*<p>)[^<]*(</p>)', lambda m: m.group(1) + html.escape(title) + m.group(2) + html.escape(sub) + m.group(3), t, count=1, flags=re.S)
    if t != s: open(f, 'w', encoding='utf8').write(t)
    return len(pts)

def same(a, b):
    """One identity rule for the whole site: same name, same kind, less than 300 m apart = the same place."""
    import math
    return a['kind'] == b['kind'] and re.sub(r'[^a-z0-9]', '', a['name'].lower()) == re.sub(r'[^a-z0-9]', '', b['name'].lower()) and \
        math.hypot((a['lat'] - b['lat']) * 111, (a['lon'] - b['lon']) * 111 * math.cos(math.radians(a['lat']))) < 0.3

def eat():
    try: d = json.load(open(os.path.join(R, 'water', 'cur', 'curated.json'), encoding='utf8'))
    except Exception: return 0
    F = d['fields']; rows = [dict(zip(F, p)) for p in d['p'] if p[1] in ('fish-food', 'water-bar')]
    keep = []
    for r in rows:
        if any(same(r, k) for k in keep[-60:]): continue
        keep.append(r)
    info = {}
    for f in glob.glob(os.path.join(R, 'curated', 'fish-food', '*.html')) + glob.glob(os.path.join(R, 'curated', 'water-bar', '*.html')):
        t = open(f, encoding='utf8').read()
        for m in re.finditer(r'<article class="spot cuS[^"]*"[^>]*id="(o-[^"]+)"[^>]*>(.*?)</article>', t, re.S):
            body = m.group(2); x = []
            k = re.search(r'Kitchen: ([^.<]+)\.', body)
            if k: x.append(html.unescape(k.group(1)).strip())
            w = re.search(r', (\d[\d,.]* k?m) from ([^.<]+)\.', body)
            if w: x.append('%s from %s' % (w.group(1), html.unescape(w.group(2)).strip()))
            if 'tables are outside' in body or 'There are tables outside' in body: x.append('tables outside')
            d = re.search(r'<p class="dsrT">(.*?)</p>', body, re.S)
            info[m.group(1)] = (x, html.unescape(re.sub(r'<[^>]+>', '', d.group(1))).split('. ')[0].strip().rstrip('.') + '.' if d else '')
    def lab(r):
        x, _ = info.get(r['url'].split('#')[-1], ([], ''))
        return ' · '.join(['fish restaurant' if r['kind'] == 'fish-food' else 'waterfront bar'] + x[:3])
    pts = [[r['name'], r['lat'], r['lon'], r['url'], 'fish' if r['kind'] == 'fish-food' else 'bar', lab(r), None, (r['cc'] or '').lower(), r['town'] or '', None,
            info.get(r['url'].split('#')[-1], ([], ''))[1]] for r in keep]
    cats = [['fish', 'Fish restaurants', '#0e7490', 'bowl'], ['bar', 'Waterfront bars', '#b45309', 'glass']]
    ncc = len({p[7] for p in pts})
    return write('fish-restaurants.html', pts, cats, 'bowl', '#0e7490', 'Every fish restaurant and waterfront bar on one map',
                 '%d venues from %d countries – search by town, name or kitchen, tap a result to see it on the map.' % (len(pts), ncc))

def reef():
    f = os.path.join(R, 'house-reef-hotels.html')
    if not os.path.exists(f): return 0
    s = open(f, encoding='utf8').read(); pts = []
    for m in re.finditer(r'<li data-pn="([^"]*)" data-la="([-\d.]+)" data-lo="([-\d.]+)"[^>]*>(.*?)</li>', s, re.S):
        body = m.group(4); nm = TX((re.search(r'<b>(.*?)</b>', body, re.S) or [None, ''])[1])
        if not nm: continue
        cc = (re.search(r'/flags/([a-z]{2})\.png', body) or [None, ''])[1]
        sec = s.rfind(' id="', 0, m.start()); sid = re.search(r' id="([^"]+)"', s[sec:sec + 80]); u = '/house-reef-hotels#' + sid.group(1) if sid else '/house-reef-hotels'
        pts.append([nm, float(m.group(2)), float(m.group(3)), u, 'hotel', 'house-reef hotel', None, cc, html.unescape(m.group(1))])
    ncc = len({p[7] for p in pts}); tot = len(re.findall(r'<ul class="hrL[^"]*">', s)) and sum(len(re.findall(r'<li[ >]', u)) for u in re.findall(r'<ul class="hrL[^"]*">(.*?)</ul>', s, re.S))
    miss = ('; %d more without a known area %s listed below' % (tot - len(pts), 'is' if tot - len(pts) == 1 else 'are')) if tot > len(pts) else ''
    return write('house-reef-hotels.html', pts, [], 'coral', '#0e7490', 'Every house-reef hotel on one map',
                 '%d hotels in %d countries, placed at their island or bay%s – search by name or area, tap one to see it.' % (len(pts), ncc, miss))

def run():
    a = eat(); b = reef(); print('map_bind: %d fish restaurants and bars, %d house-reef hotels' % (a, b)); return a + b
if __name__ == '__main__': run()
