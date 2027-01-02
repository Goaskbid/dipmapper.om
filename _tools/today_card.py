"""Redesign stage 1 (v25.2.0): "Today at the water" – the first card under the map on every town guide and city swim page.
It shows what official sources published, with source and date: sea temperature (NOAA Coral Reef Watch) against the
normal for the month, bathing-water quality (EEA), the month's average wind (NASA POWER), disaster alerts (GDACS),
the seasonal risk of the month (hazard register) and live webcams nearby. No yes/no verdict: the visitor decides.
Static HTML, rebuilt by the nightly job; nothing is inserted after load, so the page never jumps. Idempotent."""
import json, os, re, sys, glob, math, html, datetime
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
J = lambda p, d=None: json.load(open(os.path.join(R, p))) if os.path.exists(os.path.join(R, p)) else d
MN = 'January February March April May June July August September October November December'.split()
E = lambda s: html.escape(str(s), quote=True)
def km(a, b, c, d): r = math.pi / 180; x = math.sin((c - a) * r / 2) ** 2 + math.cos(a * r) * math.cos(c * r) * math.sin((d - b) * r / 2) ** 2; return 12742 * math.asin(math.sqrt(max(0, x)))
def fmt_date(s):
    try: d = datetime.date.fromisoformat(s[:10]); return '%d %s' % (d.day, MN[d.month - 1][:3])
    except Exception: return s
TEMP = J('water/swimtemp.json', {}); CLIM = J('water/swimclim.json', {}); WIND = J('water/wind/clim.json', {})
HZ = (J('water/kg/hazards.json', {}) or {}).get('r', []); AL = J('water/alerts.json', {}) or {}
def swim_coords():
    out = {}
    for k in TEMP:
        f = os.path.join(R, 'sx', 'sw', k.split('/')[-1] + '.json')
        try:
            p = json.load(open(f))['pts']; la = sum(x[1] for x in p) / len(p); lo = sum(x[2] for x in p) / len(p); out[k] = (la, lo)
        except Exception: pass
    return out
SC = swim_coords()
EEA = {}
def eea_near(la, lo, rad=6):
    best = []
    for dy in (-2, 0, 2):
        for dx in (-2, 0, 2):
            k = 'w_%d_%d' % (math.floor(la / 2) * 2 + dy, math.floor(lo / 2) * 2 + dx)
            if k not in EEA: EEA[k] = J('water/%s.json' % k, {}) or {}
            y = EEA[k].get('y', [])
            for p in EEA[k].get('p', []):
                d = km(la, lo, p[0], p[1])
                if d <= rad: best.append((d, p, y))
    return sorted(best, key=lambda x: x[0])
CLS = {'E': ('Excellent', 'ok'), 'G': ('Good', 'ok'), 'S': ('Sufficient', 'mid'), 'P': ('Poor', 'bad'), 'C': ('Closed', 'bad'), 'N': ('Not classified', 'mid')}
def in_box(la, lo, boxes): return any(b[0] <= la <= b[2] and b[1] <= lo <= b[3] for b in boxes)
def tiles_for(la, lo, temp_key, month, town=None):
    T = []
    if town and town.get('b'):
        m1 = month + 1; b = town.get('b') or []; o = town.get('o') or []
        rng = lambda L: '–'.join((MN[L[0]-1][:3], MN[L[-1]-1][:3])) if len(L) > 1 and L == list(range(L[0], L[-1] + 1)) else ', '.join(MN[x-1][:3] for x in L)
        if m1 in b: T.append(('i-calendar', 'Best time', '%s is in the best season here (%s)' % (MN[month], rng(b)), 'DipMapper town guide', 'ok'))
        elif m1 in o: T.append(('i-calendar', 'Good', '%s is a good month; best %s' % (MN[month], rng(b)), 'DipMapper town guide', ''))
        else: T.append(('i-calendar', 'Off season', 'Best months here: %s' % rng(b), 'DipMapper town guide', 'mid'))
    t = TEMP.get(temp_key) if temp_key else None
    if t and t.get('d'):
        last = t['d'][-1]; clim = (CLIM.get(temp_key) or {}).get('m'); norm = clim[month] if clim else None
        diff = '' if norm is None else (' · %+.1f° vs normal' % (last[1] - norm) if abs(last[1] - norm) >= 0.5 else ' · about normal for %s' % MN[month][:3])
        T.append(('i-drop', '%.0f °C' % last[1], 'Sea temperature' + diff, 'NOAA Coral Reef Watch, %s' % fmt_date(last[0]), ''))
    q = eea_near(la, lo)
    if q:
        d, p, y = q[0]; c = (p[5] or ' ')[0]; lab, tone = CLS.get(c, ('Not classified', 'mid'))
        n_ok = sum(1 for x in q if (x[1][5] or ' ')[0] in 'EG')
        hist = (p[5] or '')[:len(y)]; good = sum(1 for ch in hist if ch in 'EG')
        hs = (' · good or excellent in %d of the last %d seasons' % (good, len(hist))) if len(hist) > 1 else ''
        T.append(('i-shield', lab, 'Bathing water %s%s%s' % (E(p[2].title()[:30].rstrip() + ("…" if len(p[2]) > 30 else "")), hs, ' · %d of %d nearby sites good or excellent' % (n_ok, len(q)) if len(q) > 1 else ''), 'European Environment Agency, seasons %s–%s' % ((y[-1], y[0]) if y else ('', '')), tone))
    w = WIND.get('%.2f,%.2f' % (la, lo))
    if w: T.append(('i-wind', '%d kn' % round(w[month] * 1.944), 'Average wind in %s' % MN[month], 'NASA POWER climatology', ''))
    near = []
    for f in (AL.get('features') or []):
        try:
            lo2, la2 = f['geometry']['coordinates'][:2]; pr = f['properties']
            if km(la, lo, la2, lo2) <= 500 and str(pr.get('alertlevel', '')).lower() in ('orange', 'red'): near.append(pr)
        except Exception: pass
    at = fmt_date(AL.get('at', '')) if AL.get('at') else ''
    if near: T.append(('i-siren', 'Alert', E(near[0].get('name') or near[0].get('eventname') or 'Disaster alert within 500 km'), 'GDACS, %s – follow local authorities' % at, 'bad'))
    elif AL: T.append(('i-siren', 'None', 'No orange or red disaster alert within 500 km', 'GDACS, %s – not a weather forecast' % at, 'ok'))
    hz = [h for h in HZ if (month + 1) in (h[3] or []) and in_box(la, lo, h[2])]
    if hz: T.append(('i-alert', 'Season', E(hz[0][1]), E(hz[0][6] or 'Hazard register'), 'mid'))
    cams = 0
    for f in glob.glob(os.path.join(R, 'water', 'webcams', 't_%d_%d.json' % (math.floor(la / 10) * 10, math.floor(lo / 10) * 10))):
        cams = sum(1 for c in json.load(open(f))['c'] if km(la, lo, c[1], c[2]) <= 30)
    if cams: T.append(('i-camera', str(cams), 'Live webcam%s within 30 km' % ('' if cams == 1 else 's'), 'OpenStreetMap, checked weekly', ''))
    if town and town.get('e'): T.append(('i-phone', E(town['e']), 'Emergency number', 'Save it before you swim', ''))
    return T
def card(name, T, built, la=None, lo=None):
    if len(T) < 2: return ''
    wk = ('<div class="twWk" data-la="%.3f" data-lo="%.3f"><p class="twWkH">Next 7 days at the water</p><div class="twWkR" aria-live="polite"><span class="twWkL">Loading the forecast…</span></div></div>' % (la, lo)) if la is not None else ''
    li = ''.join('<li class="tw%s"><svg aria-hidden="true"><use href="/icons.svg#%s"/></svg><b>%s</b><span>%s</span><small>%s</small></li>' % ((' tw-' + tone) if tone else '', ic, v, lab, src) for ic, v, lab, src, tone in T)
    return ('<!--dmHow--><section class="dmHow" id="today" data-dm-section="Overview" aria-label="Today at the water in %s"><div class="twHd"><h2>How\'s the water in %s?</h2><p>Official data and our guide, as of %s. Check on the spot before you go in – the decision is yours.</p></div><ul class="twG">%s</ul>%s</section><!--/dmHow-->') % (E(name), E(name), E(built), li, wk)
def put(f, blk, after):
    h = open(f, encoding='utf8').read(); o = h
    h = re.sub(r'<!--dmHow-->.*?<!--/dmHow-->', '', h, flags=re.S)
    if blk:
        m = re.search(after, h, re.S)
        if not m: return False
        h = h[:m.end()] + blk + h[m.end():]
    if h != o: open(f, 'w', encoding='utf8').write(h); return True
    return False
def run():
    today = datetime.date.today(); mo = today.month - 1; built = '%d %s %d' % (today.day, MN[mo], today.year); n = 0
    for t in (J('plan-index.json', {}) or {}).get('towns', []):
        f = os.path.join(R, t['id'] + '.html')
        if not os.path.exists(f): continue
        tk = min(SC, key=lambda k: km(t['la'], t['lo'], *SC[k])) if SC else None
        if tk and km(t['la'], t['lo'], *SC[tk]) > 25: tk = None
        if put(f, card(t['n'], tiles_for(t['la'], t['lo'], tk, mo, t), built, t['la'], t['lo']), r'<section class="dmMini".*?</section>'): n += 1
    for k, (la, lo) in SC.items():
        f = os.path.join(R, k.strip('/') + '.html')
        if not os.path.exists(f): continue
        nm = TEMP[k].get('n') or k.split('/')[-1].replace('-', ' ').title()
        if put(f, card(nm, tiles_for(la, lo, k, mo), built, la, lo), r'<section class="dmTabMap".*?</section>'): n += 1
    print('today card: %d pages' % n); return n
if __name__ == '__main__': run()
