"""Atlas context (24.9.33): every atlas card (lagoons, waterfalls, springs, coves, bays, reservoirs, hot springs …)
gets a short "around it" paragraph built from DipMapper's own connected data – the nearest town guide, curated water
places close by, the nearest official bathing water and its EEA rating, protected wetlands and wildlife seasons nearby.
Facts only; nothing is invented. Idempotent (replaces its own paragraph), runs nightly after curate_osm.
Usage: python3 _tools/atlas_context.py [root]"""
import json, os, re, sys, glob, math, html, time
R = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and __name__ == '__main__' else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = lambda s: html.escape(str(s), quote=True)
MN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
QUAL = {'E': 'excellent', 'G': 'good', 'S': 'sufficient', 'P': 'poor'}
def km(a, b, c, d):
    p = math.pi / 180; x = math.sin((c - a) * p / 2); y = math.sin((d - b) * p / 2)
    return 12742 * math.asin(math.sqrt(x * x + math.cos(a * p) * math.cos(c * p) * y * y))
def bwname(n):
    n = re.sub(r'\s+P[mM]\d+$', '', n or '').strip()
    return '' if '?' in n or not n else n
def dist(k): return ('%d m' % (round(k * 10) * 100)) if k < 1 else ('%.1f km' % k if k < 10 else '%d km' % round(k))
class Grid:
    def __init__(self, pts, la, lo, cell=1.0):
        self.c = cell; self.g = {}
        for p in pts:
            try: self.g.setdefault((int(p[la] // cell), int(p[lo] // cell)), []).append(p)
            except Exception: pass
        self.la, self.lo = la, lo
    def near(self, a, b, maxkm):
        r = int(maxkm / 111 / self.c) + 1; out = []
        for i in range(-r, r + 1):
            for j in range(-r, r + 1):
                for p in self.g.get((int(a // self.c) + i, int(b // self.c) + j), []):
                    d = km(a, b, p[self.la], p[self.lo])
                    if d <= maxkm: out.append((d, p))
        return sorted(out, key=lambda z: z[0])
def run():
    NI = json.load(open(os.path.join(R, 'near-index.json')))
    towns = Grid(NI.get('towns', []), 3, 4); wild = Grid(NI.get('wild', []), 2, 3, 2.0)
    ram = Grid(json.load(open(os.path.join(R, 'water', 'ramsar.json')))['p'], 2, 3)
    cur = []
    for f in glob.glob(os.path.join(R, 'curated', 'm', 'all.json')):
        if f.endswith('/all.json'):
            try: cur = json.load(open(f))['pts']
            except Exception: pass
    curg = Grid(cur, 1, 2, 0.5)
    eea = {}
    def bw(cc):
        if cc not in eea:
            try: eea[cc] = Grid([p for p in json.load(open(os.path.join(R, 'water', 'cc', cc + '.json')))['p'] if p[2] == 'b'], 0, 1, 0.5)
            except Exception: eea[cc] = None
        return eea[cc]
    pages = changed = cards = 0
    spotpages = [f for f in glob.glob(os.path.join(R, '*.html')) if '<article class="spot" id=' in open(f, encoding='utf8', errors='ignore').read()]  # 24.9.36: the older curated pages too
    for f in glob.glob(os.path.join(R, 'atlas', '*.html')) + spotpages:
        h = open(f, encoding='utf8').read(); h0 = h
        cc = ''
        parts = os.path.basename(f)[:-5].split('-')
        for i in range(1, len(parts)):
            try:
                import pycountry
                nm = ' '.join(parts[i:]); c = pycountry.countries.lookup({'usa': 'united states', 'uk': 'united kingdom', 'uae': 'united arab emirates', 'russia': 'russian federation', 'turkey': 'türkiye', 'south korea': 'korea, republic of', 'north korea': "korea, democratic people's republic of", 'vietnam': 'viet nam', 'laos': "lao people's democratic republic", 'iran': 'iran, islamic republic of', 'syria': 'syrian arab republic', 'bolivia': 'bolivia, plurinational state of', 'venezuela': 'venezuela, bolivarian republic of', 'tanzania': 'tanzania, united republic of', 'moldova': 'moldova, republic of', 'micronesia': 'micronesia, federated states of'}.get(nm, nm))
                cc = c.alpha_2.lower(); break
            except Exception: continue
        used = {}
        def fresh(key):
            used[key] = used.get(key, 0) + 1; return used[key] <= 2
        def one(m):
            nonlocal cards
            art = re.sub(r'<p class="atX">.*?</p>', '', m.group(0), flags=re.S)
            art = art.replace(' in 1 languages', ' in one language')
            ll = re.search(r'destination=(-?[\d.]+),(-?[\d.]+)', art) or re.search(r'lat=(-?[\d.]+)&amp;lon=(-?[\d.]+)', art)
            if not ll: return art
            la, lo = float(ll.group(1)), float(ll.group(2)); s = []
            t = towns.near(la, lo, 60)[:1]
            if t and fresh('t' + t[0][1][0]): s.append('<a href="/%s">%s</a>, in our town guides, is %s away.' % (E(t[0][1][0]), E(t[0][1][1]), dist(t[0][0])))
            c = [x for x in curg.near(la, lo, 10) if x[0] > 0.05][:2]
            if c: s.append('Close by: ' + ' and '.join('<a href="%s">%s</a> (%s, %s)' % (E(p[3]), E(p[0]), E(p[5]), dist(d)) for d, p in c) + '.')
            g = bw(cc)
            if g:
                b = g.near(la, lo, 5)[:1]
                if b and b[0][1][4] in QUAL: nm = bwname(b[0][1][3]); s.append(('Nearest official bathing water: %s, %s away, rated %s (EEA).' % (E(nm), dist(b[0][0]), QUAL[b[0][1][4]])) if nm else ('The nearest official bathing water is %s away and rated %s (EEA).' % (dist(b[0][0]), QUAL[b[0][1][4]])))
            r = ram.near(la, lo, 20)[:1]
            if r and fresh('r' + r[0][1][1]): s.append('%s, a Ramsar wetland, is %s away.' % (E(r[0][1][1]), dist(r[0][0])) if r[0][0] > 0.5 else 'It lies within or next to %s, a Ramsar wetland.' % E(r[0][1][1]))
            w = wild.near(la, lo, 40)[:1]
            if w and fresh('w' + w[0][1][0]):
                ms = w[0][1][4] or []
                s.append('Wildlife nearby: <a href="%s">%s</a>%s.' % (E(w[0][1][6] if w[0][1][6] and 'legacy' not in w[0][1][6] else '/wildlife-calendar'), E(w[0][1][0]), (', best in ' + ', '.join(MN[x - 1] for x in ms[:3]) + (' and more' if len(ms) > 3 else '')) if ms else ''))
            aid = re.match(r'<article class="atC" id="([^"]+)"', art)
            if aid and '/atlas/' in f: s.append('<a href="/graph?id=a:%s.%s">See everything linked to it</a>.' % (os.path.basename(f)[:-5], aid.group(1)))
            if not s: return art
            cards += 1
            if '<div class="atB">' in art:
                return re.sub(r'(<div class="atB"><h3>.*?</h3><p(?: data-pr="1")?>.*?</p>)', lambda k: k.group(1) + '<p class="atX">' + ' '.join(s) + '</p>', art, count=1, flags=re.S)
            return re.sub(r'(<div class="kind">.*?</div>\s*<p>.*?</p>)', lambda k: k.group(1) + '<p class="atX">' + ' '.join(s) + '</p>', art, count=1, flags=re.S)
        h = re.sub(r'<article class="(?:atC|spot)"[^>]*>.*?</article>', one, h, flags=re.S)
        pages += 1
        if h != h0: open(f, 'w', encoding='utf8').write(h); changed += 1
    print('atlas context: %d pages, %d changed, %d cards with context' % (pages, changed, cards))
    return {'pages': pages, 'changed': changed, 'cards': cards}
if __name__ == '__main__': run()
