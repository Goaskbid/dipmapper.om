"""DipMapper 24.9.39 – one hero design on every page. Pages still carrying the older plain hero
(<section class="hero"><div class="wrap"><p class="crumb">…</p><h1>…</h1><p class="lead">…</p>…) get the same photo hero as
Fishing and Diving: breadcrumb, eyebrow with the section name, title, lede and a photo found in advance (data-heroph).
Nothing is removed – every element inside the old hero is kept in order. Idempotent.  Usage: python3 _tools/hero_unify.py [repo]"""
import glob, html, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
SEC = [(r'^spot/', 'Water sports spot guide'), (r'^waters/', 'Fishing water'), (r'^fish/', 'Fish species'), (r'^guides/', 'Guide'), (r'^p/', 'Water experience'),
       (r'surf', 'Surfing'), (r'kite', 'Kitesurfing'), (r'windsurf', 'Windsurfing'), (r'sail', 'Sailing'), (r'dark-sky', 'Dark skies'), (r'wetland', 'Wetlands'),
       (r'whale|wildlife', 'Sea life'), (r'aquarium', 'Aquariums'), (r'scuba|snorkel|dive', 'Diving'), (r'water-experiences-', 'Water experiences'), (r'', 'DipMapper')]
QUERY = {'Surfing': 'surfing wave', 'Kitesurfing': 'kitesurfing', 'Windsurfing': 'windsurfing', 'Sailing': 'sailing yacht', 'Dark skies': 'milky way lake',
         'Wetlands': 'wetland birds', 'Sea life': 'humpback whale', 'Aquariums': 'aquarium tunnel', 'Diving': 'coral reef diver'}
def run():
    n = 0
    for f in sorted(glob.glob(os.path.join(R, '*.html')) + glob.glob(os.path.join(R, '*', '*.html'))):
        rel = os.path.relpath(f, R).replace(os.sep, '/')
        if rel.startswith(('_tools/', 'vendor/', 'sx/')): continue
        s = open(f, encoding='utf8').read()
        m = re.search(r'<section class="hero"><div class="wrap"><p class="crumb">(.*?)</p>(.*?)</div></section>', s, re.S)
        if not m: continue
        crumb, inner = m.group(1), m.group(2)
        inner = re.sub(r'<p class="lead">', '<p class="lede">', inner, count=1)
        sec = next(lbl for pat, lbl in SEC if re.search(pat, rel))
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', inner, re.S); title = html.unescape(re.sub(r'<[^>]+>', '', h1.group(1))).strip() if h1 else sec
        q = QUERY.get(sec) or re.sub(r'(?i)\b(explorer|guide|spot guide|season|calendar)\b', '', title).strip(' –-:')
        new = ('<section class="thero dmPH dmPHx" data-heroph="%s"><div class="wrap"><nav class="dmCrumb" aria-label="Breadcrumb">%s</nav><p class="eyebrow">%s</p>%s</div></section>' % (
            html.escape(q, quote=True), crumb, html.escape(sec), inner))
        s = s[:m.start()] + new + s[m.end():]
        open(f, 'w', encoding='utf8').write(s); n += 1
    # 24.9.39: pages built on the narrow 820 px shell (directory, events, highlights, hub pages) get the same hero and width as Fishing
    for f in sorted(glob.glob(os.path.join(R, '*.html')) + glob.glob(os.path.join(R, 'curated', '*.html'))):
        s = open(f, encoding='utf8').read()
        m = re.search(r'<main id="main"><div class="wrap">\s*(?:<p class="crumb">(.*?)</p>|<header><nav>(.*?)</nav></header>)?\s*(<h1[^>]*>.*?</h1>)(\s*<p class="lede">.*?</p>)?', s, re.S)
        if not m: continue
        crumb = m.group(1) or m.group(2) or '<a href="/">DipMapper</a>'; h1 = m.group(3); lede = (m.group(4) or '').strip()
        rel = os.path.relpath(f, R).replace(os.sep, '/')
        sec = 'Water places' if rel.startswith('curated/') else 'Water events' if 'events' in rel else 'Highlights' if 'highlights' in rel else next(lbl for pat, lbl in SEC if re.search(pat, rel))
        title = html.unescape(re.sub(r'<[^>]+>', '', h1)).strip()
        q = re.sub(r'(?i)^(fish and seafood by the water|beach, lake and harbour bars|water places) in ', '', title)
        hero = ('<section class="thero dmPH dmPHx" data-heroph="%s"><div class="wrap"><nav class="dmCrumb" aria-label="Breadcrumb">%s</nav><p class="eyebrow">%s</p>%s%s</div></section>' % (
            html.escape(q, quote=True), crumb, html.escape(sec), h1, lede))
        s = s[:m.start()] + hero + '<main id="main" class="shell article dmWideM"><div class="dmWideW">' + s[m.end():]
        open(f, 'w', encoding='utf8').write(s); n += 1
    print('hero unify: %d pages moved to the shared photo hero and width' % n); return n
if __name__ == '__main__': run()
