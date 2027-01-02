"""F02 (2027-01-02): one hazard register, one scope.
Root cause: the client register (coastal.js) drew the north-west Pacific typhoon polygon from 100°E, the build register
(water/kg/hazards.json) from 105°E. Town pages in the southern Gulf of Thailand therefore said both "typhoon season Jul–Oct"
and "no hazard region covers this place". TMD: tropical storms reach southern Thailand mainly October–December.
This script aligns both registers, adds the Gulf-of-Thailand entry, and rewrites the static town text. Idempotent."""
import json, re, glob, os, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
P = lambda *a: os.path.join(R, *a)
GULF_ID = 'th-gulf-storms'
GULF_NAME = 'Gulf of Thailand storm and monsoon season'
GULF_WHAT = ('Koh Samui, Koh Phangan, Koh Tao and the southern Gulf coast get their heaviest rain, roughest sea and occasional '
             'tropical storms from October to December, when the north-east monsoon sets in and low-pressure cells can strengthen '
             'near the Gulf. Boats and ferries stop during warnings.')
GULF_SRC = ['Thai Meteorological Department – 3-month climate outlook (Oct–Dec)', 'https://www.tmd.go.th/en/climate/3-months']
SOUTH = (5.5, 99.3, 11.5, 104.5)   # lat/lon box: southern Gulf of Thailand and the peninsula's east coast
def in_south(la, lo): return SOUTH[0] <= la <= SOUTH[2] and SOUTH[1] <= lo <= SOUTH[3]
# 1 build register
hp = P('water/kg/hazards.json'); H = json.load(open(hp))
for h in H['r']:
    if h[1] == 'Typhoon season (north-west Pacific)': h[2] = [[11.5, 100, 40, 160], [5, 105, 11.5, 160]]
if not any(h[1] == GULF_NAME for h in H['r']):
    H['r'].append(['storm', GULF_NAME, [[SOUTH[0], SOUTH[1], SOUTH[2], SOUTH[3]]], [10, 11, 12], [11, 12], GULF_WHAT, GULF_SRC[0], GULF_SRC[1]])
json.dump(H, open(hp, 'w'), ensure_ascii=False, separators=(',', ':'))
# 2 client register
cp = P('coastal.js'); C = open(cp).read()
C = C.replace('poly:[[[5,100],[40,100],[40,150],[5,150]]],src:[["PAGASA', 'poly:[[[5,105],[11.5,105],[11.5,100],[40,100],[40,150],[5,150]]],src:[["PAGASA')
if GULF_ID not in C:
    ent = '{id:"%s",icon:"🌀",name:"%s",months:[10,11,12],peak:[11,12],what:%s,poly:[[[%s,%s],[%s,%s],[%s,%s],[%s,%s]]],src:[[%s,%s]]},' % (
        GULF_ID, GULF_NAME, json.dumps(GULF_WHAT), SOUTH[0], SOUTH[1], SOUTH[2], SOUTH[1], SOUTH[2], SOUTH[3], SOUTH[0], SOUTH[3], json.dumps(GULF_SRC[0]), json.dumps(GULF_SRC[1]))
    C = C.replace('{id:"nwpac-typhoon"', ent + '{id:"nwpac-typhoon"', 1)
open(cp, 'w').write(C)
# 3 town index + static town pages
ip = P('plan-index.json'); I = json.load(open(ip)); MN = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
WNP = 'Typhoon season (western North Pacific)'
NONE = [r'None of the hazard regions in our register – storm seasons, tsunami coasts, shark-incident regions, algae blooms, crocodile country – covers these places; the usual care for currents, cold water and sun still applies\.',
        r'No storm season, tsunami coast, shark-incident region, algae zone or crocodile country from our register touches these places – which leaves the everyday risks: currents, cold water, sun and alcohol\.',
        r'No hazard region from our register covers this spot – the usual care for water, weather and sun still applies\.']
NONE += [re.escape(x) for x in ('Our seasonal hazard register – storm seasons, tsunami coasts, shark-incident regions, algae blooms, crocodile country – has no entry for these places. That is not a live all-clear: check the national weather service for current warnings, and take the usual care with currents, cold water and sun.', 'No seasonal hazard from our register – storm season, tsunami coast, shark-incident region, algae zone or crocodile country – is listed for these places. It is no live all-clear: current warnings come from the national weather service, and the everyday risks remain – currents, cold water, sun and alcohol.', 'Our seasonal hazard register has no entry for this spot. That is not a live all-clear – check current warnings with the national weather service, and take the usual care with water, weather and sun.')]
changed = []
for t in I['towns']:
    la, lo = t['la'], t['lo']; f = P(t['id'] + '.html')
    if not os.path.exists(f): continue
    r = t.get('r') or []; has = any(x[0] == WNP for x in r)
    south = in_south(la, lo); wnp_ok = (la >= 11.5 and lo >= 100) or lo >= 105
    if not (south or has):
        continue
    if has and wnp_ok and not south:
        h = open(f).read(); o = h
        w = [x for x in H['r'] if x[1] == 'Typhoon season (north-west Pacific)'][0]
        rep = 'The seasonal risk here is the north-west Pacific typhoon season (peak %s, source: <a href="%s" target="_blank" rel="noopener nofollow">%s</a>): %s This is a seasonal pattern, not a live warning – check the national weather service before a boat trip.' % ('–'.join((MN[w[4][0]-1], MN[w[4][-1]-1])), w[7], w[6], w[5])
        for pat in NONE: h = re.sub(pat, rep, h)
        if h != o: open(f, 'w').write(h); changed.append(t['id'])
        continue
    h = open(f).read(); o = h
    new = [[GULF_NAME, [10, 11, 12]]] if south else []
    t['r'] = [x for x in r if x[0] != WNP] + [x for x in new if x[0] not in [y[0] for y in r]]
    # calendar marks
    def marks(m):
        k = int(m.group(1)); on = south and k in (9, 10, 11)
        return m.group(0)[:m.start(2) - m.start(0)] + ('<i>!</i>' if on else '<i></i>') + m.group(0)[m.end(2) - m.start(0):]
    h = re.sub(r'<div data-m="(\d+)"[^>]*>(?:(?!</div>).)*?<i class="f">[^<]*</i>(<i>!?</i>)</div>', marks, h)
    if south:
        h = h.replace('<i style="color:#b5462a;font-style:normal">!</i> ' + WNP, '<i style="color:#b5462a;font-style:normal">!</i> ' + GULF_NAME)
        if '<i style="color:#b5462a;font-style:normal">!</i> ' + GULF_NAME not in h:
            h = h.replace('<i style="color:#7b4fd6;font-style:normal">✦</i> Festival</span>', '<i style="color:#7b4fd6;font-style:normal">✦</i> Festival</span><span><i style="color:#b5462a;font-style:normal">!</i> %s</span>' % GULF_NAME, 1)
        h = h.replace('<dd>%s<small>Jul–Oct</small></dd>' % WNP, '<dd>%s<small>Oct–Dec</small></dd>' % GULF_NAME)
        h = h.replace('Watch out for typhoon season (western north pacific) (Jul–Oct).', 'Watch out for the Gulf of Thailand storm and monsoon season (Oct–Dec).')
        rep = ('The seasonal risk here is the %s (October–December, source: <a href="%s" target="_blank" rel="noopener nofollow">Thai Meteorological Department</a>): %s '
               'This is a seasonal pattern, not a live warning – for current storm warnings check the TMD before a boat trip.') % (GULF_NAME.lower().replace('gulf of thailand', 'Gulf of Thailand'), GULF_SRC[1], GULF_WHAT)
        for pat in NONE: h = re.sub(pat, rep, h)
    else:
        h = re.sub(r'<div><dt><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-alert"/></svg> Watch out</dt><dd>%s<small>Jul–Oct</small></dd></div>' % re.escape(WNP), '', h)
        h = h.replace(' Watch out for typhoon season (western north pacific) (Jul–Oct).', '')
        h = h.replace('<span><i style="color:#b5462a;font-style:normal">!</i> %s</span>' % WNP, '')
    if h != o: open(f, 'w').write(h); changed.append(t['id'])
json.dump(I, open(ip, 'w'), ensure_ascii=False, separators=(',', ':'))
print('hazard scope fix:', len(changed), 'town pages', changed)
