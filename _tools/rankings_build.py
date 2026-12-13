"""DipMapper data rankings: ranked charts with flags, icons and an annotated reading, built from data we hold
(EEA bathing water classifications, our experience catalogue, EOT20 tide constituents). Static HTML, no scripts needed,
readable at once by people and search engines. Re-run after data updates: python3 _tools/rankings_build.py [repo dir]"""
import json, os, re, sys, glob, math, html as H, collections, statistics, time
R = sys.argv[1] if len(sys.argv) > 1 else '.'
E = lambda s: H.escape(str(s), quote=True)
I = lambda n: '<svg class="ic" aria-hidden="true" focusable="false"><use href="/icons.svg#i-' + n + '"/></svg>'
MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
FULL = 'January February March April May June July August September October November December'.split()
TODAY = time.strftime('%d %B %Y').lstrip('0')
EEA = {'AL': 'Albania', 'AT': 'Austria', 'BE': 'Belgium', 'BG': 'Bulgaria', 'CH': 'Switzerland', 'CY': 'Cyprus', 'CZ': 'Czechia', 'DE': 'Germany', 'DK': 'Denmark',
       'EE': 'Estonia', 'EL': 'Greece', 'ES': 'Spain', 'FI': 'Finland', 'FR': 'France', 'HR': 'Croatia', 'HU': 'Hungary', 'IE': 'Ireland', 'IT': 'Italy', 'LT': 'Lithuania',
       'LU': 'Luxembourg', 'LV': 'Latvia', 'MT': 'Malta', 'NL': 'Netherlands', 'PL': 'Poland', 'PT': 'Portugal', 'RO': 'Romania', 'SE': 'Sweden', 'SI': 'Slovenia', 'SK': 'Slovakia'}
ISO = {'EL': 'gr', 'UK': 'gb'}
CONT = {}
for c, ks in {'Europe': 'AL AT BE BG CH CY CZ DE DK EE ES FI FO FR GB GR HR HU IE IS IT LT LU LV MC ME MT NL NO PL PT RO SE SI SK TR',
              'Asia': 'AE BH CN HK ID IN JP KR KW LA LK MV MY OM PH QA SA SG TH TW VN',
              'Africa': 'EG KE MA MG MU MW MZ NA RE RW SC TZ ZA ZM',
              'North America': 'AI AW BM BS BZ CA CR DO GL KY MX PA PR TC US VI',
              'South America': 'AR BR CL CO EC PE UY',
              'Oceania': 'AU CK FJ NC NU NZ PF PW TO VU WS'}.items():
    for k in ks.split(): CONT[k] = c
CICON = {'Europe': 'columns', 'Asia': 'sparkle', 'Africa': 'sunrise', 'North America': 'compass', 'South America': 'leaf', 'Oceania': 'palm'}
def flag(cc, alt=''):
    f = ISO.get(cc, cc).lower()
    return '<img class="rkF" src="/flags/%s.png" alt="%s" width="22" height="15" loading="lazy">' % (f, E(alt)) if os.path.exists(os.path.join(R, 'flags', f + '.png')) else '<span class="rkF0"></span>'
def pct(x): return '%d%%' % round(x * 100) if x * 100 >= 1 or x == 0 else '<1%'
def num(x): return '{:,}'.format(x)

# ---------- charts (plain HTML and CSS: crisp, responsive, no script) ----------
def bars(rows, unit='', maxv=None, note=None, hi=3):
    """rows: (label_html, value, display, sub)"""
    m = maxv or max([r[1] for r in rows] or [1]) or 1
    li = []
    for i, (lab, v, disp, sub) in enumerate(rows):
        w = max(1.5, 100.0 * v / m)
        li.append('<li class="%s"><span class="rkN">%d</span><span class="rkL">%s%s</span><span class="rkB"><i style="width:%.1f%%"></i></span><b class="rkV">%s</b></li>'
                  % ('top' if i < hi else '', i + 1, lab, ('<small>' + sub + '</small>') if sub else '', w, disp))
    return '<figure class="rkChart"><ol class="rkBars">%s</ol>%s</figure>' % (''.join(li), ('<figcaption>' + note + '</figcaption>') if note else '')
def stack(rows, keys, names, note=None):
    """rows: (label_html, {key: count}) – share of each class, 100% wide"""
    li = []
    for lab, d in rows:
        t = sum(d.get(k, 0) for k in keys) or 1
        segs = ''.join('<i class="s-%s" style="width:%.2f%%" title="%s: %s"></i>' % (k, 100.0 * d.get(k, 0) / t, names[k], pct(d.get(k, 0) / t)) for k in keys if d.get(k, 0))
        li.append('<li><span class="rkL">%s</span><span class="rkS">%s</span></li>' % (lab, segs))
    leg = ''.join('<span><i class="s-%s"></i>%s</span>' % (k, names[k]) for k in keys)
    return '<figure class="rkChart"><div class="rkLeg">%s</div><ol class="rkStack">%s</ol>%s</figure>' % (leg, ''.join(li), ('<figcaption>' + note + '</figcaption>') if note else '')
def months(vals, note=None, mark=None):
    m = max(vals) or 1
    cols = ''.join('<li class="%s"><b>%s</b><span><i style="height:%.1f%%"></i></span><small>%s</small></li>' % ('pk' if mark and i in mark else '', num(v), max(2, 100.0 * v / m), MON[i]) for i, v in enumerate(vals))
    return '<figure class="rkChart"><ol class="rkCols">%s</ol>%s</figure>' % (cols, ('<figcaption>' + note + '</figcaption>') if note else '')
def stat(items):
    return '<div class="rkStats">' + ''.join('<div><span>%s</span><b>%s</b><small>%s</small></div>' % (I(ic), v, E(t)) for ic, v, t in items) + '</div>'

# ---------- data ----------
def eea():
    S = []
    for f in glob.glob(os.path.join(R, 'water/w_*.json')):
        for r in json.load(open(f, encoding='utf8')).get('p', []):
            if len(r) >= 6 and r[3] in EEA: S.append(r)
    return S
PICKS = json.load(open(os.path.join(R, 'picks.json'), encoding='utf8'))
for p in PICKS:
    if p.get('cc') == 'VN': p['c'] = 'Vietnam'
    if p.get('cc') == 'TZ': p['c'] = 'Tanzania'
    if p.get('cc') == 'LA': p['c'] = 'Laos'

PAGES = []   # (slug, title, short, icon, teaser chart html, intro)
def page(slug, title, desc, h1, lede, icon, hero_q, body, teaser, related):
    PAGES.append((slug, title, desc, h1, lede, icon, hero_q, body, teaser, related))

# 1. cleanest bathing water by country
S = eea()
def cls(r, i=0): return r[5][i] if len(r[5]) > i else '-'
by = collections.defaultdict(collections.Counter)
for r in S: by[r[3]][cls(r)] += 1
rows = []
for cc, d in by.items():
    t = sum(d[k] for k in 'EGSP')
    if t >= 30: rows.append((cc, d['E'] / t, t, d))
rows.sort(key=lambda x: (-x[1], -x[2]))
tot = collections.Counter(); [tot.update(d) for d in by.values()]
eu_share = tot['E'] / max(1, sum(tot[k] for k in 'EGSP'))
top, sec, last = rows[0], rows[1], rows[-1]
med = statistics.median(x[1] for x in rows)
big = max(rows, key=lambda x: x[2])
above90 = [x for x in rows if x[1] >= 0.9]
chart1 = bars([(flag(cc, EEA[cc]) + E(EEA[cc]), v, pct(v), '%s sites' % num(t)) for cc, v, t, d in rows], note='Share of classified bathing waters rated “excellent” for the 2025 season. Countries with at least 30 classified sites. Source: European Environment Agency (CC BY 4.0).')
txt1 = ('<p>%s leads Europe: %s of its %s classified bathing waters earned the top grade in 2025, ahead of %s at %s. Across all %s classified sites in the EEA data, the share is %s – so the typical swim in Europe is in water that passes the strictest test the rules set.</p>'
        '<p>The middle of the table sits at %s. %d countries clear 90 percent, which tells you that “excellent” is the norm rather than the exception on most coasts and lakes. At the other end, %s rates %s of its sites excellent%s – the place where checking the individual beach matters most.</p>'
        '<p>Size changes the picture. %s has by far the most bathing waters (%s) and still lands at %s – keeping thousands of sites at the top grade is harder than keeping a few dozen. Small countries with only coastal sites tend to score high; countries with many lakes and slow rivers have more sites where a summer storm can wash in bacteria.</p>'
        % (E(EEA[top[0]]), pct(top[1]), num(top[2]), E(EEA[sec[0]]), pct(sec[1]), num(sum(tot[k] for k in 'EGSP')), pct(eu_share), pct(med), len(above90), E(EEA[last[0]]), pct(last[1]), (' and %s good or better' % pct((last[3]['E'] + last[3]['G']) / max(1, sum(last[3][k] for k in 'EGSP')))),
           E(EEA[big[0]]), num(big[2]), pct(big[1])))
how = ('<p class="rkHow"><b>%s How the grade works.</b> Under the EU Bathing Water Directive each site is sampled through the season for two bacteria that point to sewage or animal waste, and the last four seasons decide the class: excellent, good, sufficient or poor. It says nothing about jellyfish, algae on the day or currents – the beach flag and lifeguards do.</p>' % I('book'))
page('ranking-cleanest-bathing-water-countries', 'Cleanest bathing water in Europe: countries ranked (2025)',
     'Which European countries have the cleanest bathing water? %d countries ranked by their share of excellent sites in the 2025 EEA classification, with the full table.' % len(rows),
     'Cleanest bathing water in Europe, country by country', 'The share of beaches and lakes rated excellent in 2025 – %s leads, the European average is %s.' % (EEA[top[0]], pct(eu_share)),
     'drop', 'clear sea water beach|crystal clear lake swimming',
     stat([('drop', num(sum(tot[k] for k in 'EGSP')), 'classified bathing waters'), ('star', pct(eu_share), 'excellent across Europe'), ('flag', E(EEA[top[0]]), 'top country')]) + chart1 + '<h2>' + I('book') + ' Reading the ranking</h2>' + txt1 + how,
     bars([(flag(cc, EEA[cc]) + E(EEA[cc]), v, pct(v), '') for cc, v, t, d in rows[:5]], hi=1), ['ranking-excellent-four-years-running', 'ranking-lake-sea-river-bathing-water', 'ranking-bathing-water-improvers'])

# 2. excellent four years running
rows2 = []
for cc in by:
    sites = [r for r in S if r[3] == cc and len(r[5]) >= 4 and all(c in 'EGSP' for c in r[5][:4])]
    if len(sites) >= 30: rows2.append((cc, sum(1 for r in sites if r[5][:4] == 'EEEE') / len(sites), len(sites)))
rows2.sort(key=lambda x: -x[1])
allc = [r for r in S if len(r[5]) >= 4 and all(c in 'EGSP' for c in r[5][:4])]
streak = sum(1 for r in allc if r[5][:4] == 'EEEE') / max(1, len(allc))
gap = [(cc, dict((x[0], x[1]) for x in rows)[cc] - v) for cc, v, n in rows2 if cc in dict((x[0], x[1]) for x in rows)]
gap.sort(key=lambda x: -x[1])
chart2 = bars([(flag(cc, EEA[cc]) + E(EEA[cc]), v, pct(v), '%s sites with four graded seasons' % num(n)) for cc, v, n in rows2], note='Share of sites rated excellent in each of the four seasons 2022–2025. Only sites graded in all four seasons. Source: EEA (CC BY 4.0).')
txt2 = ('<p>One good summer can flatter a beach. Four in a row is a pattern. %s of the sites graded in every season from 2022 to 2025 were excellent each time – Europe’s dependable swimming water.</p>'
        '<p>%s tops this stricter list with %s, followed by %s (%s) and %s (%s). The gap between a country’s 2025 score and its four-year streak shows how settled the picture is: in %s the difference is %d points, the widest in the table, so a site that looks excellent today has a shorter track record there.</p>'
        '<p>Use it as a tie-breaker. If you are choosing between two beaches with the same grade, the one with a four-season streak is the safer bet after heavy rain, when the first water samples of a weak site tend to slip.</p>'
        % (pct(streak), E(EEA[rows2[0][0]]), pct(rows2[0][1]), E(EEA[rows2[1][0]]), pct(rows2[1][1]), E(EEA[rows2[2][0]]), pct(rows2[2][1]), E(EEA[gap[0][0]]), round(gap[0][1] * 100)))
page('ranking-excellent-four-years-running', 'Excellent four years running: Europe’s steadiest water',
     'Countries ranked by the share of bathing waters rated excellent in every season from 2022 to 2025 – the steadiest swimming water in Europe.',
     'Excellent four years running', '%s of Europe’s bathing waters kept the top grade four seasons in a row. Here is where.' % pct(streak), 'star', 'turquoise bay swimming|alpine lake swimmers',
     stat([('star', pct(streak), 'excellent 2022–2025 without a break'), ('flag', E(EEA[rows2[0][0]]), 'most dependable country'), ('drop', num(len(allc)), 'sites with four graded seasons')]) + chart2 + '<h2>' + I('book') + ' Reading the ranking</h2>' + txt2 + how,
     bars([(flag(cc, EEA[cc]) + E(EEA[cc]), v, pct(v), '') for cc, v, n in rows2[:5]], hi=1), ['ranking-cleanest-bathing-water-countries', 'ranking-bathing-water-improvers', 'ranking-lake-sea-river-bathing-water'])

# 3. lake vs sea
TY = {'c': 'Sea and coast', 'l': 'Lakes', 'r': 'Rivers'}
ty = collections.defaultdict(collections.Counter)
for r in S: ty[r[4]][cls(r)] += 1
keys = 'EGSP'; names = {'E': 'Excellent', 'G': 'Good', 'S': 'Sufficient', 'P': 'Poor'}
tyrows = [(I({'c': 'wave', 'l': 'drop', 'r': 'river'}[t]) + ' ' + TY[t] + ' <small>%s sites</small>' % num(sum(ty[t][k] for k in keys)), ty[t]) for t in 'clr']
sh = {t: ty[t]['E'] / max(1, sum(ty[t][k] for k in keys)) for t in 'clr'}
poor = {t: ty[t]['P'] / max(1, sum(ty[t][k] for k in keys)) for t in 'clr'}
lk = []
for cc in by:
    d = collections.Counter(cls(r) for r in S if r[3] == cc and r[4] == 'l')
    t = sum(d[k] for k in keys)
    if t >= 20: lk.append((cc, d['E'] / t, t))
lk.sort(key=lambda x: -x[1])
chart3 = stack(tyrows, keys, names, note='Grades of all classified sites in 2025 by type of water. Source: EEA (CC BY 4.0).')
chart3b = bars([(flag(cc, EEA[cc]) + E(EEA[cc]), v, pct(v), '%s lake sites' % num(t)) for cc, v, t in lk], note='Share of lake bathing waters rated excellent in 2025, countries with at least 20 graded lake sites.')
lead3 = ('Sea and lakes are almost level – %s of coastal sites and %s of lake sites are excellent – while rivers trail at %s.' % (pct(sh['c']), pct(sh['l']), pct(sh['r']))) if abs(sh['c'] - sh['l']) < 0.03 else ('%s of coastal sites are excellent, against %s of lakes and %s of rivers.' % (pct(sh['c']), pct(sh['l']), pct(sh['r'])))
txt3 = ('<p>%s Salt water, waves and big volumes dilute and break down bacteria quickly; a big clear lake does almost as well, while a river carries whatever happened upstream yesterday.</p>'
        '<p>Poor grades tell the same story: %s of coastal sites, %s of lake sites and %s of river sites are rated poor. River swimming is booming – from the Rhine in Basel to the Aare in Bern – and this is why the cities that encourage it publish daily water readings.</p>'
        '<p>For lake lovers the second chart is the useful one: %s leads with %s of its lake sites excellent, then %s and %s. Lakes fed by snowmelt and forest rivers tend to score high; shallow lowland lakes surrounded by farmland warm up early and are the first to struggle in a hot, stormy summer.</p>'
        % (lead3, pct(poor['c']), pct(poor['l']), pct(poor['r']), E(EEA[lk[0][0]]), pct(lk[0][1]), E(EEA[lk[1][0]]), E(EEA[lk[2][0]])))
page('ranking-lake-sea-river-bathing-water', 'Lake, sea or river: where is Europe’s cleanest water?',
     'Sea, lake and river bathing waters compared by their 2025 EEA grades – and the countries with the cleanest lakes, ranked.',
     'Lake, sea or river: where the water is cleanest', 'Sea, lakes and rivers compared by their grades – and the countries with the best lake swimming.', 'wave', 'lake swimming pier|river swimming city',
     stat([('wave', pct(sh['c']), 'of sea sites excellent'), ('drop', pct(sh['l']), 'of lake sites excellent'), ('river', pct(sh['r']), 'of river sites excellent')]) + chart3 + '<h2>' + I('book') + ' Reading the chart</h2>' + txt3 + '<h2>' + I('drop') + ' Cleanest lakes by country</h2>' + chart3b + how,
     stack(tyrows, keys, names), ['ranking-cleanest-bathing-water-countries', 'ranking-excellent-four-years-running', 'ranking-bathing-water-improvers'])

# 4. improvers
imp = []
for cc in by:
    a = [r for r in S if r[3] == cc and len(r[5]) >= 4 and r[5][0] in 'EGSP' and r[5][3] in 'EGSP']
    if len(a) >= 30:
        now = sum(1 for r in a if r[5][0] == 'E') / len(a); then = sum(1 for r in a if r[5][3] == 'E') / len(a)
        imp.append((cc, now - then, now, then, len(a)))
imp.sort(key=lambda x: -x[1])
up = [x for x in imp if x[1] > 0.005]; down = [x for x in imp if x[1] < -0.005]
mx = max(abs(x[1]) for x in imp) or 1
li = []
for cc, d, now, then, n in imp:
    w = 50.0 * abs(d) / mx
    li.append('<li><span class="rkL">%s%s<small>%s → %s</small></span><span class="rkD"><i class="%s" style="width:%.1f%%"></i></span><b class="rkV">%s%d</b></li>' % (flag(cc, EEA[cc]), E(EEA[cc]), pct(then), pct(now), 'up' if d >= 0 else 'dn', w, ('±' if round(d * 100) == 0 else '+' if d > 0 else '−'), abs(round(d * 100))))
chart4 = '<figure class="rkChart"><ol class="rkDiv">%s</ol><figcaption>Change in the share of excellent sites between the 2022 and 2025 seasons, in percentage points, for sites graded in both. Source: EEA (CC BY 4.0).</figcaption></figure>' % ''.join(li)
txt4 = ('<p>%d countries raised their share of excellent sites between 2022 and 2025, %d lost ground. %s made the biggest step, from %s to %s – the kind of change that usually follows new sewage plants, storm-overflow tanks or closing the worst outfalls, and it takes years to show because the grade looks back four seasons.</p>'
        '<p>%s</p><p>Small moves of one or two points are noise: a single wet August can push a handful of sites down a class. Look for countries that move several points in the same direction – that is policy, not weather.</p>'
        % (len(up), len(down), E(EEA[imp[0][0]]), pct(imp[0][3]), pct(imp[0][2]),
           ('The largest fall was in %s, from %s to %s. Heavy summer rain, ageing sewers and more people at the shore are the usual reasons – worth a look at the individual beach profile before you go.' % (E(EEA[imp[-1][0]]), pct(imp[-1][3]), pct(imp[-1][2]))) if down else 'No country lost ground in a way that stands out from normal year-to-year swings.'))
page('ranking-bathing-water-improvers', 'Europe’s bathing water 2022–2025: better or worse?',
     'Which countries improved their bathing water most since 2022, and where did grades slip? Change in the share of excellent sites, country by country.',
     'Better or worse since 2022: country by country', '%d countries raised their share of excellent bathing water, %d slipped. Biggest step: %s.' % (len(up), len(down), EEA[imp[0][0]]), 'chart', 'beach clean water summer|harbour swimming',
     stat([('chart', '%d' % len(up), 'countries improving'), ('flag', E(EEA[imp[0][0]]), 'biggest step up'), ('drop', '+%d points' % round(imp[0][1] * 100), 'its gain')]) + chart4 + '<h2>' + I('book') + ' Reading the chart</h2>' + txt4 + how,
     '<figure class="rkChart"><ol class="rkDiv">%s</ol></figure>' % ''.join(li[:5]), ['ranking-cleanest-bathing-water-countries', 'ranking-excellent-four-years-running', 'ranking-lake-sea-river-bathing-water'])

# 5. countries with the most water experiences
cc_n = collections.Counter(); cc_name = {}; cc_act = collections.defaultdict(collections.Counter)
for p in PICKS:
    if p.get('cc'): cc_n[p['cc']] += 1; cc_name[p['cc']] = p['c']; cc_act[p['cc']][p.get('a', '')] += 1
r5 = cc_n.most_common(25)
def mix(cc): return ', '.join('%s %d' % (a.lower(), n) for a, n in cc_act[cc].most_common(3))
chart5 = bars([(flag(cc, cc_name[cc]) + E(cc_name[cc]), n, str(n), E(mix(cc))) for cc, n in r5], note='Water experiences in the DipMapper catalogue per country (beaches, wildlife trips, aquariums, baths, cruises and more), top 25 of %d countries.' % len(cc_n))
cont_n = collections.Counter(CONT.get(p.get('cc'), 'Other') for p in PICKS)
txt5 = ('<p>%s comes first with %d experiences – from whale watching off both coasts to hot springs and kelp-forest aquariums. %s (%d) and %s (%d) follow. A big country with two oceans simply has more to offer; per square kilometre, small island states and the Alps would win.</p>'
        '<p>The list is deliberately broad: %d countries and territories on six continents have at least one entry. Europe has %d of the %d experiences, Asia %d, North America %d, Oceania %d, South America %d and Africa %d – and the catalogue keeps growing where we still have gaps.</p>'
        '<p>The small line under each country shows its character. Some are aquarium and city-break countries, others are all about wild water: whales, reefs and rivers. Tap through to a country to see the places on the map.</p>'
        % (E(cc_name[r5[0][0]]), r5[0][1], E(cc_name[r5[1][0]]), r5[1][1], E(cc_name[r5[2][0]]), r5[2][1], len(cc_n), cont_n['Europe'], len(PICKS), cont_n['Asia'], cont_n['North America'], cont_n['Oceania'], cont_n['South America'], cont_n['Africa']))
page('ranking-countries-most-water-experiences', 'Countries with the most water experiences: top 25 ranked',
     'The 25 countries with the most water experiences – beaches, whale watching, diving, aquariums, thermal baths and cruises – ranked, with what each does best.',
     'The countries with the most to do on the water', 'Top 25 of %d countries, with what each is known for on the water.' % len(cc_n), 'globe', 'whale watching boat|coral reef snorkel',
     stat([('globe', str(len(cc_n)), 'countries and territories'), ('star', num(len(PICKS)), 'water experiences'), ('flag', E(cc_name[r5[0][0]]), 'most experiences')]) + chart5 + '<h2>' + I('book') + ' Reading the ranking</h2>' + txt5,
     bars([(flag(cc, cc_name[cc]) + E(cc_name[cc]), n, str(n), '') for cc, n in r5[:5]], hi=1), ['ranking-water-experiences-by-continent', 'ranking-best-months-for-water-trips', 'ranking-aquarium-countries'])

# 6. by continent – what each continent is best at
CA = collections.defaultdict(collections.Counter)
for p in PICKS: CA[CONT.get(p.get('cc'), 'Other')][p.get('a', '')] += 1
GR = {'Beach': 'B', 'Snorkelling': 'R', 'Diving': 'R', 'Snorkelling trip': 'R', 'Glass-bottom boat': 'R', 'Whale watching': 'W', 'Seabirds': 'W', 'Seal centre': 'W', 'Wildlife boat trip': 'W', 'Seal watching': 'W', 'Aquarium': 'A', 'Thermal bath': 'T', 'Sauna & swim': 'T'}
gn = {'B': 'Beaches', 'R': 'Reefs and diving', 'W': 'Wildlife', 'A': 'Aquariums', 'T': 'Baths and saunas', 'O': 'Boats, parks and more'}
crow = []
for c in ['Europe', 'Asia', 'North America', 'Oceania', 'South America', 'Africa']:
    d = collections.Counter()
    for a, n in CA[c].items(): d[GR.get(a, 'O')] += n
    crow.append((c, d))
chart6 = stack([(I(CICON[c]) + ' ' + c + ' <small>%d</small>' % sum(d.values()), d) for c, d in crow], list('BRWATO'), gn, note='Mix of experiences per continent in the DipMapper catalogue.')
def lead(d): k, n = max(((k, v) for k, v in d.items() if k != 'O'), key=lambda x: x[1]); return gn[k].lower(), n / max(1, sum(d.values()))
txt6 = '<p>Every continent has its own water character, and the mix shows it.</p><ul class="rkList">' + ''.join('<li>%s<b>%s</b> – strongest in %s (%s of its entries).</li>' % (I(CICON[c]), c, lead(d)[0], pct(lead(d)[1])) for c, d in crow) + '</ul><p>' + ' '.join('For %s, %s has the largest share (%s).' % (gn[k].lower(), c, pct(sh)) for k, (c, sh) in [(k, max(((c, d[k] / max(1, sum(d.values()))) for c, d in crow), key=lambda x: x[1])) for k in 'WRTB']) + ' Use the chart to match a trip to a continent – and the country rankings to narrow it down.</p>'
page('ranking-water-experiences-by-continent', 'Water experiences by continent: what each does best',
     'Beaches, reefs, wildlife, aquariums and baths: how the six continents compare, with the strongest kind of water experience on each.',
     'Six continents, six water characters', 'What each continent does best – from reefs and whales to baths and beaches.', 'globe', 'tropical island aerial|fjord boat',
     stat([(CICON[c], str(sum(d.values())), c) for c, d in crow[:3]]) + chart6 + '<h2>' + I('book') + ' Reading the chart</h2>' + txt6,
     stack([(c, d) for c, d in crow], list('BRWATO'), gn), ['ranking-countries-most-water-experiences', 'ranking-best-months-for-water-trips', 'ranking-wildlife-trip-countries'])

# 7. best months
def parse(se):
    se = se or ''; m = set()
    if se.startswith('Best '):
        for t in re.findall(r'\b(%s)\b' % '|'.join(MON), se): m.add(MON.index(t))
    mm = re.search(r'(%s)–(%s)' % ('|'.join(MON), '|'.join(MON)), se)
    if mm:
        a, b = MON.index(mm.group(1)), MON.index(mm.group(2)); i = a
        while True:
            m.add(i)
            if i == b: break
            i = (i + 1) % 12
    return m
mv = [0] * 12; north = [0] * 12; south = [0] * 12; seasonal = 0
for p in PICKS:
    ms = parse(p.get('se'))
    if not ms: continue
    seasonal += 1
    for i in ms:
        mv[i] += 1
        (north if (p.get('la') or 0) >= 0 else south)[i] += 1
pk = sorted(range(12), key=lambda i: -mv[i])[:3]; lo = min(range(12), key=lambda i: mv[i])
allyear = sum(1 for p in PICKS if (p.get('se') or '').startswith('All year'))
chart7 = months(mv, note='Number of seasonal experiences at their best in each month (%d with a listed season). Another %d run all year.' % (seasonal, allyear), mark=set(pk))
chart7b = '<div class="rkTwin">' + months(north, note='Northern hemisphere') + months(south, note='Southern hemisphere') + '</div>'
txt7 = ('<p>%s is the busiest month on the water: %d seasonal experiences are at their best, followed by %s and %s. That is the northern summer at work – whale season in the North Atlantic, warm Mediterranean water, and lakes finally warm enough to swim.</p>'
        '<p>The quietest month is %s with %d. But quiet is relative: it is high season in the southern hemisphere, when the Great Barrier Reef, New Zealand’s coast and the Cape all shine. The two smaller charts split the picture – the north peaks in midsummer, the south runs from November to April.</p>'
        '<p>And %d experiences in the catalogue do not depend on a season at all: aquariums, thermal baths and tropical reefs work all year, which makes them the safest plan for a trip you cannot move.</p>'
        % (FULL[pk[0]], mv[pk[0]], FULL[pk[1]], FULL[pk[2]], FULL[lo], mv[lo], allyear))
page('ranking-best-months-for-water-trips', 'The best months for water trips: every month ranked',
     'Which month has the most water experiences at their best? All twelve months ranked, split by northern and southern hemisphere.',
     'Every month ranked for water trips', '%s has the most experiences at their best – the southern summer fills the quiet months.' % FULL[pk[0]], 'calendar', 'summer beach crowd|whale tail ocean',
     stat([('calendar', FULL[pk[0]], 'busiest month'), ('sunrise', str(allyear), 'experiences all year'), ('calendar', FULL[lo], 'quietest month')]) + chart7 + '<h2>' + I('globe') + ' North and south</h2>' + chart7b + '<h2>' + I('book') + ' Reading the chart</h2>' + txt7,
     months(mv, mark=set(pk)), ['best-water-experiences-by-month', 'ranking-water-experiences-by-continent', 'ranking-countries-most-water-experiences'])

# 8. biggest tides (estimated spring range from EOT20 constituents)
th = json.load(open(os.path.join(R, 'tide-hc.json'), encoding='utf8'))
NAME = {('pick-' + p['id']) if not str(p['id']).startswith('pick-') else p['id']: (p['n'], p.get('cc'), p.get('c')) for p in PICKS}
NAME.update({p['id']: (p['n'], p.get('cc'), p.get('c')) for p in PICKS})
try:
    for t in json.load(open(os.path.join(R, 'near-index.json'), encoding='utf8')).get('towns', []): NAME[t[0]] = (t[1], t[2], None)
except Exception: pass
tides = []
for k, v in th.get('points', {}).items():
    if len(v) < 3: continue
    h = v[2]; a = lambda c: (h.get(c) or [0])[0]
    rng = 2 * (a('M2') + a('S2') + a('K1') + a('O1'))
    nm = NAME.get(k) or NAME.get(k.replace('pick-', ''))
    if nm and rng > 0: tides.append((nm[0], nm[1], nm[2], rng, round(v[0], 1), round(v[1], 1)))
tides.sort(key=lambda x: -x[3])
seen, tt = {}, []
for t in sorted(tides, key=lambda x: (-x[3], len(x[0]))):
    k2 = (t[4], t[5])
    if k2 in seen or t[0] in seen: continue
    seen[k2] = seen[t[0]] = 1; tt.append(t[:4])
t25 = tt[:25]
chart8 = bars([(flag(cc, c or '') + E(n), r, '%.1f m' % r, '') for n, cc, c, r in t25], note='Estimated range of a big spring tide: twice the sum of the four main tide constituents (M2, S2, K1, O1) from the EOT20 global tide model (DGFI-TUM, CC BY 4.0) at each place. A guide, not a tide table.')
small = tt[-1] if tt else None
txt8 = ('<p>At %s the sea can rise and fall by about %.1f metres on a big spring tide – the highest of the %d beaches and places we model. %s (%.1f m) and %s (%.1f m) follow. Tides this big turn a bay into a sand flat and back twice a day, and they make tide times the first thing to check before a swim, a walk to an island or a kayak trip.</p>'
        '<p>Big ranges come from geography: funnel-shaped bays and shallow shelves pile the ocean up, as in Brittany, the Bristol Channel or northern Australia. At the other end, enclosed seas barely move – the Mediterranean and the Baltic have ranges of a few tens of centimetres, which is why their beaches look the same at noon and at dusk.</p>'
        '<p>Every place on this list has a live tide chart on its page: when the water turns, how high it gets and where the current is strongest.</p>'
        % (E(t25[0][0]), t25[0][3], len(tt), E(t25[1][0]), t25[1][3], E(t25[2][0]), t25[2][3])) if len(t25) >= 3 else ''
if len(t25) >= 10:
    page('ranking-biggest-tides', 'The biggest tides at beaches: top 25 places ranked',
         'Where does the sea rise and fall the most? The 25 beaches and water places with the biggest spring tides, estimated from the EOT20 tide model.',
         'Where the tide moves the most', 'Top 25 places by spring tide range – up to %.1f metres at %s.' % (t25[0][3], t25[0][0]), 'wave', 'low tide beach sand flats|tidal island causeway',
         stat([('wave', '%.1f m' % t25[0][3], 'biggest spring range'), ('pin', E(t25[0][0]), 'top place'), ('globe', str(len(tt)), 'places modelled')]) + chart8 + '<h2>' + I('book') + ' Reading the ranking</h2>' + txt8,
         bars([(flag(cc, c or '') + E(n), r, '%.1f m' % r, '') for n, cc, c, r in t25[:5]], hi=1), ['ranking-countries-most-water-experiences', 'ranking-best-months-for-water-trips', 'ranking-water-experiences-by-continent'])

# 9–11. aquariums, thermal baths, wildlife trips by country
def by_kind(slug, kinds, title, desc, h1, lede, icon, q, what, para):
    c = collections.Counter(p['cc'] for p in PICKS if p.get('a') in kinds and p.get('cc'))
    if len(c) < 5: return
    rr = c.most_common(20); tot_k = sum(c.values())
    ch = bars([(flag(cc, cc_name[cc]) + E(cc_name[cc]), n, str(n), '') for cc, n in rr], note='%s in the DipMapper catalogue per country, top %d of %d countries.' % (what, len(rr), len(c)))
    conts = collections.Counter(CONT.get(cc, 'Other') for cc in c.elements())
    t = para(rr, tot_k, len(c), conts)
    page(slug, title, desc % (tot_k, len(c)), h1, lede, icon, q,
         stat([(icon, str(tot_k), what.lower()), ('globe', str(len(c)), 'countries'), ('flag', E(cc_name[rr[0][0]]), 'most')]) + ch + '<h2>' + I('book') + ' Reading the ranking</h2>' + t,
         bars([(flag(cc, cc_name[cc]) + E(cc_name[cc]), n, str(n), '') for cc, n in rr[:5]], hi=1), ['ranking-countries-most-water-experiences', 'ranking-water-experiences-by-continent', 'ranking-best-months-for-water-trips'])
by_kind('ranking-aquarium-countries', {'Aquarium'}, 'Countries with the most great aquariums, ranked',
        '%d public aquariums worth a visit in %d countries – which countries have the most, ranked with flags.', 'The aquarium countries', 'Where the great public aquariums are – country by country.', 'fish', 'aquarium tunnel sharks|jellyfish aquarium',
        'Aquariums', lambda rr, t, n, c: '<p>%s has the most aquariums in our catalogue (%d), then %s (%d) and %s (%d). Big aquariums need big cities and long coastlines – and in Japan and the United States they are part of everyday family life, with research programmes behind the glass.</p><p>The %d aquariums are spread over %d countries. Asia has %d, Europe %d and North America %d. Many of the newest and largest open in the Gulf states and East Asia, often inside shopping malls – we list those separately.</p><p>Aquariums are the all-weather water plan: no season, no tide, no wind. For many children they are the first look at a shark, a ray or a jellyfish – and the good ones explain the ocean right outside their doors.</p>' % (E(cc_name[rr[0][0]]), rr[0][1], E(cc_name[rr[1][0]]), rr[1][1], E(cc_name[rr[2][0]]), rr[2][1], t, n, c['Asia'], c['Europe'], c['North America']))
by_kind('ranking-thermal-bath-countries', {'Thermal bath', 'Sauna & swim'}, 'Thermal baths and sauna swims: countries ranked',
        '%d thermal baths, hot springs and sauna-and-swim places in %d countries, ranked by country.', 'Warm water and saunas, country by country', 'From Finnish saunas by the lake to Alpine thermal baths and Japanese onsen.', 'spa', 'thermal bath steam winter|sauna lake finland',
        'Baths and saunas', lambda rr, t, n, c: '<p>%s leads with %d places, ahead of %s (%d) and %s (%d). Two traditions meet here: the hot spring, where volcanic or deep water comes up warm on its own, and the sauna culture of the north, where you heat up and then jump into a cold lake or the sea.</p><p>Europe holds %d of the %d entries – the Alps, Hungary and the Nordic countries are bath countries through and through. Asia adds onsen and hot springs, and the Americas and Oceania add geothermal pools in Iceland-like landscapes.</p><p>Baths are the best answer to a grey day by the water, and winter is their high season: steam rising over a cold pool is one of the great water experiences.</p>' % (E(cc_name[rr[0][0]]), rr[0][1], E(cc_name[rr[1][0]]), rr[1][1], E(cc_name[rr[2][0]]), rr[2][1], c['Europe'], t))
by_kind('ranking-wildlife-trip-countries', {'Whale watching', 'Seabirds', 'Seal centre', 'Wildlife boat trip', 'Seal watching'}, 'Best countries for whale, seal and seabird trips, ranked',
        '%d whale-watching, seal and seabird trips in %d countries – ranked by country, with the continents that lead.', 'Whales, seals and seabirds: the top countries', 'Where to meet wild animals on the water – country by country.', 'whale', 'humpback whale breach|puffins cliff',
        'Wildlife trips', lambda rr, t, n, c: '<p>%s tops the list with %d wildlife trips, followed by %s (%d) and %s (%d). Whales follow food and calving waters, so the leaders are countries on rich, cold currents and long migration routes.</p><p>The %d trips are spread over %d countries. Europe has %d, North America %d and Oceania %d. The Atlantic islands and the North Sea add seabird cliffs and seal colonies – often reachable on a short boat trip from the harbour.</p><p>Season decides almost everything here. Each trip page shows the months when the animals are reliably there, and how to choose an operator who keeps a respectful distance.</p>' % (E(cc_name[rr[0][0]]), rr[0][1], E(cc_name[rr[1][0]]), rr[1][1], E(cc_name[rr[2][0]]), rr[2][1], t, n, c['Europe'], c['North America'], c['Oceania']))

# ---------- write pages ----------
T = open(os.path.join(R, 'fish-restaurants.html'), encoding='utf8').read()
head = T[:T.find('<main id="main" class="wrap">')]; foot = T[T.find('</main>') + 7:]
foot = re.sub(r'<script>(?:(?!</script>).)*?(?:eatMe|etCurrentPosition|eatOut)(?:(?!</script>).)*?</script>', '', foot, flags=re.S)
foot = re.sub(r'<script src="/dm-(?:osm-near|chart)\.js[^"]*" defer></script>', '', foot)
head = re.sub(r'<script>(?:(?!</script>).)*?(?:eatMe|etCurrentPosition|eatOut)(?:(?!</script>).)*?</script>', '', head, flags=re.S)
head = re.sub(r'<body[^>]*>', '<body data-p="todo">', head, count=1)
head = head.replace(' class="on" aria-current="page"', '')
head = re.sub(r'<style>\.dmNowB.*?</style>', '', head, count=1, flags=re.S)
RANKS = {p[0]: p for p in PAGES}
def build(slug, title, desc, h1, lede, icon, q, body, teaser, related):
    url = 'https://dipmapper.com/' + slug
    h = head
    h = re.sub(r'<title>.*?</title>', '<title>%s | DipMapper</title>' % E(title), h, count=1)
    h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % E(desc), h, count=1)
    h = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, h, count=1)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % E(title), h, count=1)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % E(desc), h, count=1)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % url, h, count=1)
    ld = {'@context': 'https://schema.org', '@graph': [{'@type': 'Article', 'headline': h1, 'description': desc, 'url': url, 'dateModified': time.strftime('%Y-%m-%d'), 'author': {'@type': 'Organization', 'name': 'DipMapper'}, 'publisher': {'@type': 'Organization', 'name': 'DipMapper'}},
                                                          {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': 'https://dipmapper.com/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Data rankings', 'item': 'https://dipmapper.com/data-rankings'}, {'@type': 'ListItem', 'position': 3, 'name': h1, 'item': url}]}]}
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False), h, count=1, flags=re.S)
    h = re.sub(r'<section class="thero[^>]*>.*?</section>', lambda m: ('<section class="thero dmPH dmPHx dmH94 rkHero" data-heroph="%s"><div class="wrap"><p class="eyebrow">%s Data ranking</p><h1>%s</h1><p class="lede">%s</p>'
               '<nav class="dmCrumb" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/data-rankings">Data rankings</a> › <span>%s</span></nav></div></section>') % (E(q), I(icon), E(h1), E(lede), E(h1)), h, 1, flags=re.S)
    rel = ''.join('<a class="rkRel" href="/%s">%s<span><b>%s</b><small>%s</small></span></a>' % (r, I(RANKS[r][5]), E(RANKS[r][3]), E(RANKS[r][4])) for r in related if r in RANKS)
    if any(r == 'best-water-experiences-by-month' for r in related): rel += '<a class="rkRel" href="/best-water-experiences-by-month">%s<span><b>Best water experiences by month</b><small>The highlights of every month, with maps.</small></span></a>' % I('calendar')
    main = ('<main id="main" class="wrap rkPage"><article class="rkArt">%s<p class="rkBy">By DipMapper · data checked %s · <a href="/data-rankings">All data rankings</a></p></article>'
            '<section class="rkMore"><h2>%s More rankings to explore</h2><div class="rkRelG">%s</div></section></main>') % (body, TODAY, I('chart'), rel)
    open(os.path.join(R, slug + '.html'), 'w', encoding='utf8').write(h + main + foot)
for p in PAGES: build(*p)
# hub
cards = ''.join('<a class="rkCard" href="/%s"><span class="rkCardH">%s<b>%s</b></span>%s<span class="rkCardT">%s</span><span class="rkGo">Explore %s</span></a>' % (p[0], I(p[5]), E(p[3]), p[8], E(p[4]), I('arrow')) for p in PAGES)
hub = ('<article class="rkArt"><p class="rkIntro">Numbers tell you things a brochure never will: which country keeps its beaches cleanest year after year, where the sea rises ten metres twice a day, which month has the most to offer and which continent is best for whales. Every ranking here is built from open data or our own catalogue, every chart is explained in plain words, and every number links back to its source.</p>'
       + stat([('chart', str(len(PAGES)), 'data rankings'), ('drop', num(sum(tot[k] for k in 'EGSP')), 'graded bathing waters'), ('globe', str(len(cc_n)), 'countries with experiences')])
       + '<div class="rkCards">%s</div><p class="rkHow"><b>%s Where the numbers come from.</b> Bathing water: the European Environment Agency’s 2025 classification (CC BY 4.0). Experiences, seasons and countries: the DipMapper catalogue of %s places. Tides: the EOT20 global tide model by DGFI-TUM (CC BY 4.0). Rankings are rebuilt when the data changes.</p>'
       '<p class="rkBy">By DipMapper · updated %s · <a href="/rankings">Editorial rankings: Top 200 and more</a></p></article>') % (cards, I('book'), num(len(PICKS)), TODAY)
build('data-rankings', 'Data rankings: water quality, tides and seasons', 'Charts from open data: Europe’s cleanest bathing water, the biggest tides, the best months and the top countries for whales, aquariums and baths.',
      'Data rankings: the world of water in charts', 'Clean water, big tides, the best months and the top countries – ranked, charted and explained.', 'chart', 'ocean aerial turquoise|lake mountains reflection', hub, '', [])
# hub page has no "more rankings" block of its own
s = open(os.path.join(R, 'data-rankings.html'), encoding='utf8').read()
s = re.sub(r'<p class="rkBy">By DipMapper · data checked [^<]*<a href="/data-rankings">All data rankings</a></p></article><section class="rkMore">.*?</section>', '</article>', s, count=1, flags=re.S)
s = s.replace('<nav class="dmCrumb" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/data-rankings">Data rankings</a> › <span>Data rankings: the world of water in charts</span></nav>', '<nav class="dmCrumb" aria-label="Breadcrumb"><a href="/">Home</a> › <a href="/rankings">Rankings</a> › <span>Data rankings</span></nav>')
open(os.path.join(R, 'data-rankings.html'), 'w', encoding='utf8').write(s)
json.dump([{'slug': p[0], 'title': p[3], 'icon': p[5], 'lede': p[4]} for p in PAGES], open(os.path.join(R, '_tools/rankings.json'), 'w'), ensure_ascii=False, indent=1)
print('rankings built:', len(PAGES), [p[0] for p in PAGES])
