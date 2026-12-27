"""24.9.78 – /explore, the "things to do on the water" hub, carries its ranking as real page content: the 200 best water
experiences as cards (rank, what it is, where, season, its own guide page), so search engines can read and rank the page
that answers "things to do on the water" – it was noindex because everything on it was drawn by script.
Idempotent between <!--dmXstatic--> markers.  Usage: python3 _tools/explore_static.py [repo]"""
import html, json, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
P = lambda *a: os.path.join(R, *a)
E = lambda s: html.escape(str(s), quote=True)
def run(n=200):
    picks = json.load(open(P('picks.json'), encoding='utf8'))
    top = sorted(picks, key=lambda x: (-(x.get('s') or 0), x['n']))
    items = []
    for x in top:
        u = next(('/' + c[:-5] for c in ('p/pick-%s.html' % x['id'], 'pick-%s.html' % x['id']) if os.path.exists(P(c))), None)
        if not u: continue
        w = re.split(r'(?<=[.!?])\s', (x.get('w') or '').replace('…', '').strip())[0]
        items.append('<li><a href="%s"><b>%s</b><small>%s · %s · %s</small><span>%s</span></a></li>' % (E(u), E(x['n']), E(x.get('a') or ''), E(x.get('g') or x.get('c') or ''), E(x.get('se') or ''), E(w if w.endswith(('.', '!', '?')) else '')))
        if len(items) >= n: break
    blk = ('<!--dmXstatic--><section class="khS xSt" id="ranking"><h2>The %d best water experiences in the world, ranked</h2><p>Boat trips, snorkelling and diving, whale watching, thermal baths, river swims and water parks – ranked by DipMapper on season, access and what you will see. Each opens its own guide with the best months, how to get there and what to combine it with.</p><ol class="xStL">%s</ol></section><!--/dmXstatic-->' % (len(items), ''.join(items)))
    f = P('explore.html'); s = open(f, encoding='utf8').read(); o = s
    s = re.sub(r'<!--dmXstatic-->.*?<!--/dmXstatic-->', '', s, flags=re.S)
    s = s.replace('</main>', blk + '</main>', 1)
    s = s.replace('<meta name="robots" content="noindex,follow">', '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">', 1)
    s = re.sub(r'<title>[^<]*</title>', '<title>Things to do on the water: the 200 best water experiences</title>', s, count=1)
    if s != o: open(f, 'w', encoding='utf8').write(s); print('explore: %d experiences as page content' % len(items)); return ['explore.html']
    return []
if __name__ == '__main__': run()
