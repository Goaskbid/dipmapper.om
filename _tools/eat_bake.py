"""DipMapper: bake the waterfront venue list into each town page, so it shows instantly and search engines can read it.
Reads water/osm/<lat>_<lon>.json (written by the daily refresh) and writes a short, readable list into the "Eat and drink"
box of the matching page (<area id>.html). Idempotent: the block sits between <!--dmEat--> markers and is replaced in place.
Pages without data, or with fewer than 3 named places, are left untouched. Stages changed pages with git when run in Actions.
Usage: python3 _tools/eat_bake.py [repo dir]"""
import json, os, re, sys, glob, subprocess, html as H
R = sys.argv[1] if len(sys.argv) > 1 else '.'
E = lambda s: H.escape(str(s), quote=True)
I = lambda n: '<svg class="ic" aria-hidden="true" focusable="false"><use href="/icons.svg#i-' + n + '"/></svg>'
KIND = {'restaurant': 'Restaurant', 'bar': 'Bar', 'pub': 'Pub', 'biergarten': 'Beer garden', 'cafe': 'Café', 'ice_cream': 'Ice cream'}
WATER = {'sea': 'by the sea', 'beach': 'on the beach', 'lake': 'by the lake', 'river': 'by the river'}
MON = 'January February March April May June July August September October November December'.split()
def nice_date(d):
    try: y, m, dd = d.split('-'); return '%d %s %s' % (int(dd), MON[int(m) - 1], y)
    except Exception: return d
def cuisine(c):
    return ', '.join(x.strip().replace('_', ' ') for x in c.split(';')[:3] if x.strip())
def item(x):
    t = x['tags']; n = t.get('name:en') or t.get('name'); loc = t.get('name')
    if not n: return None
    bits = []
    k = KIND.get(t.get('amenity', ''), '')
    c = cuisine(t.get('cuisine', ''))
    bits.append((k + (': ' + c if c else '')) if k else c)
    w = t.get('dm:water', '')
    if w in WATER: bits.append(WATER[w])
    if t.get('outdoor_seating') == 'yes': bits.append('outdoor seating')
    if t.get('opening_hours'): bits.append('hours: ' + t['opening_hours'][:60])
    if t.get('dm:parking'): bits.append('parking ' + t['dm:parking'])
    if t.get('wheelchair') == 'yes': bits.append('step-free')
    sub = ' · '.join(b for b in bits if b); sub = sub[:1].upper() + sub[1:]
    alt = ' <span class="dmEatO">(' + E(loc) + ')</span>' if loc and loc != n else ''
    url = 'https://www.openstreetmap.org/%s/%s' % (x.get('type', 'node'), x['id'])
    web = t.get('website') or t.get('contact:website') or ''
    wl = ' <a href="%s" rel="noopener nofollow" target="_blank">website</a>' % E(web) if web.startswith(('http://', 'https://')) else ''
    return '<li><b>%s</b>%s<small>%s</small><a href="%s" rel="noopener" target="_blank">map</a>%s</li>' % (E(n), alt, E(sub), url, wl)
def block(d, town):
    seen, rows = set(), []
    fish = {x['id'] for x in d.get('fish', [])}
    pool = sorted(d.get('food', []) + d.get('bars', []), key=lambda x: (x['id'] not in fish, x['tags'].get('dm:water', '') == '', (x['tags'].get('name:en') or x['tags'].get('name') or '').lower()))
    for x in pool:
        if x['id'] in seen: continue
        seen.add(x['id']); li = item(x)
        if li: rows.append(li)
        if len(rows) == 12: break
    if len(rows) < 3: return None
    nf = len(fish); nb = len({x['id'] for x in d.get('bars', [])}); nall = len({x['id'] for x in d.get('food', [])} | {x['id'] for x in d.get('bars', [])})
    parts = []
    if nf: parts.append('%d fish and seafood place%s' % (nf, '' if nf == 1 else 's'))
    if nb: parts.append('%d bar%s near the water' % (nb, '' if nb == 1 else 's'))
    lead = ('Mapped around %s: %s, %d places to eat and drink in all.' % (E(town), ' and '.join(parts), nall)) if parts else 'Mapped around %s: %d places to eat and drink.' % (E(town), nall)
    return ('<!--dmEat--><div class="dmEatB"><h3>%s Waterfront tables</h3><p class="dmEatS">%s Fish and seafood first. Here are %d of them.</p><ul class="dmEatL">%s</ul>'
            '<p class="dmEatC">From OpenStreetMap (© contributors, ODbL), checked %s. Opening hours change, so check before you go.</p></div><!--/dmEat-->'
            % (I('bowl'), lead, len(rows), ''.join(rows), nice_date(d.get('at', ''))))
def main():
    tg = json.load(open(os.path.join(R, '_tools/crawl-targets.json'), encoding='utf8'))
    by = {'%.2f_%.2f' % (t['la'], t['lo']): t for t in tg}
    changed = []
    for f in sorted(glob.glob(os.path.join(R, 'water/osm/*.json'))):
        t = by.get(os.path.basename(f)[:-5])
        if not t: continue
        page = os.path.join(R, t['id'] + '.html')
        if not os.path.exists(page): continue
        try: d = json.load(open(f, encoding='utf8'))
        except Exception: continue
        b = block(d, t['n'])
        if not b: continue
        s = open(page, encoding='utf8').read()
        if '<!--dmEat-->' in s: n = re.sub(r'<!--dmEat-->.*?<!--/dmEat-->', lambda m: b, s, count=1, flags=re.S)
        else:
            i = s.find('id="eat"')
            if i < 0: continue
            j = s.find('</section>', i)
            if j < 0: continue
            n = s[:j] + b + s[j:]
        if n != s:
            open(page, 'w', encoding='utf8').write(n); changed.append(os.path.relpath(page, R))
    print('venue lists baked into', len(changed), 'pages:', ', '.join(changed[:20]))
    if changed and os.environ.get('GITHUB_ACTIONS'):
        subprocess.run(['git', 'add', '--'] + changed, cwd=R)
    return changed
if __name__ == '__main__': main()
