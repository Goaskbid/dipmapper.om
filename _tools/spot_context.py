"""Spot-guide pages (24.9.36): a written "The year here" section on every spot/*.html page, built from DipMapper's own
enrichment (NASA POWER long-term climate, OpenStreetMap facilities and stops) – numbers specific to each spot, no filler.
Idempotent, runs nightly after the enrichment. Usage: python3 _tools/spot_context.py [root]"""
import json, os, re, sys, glob, math, html
R = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and __name__ == '__main__' else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = lambda s: html.escape(str(s), quote=True)
MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
SP = {'kite': 'kitesurfing', 'wind': 'windsurfing', 'surf': 'surfing', 'sail': 'sailing'}
def km(a, b, c, d):
    p = math.pi / 180; x = math.sin((c - a) * p / 2); y = math.sin((d - b) * p / 2)
    return 12742 * math.asin(math.sqrt(x * x + math.cos(a * p) * math.cos(c * p) * y * y))
def run():
    en = json.load(open(os.path.join(R, 'water', 'xs', 'guide-enrich.json'), encoding='utf8')).get('s', {})
    G = {}
    for k in SP:
        try: G[k] = json.load(open(os.path.join(R, 'water', 'xs', 'guide-%s.json' % k), encoding='utf8'))['p']
        except Exception: G[k] = []
    n = ch = 0
    for f in glob.glob(os.path.join(R, 'spot', '*.html')):
        kind = os.path.basename(f).split('-')[0]
        if kind not in SP: continue
        h = open(f, encoding='utf8').read(); h0 = h
        h = re.sub(r'<section class="spX".*?</section><!--/spX-->', '', h, flags=re.S)
        m = re.search(r'data-la="(-?[\d.]+)" data-lo="(-?[\d.]+)"', h)
        if not m or not G[kind]: continue
        la, lo = float(m.group(1)), float(m.group(2))
        g = min(G[kind], key=lambda r: km(la, lo, r[2], r[3]))
        e = en.get('%s:%.3f,%.3f' % (kind, g[2], g[3])) or {}
        c = e.get('clim') or {}; s = []
        best = [x for x in (g[5] or []) if 1 <= x <= 12]
        w = c.get('wind_kn') or []
        if len(w) == 12 and all(v is not None for v in w):
            hi = max(range(12), key=lambda i: w[i]); lo_ = min(range(12), key=lambda i: w[i])
            s.append('Long-term NASA averages for the area put the mean wind at 10 m between %.0f knots in %s and %.0f knots in %s.' % (w[lo_], MON[lo_], w[hi], MON[hi]))
            if best:
                bw = sum(w[i - 1] for i in best) / len(best)
                s.append('Across the best %s months (%s) it averages %.0f knots – gusts and sea breezes on the day are usually stronger than this mean.' % (SP[kind], ', '.join(MON[i - 1] for i in best), bw))
        t = c.get('air_c') or []
        if len(t) == 12 and all(v is not None for v in t):
            s.append('Air temperature runs from about %.0f °C in %s to %.0f °C in %s.' % (min(t), MON[t.index(min(t))], max(t), MON[t.index(max(t))]))
        cl = c.get('cloud_pct') or []
        if len(cl) == 12 and all(v is not None for v in cl):
            i = cl.index(min(cl)); s.append('%s is the clearest month, with cloud over about %.0f%% of the sky on average.' % (MON[i], cl[i]))
        fa = e.get('fac') or {}
        if fa:
            cc = fa.get('c', {}); bits = []
            for k, lab in (('parking', 'car park'), ('toilets', 'toilet'), ('shower', 'shower'), ('lifeguard', 'lifeguard post'), ('rental', 'rental'), ('school', 'school')):
                if cc.get(k): bits.append('%d %s%s' % (cc[k], lab, '' if cc[k] == 1 else 's'))
            if bits: s.append('Mapped within 2–3 km: %s.' % ', '.join(bits))
            pt = fa.get('pt')
            if pt: s.append('Without a car, the nearest %s stop%s is %s away.' % (pt[1], (' (' + pt[0] + ')') if pt[0] else '', ('%d m' % round(pt[2] * 1000)) if pt[2] < 1 else '%.1f km' % pt[2]))
            elif fa.get('v') == 2: s.append('No bus, train, tram or ferry stop is mapped within 1.2 km – plan on a car or bike.')
        if not s:
            if h != h0: open(f, 'w', encoding='utf8').write(h); ch += 1
            continue
        sec = '<section class="spX"><h2>The year here</h2><p>%s</p><p><a class="kgCta" href="/graph?id=s:%s">See everything linked to this spot</a></p><p class="kgS">Climate: NASA POWER long-term averages (public domain). Facilities and stops: OpenStreetMap contributors (ODbL).</p></section><!--/spX-->' % (E(' '.join(s)), E(os.path.basename(f)[:-5]))
        mm = re.search(r'<section[^>]*>\s*<h2[^>]*>[^<]*(?:<[^>]+>[^<]*)*?Sources and licences', h)
        h = (h[:mm.start()] + sec + h[mm.start():]) if mm else h.replace('</main>', sec + '</main>', 1)
        n += 1
        if h != h0: open(f, 'w', encoding='utf8').write(h); ch += 1
    print('spot context: %d spot pages with "The year here", %d changed' % (n, ch))
    return {'pages': n, 'changed': ch}
if __name__ == '__main__': run()
