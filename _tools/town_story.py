"""DipMapper 24.9.64 – the long read for every destination: a Baedeker-style chapter written from everything DipMapper knows
about the place – the curated places around it (OpenStreetMap), official bathing-water classes (EEA), marinas, in-water wildlife
encounters, the night sky and the seasons. Every sentence carries a fact about this place; nothing is invented.
Destinations with a hand-written chapter (_tools/chapters/) get this as a second chapter, "The water around X in numbers".
Inserted in the Overview tab between <!--dm-story--> markers. Idempotent. Usage: python3 _tools/town_story.py [repo]"""
import collections, hashlib, html, json, math, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
P = lambda *a: os.path.join(R, *a)
E = lambda s: html.escape(str(s), quote=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from curate_osm import CAT
MF = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
def ic(n): return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg>' % n
def km(a, b, c, d):
    p = math.pi / 180; x = math.sin((c - a) * p / 2); y = math.sin((d - b) * p / 2)
    return 12742 * math.asin(math.sqrt(x * x + math.cos(a * p) * math.cos(c * p) * y * y))
def pick(key, opts): return opts[int(hashlib.md5(key.encode()).hexdigest(), 16) % len(opts)]
def fk(d): return '%d m' % round(d * 1000) if d < 1 else '%.1f km' % d if d < 10 else '%d km' % round(d)
def mrange(ms):
    ms = sorted(set(m for m in ms if 1 <= m <= 12))
    if not ms: return ''
    if len(ms) == 12: return 'all year'
    runs, cur = [], [ms[0]]
    for m in ms[1:]:
        if m == cur[-1] + 1: cur.append(m)
        else: runs.append(cur); cur = [m]
    runs.append(cur)
    if len(runs) > 1 and runs[0][0] == 1 and runs[-1][-1] == 12: runs = [runs[-1] + runs[0]] + runs[1:-1]
    return ', '.join(MF[r[0] - 1] if len(r) == 1 else '%s to %s' % (MF[r[0] - 1], MF[r[-1] - 1]) for r in runs)
FIXP = {'boat-rental': ('boat rental', 'boat rentals'), 'paddle-row': ('paddling or rowing base', 'paddling and rowing bases'), 'wake': ('wakeboard or water-ski place', 'wakeboard and water-ski places'), 'fish-food': ('fish restaurant', 'fish restaurants'), 'water-bar': ('waterfront bar', 'waterfront bars'), 'swim': ('bathing place', 'bathing places and beaches')}
def plural(n, k):
    if k in FIXP: return '%d %s' % (n, FIXP[k][n != 1])
    return '%d %s' % (n, (CAT[k][1] if n == 1 else CAT[k][0].lower()) if k in CAT else k)
GROUPS = [('swim', ['swim', 'pool', 'waterpark', 'thermal', 'sauna']), ('boat', ['marina', 'boat-rental', 'sailing', 'ferry', 'slipway', 'pier', 'paddle-row', 'putin', 'wake', 'kite-wind', 'surf', 'shop']),
          ('dive', ['dive-centre', 'dive-site', 'wreck']), ('nature', ['island', 'bay', 'cape', 'waterfall', 'spring', 'cave', 'viewpoint', 'lighthouse', 'castle', 'wildlife', 'aquarium', 'fishing']),
          ('food', ['fish-food', 'water-eat', 'water-bar', 'water-stay'])]
def run():
    towns = json.load(open(P('water', 'kg', 'towns.json'), encoding='utf8'))
    cur = json.load(open(P('water', 'cur', 'curated.json'), encoding='utf8'))['p']
    grid = collections.defaultdict(list)
    for r in cur: grid[(int(r[3] // .5), int(r[4] // .5))].append(r)
    mar = json.load(open(P('water', 'marinas.json'), encoding='utf8')) if os.path.exists(P('water', 'marinas.json')) else []
    enc = json.load(open(P('water', 'encounters.json'), encoding='utf8'))['items'] if os.path.exists(P('water', 'encounters.json')) else []
    sky = json.load(open(P('water', 'sky', 'sky.json'), encoding='utf8'))['towns'] if os.path.exists(P('water', 'sky', 'sky.json')) else {}
    hand = {os.path.basename(f)[:-5] for f in os.listdir(P('_tools', 'chapters')) if f.endswith('.html')}
    ch = []
    for key, t in towns.items():
        f = P(key + '.html')
        if t.get('la') is None or not os.path.exists(f): continue
        la, lo, nm = t['la'], t['lo'], t['name']; short = nm.split(' / ')[0]
        near = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for r in grid.get((int(la // .5) + dx, int(lo // .5) + dy), []):
                    d = km(la, lo, r[3], r[4])
                    if d <= 25: near.append((d, r))
        near.sort(key=lambda z: (-z[1][9], z[0]))
        byk = collections.defaultdict(list)
        for d, r in near: byk[r[1]].append((d, r))
        S = []   # (heading, paragraph html)
        # 1. at a glance
        tot = len(near)
        if tot:
            top = sorted(((k, len(v)) for k, v in byk.items()), key=lambda z: -z[1])[:5]
            S.append(('The water around %s at a glance' % short,
                      pick(key + 'a', ['Within 25 km of the centre DipMapper knows %d places on and by the water: %s.', 'Count what lies within 25 km and you reach %d water places – %s.', 'Around %s, inside a 15 km circle, there are %d mapped water places: %s.'.replace('Around %s, ', '')])
                      % (tot, ', '.join(plural(n, k) for k, n in top))))
        # 2. swimming
        sw = [x for k in GROUPS[0][1] for x in byk.get(k, [])]
        bw = t.get('bw') or {}
        p = []
        if sw:
            ex = ', '.join(E(r[2]) for d, r in sw[:4])
            p.append(pick(key + 's', ['For a swim there are %d places close by, among them %s.', 'Swimmers have %d options nearby – %s, for a start.', 'The nearest swims: %s, and %d more within 25 km.']) % ((len(sw), ex) if not pick(key + 's', ['a', 'b', 'c']) == 'c' else (ex, len(sw) - min(4, len(sw)))) if True else '')
        if bw and sum(bw.values()):
            n = sum(bw.values()); e = bw.get('E', 0)
            p.append('The official EU bathing-water monitoring covers %d sites around here; %d of them are classed excellent%s.' % (n, e, (', %d good' % bw['G']) if bw.get('G') else '') + (' A few are only sufficient or poor – the map shows which.' if bw.get('S') or bw.get('P') else ''))
        if p: S.append(('Where to swim', ' '.join(p)))
        # 3. on the water
        bo = [x for k in GROUPS[1][1] for x in byk.get(k, [])]
        mnear = sorted(((km(la, lo, m['la'], m['lo']), m) for m in mar if abs(m['la'] - la) < .3 and abs(m['lo'] - lo) < .4), key=lambda z: z[0])
        mnear = [z for z in mnear if z[0] <= 20]
        p = []
        if bo:
            kinds = collections.Counter(r[1] for d, r in bo)
            p.append('On the water itself: %s.' % ', '.join(plural(n, k) for k, n in kinds.most_common(4)))
        if mnear:
            big = max(mnear, key=lambda z: z[1]['cap'] or 0)
            p.append(pick(key + 'm', ['%d marinas and harbours lie within 20 km%s.', 'Boats berth in %d marinas within 20 km%s.']) % (len(mnear), (' – the largest, %s, has about %s berths' % (E(big[1]['n']), format(big[1]['cap'], ','))) if big[1]['cap'] else ''))
        dv = [x for k in GROUPS[2][1] for x in byk.get(k, [])]
        if dv:
            p.append('Divers and snorkellers find %s here%s.' % (', '.join(plural(len(byk[k]), k) for k in GROUPS[2][1] if byk.get(k)), (', the nearest wreck being %s' % E(byk['wreck'][0][1][2])) if byk.get('wreck') else ''))
        if p: S.append(('Boats, paddles and diving', ' '.join(p)))
        # 4. nature and sights
        na = [x for k in GROUPS[3][1] for x in byk.get(k, [])]
        if na:
            ex = [r for d, r in sorted(na, key=lambda z: z[0])][:5]
            S.append(('Islands, capes and other sights by the water', 'Worth the detour: %s. In all there are %s.' % (', '.join('%s (%s)' % (E(r[2]), CAT[r[1]][1]) for r in ex), ', '.join(plural(len(byk[k]), k) for k in GROUPS[3][1] if byk.get(k)))))
        # 5. wildlife
        en = sorted(((km(la, lo, e['la'], e['lo']), e) for e in enc if e['flag'] not in ('captive',)), key=lambda z: z[0])[:2]
        wl = t.get('wild') or []
        p = []
        if wl: p.append('Sea-life seasons close by: %s.' % '; '.join('%s, %d km away, %s' % (E(w[0]), w[1], mrange(w[2]) or 'in season') for w in wl[:3]))
        if en and en[0][0] <= 600:
            d, e = en[0]
            p.append('The nearest chance to be in the water with wild animals: %s, %s away – best %s%s.' % (E(e['name']), fk(d), mrange(e['months']) or 'in season', ' (look, don\'t swim)' if e['flag'] == 'restricted' else ''))
        if p: S.append(('Wildlife', ' '.join(p)))
        # 6. night
        sk = sky.get(key)
        if sk:
            p = []
            if sk.get('mw'): p.append('The core of the Milky Way rises high enough to see from %s%s.' % (mrange(sk['mw']), (', up to about %d° above the horizon' % sk['mw_alt']) if sk.get('mw_alt') else ''))
            hi = [e for e in sk.get('events', []) if e.get('hi')][:1]
            if hi: p.append('Mark the date: %s (%s).' % (E(hi[0]['txt'].split(' – ')[0]), hi[0]['d'][:10]))
            if sk.get('aurora') and sk['aurora'] != 'none': p.append('Northern lights: %s at this latitude.' % sk['aurora'])
            if p: S.append(('After dark', ' '.join(p)))
        if len(S) < 3: continue
        title = ('The water around %s in numbers' % short) if key in hand else ('%s for water lovers: the long read' % short)
        body = ''.join('<h3>%s</h3><p>%s</p>' % (E(h), x) for h, x in S)
        blk = ('<!--dm-story--><section class="tbox w dmChapter dmStory" id="long-read" data-dm-section="Overview"><div class="chA"><h2>%s</h2>%s'
               '<p class="chSrc">Built from DipMapper\'s data for this place: OpenStreetMap contributors (ODbL), EU bathing-water reporting (EEA), DipMapper\'s marina, wildlife and night-sky registers. Updated every night.</p></div></section><!--/dm-story-->') % (E(title), body)
        s = open(f, encoding='utf8').read()
        s2 = re.sub(r'<!--dm-story-->.*?<!--/dm-story-->', '', s, flags=re.S)
        m = re.search(r'<!--/dm-chapter-->', s2) or re.search(r'<!--dm-ideas-->', s2)
        if not m: continue
        k = m.end() if s2[m.start():m.start() + 4] == '<!--' and '/dm-chapter' in m.group(0) else m.start()
        s2 = s2[:k] + blk + s2[k:]
        if s2 != s: open(f, 'w', encoding='utf8').write(s2); ch.append(key + '.html')
    print('town story: %d destinations' % len(ch)); return ch
if __name__ == '__main__': run()
