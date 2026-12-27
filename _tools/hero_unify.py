"""DipMapper 24.9.39 – one hero design on every page. Pages still carrying the older plain hero
(<section class="hero"><div class="wrap"><p class="crumb">…</p><h1>…</h1><p class="lead">…</p>…) get the same photo hero as
Fishing and Diving: breadcrumb, eyebrow with the section name, title, lede and a photo found in advance (data-heroph).
Nothing is removed – every element inside the old hero is kept in order. Idempotent.  Usage: python3 _tools/hero_unify.py [repo]"""
import glob, html, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
SEC = [(r'^spot/', 'Water sports spot guide'), (r'^waters/', 'Fishing water'), (r'^fish/', 'Fish species'), (r'^guides/', 'Guide'), (r'^p/', 'Water experience'),
       (r'kite', 'Kitesurfing'), (r'windsurf', 'Windsurfing'), (r'surf', 'Surfing'), (r'sail', 'Sailing'), (r'dark-sky', 'Dark skies'), (r'wetland', 'Wetlands'),
       (r'whale|wildlife', 'Sea life'), (r'aquarium', 'Aquariums'), (r'scuba|snorkel|dive', 'Diving'), (r'water-experiences-', 'Water experiences'), (r'', 'DipMapper')]
QUERY = {'Surfing': 'surfer riding wave|surfing hossegor|river surfing eisbach', 'Kitesurfing': 'kitesurfing|kitesurfer tarifa|kiteboarding jump', 'Windsurfing': 'windsurfing|windsurfer sylt|windsurfing fuerteventura', 'Sailing': 'sailing yacht|sailing regatta lake|catamaran sailing turquoise|sailboat sunset harbour', 'Dark skies': 'milky way lake|night sky stars mountain lake|bioluminescence beach night',
         'Wetlands': 'wetland birds', 'Sea life': 'humpback whale', 'Aquariums': 'aquarium tunnel', 'Diving': 'coral reef diver'}
def run():
    n = 0
    for f in sorted(glob.glob(os.path.join(R, '*.html')) + glob.glob(os.path.join(R, '*', '*.html')) + glob.glob(os.path.join(R, 'curated', '*', '*.html'))):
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
    for f in sorted(glob.glob(os.path.join(R, '*.html')) + glob.glob(os.path.join(R, 'curated', '*.html')) + glob.glob(os.path.join(R, 'curated', '*', '*.html')) + glob.glob(os.path.join(R, 'hl', '*.html'))):
        s = open(f, encoding='utf8').read()
        m = re.search(r'<main id="main"><div class="wrap">\s*(?:<p class="crumb">(.*?)</p>|<header><nav>(.*?)</nav></header>)?\s*(<h1[^>]*>.*?</h1>)(\s*<p class="lede">.*?</p>)?', s, re.S)
        if not m: continue
        crumb = m.group(1) or m.group(2) or '<a href="/">DipMapper</a>'; h1 = m.group(3); lede = (m.group(4) or '').strip()
        rel = os.path.relpath(f, R).replace(os.sep, '/')
        sec = 'Water places' if rel.startswith('curated/') else 'Water events' if 'events' in rel else 'Highlights' if ('highlights' in rel or rel.startswith('hl/')) else next(lbl for pat, lbl in SEC if re.search(pat, rel))
        title = html.unescape(re.sub(r'<[^>]+>', '', h1)).strip()
        q = re.sub(r'(?i)^(fish and seafood by the water|beach, lake and harbour bars|water places) in ', '', title)
        hero = ('<section class="thero dmPH dmPHx" data-heroph="%s"><div class="wrap"><nav class="dmCrumb" aria-label="Breadcrumb">%s</nav><p class="eyebrow">%s</p>%s%s</div></section>' % (
            html.escape(q, quote=True), crumb, html.escape(sec), h1, lede))
        s = s[:m.start()] + hero + '<main id="main" class="shell article dmWideM"><div class="dmWideW">' + s[m.end():]
        open(f, 'w', encoding='utf8').write(s); n += 1
    print('hero unify: %d pages moved to the shared photo hero and width' % n); dedupe(); return n
# 24.9.41: every page gets its own header photo – no two pages share the same photo search
FIX = [(r'^danger-zones\.html$', 'storm waves lighthouse|tsunami evacuation sign|stormy sea coast'), (r'^night-sky\.html$', 'milky way lake|milky way beach|starry sky reflection lake'), (r'^trips\.html$', 'tropical beach turquoise water|lake boat summer|coastal village harbour'), (r'^kitesurfing-explorer\.html$', 'kitesurfing|kitesurfer tarifa|kiteboarding jump'), (r'^windsurfing-explorer\.html$', 'windsurfing|windsurfer sylt|windsurfing fuerteventura'),
       (r'^surfing-explorer\.html$', 'surfer riding wave|surfing hossegor|river surfing eisbach'), (r'^snorkel\.html$', 'snorkeling coral reef|snorkeler tropical fish'),
       (r'^scuba\.html$', 'scuba diver coral reef|scuba diving wreck'), (r'^snorkel-excursion\.html$', 'snorkeling boat trip|snorkel excursion lagoon'),
       (r'^whale-watch\.html$', 'humpback whale breaching|whale watching boat'), (r'^wildlife-guide\.html$', 'sea turtle|harbour seal|puffin'),
       (r'^wildlife-calendar-legacy\.html$', 'dolphins|orca'), (r'^aquariums-in-shopping-malls\.html$', 'aquarium shopping mall|aquarium tank fish'),
       (r'^press-coverage\.html$', 'lake swimming|beach aerial')]
POOL = [(r'aquarium', ['aquarium tunnel sharks', 'jellyfish aquarium', 'coral reef fish']),
        (r'kayak|paddle|canoe|sup', ['sea kayak coast', 'canoe lake mountains', 'stand up paddle lake']),
        (r'raft|canyon', ['white water rafting', 'canyoning waterfall', 'river gorge turquoise']),
        (r'ferry|boat', ['ferry boat fjord', 'lake steamer switzerland', 'boat trip turquoise bay']),
        (r'dive|diving|snorkel|reef', ['scuba diver coral reef', 'snorkeling turtle', 'manta ray']),
        (r'kite', ['kitesurfing', 'kitesurfer tarifa', 'kiteboarding jump']),
        (r'surf', ['surfer riding wave', 'surfing hossegor', 'river surfing eisbach']),
        (r'sail|regatta', ['sailing yacht', 'sailing regatta lake', 'catamaran sailing turquoise']),
        (r'sky|night|star', ['milky way lake', 'night sky stars mountain lake', 'bioluminescence beach night']),
        (r'whale|wildlife|sea life|dolphin|seal', ['humpback whale breaching', 'dolphins jumping', 'grey seal']),
        (r'thermal|spa|sauna|bath', ['thermal bath steam winter', 'hot spring pool mountains', 'sauna lake finland']),
        (r'ice|skat|winter', ['ice skating frozen lake', 'natural ice rink alps', 'frozen lake skating']),
        (r'fish', ['fly fishing river', 'fishing boat sunrise', 'angler lake']),
        (r'lake|zurich|meilen|switzerland', ['alpine lake swimming', 'lake zurich swimming', 'mountain lake turquoise']),
        (r'', ['turquoise sea beach aerial', 'alpine lake swimming', 'mediterranean harbour town'])]
def dedupe():
    n = 0
    for f in sorted(glob.glob(os.path.join(R, '*.html')) + glob.glob(os.path.join(R, '*', '*.html')) + glob.glob(os.path.join(R, 'curated', '*', '*.html'))):
        rel = os.path.relpath(f, R).replace(os.sep, '/'); s = open(f, encoding='utf8').read()
        m = re.search(r'data-heroph="([^"]*)"', s)
        if not m: continue
        cur = html.unescape(m.group(1)); new = None
        for pat, q in FIX:
            if re.search(pat, rel): new = q
        b = os.path.basename(rel)[:-5]
        if not new and rel.startswith('spot/'):
            act = {'kite': 'kitesurfing', 'wind': 'windsurfing', 'sail': 'sailing', 'surf': 'surfing'}.get(b.split('-')[0])
            if act and not cur.lower().startswith(act): new = '%s %s|%s' % (act, cur.split('|')[0], cur.split('|')[0])
        if not new and rel.startswith('waters/') and '|' not in cur and not cur.lower().startswith('fishing'): new = 'fishing %s|%s' % (cur, cur)
        if not new and rel.startswith('curated/'):
            if b.startswith('fish-food-') and 'seafood' not in cur: new = '%s seafood restaurant|%s fish market|%s harbour' % (cur, cur, cur)
            elif b.startswith('water-bar-') and 'bar' not in cur: new = '%s beach bar|%s sunset beach|%s waterfront' % (cur, cur, cur)
            elif re.match(r'^[a-z-]+$', b) and '-' not in b.replace('south-africa', 'x').replace('new-zealand', 'x') and '|' not in cur and 'coast' not in cur: new = '%s coast|%s lake|%s beach' % (cur, cur, cur)
        # 24.9.45: every header rotates through at least three photos
        base = new or cur; parts = [x for x in base.split('|') if x.strip()]
        if len(parts) < 3:
            pool = POOL[-1][1]
            for pat, q in POOL:
                if re.search(pat, rel + ' ' + base.lower()): pool = q; break
            for q in pool:
                if len(parts) >= 3: break
                if q not in parts: parts.append(q)
            new = '|'.join(parts)
        if new and new != cur:
            s = s[:m.start(1)] + html.escape(new, quote=True) + s[m.end(1):]; open(f, 'w', encoding='utf8').write(s); n += 1
    print('hero photos: %d pages given their own photo search' % n); return n
def fill():
    """24.9.45: every photo header (thero) gets a photo search with at least three rotating photos."""
    n = 0
    for f in sorted(glob.glob(os.path.join(R, '*.html')) + glob.glob(os.path.join(R, '*', '*.html')) + glob.glob(os.path.join(R, 'curated', '*', '*.html'))):
        rel = os.path.relpath(f, R).replace(os.sep, '/')
        if rel.startswith(('_tools/', 'embed-', 'pick-', 'town-', 'hl/', 'spot/', 'p/', 'curated/', 'waters/', 'fish/', 'guides/', 'wildlife-species-', 'atlas/', 'pick/')) or rel in ('404.html', 'index.html'): continue  # place pages keep their own photos
        s = open(f, encoding='utf8').read()
        m = re.search(r'<section class="([^"]*\bthero\b[^"]*)"(?![^>]*data-heroph)([^>]*)>', s)
        if not m or 'data-heroph' in s: continue
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S); t = re.sub(r'<[^>]+>', ' ', h1.group(1)).lower() if h1 else ''
        pool = POOL[-1][1]
        for pat, q in POOL:
            if re.search(pat, rel + ' ' + t): pool = q; break
        s = s[:m.end(2)] + ' data-heroph="%s"' % html.escape('|'.join(pool), quote=True) + s[m.end(2):]
        open(f, 'w', encoding='utf8').write(s); n += 1
    print('hero photos: %d plain headers given rotating photos' % n); return n
if __name__ == '__main__': run(); fill(); dedupe()
