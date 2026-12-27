"""DipMapper 24.9.63 – the night sky, computed for every destination.

Everything here is astronomy, computed with the Astronomy Engine library (MIT licence, offline, no data feed):
  * solar eclipses as seen from the place (total, annular, partial – with how much of the Sun is covered and how high it stands);
  * lunar eclipses with the Moon above the place's horizon (total = "blood moon", partial, penumbral);
  * the yearly meteor showers, with how high their radiant climbs here and how bright the Moon is on the peak night;
  * supermoons (full moons closer than 360,000 km), the Milky Way core season, the darkest new-moon nights;
  * aurora chances from the place's geomagnetic latitude and its dark season;
  * planet highlights (oppositions of Mars, Jupiter and Saturn; close Venus–Jupiter and other bright-planet pairings).
Weather is not forecast here: a clear sky is never promised, only what is up there and when.

Writes water/sky/sky.json (global calendar + one block per town) and renders:
  * a "The night sky here" chapter on every town page (between <!--dm-sky--> markers, replaced on every run);
  * the "Sky calendar" chapter on night-sky.html (between <!--dm-skycal--> markers).
Idempotent. Usage: python3 _tools/sky.py [repo]"""
import datetime as dt, glob, html, json, math, os, re, sys
try:
    import astronomy as A
except ImportError:  # 24.9.77: the nightly runner has no Astronomy Engine – install it into the fixed pylib folder (see rgload.py)
    import importlib, subprocess
    _D = os.path.join(os.environ.get('RUNNER_TEMP') or '/tmp', 'dm-pylib')
    if _D not in sys.path: sys.path.insert(0, _D)
    try: import astronomy as A
    except ImportError:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--target', _D, 'astronomy-engine'], timeout=240)
        importlib.invalidate_caches(); import astronomy as A

R = sys.argv[1] if len(sys.argv) > 1 else '.'
P = lambda *a: os.path.join(R, *a)
E = lambda s: html.escape(str(s), quote=True)
MN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
def ic(n): return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg>' % n

# The major showers: peak date (day of year as month/day), zenithal hourly rate, radiant declination, parent body – IMO working list.
SHOWERS = [
    ('Quadrantids', 1, 3, 110, 49, 'a short, sharp peak of a few hours – fireballs possible', 'asteroid 2003 EH1'),
    ('Lyrids', 4, 22, 18, 33, 'one of the oldest recorded showers, occasional bright bursts', 'comet Thatcher'),
    ('Eta Aquariids', 5, 6, 50, -1, 'debris of Halley\'s Comet; best before dawn and from the southern hemisphere', 'comet Halley'),
    ('Delta Aquariids', 7, 30, 25, -16, 'faint, steady meteors on warm southern-summer nights', 'comet 96P/Machholz'),
    ('Perseids', 8, 12, 100, 58, 'the summer classic – long, bright meteors, best after midnight', 'comet Swift–Tuttle'),
    ('Orionids', 10, 21, 20, 16, 'Halley\'s Comet again, fast meteors before dawn', 'comet Halley'),
    ('Leonids', 11, 17, 15, 22, 'the fastest meteors of the year; famous storms in some years', 'comet Tempel–Tuttle'),
    ('Geminids', 12, 14, 150, 33, 'the richest shower of the year, slow and bright, good from evening on', 'asteroid 3200 Phaethon'),
    ('Ursids', 12, 22, 10, 76, 'a modest shower around the winter solstice, northern skies only', 'comet 8P/Tuttle'),
]

def t_of(d): return A.Time.Make(d.year, d.month, d.day, d.hour, d.minute, 0)
def dt_of(t): return t.Utc()
def local(t, lo):  # approximate local date: solar time from longitude (time zones and summer time can shift it by an hour)
    return dt_of(t) + dt.timedelta(hours=lo / 15.0)
def ds(d): return '%d %s %d' % (d.day, MN[d.month - 1], d.year)
def dpart(d):
    h = d.hour
    return 'before dawn' if 2 <= h < 6 else 'morning' if 6 <= h < 11 else 'midday' if 11 <= h < 15 else 'afternoon' if 15 <= h < 18 else 'evening' if 18 <= h < 22 else 'night'

def moon_alt(t, ob):
    eq = A.Equator(A.Body.Moon, t, ob, True, True); return A.Horizon(t, ob, eq.ra, eq.dec, A.Refraction.Normal).altitude
def sun_alt(t, ob):
    eq = A.Equator(A.Body.Sun, t, ob, True, True); return A.Horizon(t, ob, eq.ra, eq.dec, A.Refraction.Normal).altitude

def lunar_eclipses(t0, years):
    out = []; e = A.SearchLunarEclipse(t0); end = t0.AddDays(365.25 * years)
    while e.peak.ut < end.ut:
        out.append(e); e = A.NextLunarEclipse(e.peak)
    return out
def global_solar(t0, years):
    out = []; e = A.SearchGlobalSolarEclipse(t0); end = t0.AddDays(365.25 * years)
    while e.peak.ut < end.ut:
        out.append(e); e = A.NextGlobalSolarEclipse(e.peak)
    return out
def local_solar(t0, ob, years):
    out = []; e = A.SearchLocalSolarEclipse(t0, ob); end = t0.AddDays(365.25 * years)
    while e.peak.time.ut < end.ut:
        if e.peak.altitude > 2: out.append(e)
        e = A.NextLocalSolarEclipse(e.peak.time, ob)
    return out
def full_moons(t0, n):
    out = []; t = t0
    for _ in range(n):
        f = A.SearchMoonPhase(180, t, 40)
        if not f: break
        d_km = A.GeoMoon(f).Length() * A.KM_PER_AU
        out.append((f, d_km)); t = f.AddDays(5)
    return out
def new_moons(t0, n):
    out = []; t = t0
    for _ in range(n):
        f = A.SearchMoonPhase(0, t, 40)
        if not f: break
        out.append(f); t = f.AddDays(5)
    return out
def phase_frac(t): return A.Illumination(A.Body.Moon, t).phase_fraction

def planet_events(t0, years):
    ev = []; end = t0.AddDays(365.25 * years)
    for b, nm in ((A.Body.Mars, 'Mars'), (A.Body.Jupiter, 'Jupiter'), (A.Body.Saturn, 'Saturn')):
        t = t0
        while True:
            o = A.SearchRelativeLongitude(b, 0.0, t)
            if o.ut > end.ut: break
            ev.append({'t': o, 'k': 'opposition', 'n': nm, 'txt': '%s at opposition – opposite the Sun, up all night and at its brightest' % nm})
            t = o.AddDays(30)
    pairs = [(A.Body.Venus, 'Venus', A.Body.Jupiter, 'Jupiter'), (A.Body.Venus, 'Venus', A.Body.Saturn, 'Saturn'), (A.Body.Venus, 'Venus', A.Body.Mars, 'Mars'), (A.Body.Jupiter, 'Jupiter', A.Body.Mars, 'Mars'), (A.Body.Jupiter, 'Jupiter', A.Body.Saturn, 'Saturn'), (A.Body.Mars, 'Mars', A.Body.Saturn, 'Saturn')]
    days = int(365.25 * years)
    for b1, n1, b2, n2 in pairs:
        prev = None; best = None
        for i in range(days):
            t = t0.AddDays(i)
            v1 = A.GeoVector(b1, t, True); v2 = A.GeoVector(b2, t, True)
            sep = A.AngleBetween(v1, v2)
            if sep < 1.2 and min(A.AngleFromSun(b1, t), A.AngleFromSun(b2, t)) > 18:
                if best is None or sep < best[1]: best = (t, sep)
            elif best is not None:
                ev.append({'t': best[0], 'k': 'pair', 'n': n1 + '–' + n2, 'sep': round(best[1], 2),
                           'txt': '%s and %s only %s° apart – %s' % (n1, n2, ('%.1f' % best[1]).rstrip('0').rstrip('.'), 'close enough to share one view in binoculars' if best[1] < 0.6 else 'a striking pair to the naked eye')})
                best = None
    ev.sort(key=lambda e: e['t'].ut)
    return ev

def geomag_lat(la, lo):  # centred dipole, pole near 80.7° N 72.7° W (IGRF-13, 2025)
    p = math.radians
    pl, plo = p(80.7), p(-72.7); a, b = p(la), p(lo)
    return math.degrees(math.asin(math.sin(a) * math.sin(pl) + math.cos(a) * math.cos(pl) * math.cos(b - plo)))

def milky_way(la):
    alt = 90 - abs(la - (-29.0))  # galactic centre declination −29°
    if alt < 8: return None, alt
    months = [4, 5, 6, 7, 8, 9] if la >= 0 else [3, 4, 5, 6, 7, 8, 9, 10]
    if la > 50: months = [7, 8, 9] if alt > 8 else []
    return months, alt

def town_sky(name, la, lo, t0, LE, SH_cache):
    ob = A.Observer(la, lo, 0)
    out = {'la': la, 'lo': lo, 'events': []}
    for e in LE:  # lunar eclipses with the Moon up
        alt = moon_alt(e.peak, ob)
        if alt > 5 and e.kind != A.EclipseKind.Penumbral:
            d = local(e.peak, lo)
            out['events'].append({'d': d.isoformat()[:16], 'k': 'lunar', 'sub': e.kind.name.lower(), 'alt': round(alt),
                                  'txt': ('Total lunar eclipse – a "blood moon", the Moon turns copper-red for about %d minutes' % round(e.sd_total * 2)) if e.kind == A.EclipseKind.Total else ('Partial lunar eclipse – Earth\'s shadow takes a bite out of the Moon'),
                                  'when': dpart(d), 'hi': e.kind == A.EclipseKind.Total})
    for e in local_solar(t0, ob, 6):
        d = local(e.peak.time, lo); k = e.kind.name.lower(); ob_pc = round(e.obscuration * 100)
        if k == 'partial' and ob_pc < 15: continue
        txt = {'total': 'Total solar eclipse – day turns to dusk, the corona and stars appear',
               'annular': 'Annular solar eclipse – a "ring of fire" around the Moon',
               'partial': 'Partial solar eclipse – %d%% of the Sun covered' % ob_pc}[k]
        out['events'].append({'d': d.isoformat()[:16], 'k': 'solar', 'sub': k, 'alt': round(e.peak.altitude), 'cov': ob_pc, 'txt': txt + ' (Sun %d° above the horizon)' % round(e.peak.altitude), 'when': dpart(d), 'hi': k != 'partial' or ob_pc >= 60, 'eye': True})
    # meteor showers in the coming 12 months
    y0 = dt_of(t0).year
    for nm, m, dday, zhr, dec, note, parent in SHOWERS:
        for y in (y0, y0 + 1):
            pk = dt.datetime(y, m, dday, 2)
            if pk < dt_of(t0) or pk > dt_of(t0) + dt.timedelta(days=366): continue
            rad = 90 - abs(la - dec)
            if rad < 15: continue
            fr = phase_frac(t_of(pk))
            rate = round(zhr * math.sin(math.radians(min(rad, 90))) * (0.35 if fr > 0.6 else 0.65 if fr > 0.3 else 1.0))
            moon = 'dark sky – no moonlight' if fr < 0.25 else 'some moonlight' if fr < 0.6 else 'bright moon washes out the fainter ones'
            out['events'].append({'d': pk.isoformat()[:16], 'k': 'meteors', 'n': nm, 'zhr': zhr, 'rate': max(rate, 1), 'moon': round(fr * 100),
                                  'txt': '%s meteor shower – up to about %d an hour from here under a truly dark sky, %s; %s' % (nm, max(rate, 1), moon, note), 'when': 'night', 'hi': rate >= 30, 'src': parent})
            break
    for f, dkm in SH_cache['full']:
        if dkm < 360000:
            d = local(f, lo); out['events'].append({'d': d.isoformat()[:16], 'k': 'supermoon', 'km': round(dkm), 'txt': 'Supermoon – the full Moon only %s km away, about 7%% larger and 15%% brighter than average' % format(round(dkm), ','), 'when': 'night', 'hi': dkm < 357500})
    for e in SH_cache['planets']:
        d = local(e['t'], lo)
        out['events'].append({'d': d.isoformat()[:16], 'k': 'planet', 'n': e['n'], 'txt': e['txt'], 'when': 'night', 'hi': e['k'] == 'opposition' and e['n'] in ('Mars', 'Jupiter') or e.get('sep', 9) < 0.6})
    out['events'].sort(key=lambda e: e['d'])
    mw, galt = milky_way(la); out['mw'] = mw; out['mw_alt'] = round(galt)
    gm = geomag_lat(la, lo); out['gm'] = round(gm, 1)
    a = abs(gm)
    out['aurora'] = ('frequent' if a >= 62 else 'regular' if a >= 58 else 'occasional' if a >= 54 else 'rare' if a >= 48 else 'none')
    out['dark'] = [local(n, lo).date().isoformat() for n in SH_cache['new'][:13]]
    return out

def sky_chapter(tk, town, s):
    nm = town['name']; ev = s['events']; la = s['la']
    major = [e for e in ev if e.get('hi') and (e['k'] == 'solar' or (e['k'] == 'lunar' and e.get('sub') == 'total'))]
    hi = (major or [e for e in ev if e.get('hi')])[:6]
    nxt = ev[:10]
    rows = ''.join('<li class="skE k-%s%s"><span class="skD">%s</span><span class="skT">%s%s</span></li>' % (
        e['k'], ' hi' if e.get('hi') else '', E(ds(dt.date.fromisoformat(e['d'][:10]))),
        E(e['txt']), (' · <i>%s</i>' % E(e['when'])) if e.get('when') and e['k'] in ('lunar', 'solar') else '') for e in nxt)
    mw = s.get('mw')
    try:
        import skyglow; _lv, _tn = skyglow.level(s.get('la', 0), s.get('lo', 0)) if s.get('la') is not None else ('dark', None)
    except Exception: _lv, _tn = 'dark', None
    mw_txt = ('The core of the Milky Way climbs high enough here from %s to %s, but the lights of %s wash it out – drive half an hour away from the towns on a moonless night to see it.' % (MN[mw[0] - 1], MN[mw[-1] - 1], E(_tn or 'the towns'))) if mw and _lv == 'bright' else ('The core of the Milky Way – the bright, dusty heart of our galaxy – climbs to about %d° above the southern horizon here. It is best seen on moonless nights from %s to %s, late in the evening early in the season and soon after dark towards its end.' % (s['mw_alt'], MN[mw[0] - 1], MN[mw[-1] - 1])) if mw else ('The galactic core stays very low or below the horizon at this latitude, so the summer Milky Way is a faint band rather than the bright core seen further south.')
    au = {'frequent': 'Aurora is frequent: on clear, dark nights from September to March the northern lights appear most weeks.',
          'regular': 'Aurora is a regular sight in the dark season (September to March) when the Sun is active.',
          'occasional': 'Aurora reaches this far only during strong geomagnetic storms – a few nights a year, more often around solar maximum.',
          'rare': 'Aurora is rare here – only the great storms (once or twice in a decade) bring it this far.',
          'none': ''}[s['aurora']]
    if la < 0 and au: au = au.replace('northern lights', 'southern lights').replace('September to March', 'March to September')
    dark = s['dark'][:4]
    dark_txt = 'The darkest nights – new Moon – fall on %s. Plan stargazing, night swims under the stars and bioluminescence trips within three days of these dates.' % ', '.join(ds(dt.date.fromisoformat(x)) for x in dark)
    eye = '<p class="skW">' + ic('alert') + ' Never look at a partial or annular eclipse without certified eclipse glasses (ISO 12312-2) – only the short total phase is safe to watch with the naked eye.</p>' if any(e['k'] == 'solar' for e in ev) else ''
    hi_txt = ''
    if hi:
        e = hi[0]
        hi_txt = '<p class="skLead">' + ic('sparkle') + ' <b>Next highlight:</b> %s on %s.</p>' % (E(e['txt'].split(' – ')[0]), E(ds(dt.date.fromisoformat(e['d'][:10]))))
    return ('<!--dm-sky--><section class="tbox w dmSky" id="night-sky-here" data-dm-section="Things to do"><h2><span class="dmI">%s</span>The night sky over %s</h2>%s'
            '<p>What is up there, and when – computed for this exact place. A clear sky is never guaranteed; the dates are.</p>'
            '<ul class="skL">%s</ul>%s<h3>%s Milky Way</h3><p>%s</p>%s<h3>%s Dark nights</h3><p>%s</p>'
            '<p class="skC">Positions computed with Astronomy Engine (Don Cross, MIT licence); meteor rates are the International Meteor Organization\'s peak rates adjusted for this latitude and the Moon. Dates are local and can shift by a day near midnight. <a href="/night-sky#sky-calendar">Sky calendar</a></p></section><!--/dm-sky-->') % (
        ic('moon'), E(nm), hi_txt, rows, eye, ic('sparkle'), E(mw_txt), ('<h3>%s Aurora</h3><p>%s</p>' % (ic('wave'), E(au))) if au else '', ic('moon'), E(dark_txt))

def calendar_chapter(G, towns, per):
    rows = []
    for g in G:
        d = dt.date.fromisoformat(g['d'][:10])
        where = [towns[k]['name'] for k, s in per.items() if any(e['k'] == g['k'] and e['d'][:10] in (g['d'][:10], (d + dt.timedelta(days=1)).isoformat(), (d - dt.timedelta(days=1)).isoformat()) and e.get('sub') == g.get('sub') for e in s['events'])]
        w = ('<span class="skWh">Seen from %d DipMapper destinations, e.g. %s</span>' % (len(where), E(', '.join(where[:8])))) if where else '<span class="skWh">Not visible from any DipMapper destination</span>'
        rows.append('<li class="skE k-%s hi"><span class="skD">%s</span><span class="skT">%s %s</span></li>' % (g['k'], E(ds(d)), E(g['txt']), w))
    import dmchart, collections
    mwc = [sum(1 for k in per if (i + 1) in (per[k].get('mw') or [])) for i in range(12)]
    kc = collections.Counter(g['k'] for g in G)
    lab = {'planet': 'Planet events', 'meteors': 'Meteor showers', 'solar': 'Solar eclipses', 'lunar': 'Lunar eclipses', 'supermoon': 'Supermoons', 'opposition': 'Planet oppositions', 'conj': 'Planet pairs'}
    charts = '<div class="dmChRow">%s%s</div>' % (dmchart.box('Milky Way season: destinations where the core is high enough, month by month', dmchart.months(mwc, 'Destinations with the Milky Way core per month', now=dt.date.today().month - 1, color='#3b3f8f')),
        dmchart.box('The coming year in the sky', dmchart.ranked([(lab.get(k, k.title()), v) for k, v in kc.most_common()], 'Big sky events in the coming year', color='#3b3f8f')))
    return ('<!--dm-skycal--><section class="tbox w dmSky" id="sky-calendar"><h2><span class="dmI">%s</span>Sky calendar: the big events and where to watch them</h2>%s'
            '<p>Eclipses, supermoons and planet meetings for the next years, with the DipMapper destinations that see each one. Open a destination to read its own night-sky chapter.</p>'
            '<ul class="skL">%s</ul><p class="skC">Computed with Astronomy Engine (MIT licence). Eclipse visibility is checked for each destination\'s coordinates.</p></section><!--/dm-skycal-->') % (ic('moon'), charts, ''.join(rows))

def put(path, block, marker, anchor_rx):
    s = open(path, encoding='utf8').read()
    s2 = re.sub(r'<!--%s-->.*?<!--/%s-->' % (marker, marker), '', s, flags=re.S)
    m = re.search(anchor_rx, s2)
    if not m: return False
    s2 = s2[:m.start()] + block + s2[m.start():]
    if s2 != s: open(path, 'w', encoding='utf8').write(s2); return True
    return False

def run(today=None):
    today = today or dt.datetime.now(dt.timezone.utc).replace(tzinfo=None, hour=0, minute=0, second=0, microsecond=0)
    t0 = t_of(today)
    towns = json.load(open(P('water/kg/towns.json'), encoding='utf8'))
    LE = lunar_eclipses(t0, 4)
    cache = {'full': full_moons(t0, 26), 'new': new_moons(t0, 14), 'planets': planet_events(t0, 2)}
    per = {}
    for k, v in towns.items():
        if v.get('la') is None: continue
        per[k] = town_sky(v['name'], v['la'], v['lo'], t0, LE, cache)
    G = []
    for e in global_solar(t0, 6):
        k = e.kind.name.lower()
        if k == 'partial': continue
        G.append({'d': dt_of(e.peak).isoformat()[:16], 'k': 'solar', 'sub': k, 'txt': {'total': 'Total solar eclipse', 'annular': 'Annular "ring of fire" eclipse', 'hybrid': 'Hybrid solar eclipse'}.get(k, 'Solar eclipse') + ', greatest at %.1f°, %.1f°' % (e.latitude, e.longitude)})
    for e in LE:
        if e.kind == A.EclipseKind.Total: G.append({'d': dt_of(e.peak).isoformat()[:16], 'k': 'lunar', 'sub': 'total', 'txt': 'Total lunar eclipse ("blood moon"), totality about %d minutes' % round(e.sd_total * 2)})
    for f, dkm in cache['full']:
        if dkm < 358000: G.append({'d': dt_of(f).isoformat()[:16], 'k': 'supermoon', 'txt': 'Biggest supermoon of the season – %s km' % format(round(dkm), ',')})
    for e in cache['planets']:
        if e['k'] == 'opposition' or e.get('sep', 9) < 0.6: G.append({'d': dt_of(e['t']).isoformat()[:16], 'k': 'planet', 'txt': e['txt']})
    G.sort(key=lambda g: g['d'])
    os.makedirs(P('water', 'sky'), exist_ok=True)
    out = {'built': today.date().isoformat(), 'source': 'Astronomy Engine (MIT) computed positions; IMO meteor shower rates', 'global': G, 'towns': per}
    json.dump(out, open(P('water', 'sky', 'sky.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    ch = ['water/sky/sky.json']
    for k, s in per.items():
        f = P(k + '.html')
        if not os.path.exists(f): continue
        blk = sky_chapter(k, towns[k], s)
        if put(f, blk, 'dm-sky', r'<!--dm-ideas-->|<section class="tbox w dmNearby"|</main>'): ch.append(k + '.html')
    if os.path.exists(P('night-sky.html')):
        if put(P('night-sky.html'), calendar_chapter(G, towns, per), 'dm-skycal', r'</main>'): ch.append('night-sky.html')
    print('sky: %d towns, %d global events, %d files' % (len(per), len(G), len(ch)))
    return ch

if __name__ == '__main__':
    run()
