"""DipMapper 24.9.48 – the ontology made visible on every entity page (town guides, picks, highlights, spot guides):
a "How it connects" panel with a radial graph of the nearest linked instances of each class (wildlife, wetlands,
experiences, highlights, events, water places, other towns), a legend with the counts per class within reach, and
numbered relation cards that open each linked page. Static HTML + SVG, built from water/kg/graph.json; idempotent
between <!--dmOnto--> markers.  Usage: python3 _tools/onto_panel.py [repo]"""
import html, json, math, os, re, sys, collections
R = sys.argv[1] if len(sys.argv) > 1 else '.'
E = lambda s: html.escape(str(s), quote=True)
TY = {'T': ('Town guide', 'Town guides', '#c2410c', 'city'), 'W': ('Wildlife season', 'Wildlife seasons', '#6741d9', 'binoculars'),
      'R': ('Protected wetland', 'Protected wetlands', '#2f855a', 'leaf'), 'X': ('Experience', 'Experiences', '#b45309', 'star'),
      'H': ('Highlight', 'Highlights', '#db2777', 'sparkle'), 'E': ('Water event', 'Water events', '#ea580c', 'calendar'),
      'S': ('Wind spot', 'Wind spots', '#0f766e', 'wind'), 'P': ('Water place', 'Water places', '#0b6e7f', 'pin'),
      'A': ('Atlas feature', 'Atlas features', '#0369a1', 'drop')}
REACH = {'T': 40, 'P': 12, 'W': 60, 'R': 30, 'X': 40, 'A': 15, 'S': 40, 'H': 80, 'E': 60}
ORDER = 'WHXRSETPA'
MN = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
RX = re.compile(r'<!--dmOnto-->.*?<!--/dmOnto-->', re.S)

def km(a, b, c, d):
    p = math.pi / 180; x = math.sin((c - a) * p / 2); y = math.sin((d - b) * p / 2)
    return 12742 * math.asin(math.sqrt(x * x + math.cos(a * p) * math.cos(c * p) * y * y))

WHY = [(r'bath|bathing|beach|lido|swim', 'a swim stop'), (r'pool', 'for a rainy day'), (r'thermal|spa|sauna', 'warm up after the water'), (r'restaurant|seafood|fish', 'lunch by the water'),
       (r'bar|cafe|café', 'a drink with a view'), (r'ferry|pier|boat', 'see it from the water'), (r'rental|hire', 'take a boat out'), (r'marina|harbour|sailing', 'boats and sailing'),
       (r'island', 'a boat trip out'), (r'waterfall|viewpoint|castle|lighthouse', 'a walk with a view'), (r'stay|hotel', 'a bed by the water'), (r'dive|snorkel|wreck', 'under water'), (r'kite|surf|wind', 'wind and waves')]
def rel(n, d):
    dd = '%d m' % round(d * 1000) if d < 1 else ('%.1f km' % d if d < 10 else '%d km' % round(d))
    t = n[1]
    if t == 'W': return 'wildlife within reach · %s%s' % (dd, (' · best ' + ' '.join(MN[m - 1] for m in n[8][:3])) if len(n) > 8 and n[8] else '')
    if t == 'R': return 'Ramsar wetland · ' + dd
    if t == 'E': return 'event%s · %s' % ((' · ' + n[6]) if n[6] else '', dd)
    if t == 'P':
        k = (n[6] or 'water place'); kl = k.lower()
        why = next((w for rx, w in WHY if re.search(rx, kl)), '')
        return '%s · %s%s' % (k, dd, (' – ' + why) if why else '')
    if t == 'A':
        k = n[0][2:].split('.')[0]; k = re.sub(r'-[a-z-]+$', '', k) if not k.startswith('hot-spring') else 'hot spring'
        return '%s in the water atlas · %s' % (k.replace('-', ' '), dd)
    return '%s · %s' % (TY[t][0].lower() if t != 'X' else (n[6] or 'experience').lower(), dd)

def page_of(n):
    t, i = n[1], n[0][2:]
    if t == 'T': return n[5].lstrip('/') + '.html'
    if t == 'X': return 'pick-%s.html' % i
    if t == 'H': return 'hl/%s.html' % i
    if t == 'S': return n[5].lstrip('/') + '.html'
    return None

def url(n):
    t, i = n[1], n[0][2:]
    if t == 'X' and os.path.exists(os.path.join(R, 'pick-%s.html' % i)): return '/pick-' + i
    if t == 'H' and os.path.exists(os.path.join(R, 'hl', i + '.html')): return '/hl/' + i
    if t == 'A' and '.' in i: pg, anc = i.split('.', 1); return '/atlas/%s#%s' % (pg, anc)
    return n[5] if len(n) > 5 else ''

def panel(c, grid):
    la, lo = c[3], c[4]; cand = []
    for gx in range(int(math.floor(la)) - 1, int(math.floor(la)) + 2):
        for gy in range(int(math.floor(lo)) - 2, int(math.floor(lo)) + 3):
            for n in grid.get((gx, gy), ()):
                if n is c or n[0] == c[0]: continue
                d = km(la, lo, n[3], n[4])
                if d <= REACH[n[1]] and url(n) and url(n).split('#')[0] != (c[5] if len(c) > 5 else '').split('#')[0]: cand.append((d, n))
    # 24.9.78: only what makes a day of it – no schools, offices or clubs' addresses, at most a few plain water places
    JUNK = re.compile(r'(?i)hochschule|universit|school|schule|college|institut|office|amt\b|verwaltung|hospital|klinik|association|verein|parking|parkplatz|camping office')
    _me = (c[2] or '').lower()
    cand = [(d, n) for d, n in cand if not JUNK.search(n[2] or '') and not ((n[2] or '').lower() in _me or _me in (n[2] or '').lower())]
    if len(cand) < 3: return ''
    cand.sort(key=lambda x: x[0])
    cnt = collections.Counter(n[1] for d, n in cand)
    per, pick, seen = collections.Counter(), [], set()
    for t in ORDER:
        for d, n in cand:
            if n[1] != t: continue
            key = n[1] + (str(n[8]) if n[1] == 'P' and len(n) > 8 else n[0][2:].split('-')[0] if n[1] == 'A' else '')
            if per[key] >= (2 if t == 'P' else 3) or n[2] in seen or (t == 'P' and sum(1 for _, z in pick if z[1] == 'P') >= 4): continue
            per[key] += 1; seen.add(n[2]); pick.append((d, n))
    pick = pick[:12]
    if len(pick) < 3: return ''
    W, H, cx, cy, rx, ry = 760, 400, 380, 200, 245, 140
    k = len(pick); nodes = []
    for i, (d, n) in enumerate(pick):
        a = -math.pi / 2 + math.pi / k + 2 * math.pi * i / k  # 24.9.78: half a step off the vertical – no node sits straight above or below the centre
        nodes.append((cx + rx * math.cos(a), cy + ry * math.sin(a), d, n, i + 1))
    # 24.9.78: labels never overlap – each pill is placed beside its node, then pushed away from any other pill or node it touches
    LB = []
    for x, y, d, n, i in nodes:
        lab = n[2] if len(n[2]) <= 24 else n[2][:23].rstrip() + '…'
        tw = 7.2 * len(lab) + 18
        if abs(x - cx) < 70: lx, ly = x - tw / 2, (y - 56 if y < cy else y + 30)
        else: lx, ly = (x + 28 if x >= cx else x - 28 - tw), y - 13
        LB.append([lx, ly, tw, lab])
    def _hit(a1, b1):
        return a1[0] < b1[0] + b1[2] + 4 and b1[0] < a1[0] + a1[2] + 4 and a1[1] < b1[1] + b1[3] + 3 and b1[1] < a1[1] + a1[3] + 3
    for _ in range(40):
        moved = False
        for j, (x, y, d, n, i) in enumerate(nodes):
            r = (LB[j][0], LB[j][1], LB[j][2], 26)
            obst = [(LB[q][0], LB[q][1], LB[q][2], 26) for q in range(j)] + [(nodes[q][0] - 22, nodes[q][1] - 22, 44, 44) for q in range(len(nodes)) if q != j]
            if any(_hit(r, o) for o in obst):
                if abs(x - cx) < 70: LB[j][0] += 10 if x >= cx else -10   # above or below the centre: slide sideways
                else: LB[j][1] += -8 if y < cy else 8
                moved = True
        if not moved: break
    # 24.9.66: ontology redesign – distance rings, curved links in the class colour, icon nodes, labels on pills, a glowing centre
    sv = ['<svg class="onG" viewBox="-90 -30 %d %d" role="img" aria-label="%s and the %d places it connects to">' % (W + 180, H + 60, E(c[2]), k),
          '<defs><radialGradient id="onBg" cx="50%%" cy="50%%" r="50%%"><stop offset="0" stop-color="#e6f6f3"/><stop offset="1" stop-color="#e6f6f3" stop-opacity="0"/></radialGradient>'
          '<radialGradient id="onCt" cx="35%%" cy="30%%" r="75%%"><stop offset="0" stop-color="#0f8f86"/><stop offset="1" stop-color="#053b46"/></radialGradient>'
          '<filter id="onSh" x="-30%%" y="-30%%" width="160%%" height="160%%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#06343c" flood-opacity=".22"/></filter></defs>',
          '<ellipse cx="%d" cy="%d" rx="%d" ry="%d" fill="url(#onBg)"/>' % (cx, cy, rx + 70, ry + 55)]
    for f in (.45, .75, 1.0):
        sv.append('<ellipse cx="%d" cy="%d" rx="%.0f" ry="%.0f" fill="none" stroke="#0a8a84" stroke-opacity=".14" stroke-dasharray="3 6"/>' % (cx, cy, rx * f, ry * f))
    for x, y, d, n, i in nodes:
        mx, my = (cx + x) / 2, (cy + y) / 2; dx, dy = x - cx, y - cy; L = math.hypot(dx, dy) or 1
        qx, qy = mx - dy / L * 18, my + dx / L * 18
        sv.append('<path data-t="%s" d="M%d %d Q%.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-opacity=".55" stroke-width="%.1f" stroke-linecap="round"/>' % (n[1], cx, cy, qx, qy, x, y, TY[n[1]][2], max(1.6, 4.2 - d / 15)))
    sv.append('<circle cx="%d" cy="%d" r="72" fill="#0a8a84" fill-opacity=".10"/><circle cx="%d" cy="%d" r="62" fill="url(#onCt)" filter="url(#onSh)"/>' % (cx, cy, cx, cy))
    words, lines = c[2].split(), ['']
    for w in words:
        if len(lines[-1]) + len(w) + 1 > 13 and lines[-1]: lines.append(w)
        else: lines[-1] = (lines[-1] + ' ' + w).strip()
    if len(lines) > 4: lines = lines[:4]; lines[3] = lines[3][:11].rstrip() + '…'
    y0 = cy + 5 - (len(lines) - 1) * 8
    sv.append('<text x="%d" y="%d" text-anchor="middle" class="onC">%s</text>' % (cx, y0, ''.join('<tspan x="%d" dy="%d">%s</tspan>' % (cx, 0 if q == 0 else 16, E(l)) for q, l in enumerate(lines))))
    for x, y, d, n, i in nodes:
        lx, ly, tw, lab = LB[i - 1]
        col = TY[n[1]][2]
        sv.append('<a href="%s" data-i="%d" data-t="%s"><g class="onN" filter="url(#onSh)"><rect class="onP" x="%.1f" y="%.1f" width="%.1f" height="26" rx="13" fill="#fff" stroke="%s" stroke-opacity=".25"/>'
                  '<text x="%.1f" y="%.1f" text-anchor="start" class="onL">%s</text>'
                  '<circle class="onB" cx="%.1f" cy="%.1f" r="20" style="fill:%s"/><use href="/icons.svg#i-%s" x="%.1f" y="%.1f" width="18" height="18" class="onU" style="color:#fff"/>'
                  '<circle class="onBd" cx="%.1f" cy="%.1f" r="8" style="fill:#fff" stroke="%s" stroke-width="1.5"/><text x="%.1f" y="%.1f" text-anchor="middle" class="onI" fill="%s">%d</text></g></a>' % (
                      E(url(n)), i, n[1], lx, ly, tw, col, lx + 9, ly + 17.5, E(lab), x, y, col, TY[n[1]][3], x - 9, y - 9, x + 15, y - 15, col, x + 15, y - 11.5, col, i))
    sv.append('</svg>')
    leg = ''.join('<button type="button" class="onK" data-t="%s" style="--c:%s"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg><b>%d</b> %s</button>' % (
        t, TY[t][2], TY[t][3], cnt[t], TY[t][0] if cnt[t] == 1 else TY[t][1]) for t in ORDER if cnt[t])
    cards = ''.join('<a class="onR" href="%s" data-i="%d" data-t="%s" data-la="%.5f" data-lo="%.5f" data-k="%s" data-ic="%s" style="--c:%s"><i>%d</i><span><b>%s</b><small>%s</small></span></a>' % (
        E(url(n)), i, n[1], n[3], n[4], E(TY[n[1]][0]), TY[n[1]][3], TY[n[1]][2], i, E(n[2]), E(rel(n, d))) for x, y, d, n, i in nodes)
    return ('<!--dmOnto--><section class="dmOnto" data-dm-section="Overview" aria-labelledby="onH"><span class="onKk">Around here</span><h2 id="onH">Make a day of it around %s</h2>'
            '<p class="onP">What goes with it, nearest first, and why each one fits – tap one to see it. Within reach: %s.</p><div class="onLeg">%s</div>'
            '<div class="onW">%s<div class="onRs">%s</div></div><p class="onS"><a href="/graph?id=%s">Everything linked to this place</a></p></section><!--/dmOnto-->') % (
        E(c[2]), ', '.join('%d %s' % (cnt[t], (TY[t][0] if cnt[t] == 1 else TY[t][1]).lower()) for t in ORDER if cnt[t]), leg, ''.join(sv), cards, E(c[0]))

def run():
    global JSV
    import hashlib
    try: JSV = hashlib.md5(open(os.path.join(R, 'dm-onto.js'), 'rb').read()).hexdigest()[:12]
    except Exception: JSV = '0'
    try: N = __import__('curjson').load(os.path.join(R, 'water/kg/graph.json'), key='n')['n']
    except Exception: print('onto_panel: no graph'); return []
    grid = collections.defaultdict(list)
    for n in N:
        if len(n) > 4 and isinstance(n[3], (int, float)) and isinstance(n[4], (int, float)): grid[(int(math.floor(n[3])), int(math.floor(n[4])))].append(n)
    done, ch = 0, []
    for c in N:
        if c[1] not in 'TXHS' or len(c) < 6: continue
        pg = page_of(c)
        if not pg: continue
        p = os.path.join(R, pg)
        if not os.path.exists(p): continue
        s = open(p, encoding='utf8').read(); s0 = s
        s = RX.sub('', s); s = re.sub(r'<script src="/dm-onto\.js\?v=[0-9a-f]+" defer></script>', '', s)
        b = panel(c, grid)
        if b:
            m = re.search(r'<section class="khS dmFb"', s)
            at = m.start() if m else s.rfind('</main>')
            if at < 0: continue
            s = s[:at] + b + s[at:]; done += 1
            s = s.replace('</body>', '<script src="/dm-onto.js?v=%s" defer></script></body>' % JSV, 1)
        if s != s0: open(p, 'w', encoding='utf8').write(s); ch.append(pg)
    print('onto_panel: %d entity pages show their connections (%d changed)' % (done, len(ch))); return ch
if __name__ == '__main__': run()
