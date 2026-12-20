"""DipMapper 24.9.39 – "Water highlights of the world": the hand-curated highlights from home-index.json (ids x-…) grouped by
theme – legendary dives, harbour cruises, sea fortresses and places where history happened, special beaches, geysers and hot
water, festivals – with one map, colour per kind, month strip, photo (found in advance), and links into the live map and the
knowledge graph. Rebuilt nightly; idempotent.  Usage: python3 _tools/highlights_build.py [repo]"""
import hashlib, html, json, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
sys.path.insert(0, os.path.join(R, '_tools'))
E = lambda s: html.escape(str(s), quote=True)
MN = 'JFMAMJJASOND'
THEMES = [
 ('dive', 'Legendary dives and snorkels', 'mask', '#4338ca', lambda p: p['a'] in ('Diving', 'Snorkelling', 'Snorkelling trip', 'Wreck dive', 'Cave swimming')),
 ('history', 'Fortresses, harbours and places where history happened', 'columns', '#475569', lambda p: re.search(r'(?i)fort|castle|castillo|fortress|kronstadt|omaha|arizona|scapa|anzac|dunkirk|mary rose|vasa|titanic|elmina|abu simbel|grave|chillon|valletta|rocks|monastery|herrenchiemsee|mont-saint', p['n'])),
 ('cruise', 'Harbour cruises, ferries and canals', 'ship', '#ea580c', lambda p: p['a'] in ('Scenic cruise', 'Ferry', 'Boat trip', 'Island boat trip', 'Glass-bottom boat', 'Jet ski', 'Boat rental', 'Kayaking', 'Rafting')),
 ('beach', 'Beaches you will not forget', 'beach', '#0891b2', lambda p: p['a'] in ('Beach', 'Drive-on beach', 'Swimming')),
 ('hot', 'Geysers, hot springs and thermal water', 'spa', '#e11d48', lambda p: p['a'] in ('Geysers', 'Hot spring', 'Thermal bath')),
 ('wild', 'Wildlife from the water', 'whale', '#db2777', lambda p: p['a'] in ('Whale watching', 'Seal watching', 'Wildlife boat trip', 'Seabirds', 'Salmon leap', 'Shore wildlife', 'Aquarium')),
 ('nature', 'Lakes, waterfalls and wild water', 'drop', '#15803d', lambda p: True)]
FLAG = lambda cc: os.path.exists(os.path.join(R, 'flags', cc.lower() + '.png'))
def run():
    j = json.load(open(os.path.join(R, 'home-index.json'), encoding='utf8'))
    H = [p for p in j['p'] if str(p.get('id', '')).startswith('x-') and p.get('la') is not None]
    groups = {t[0]: [] for t in THEMES}
    for p in H:
        for t in THEMES:
            if t[4](p): groups[t[0]].append(p); break
    pts, secs = [], []
    for tid, title, ic, col, _ in THEMES:
        L = sorted(groups[tid], key=lambda p: (p['cc'], p['n']))
        if not L: continue
        cards = []
        for p in L:
            months = [i for i in range(12) if p.get('m', 0) >> i & 1]
            strip = '<span class="hlM" aria-label="Good months">%s</span>' % ''.join('<i class="%s">%s</i>' % ('on' if i in months else '', MN[i]) for i in range(12))
            fl = ('<img class="fl" src="/flags/%s.png" width="20" height="15" alt="" loading="lazy"> ' % E(p['cc'].lower())) if FLAG(p['cc']) else ''
            aid = 'hl-' + p['id'][2:]
            cards.append(('<article class="hlC" id="%s" data-pn="%s" data-la="%.4f" data-lo="%.4f" style="--c:%s"><div class="hlH"><span class="hlI"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg></span>'
                          '<div><h3>%s</h3><small>%s%s · %s</small></div></div>%s<p>%s</p><p class="hlL"><a class="kgCta" href="/spots?lat=%.4f&amp;lon=%.4f&amp;name=%s">Live conditions here</a> '
                          '<a href="https://www.google.com/maps/dir/?api=1&amp;destination=%.5f,%.5f" rel="noopener" target="_blank">Route</a></p></article>') % (
                aid, E(p['n']), p['la'], p['lo'], col, ic, E(p['n']), fl, E(p.get('sub', '')), E(p['a']), strip, E(p.get('w', '')), p['la'], p['lo'], E(p['n']).replace(' ', '%20'), p['la'], p['lo']))
            pts.append([p['n'], p['la'], p['lo'], '#' + aid, tid, title, [m + 1 for m in months]])
        secs.append('<section class="khS hlS" id="%s"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg> %s <small>%d</small></h2><div class="hlG">%s</div></section>' % (tid, ic, E(title), len(L), ''.join(cards)))
    cats = [[t[0], t[1], t[3], t[2]] for t in THEMES if groups[t[0]]]
    js = json.dumps({'cats': cats, 'pts': pts}, ensure_ascii=False, separators=(',', ':')); h = hashlib.md5(js.encode()).hexdigest()[:10]; mp = 'sx/m-highlights-%s.json' % h
    for f in os.listdir(os.path.join(R, 'sx')):
        if f.startswith('m-highlights-') and f != os.path.basename(mp): os.remove(os.path.join(R, 'sx', f))
    open(os.path.join(R, mp), 'w', encoding='utf8').write(js)
    jump = ''.join('<a class="hlJ" href="#%s" style="--c:%s"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg><b>%s</b><small>%d places</small></a>' % (t[0], t[3], t[2], E(t[1]), len(groups[t[0]])) for t in THEMES if groups[t[0]])
    body = ('<p class="crumb"><a href="/">DipMapper</a> › <a href="/activities">To do</a> › Water highlights</p><h1>Water highlights of the world</h1>'
            '<p class="lede">%d places worth a detour – from the Blue Hole in Dahab to the pink sands of Harbour Island, from Hamburg’s harbour tour to the grave of Ulrich von Hutten on a Lake Zurich island. Hand-picked, described in our own words, and on the map.</p>'
            '<section class="dmTabMap" data-src="/%s" aria-label="Map of the highlights"><div class="tmHd"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-map"/></svg> Where they are</h2><p>One colour per theme – tap a dot to jump to the place.</p></div><div class="tmMap" role="region" aria-label="Map of the highlights"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>'
            '<div class="hlJs">%s</div>%s') % (len(H), mp, jump, ''.join(secs))
    css = ('<style>.hlJs{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,220px),1fr));gap:8px;margin:16px 0}.hlJ{display:flex;flex-wrap:wrap;align-items:center;gap:4px 10px;padding:12px;border:1px solid #dcebe8;border-left:4px solid var(--c);border-radius:14px;background:#fff;text-decoration:none;color:#06343c}'
           '.hlJ .ic{width:20px;height:20px;color:var(--c)}.hlJ b{font:800 14px/1.3 Manrope,system-ui,sans-serif;flex:1 1 140px}.hlJ small{flex:0 0 100%;font:600 12px Manrope,system-ui,sans-serif;color:#3d5d63}'
           '.hlG{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,320px),1fr));gap:12px;margin:12px 0}.hlC{padding:14px;border:1px solid #dcebe8;border-radius:16px;background:#fff;overflow:hidden}'
           '.hlH{display:flex;gap:12px;align-items:flex-start;margin-bottom:8px}.hlI{flex:0 0 44px;height:44px;border-radius:14px;display:grid;place-items:center;background:var(--c)}.hlI .ic{width:24px;height:24px;color:#fff}'
           '.hlC h3{margin:0;font:800 17px/1.25 Manrope,system-ui,sans-serif;color:#06343c}.hlH small{display:block;margin-top:2px;font:600 12px/1.4 Manrope,system-ui,sans-serif;color:#3d5d63}'
           '.hlM{display:flex;gap:2px}.hlM i{flex:1 1 0;max-width:22px;height:16px;border-radius:4px;background:#e6efee;color:#6b7f83;font:700 9px/16px Manrope,system-ui,sans-serif;text-align:center;font-style:normal}.hlM i.on{background:var(--c);color:#fff}'
           '.hlC p{margin:8px 0;font:500 14px/1.55 Manrope,system-ui,sans-serif;color:#24393d}.hlL{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center}.hlL a{font:700 13px Manrope,system-ui,sans-serif;color:#075e6c}.hlL a.kgCta{color:#fff;background:#075e6c;padding:8px 14px;border-radius:999px;text-decoration:none}'
           '.hlS h2 small{font:700 13px Manrope,system-ui,sans-serif;color:#3d5d63;margin-left:6px}.hlC .dmRpF{margin:-14px -14px 10px}</style>')
    import curate_osm
    ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Water highlights of the world', 'numberOfItems': len(H)}
    curate_osm.page('highlights.html', 'Water highlights of the world – dives, cruises, forts, beaches | DipMapper', 'Hand-picked water places worth a detour: legendary dives, harbour cruises, sea fortresses, pink and magnetic beaches, geysers.', body, ld)
    p = os.path.join(R, 'highlights.html'); s = open(p, encoding='utf8').read().replace('</head>', css + '</head>', 1); open(p, 'w', encoding='utf8').write(s)
    print('highlights: %d places in %d themes' % (len(H), len(secs))); return len(H)
if __name__ == '__main__': run()
