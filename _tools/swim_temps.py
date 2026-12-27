"""25.0 – the sea temperature of every coastal swim city, as real page text Google can read.

Nightly, after swim_hubs.py: one small ERDDAP request per city (daily satellite SST, last 30 days, 0.1° box). A city gets the block only when the sea cell lies within 25 km
of it, so inland cities (Berlin, Madrid …) never show a sea that is not theirs. Writes water/swimtemp.json and,
between <!--dmSea--> markers, a "Sea temperature today" card with a 37-day curve into swim/<slug>.html, plus one
FAQ answer in the page's FAQPage data. Fail-safe: on any network error the last good values stay.
Data: NOAA Coral Reef Watch CRW_SST via CoastWatch ERDDAP (US public domain) – the same source the live map uses.
Usage: python3 _tools/swim_temps.py [repo] [--offline]"""
import datetime, html, json, math, os, re, sys, time, urllib.request, urllib.parse
R = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
P = lambda *a: os.path.join(R, *a)
E = lambda s: html.escape(str(s), quote=True)
API = 'https://coastwatch.pfeg.noaa.gov/erddap/griddap/NOAA_DHW.json'
MAXKM = 25


def km(a, b, c, d):
    r = math.radians; x = math.sin(r(c - a) / 2) ** 2 + math.cos(r(a)) * math.cos(r(c)) * math.sin(r(d - b) / 2) ** 2
    return 12742 * math.asin(min(1, math.sqrt(x)))


def _get(u):
    req = urllib.request.Request(u, headers={'User-Agent': 'DipMapper nightly (https://dipmapper.com)'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf8'))


def fetch_one(la, lo, now):
    """NOAA Coral Reef Watch daily 5 km SST (public domain), last 30 days, a 0.1° box around the city."""
    t0 = (now - datetime.timedelta(days=31)).strftime('%Y-%m-%dT12:00:00Z')
    hi, lw = '%.3f' % min(89.9, la + .05), '%.3f' % max(-89.9, la - .05)
    lon = '[(%.3f):(%.3f)]' % (max(-180, lo - .05), min(180, lo + .05))
    for a in ('[(%s):(%s)]' % (hi, lw), '[(%s):(%s)]' % (lw, hi)):
        try:
            return _get(API + '?CRW_SST[(%s):1:(last)]%s%s' % (t0, a, lon))
        except Exception as e:
            err = e
    raise err


def summarise(name, la, lo, res, now):
    try:
        tb = res['table']; cn = tb['columnNames']; ti, ya, xa, k = (cn.index(x) for x in ('time', 'latitude', 'longitude', 'CRW_SST'))
    except Exception:
        return None
    rows = [w for w in tb['rows'] if w[k] is not None and not (isinstance(w[k], float) and math.isnan(w[k]))]
    if not rows: return None
    b = min(rows, key=lambda w: (w[ya] - la) ** 2 + (w[xa] - lo) ** 2)
    if km(la, lo, b[ya], b[xa]) > MAXKM: return None
    ser = sorted((w[ti][:10], float(w[k])) for w in rows if w[ya] == b[ya] and w[xa] == b[xa])
    if len(ser) < 10: return None
    vs = [v for d, v in ser]
    f = lambda x: round(x) if abs(x - round(x)) < 0.05 else round(x, 1)
    last = datetime.date.fromisoformat(ser[-1][0])
    return {'n': name, 't': round(vs[-1]), 'lo': round(min(vs)), 'hi': round(max(vs)), 'm30': f(sum(vs) / len(vs)),
            'd': [[d, round(v, 1)] for d, v in ser], 'at': last.isoformat()}


MON = 'https://coastwatch.pfeg.noaa.gov/erddap/griddap/NOAA_DHW_monthly.json'
MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
MF = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


def clim_one(la, lo, y0, y1):
    """Monthly mean SST 10 years (NOAA CRW CoralTemp monthly, 5 km) -> 12 monthly averages at the nearest sea pixel."""
    hi, lw = '%.3f' % min(89.9, la + .05), '%.3f' % max(-89.9, la - .05)
    lon = '[(%.3f):(%.3f)]' % (max(-180, lo - .05), min(180, lo + .05))
    j = _get(MON + '?sea_surface_temperature[(%d-01-01):1:(%d-12-31)][(%s):(%s)]%s' % (y0, y1, hi, lw, lon))
    tb = j['table']; cn = tb['columnNames']; ti, ya, xa, k = (cn.index(x) for x in ('time', 'latitude', 'longitude', 'sea_surface_temperature'))
    rows = [w for w in tb['rows'] if w[k] is not None and not (isinstance(w[k], float) and math.isnan(w[k]))]
    if not rows: return None
    b = min(rows, key=lambda w: (w[ya] - la) ** 2 + (w[xa] - lo) ** 2)
    if km(la, lo, b[ya], b[xa]) > MAXKM: return None
    acc = [[] for _ in range(12)]
    for w in rows:
        if w[ya] == b[ya] and w[xa] == b[xa]: acc[int(w[ti][5:7]) - 1].append(float(w[k]))
    if any(len(a) < 5 for a in acc): return None
    return {'m': [round(sum(a) / len(a), 1) for a in acc], 'y': [y0, y1]}


def bars(m):
    lo, hi = min(m), max(m); sp = max(hi - lo, 1.0); W, H, bw = 336, 96, 24
    out = ['<svg class="sstM" viewBox="0 0 %d %d" role="img" aria-label="Average sea temperature by month">' % (W, H)]
    for i, v in enumerate(m):
        h = 14 + (v - lo) / sp * (H - 44); x = 4 + i * 28; y = H - 16 - h
        col = '#c2410c' if v >= 22 else ('#0891b2' if v >= 17 else '#7aa7b4')
        out.append('<rect x="%d" y="%.1f" width="%d" height="%.1f" rx="5" fill="%s"/><text x="%d" y="%.1f" font-size="11" fill="#06343c" text-anchor="middle">%d°</text>'
                   '<text x="%d" y="%d" font-size="11" fill="#4b6268" text-anchor="middle">%s</text>' % (x, y, bw, h, col, x + bw // 2, y - 3, round(v), x + bw // 2, H - 3, MN[i][0]))
    return ''.join(out) + '</svg>'


def span(m, t):
    ok = [i for i, v in enumerate(m) if v >= t]
    if not ok or len(ok) == 12: return None
    st = next(i for i in ok if (i - 1) % 12 not in ok); L = [st]
    while (L[-1] + 1) % 12 in ok and len(L) < 12: L.append((L[-1] + 1) % 12)
    return MF[L[0]], MF[L[-1]], len(L) == len(ok)


def curve(daily, today):
    vs = [v for d, v in daily]; lo, hi = min(vs), max(vs); sp = max(hi - lo, 1.0)
    W, H = 320, 74; n = len(vs)
    xy = [(4 + i * (W - 8) / max(n - 1, 1), H - 16 - (v - lo) / sp * (H - 30)) for i, v in enumerate(vs)]
    path = 'M' + ' L'.join('%.1f %.1f' % p for p in xy)
    ti = n - 1
    tx, ty = xy[ti]
    return ('<svg class="sstC" viewBox="0 0 %d %d" role="img" aria-label="Sea temperature, last 30 days and the coming week">'
            '<path d="%s L%.1f %d L4 %d Z" fill="rgba(8,145,178,.12)"/><path d="%s" fill="none" stroke="#0891b2" stroke-width="2.2" stroke-linejoin="round"/>'
            '<line x1="%.1f" y1="6" x2="%.1f" y2="%d" stroke="#c2410c" stroke-dasharray="3 3"/><circle cx="%.1f" cy="%.1f" r="4" fill="#c2410c"/>'
            '<text x="4" y="%d" font-size="11" fill="#4b6268">30 days ago</text><text x="%.1f" y="%.1f" font-size="11" fill="#c2410c" text-anchor="end">latest</text></svg>') % (
        W, H, path, xy[-1][0], H - 16, H - 16, path, tx, tx, H - 16, tx, ty, H - 3, tx - 7, max(ty - 7, 11))


def feel(t):
    if t >= 26: return 'bath-warm – you can stay in as long as you like'
    if t >= 22: return 'warm – a long, easy swim'
    if t >= 19: return 'pleasant once you are in'
    if t >= 16: return 'fresh – most people swim for a short while, a shorty helps'
    if t >= 12: return 'cold – a wetsuit for anything longer than a quick dip'
    return 'very cold – winter swimmers only, never alone'


def run(offline=False):
    try: ix = json.load(open(P('sx', 'sw', 'index.json'), encoding='utf8'))['pts']
    except Exception as e: print('swim temps: no city index –', e); return []
    city = [(p[0], p[1], p[2], p[3]) for p in ix if str(p[3]).startswith('/swim/')]
    try: old = json.load(open(P('water', 'swimtemp.json'), encoding='utf8'))
    except Exception: old = {}
    now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None).replace(minute=0, second=0, microsecond=0)
    new, ok, bad = dict(old), 0, 0
    if not offline:
        from concurrent.futures import ThreadPoolExecutor
        def one(c):
            try: return c, summarise(c[0], c[1], c[2], fetch_one(c[1], c[2], now), now), None
            except Exception as e: return c, None, e
        probe = [one(c) for c in city[:6]]   # circuit breaker: if the server is down, the nightly run does not wait for it
        if all(e is not None and '404' not in str(e) for c, sm, e in probe):
            print('swim temps: NOAA ERDDAP not reachable (%s) – last values kept' % str(probe[0][2])[:80]); city_rest = []
        else: city_rest = city[6:]
        with ThreadPoolExecutor(4) as ex:
            for c, sm, e in probe + list(ex.map(one, city_rest)):
                if e is not None:
                    if '404' in str(e) or 'No data' in str(e) or 'nRows = 0' in str(e): new.pop(c[3], None)
                    else: bad += 1
                elif sm: new[c[3]] = sm; ok += 1
                else: new.pop(c[3], None)
        try: cl = json.load(open(P('water', 'swimclim.json'), encoding='utf8'))
        except Exception: cl = {}
        y1 = now.year - 1; y0 = y1 - 9
        todo = [c for c in city if c[3] not in cl or cl[c[3]].get('y', [0, 0])[1] < y1]
        if not city_rest: todo = []
        def cone(c):
            try: return c, clim_one(c[1], c[2], y0, y1), None
            except Exception as e: return c, None, e
        nc = 0
        with ThreadPoolExecutor(3) as ex:
            for c, r, e in ex.map(cone, todo[:300]):
                if e is None: cl[c[3]] = r or {'m': None, 'y': [y0, y1]}; nc += 1
        if nc: json.dump(cl, open(P('water', 'swimclim.json'), 'w', encoding='utf8'), separators=(',', ':'))
        if ok: json.dump(new, open(P('water', 'swimtemp.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    ch = ['water/swimtemp.json', 'water/swimclim.json']
    try: clim = json.load(open(P('water', 'swimclim.json'), encoding='utf8'))
    except Exception: clim = {}
    n = 0
    QS = ('How warm is the sea in ', 'When is the sea warmest in ')
    for name, la, lo, url in city:
        f = P(url.lstrip('/') + '.html')
        if not os.path.exists(f): continue
        s = open(f, encoding='utf8').read(); o = s
        s = re.sub(r'<!--dmSea-->.*?<!--/dmSea-->', '', s, flags=re.S)
        v = new.get(url); c = (clim.get(url) or {}).get('m')
        if v and (now.date() - datetime.date.fromisoformat(v['at'])).days > 5: v = None
        parts, qa = [], []
        if v:
            dt = datetime.date.fromisoformat(v['at'])
            parts.append('<div class="sstT"><span class="sstN">%s<small>°C</small></span><div><h2>Sea temperature in %s now</h2>'
                         '<p>%s °C – %s. Over the last 30 days %s–%s °C, %s °C on average.</p></div></div>%s'
                         '<p class="sstSrc">Measured by satellite: NOAA Coral Reef Watch, 5 km daily, nearest sea pixel, latest %d %s.</p>' % (
                             E(v['t']), E(name), E(v['t']), E(feel(v['t'])), E(v['lo']), E(v['hi']), E(v['m30']), curve(v['d'], ''), dt.day, dt.strftime('%B %Y')))
            qa.append((QS[0] + name + ' right now?', 'The sea off %s is about %s °C (satellite measurement of %d %s – %s). Over the last 30 days it ranged from %s to %s °C, on average %s °C.' % (
                name, v['t'], dt.day, dt.strftime('%B %Y'), feel(v['t']).split(' – ')[0], v['lo'], v['hi'], v['m30'])))
        if c:
            w = max(range(12), key=lambda k: c[k]); k0 = min(range(12), key=lambda k: c[k])
            s20 = span(c, 20); s24 = span(c, 24)
            txt = 'Warmest in %s (about %d °C), coldest in %s (about %d °C).' % (MF[w], round(c[w]), MF[k0], round(c[k0]))
            if s24 and s24[2]: txt += ' Bath-warm water of 24 °C and more from %s to %s.' % s24[:2]
            elif s20 and s20[2]: txt += ' 20 °C and more – a comfortable long swim – from %s to %s.' % s20[:2]
            elif not s20 and max(c) < 20: txt += ' The sea stays below 20 °C all year – a wetsuit makes longer swims far more pleasant.'
            elif min(c) >= 20: txt += ' Above 20 °C all year round.'
            cy = clim[url]['y']
            parts.append('<div class="sstY"><h2>Sea temperature in %s by month</h2><p>%s</p>%s<p class="sstSrc">Average of %d–%d, NOAA Coral Reef Watch CoralTemp monthly SST, 5 km.</p></div>' % (
                E(name), E(txt), bars(c), cy[0], cy[1]))
            qa.append((QS[1] + name + '?', 'On average the sea off %s is warmest in %s at about %d °C and coldest in %s at about %d °C (satellite averages %d–%d).%s' % (
                name, MF[w], round(c[w]), MF[k0], round(c[k0]), cy[0], cy[1], (' It reaches 20 °C from %s to %s.' % s20[:2]) if s20 and s20[2] else '')))
        parts = [re.sub(r'(\d) °C', '\\1\u00a0°C', x) for x in parts]
        if parts:
            blk = '<!--dmSea--><section class="sstS" aria-label="Sea temperature in %s">%s</section><!--/dmSea-->' % (E(name), ''.join(parts))
            m = re.search(r'<p class="lede">.*?</p>', s, re.S)
            if m: s = s[:m.end()] + blk + s[m.end():]
        def faq(mm):
            try: j = json.loads(mm.group(1))
            except Exception: return mm.group(0)
            if j.get('@type') != 'FAQPage': return mm.group(0)
            j['mainEntity'] = [x for x in j.get('mainEntity', []) if not str(x.get('name', '')).startswith(QS)] + [
                {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]
            return '<script type="application/ld+json">%s</script>' % json.dumps(j, ensure_ascii=False)
        s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', faq, s, flags=re.S)
        if s != o: open(f, 'w', encoding='utf8').write(s); ch.append(os.path.relpath(f, R)); n += 1
    print('swim temps: %d cities with the latest sea temperature, %d with the monthly averages, %d pages changed%s' % (sum(1 for u in new if u.startswith('/swim/')), sum(1 for u in clim.values() if u.get('m')), n, (', %d cities not reachable' % bad) if bad else ''))
    return ch


if __name__ == '__main__': run('--offline' in sys.argv)
