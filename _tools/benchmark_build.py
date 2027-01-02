"""DipMapper benchmark page /benchmark (24.9.53): feature by feature against the swim, water-quality, surf, wind and fishing
apps, the size of the swim catalogue, where DipMapper leads and where it is behind. Competitor facts come from
_tools/benchmark.json (each column links to the page it was read from); DipMapper's figures are counted from the site's
data on every nightly run (via coverage_build.measure). Idempotent. Usage: python3 _tools/benchmark_build.py [repo]"""
import html, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coverage_build as cb
R = cb.R
E = lambda s: html.escape(str(s), quote=True)
def fmt(n): return format(int(n), ',')

def build():
    B = json.load(open(os.path.join(R, '_tools', 'benchmark.json'), encoding='utf8'))
    C = cb.parts(); m = C['m']
    import bench_regions as brg
    REG, _ra, _rc = brg.section()
    for g in B['groups']:
        for r in g['rows']:
            if r['f'] == 'Live webcams' and m.get('webcams'): r['c']['dm'] = [1, '{webcams} webcams near the water, on the town and city pages']
    tok = {k: fmt(v) for k, v in m.items() if isinstance(v, (int, float))}
    # 24.9.78: the headline claims in plain sentences – what a searcher or an AI summary should take away, each one counted
    KM = [('One free map for all water', 'Swimming, diving, snorkelling, surfing, kiting, sailing, fishing and sea life on one map in %s countries – free, with no account and nothing to install.' % tok['experience_countries']),
          ('Every official EU bathing water', 'All %s bathing waters reported to the European Environment Agency, each with its latest rating next to the weather and the water temperature.' % tok['eu_bathing']),
          ('The largest catalogue of swim spots', '%s named beaches and bathing places worldwide – %s times the figure the next-largest swim catalogue publishes – and %s counting the unnamed shore.' % (tok['swim_named'], ('%.1f' % (m['swim_named'] / 23000.0)), tok['swim_places'])),
          ('Conditions for every dive and snorkel site', 'Seven days of waves, wind, water temperature and tide for each site, and what lives there month by month.'),
          ('What to do, in season', '%s ranked water experiences, the ones in season first, with a sea-life calendar and fishing licence rules country by country.' % tok['experiences']),
          ('Grows every night', '%s places on the map tonight, read from OpenStreetMap region by region and linked to the nearest beach, pier or town.' % tok['on_map'])]
    KEY = '<section class="bmKey" aria-labelledby="bmKeyH"><h2 id="bmKeyH">DipMapper in six sentences</h2><ul>' + ''.join('<li><b>%s.</b> %s</li>' % (E(a), E(b)) for a, b in KM) + '</ul></section>'
    T = lambda s: re.sub(r'\{(\w+)\}', lambda x: tok.get(x.group(1), x.group(0)), s)
    P = B['products']; ids = [p['id'] for p in P]
    rows = [r for g in B['groups'] for r in g['rows']]
    def score(pid, free):
        s = 0
        for r in rows:
            v = r['c'].get(pid, ['?'])[0]
            s += (v if isinstance(v, int) else (0 if free or v == '?' else 2))
        return round(100 * s / (2 * len(rows)))
    # header tiles
    tiles = ''.join('<p><b>%s</b><span>%s</span></p>' % (v, E(t)) for v, t in (
        (tok['on_map'], 'places on the map'), (tok['eu_bathing'], 'official EU bathing waters, all of them'), (tok['swim_places'], 'beaches and bathing places'),
        (tok['experiences'], 'ranked water experiences'), (tok['experience_countries'], 'countries'), (tok['world_classes'], 'kinds of place read every night')))
    # score board
    sb = ''.join('<li data-t="%s" data-s="%d" data-f="%d"%s><span>%s</span><i><b style="width:%d%%"></b></i><em>%d%%</em></li>' % (
        p['type'], score(p['id'], False), score(p['id'], True), ' class="us"' if p.get('us') else '', E(p['name']), score(p['id'], False), score(p['id'], False)) for p in P)
    # matrix
    NM = {p['id']: p['name'] for p in P}
    def cell(v, note, pid=''):
        k = {2: 'f', 1: 'h', 0: 'n', '?': 'q', 'paid': 'p'}[v]
        lab = {2: 'there in full', 1: 'there in part', 0: 'not offered', '?': 'its own pages do not say', 'paid': 'paid plan only'}[v]
        dots = {'f': '<i class="d1"></i><i class="d1"></i>', 'h': '<i class="d1"></i><i class="d0"></i>', 'n': '<i class="d0"></i><i class="d0"></i>', 'q': '<span class="bq">?</span>', 'p': '<span class="bp">paid</span>'}[k]
        return '<td class="bx%s" data-p="%s" title="%s"><span class="bd" aria-label="%s">%s</span>%s</td>' % (k, E(NM.get(pid, '')), E(lab), E(lab), dots, ('<small>%s</small>' % E(T(note))) if note else '')
    head = '<tr><th scope="col">Feature</th>' + ''.join('<th scope="col" data-t="%s"%s>%s</th>' % (p['type'], ' class="us"' if p.get('us') else '',
            E(p['name']) if p.get('us') else '<a href="%s" target="_blank" rel="noopener nofollow">%s</a>' % (E(p['url']), E(p['name']))) for p in P) + '</tr>'
    body = ''
    for g in B['groups']:
        body += '<tr class="bg"><th colspan="%d" scope="rowgroup">%s</th></tr>' % (len(P) + 1, E(g['name']))
        for r in g['rows']:
            body += '<tr><th scope="row">%s</th>%s</tr>' % (E(r['f']), ''.join(cell(*r['c'].get(pid, ['?', '']), pid=pid) for pid in ids))
    # size bars (log scale)
    S = B['size']; ours = m.get(S['ours']['key'], 0)
    items = [('DipMapper, now', ours, T(S['ours']['label']), S['ours']['url'], True)] + [(x['name'], x['n'], x['label'], x['url'], False) for x in S['rows']]
    items.sort(key=lambda x: -x[1]); mx = math.log10(max(x[1] for x in items))
    bars = ''
    for n, v, lab, u, us in items:
        w = max(4, math.log10(max(v, 1)) / mx * 100)
        rel = '' if us else (' · %s× ours' % ('%.1f' % (v / ours)) if v > ours else ' · ours is %s× bigger' % ('%.1f' % (ours / v)))
        bars += '<div class="szR%s"><p><b>%s</b><span>%s%s</span></p><div class="szB"><i style="width:%.1f%%"></i><em>%s</em></div><small>%s · <a href="%s"%s>source</a></small></div>' % (
            ' us' if us else '', E(n), fmt(v), E(rel), w, fmt(v), E(lab), E(u), '' if us else ' target="_blank" rel="noopener nofollow"')
    lead = ''.join('<li><a href="%s">%s</a></li>' % (E(u), E(T(t))) for t, u in B['lead'])
    behind = ''.join('<li>%s</li>' % E(T(t)) for t in B['behind'])
    chips = ''.join('<button type="button" data-t="%s" aria-pressed="%s">%s</button>' % (t, 'true' if t == 'all' else 'false', E(n)) for t, n in B['types'])
    main = ('<main class="shell" id="main"><nav class="dmCrumb" aria-label="Breadcrumb"><a href="/">Home</a> › <span>How we compare</span></nav>'
            '<section class="cvHero">' + C['map'].replace('%', '%%') + '<div class="cvHx"><span class="vdK">Benchmark and coverage · %s</span><h1>How DipMapper compares</h1>'
            '<p class="lede">Facts only. Our figures come from the data the map itself uses, counted every night; every other figure is the one the product or body publishes about itself, linked to where it says so. Where we are behind, it says so.</p>'
            '<p class="cvKey"><i style="--c:#3fb8ac"></i>Water places <i style="--c:#6fb7ff"></i>Official bathing waters <i style="--c:#ffb05a"></i>Eat, stay and explore</p>'
            '<p class="bmNav"><a href="#features">Feature by feature</a><a href="#size">Size of the catalogue</a><a href="#categories">Category by category</a><a href="#regions">Region by region</a><a href="#progress">Progress</a><a href="#lead">Where we lead</a><a href="#behind">Where we are behind</a></p></div></section>'
            '<div class="cvT">%s</div>' + KEY.replace('%', '%%') +
            '<h2 id="features">Feature by feature</h2><p class="bmK">Two dots: there in full. One dot: there in part. Empty: not offered. “?”: its own pages do not say – counted as not offered. “paid”: only in a paid plan. Read on each product’s own pages on %s; write to info@dipmapper.com if something has changed and we correct it.</p>'
            '<div class="bmBar"><div class="bmCh" role="group" aria-label="Compare with">%s</div><label class="bmFree"><input type="checkbox" id="bmFree"> Count only what is free</label></div>'
            '<ol class="bmSc" id="bmSc">%s</ol>'
            '<div class="bmTw"><table class="bmT" id="bmT"><thead>%s</thead><tbody>%s</tbody></table></div>'
            '<h2 id="size">How big is the gap? Swim places in the catalogue</h2><p class="bmK">Bars on a log scale. %s</p><div class="szW">%s</div>'
            '<h2 id="categories">Category by category</h2><p class="bmK">DipMapper against the figure the leader of each category publishes.</p><div class="cvRs">' + C['rows'].replace('%', '%%') + '</div>'
            + REG.replace('%', '%%') + '<h2 id="progress">How DipMapper is growing, night by night</h2>' + C['grow'].replace('%', '%%') + '<p class="cvS">' + tok['on_map'] + ' places on the map tonight. The nightly pass reads OpenStreetMap region by region against DipMapper’s list of ' + tok['world_classes'] + ' kinds of place, links each one to the nearest beach, pier or town, and adds what is new.</p>'
            '<div class="bmLB"><section id="lead"><h2>Where DipMapper leads today</h2><ul>%s</ul></section><section id="behind"><h2>Honest view: where we are still behind</h2><ul>%s</ul></section></div>'
            '<h2>How this is counted</h2><p>DipMapper’s figures are the places in the files the site serves: the official bathing waters reported to the European Environment Agency, the water places and the places to eat, stay and explore read from OpenStreetMap (© OpenStreetMap contributors, ODbL), and the hand-checked experiences and directory entries. Every other figure is quoted as its owner publishes it, with the link and the day it was read; the products and categories do not always measure the same thing, and each row says how they differ. Nothing here is an estimate.</p>'
            '<p class="vdUp">Counted %s · <a href="/facts">Facts and figures</a> · <a href="/video">Video tour</a> · <a href="/press">Press</a></p>'
            '<script>(function(){var D=document,f=D.getElementById("bmFree"),t="all";function up(){D.querySelectorAll("#bmSc li").forEach(function(l){var on=t==="all"||l.dataset.t===t||l.classList.contains("us");l.hidden=!on;var s=+(f.checked?l.dataset.f:l.dataset.s);l.querySelector("b").style.width=s+"%%";l.querySelector("em").textContent=s+"%%"});'
            'var L=[].slice.call(D.querySelectorAll("#bmSc li"));L.sort(function(a,b){return +(f.checked?b.dataset.f:b.dataset.s)-+(f.checked?a.dataset.f:a.dataset.s)});L.forEach(function(l){l.parentNode.appendChild(l)});'
            'var hs=[].slice.call(D.querySelectorAll("#bmT thead th"));hs.forEach(function(h,i){if(!i)return;var on=t==="all"||h.dataset.t===t||h.classList.contains("us");D.querySelectorAll("#bmT tr").forEach(function(r){if(r.classList.contains("bg"))return;var c=r.children[i];if(c)c.hidden=!on})})}'
            'D.querySelectorAll(".bmCh button").forEach(function(b){b.onclick=function(){t=b.dataset.t;D.querySelectorAll(".bmCh button").forEach(function(x){x.setAttribute("aria-pressed",x===b?"true":"false")});up()}});f.onchange=up;up()})();</script></main>') % (
        E(B['checked']), tiles, E(B['checked']), chips, sb, head, body, E(S['note']), bars, lead, behind, E(B['checked']))
    s = open(os.path.join(R, 'about.html'), encoding='utf8').read()
    title = 'How DipMapper compares – features and coverage against the leaders'
    desc = ('One free map for all water: %s beaches and bathing places, all %s EU bathing waters rated, conditions for every dive site – compared with the leaders.' % (tok['swim_places'], tok['eu_bathing']))[:168]
    for a, b in ((r'<title>.*?</title>', '<title>%s</title>' % E(title)), (r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % E(desc)),
                 (r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="https://dipmapper.com/benchmark">'), (r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % E(title)),
                 (r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % E(desc)), (r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="https://dipmapper.com/benchmark">')):
        s = re.sub(a, b.replace('\\', '\\\\'), s, count=1, flags=re.S)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
    ds = {'@context': 'https://schema.org', '@type': 'Dataset', 'name': 'DipMapper benchmark and coverage', 'description': desc, 'url': 'https://dipmapper.com/benchmark', 'dateModified': C['day'],
          'creator': {'@type': 'Organization', 'name': 'DipMapper', 'url': 'https://dipmapper.com/'}, 'license': 'https://opendatacommons.org/licenses/odbl/1-0/',
          'variableMeasured': [{'@type': 'PropertyValue', 'name': k, 'value': m[v]} for k, v in (('places on the map', 'on_map'), ('EU bathing waters', 'eu_bathing'), ('beaches and bathing places', 'swim_places'), ('places to eat, stay and explore', 'world'))]}
    ds['keywords'] = ['swim spots map', 'EU bathing water quality', 'dive site conditions', 'water activities map', 'beaches worldwide']
    org = {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': 'DipMapper', 'url': 'https://dipmapper.com/', 'applicationCategory': 'TravelApplication', 'operatingSystem': 'Any (web browser)',
           'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EUR'}, 'description': ' '.join(b for a, b in KM[:3]), 'featureList': [a + ': ' + b for a, b in KM]}
    s = s.replace('</head>', '<script type="application/ld+json">%s</script><script type="application/ld+json">%s</script></head>' % (json.dumps(ds, ensure_ascii=False), json.dumps(org, ensure_ascii=False)), 1)
    i = s.find('<main'); j = s.find('</main>') + 7; s = s[:i] + main + s[j:]
    s = re.sub(r'<section class="thero[^"]*"[^>]*>.*?</section>', '', s, count=1, flags=re.S)
    p = os.path.join(R, 'benchmark.html'); out = []
    if not (os.path.exists(p) and open(p, encoding='utf8').read() == s): open(p, 'w', encoding='utf8').write(s); out.append('benchmark.html')
    # one link from coverage, press, facts, about and llms.txt
    for f in ('press.html', 'facts.html', 'about.html'):
        q = os.path.join(R, f)
        if not os.path.exists(q): continue
        t = open(q, encoding='utf8').read(); o = t
        blk = '<!--dmBm--><p class="cvLk"><a href="/benchmark"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-scale"/></svg> How DipMapper compares: features, coverage and the leaders</a></p><!--/dmBm-->'
        t = re.sub(r'<!--dmBm-->.*?<!--/dmBm-->', '', t, flags=re.S); t = t.replace('</main>', blk + '</main>', 1)
        if t != o: open(q, 'w', encoding='utf8').write(t); out.append(f)
    q = os.path.join(R, 'llms.txt')
    if os.path.exists(q):  # 24.9.78: the summary AI assistants read first – the counted claims, refreshed every night
        t = open(q, encoding='utf8').read(); o = t
        summ = '> DipMapper (dipmapper.com) is one free map for all water: %s beaches and bathing places worldwide, all %s official EU bathing waters with their latest rating, %s ranked water experiences in %s countries, seven-day conditions for every dive and snorkel site, a sea-life calendar and fishing rules country by country. Free, no account, nothing to install.' % (tok['swim_places'], tok['eu_bathing'], tok['experiences'], tok['experience_countries'])
        t = re.sub(r'(?m)^> DipMapper.*$', lambda _m: summ, t, count=1)
        kb = '<!--dmKey-->\n## Key facts (counted %s)\n' % B['checked'] + ''.join('- %s: %s\n' % (a_, b_) for a_, b_ in KM) + '- Full comparison with sources: https://dipmapper.com/benchmark\n<!--/dmKey-->\n'
        t = re.sub(r'<!--dmKey-->.*?<!--/dmKey-->\n?', '', t, flags=re.S)
        i_ = t.find('\n## '); t = (t[:i_ + 1] + kb + t[i_ + 1:]) if i_ > 0 else t + '\n' + kb
        if t != o: open(q, 'w', encoding='utf8').write(t); out.append('llms.txt')
    if os.path.exists(q) and '/benchmark' not in open(q, encoding='utf8').read():
        open(q, 'a', encoding='utf8').write('- [How DipMapper compares](https://dipmapper.com/benchmark): feature by feature against swim, water-quality, surf, wind and fishing apps, coverage category by category against the EEA, Blue Flag, PADI, Surf-Forecast and Windfinder figures, counted every night, with sources.\n'); out.append('llms.txt')
    if out: print('benchmark:', ', '.join(out))
    return out

def run():
    try: return build()
    except Exception as e: print('benchmark: not built -', str(e)[:160]); return []
if __name__ == '__main__': run()
