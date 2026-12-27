"""DipMapper 24.9.39 – the fish restaurants and waterfront bars page opens its own curated directory: a short intro, the
richest twelve venues as cards (kind, setting, kitchen, town) and every country as a flag tile with its count. Built from
water/cur/curated.json after curate_osm; idempotent between <!--dmEatHub--> markers.  Usage: python3 _tools/eat_hub.py [repo]"""
import html, json, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
E = lambda s: html.escape(str(s), quote=True)
def run():
    try: d = json.load(open(os.path.join(R, 'water', 'cur', 'curated.json'), encoding='utf8'))
    except Exception: print('eat hub: no directory yet'); return 0
    F = d['fields']; rows = [dict(zip(F, p)) for p in d['p'] if p[1] in ('fish-food', 'water-bar')]
    if not rows: print('eat hub: no venues yet'); return 0
    by = {}
    for r in rows: by.setdefault(r['cc'], []).append(r)
    pages = {os.path.basename(f)[:-5] for f in os.listdir(os.path.join(R, 'curated')) if f.endswith('.html')} if os.path.isdir(os.path.join(R, 'curated')) else set()
    top = sorted(rows, key=lambda r: (-r['facts'], r['name']))[:12]
    def card(r):
        k = r['kind'] == 'fish-food'
        return ('<article class="ehC" data-pn="%s" data-la="%.4f" data-lo="%.4f"><span class="ehI" style="--c:%s"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg></span><div><b>%s</b>'
                '<small><img class="fl" src="/flags/%s.png" width="20" height="15" alt="" loading="lazy"> %s · %s</small><a href="%s">Open its card</a></div></article>') % (
            E(r['name']), r['lat'], r['lon'], '#0e7490' if k else '#c2410c', 'bowl' if k else 'sunrise', E(r['name']), E(r['cc']), E(r['town']), 'Fish and seafood' if k else 'Bar by the water', E(r['url']))
    tiles = []
    for cc, L in sorted(by.items(), key=lambda x: -len(x[1])):
        f = sum(1 for r in L if r['kind'] == 'fish-food'); b = len(L) - f
        u = L[0]['url'].split('#')[0]
        tiles.append('<a class="ehT" href="%s"><img class="fl" src="/flags/%s.png" width="20" height="15" alt="" loading="lazy"><b>%s</b><small>%d fish restaurants · %d bars</small></a>' % (
            E(u), E(cc), E(re.sub(r'^/curated/(fish-food|water-bar)[-/]', '', u).replace('-', ' ').title()), f, b))
    blk = ('<!--dmEatHub--><section class="khS ehS" id="eat-directory"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-bowl"/></svg> Tables by the water</h2>'
           '<p>%d fish restaurants and waterfront bars in %d countries, each mapped within sight of a beach, lake, river or harbour – a fish hut on a quay, a lakeside terrace, a bar with its feet in the sand. '
           'Each card says where the place sits – on the beach, by the lake, on the harbour – what the kitchen is known for when that is mapped, whether there are tables outside, the opening hours and the nearest parking. The list grows every night as our map data reaches more coasts and lakes; below it, every beach town with its own eating-out guide.</p><div class="ehG">%s</div><h3>By country</h3><div class="ehTs">%s</div></section><!--/dmEatHub-->') % (
        len(rows), len(by), ''.join(card(r) for r in top), ''.join(tiles))
    css = ('<style id="ehCss">.ehG{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,260px),1fr));gap:10px;margin:12px 0}.ehC{display:flex;gap:12px;align-items:flex-start;padding:12px;border:1px solid #dcebe8;border-radius:16px;background:#fff}'
           '.ehI{flex:0 0 40px;height:40px;border-radius:12px;display:grid;place-items:center;background:var(--c)}.ehI .ic{width:22px;height:22px;color:#fff}.ehC b{display:block;font:700 15px/1.3 Manrope,system-ui,sans-serif;color:#06343c}'
           '.ehC small{display:block;margin:2px 0 6px;font:600 12px/1.4 Manrope,system-ui,sans-serif;color:#3d5d63}.ehC a{font:700 13px Manrope,system-ui,sans-serif;color:#075e6c}'
           '.ehTs{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,180px),1fr));gap:8px}.ehT{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;padding:10px 12px;border:1px solid #dcebe8;border-radius:14px;background:#fff;text-decoration:none;color:#06343c}'
           '.ehT b{font:800 14px Manrope,system-ui,sans-serif}.ehT small{flex:0 0 100%;font:600 12px Manrope,system-ui,sans-serif;color:#3d5d63}</style>')
    p = os.path.join(R, 'fish-restaurants.html'); s = open(p, encoding='utf8').read(); s0 = s
    s = re.sub(r'<!--dmEatHub-->.*?<!--/dmEatHub-->', '', s, flags=re.S); s = re.sub(r'<style id="ehCss">.*?</style>', '', s, flags=re.S)
    m = re.search(r'</nav>', s[s.find('class="dmPlSw"'):]) if 'class="dmPlSw"' in s else None
    i = s.find('class="dmPlSw"') + m.end() if m else s.find('</section>', s.find('<main')) + 10
    s = s[:i] + blk + s[i:]; s = s.replace('</head>', css + '</head>', 1)
    if s != s0: open(p, 'w', encoding='utf8').write(s)
    # 24.9.41: every beach-town tile gets a line from the knowledge graph – venues mapped, water quality, a day trip
    try: TW = json.load(open(os.path.join(R, 'water', 'kg', 'towns.json'), encoding='utf8'))
    except Exception: TW = {}
    s = open(p, encoding='utf8').read(); s0 = s
    s = re.sub(r'<span class="eatY">.*?</span>', '', s)
    def tile(m):
        o = TW.get(m.group(1))
        if not o: return m.group(0)
        bits = []; e = (o.get('acts') or {}).get('eat')
        if e and e.get('n'): bits.append('%d fish restaurants and bars mapped by the water%s' % (e['n'], (', among them ' + ' and '.join(html.unescape(x[0]) for x in e['ex'][:2])) if e.get('ex') else ''))
        bw = o.get('bw') or {}; tot = sum(bw.values())
        if tot: bits.append('%d of %d official bathing waters nearby rated excellent' % (bw.get('E', 0), tot))
        if o.get('exp'): x = o['exp'][0]; bits.append(('on the doorstep: %s' % html.unescape(x[0])) if x[2] < 2 else ('day trip: %s, %d km' % (html.unescape(x[0]), x[2])))
        if not bits: return m.group(0)
        txt = '. '.join(b[:1].upper() + b[1:] for b in bits) + '.'
        return m.group(0) + '<span class="eatY">%s</span>' % E(txt)
    s = re.sub(r'<a href="/(town-[a-z0-9-]+)#eat"[^>]*>.*?<span class="eatX">.*?</span>', tile, s, flags=re.S)
    if s != s0: open(p, 'w', encoding='utf8').write(s)
    print('eat hub: %d venues in %d countries' % (len(rows), len(by))); return len(rows)
if __name__ == '__main__': run()
