"""DipMapper 24.9.39 – water events register (festivals, regattas, races, fishing tournaments) with nightly upkeep, in the
spirit of CurveScout's event register:
  * rule events (fixed dates, 'third Sunday of July' …) are rolled forward to their next date every night;
  * confirmed dates come from the organiser or the official holiday calendar (source kept); once past they are retired to
    'dates for next year not yet published' – no date is ever guessed;
  * once a week each official site is checked and its status recorded (water/events-check.json), so stale entries show up.
Writes events.html (map, month strip, rich cards with countdown) and water/events.json.  Usage: python3 _tools/events_build.py [repo]"""
import calendar, datetime as dt, hashlib, html, json, os, re, sys, time, urllib.request
R = sys.argv[1] if len(sys.argv) > 1 else '.'
sys.path.insert(0, os.path.join(R, '_tools'))
E = lambda s: html.escape(str(s), quote=True)
KIND = {'sail': ('Sailing', 'boat', '#ea580c'), 'festival': ('Water festival', 'sparkle', '#db2777'), 'paddle': ('Rowing and paddling', 'kayak', '#ea580c'),
        'fish': ('Fishing', 'fish', '#2e9e4f'), 'surf': ('Surfing', 'surf', '#0891b2'), 'wind': ('Windsurf and kite', 'wind', '#ea580c'), 'ice': ('Ice', 'snow', '#475569')}
MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
def nth_weekday(y, m, n, wd):
    c = [d for d in calendar.Calendar().itermonthdates(y, m) if d.month == m and d.weekday() == wd]
    return c[n - 1] if n > 0 else c[n]
def next_rule(rule, today):
    p = rule.split(':')
    for y in (today.year, today.year + 1, today.year + 2):
        if p[0] == 'fixed':
            a = dt.date(y, int(p[1][:2]), int(p[1][3:])); b = dt.date(y, int(p[2][:2]), int(p[2][3:]))
        elif p[0] == 'nthweekday':
            d = nth_weekday(y, int(p[1]), int(p[2]), int(p[3])) + dt.timedelta(days=int(p[4])); a = b = d
        else: return None
        if b >= today: return a, b
    return None
def fmt(a, b):
    if a == b: return '%d %s %d' % (a.day, MN[a.month - 1], a.year)
    if a.month == b.month: return '%d–%d %s %d' % (a.day, b.day, MN[a.month - 1], a.year)
    return '%d %s – %d %s %d' % (a.day, MN[a.month - 1], b.day, MN[b.month - 1], b.year)
def check_sources(ev, state):
    if time.time() - state.get('at', 0) < 6.5 * 86400: return state
    res = {}
    for e in ev:
        for k in ('url', 'src'):
            u = e.get(k)
            if not u or u in res: continue
            try:
                r = urllib.request.urlopen(urllib.request.Request(u, method='HEAD', headers={'User-Agent': 'DipMapperEvents/1.0 (+https://dipmapper.com; info@dipmapper.com)'}), timeout=20); res[u] = r.status
            except Exception as x: res[u] = getattr(x, 'code', None) or str(x)[:40]
            time.sleep(1)
    return {'at': time.time(), 'r': res}
def run(check=True):
    reg = json.load(open(os.path.join(R, '_tools', 'events', 'register.json'), encoding='utf8'))['e']
    today = dt.date.today(); out = []
    for e in reg:
        e = dict(e); st = e['status']
        if st == 'rule':
            nx = next_rule(e['rule'], today)
            if nx: e['from'], e['to'] = nx[0].isoformat(), nx[1].isoformat()
        elif st == 'confirmed' and e.get('to') and dt.date.fromisoformat(e['to']) < today:
            e['status'] = 'tba'; e.pop('from', None); e.pop('to', None)   # past: wait for the organiser's next dates
        out.append(e)
    sp = os.path.join(R, 'water', 'events-check.json')
    state = json.load(open(sp)) if os.path.exists(sp) else {}
    if check:
        try: state = check_sources(out, state); json.dump(state, open(sp, 'w'))
        except Exception as x: print('events: source check skipped', x)
    def key(e): return (0, e['from']) if e.get('from') else (1, e.get('usual', ''))
    out.sort(key=key)
    json.dump({'built': today.isoformat(), 'licence': 'DipMapper (facts from the sources named per event)', 'e': out}, open(os.path.join(R, 'water', 'events.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    # map file
    cats = [[k, v[0], v[2], v[1]] for k, v in KIND.items() if any(e['k'] == k for e in out)]
    pts = []
    for e in out:
        ms = []
        if e.get('from'):
            a = dt.date.fromisoformat(e['from']); b = dt.date.fromisoformat(e['to']); ms = sorted({a.month, b.month})
        pts.append([e['n'], e['la'], e['lo'], '#ev-' + e['id'], e['k'], KIND[e['k']][0], ms])
    j = json.dumps({'cats': cats, 'pts': pts}, ensure_ascii=False, separators=(',', ':'))
    h = hashlib.md5(j.encode()).hexdigest()[:10]; mp = 'sx/m-events-%s.json' % h
    for f in os.listdir(os.path.join(R, 'sx')):
        if f.startswith('m-events-') and f != os.path.basename(mp): os.remove(os.path.join(R, 'sx', f))
    open(os.path.join(R, mp), 'w', encoding='utf8').write(j)
    # cards
    cards = []
    for e in out:
        kd = KIND[e['k']]
        if e.get('from'):
            a = dt.date.fromisoformat(e['from']); b = dt.date.fromisoformat(e['to']); days = (a - today).days
            when = '<span class="evD"><b>%s</b><small>%s</small></span>' % (E(fmt(a, b)), ('in %d days' % days) if days > 1 else 'tomorrow' if days == 1 else 'on now' if days <= 0 <= (b - today).days else '')
            tag = 'Confirmed' if e['status'] == 'confirmed' else 'Every year'
        else:
            when = '<span class="evD"><b>%s</b><small>dates follow when the organiser publishes them</small></span>' % E(e['usual'][:1].upper() + e['usual'][1:])
            tag = 'Usual timing'
        mstrip = ''
        if e.get('from'):
            on = {dt.date.fromisoformat(e['from']).month, dt.date.fromisoformat(e['to']).month}
            mstrip = '<span class="evM" aria-hidden="true">%s</span>' % ''.join('<i class="%s">%s</i>' % ('on' if i + 1 in on else '', MN[i][0]) for i in range(12))
        note = ('<p class="evN">%s</p>' % E(e['note'])) if e.get('note') else ''
        cards.append(('<article class="evC" data-nocv="1" id="ev-%s" data-la="%.4f" data-lo="%.4f"><div class="evH"><span class="evI" style="--c:%s"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg></span>'
                      '<div><h3>%s</h3><small><img class="fl" src="/flags/%s.png" width="20" height="15" alt="" loading="lazy"> %s · %s · <em>%s</em></small></div></div>%s%s<p>%s</p>%s'
                      '<p class="evL"><a class="kgCta" href="%s" rel="noopener" target="_blank">Event website</a> <a href="/spots?lat=%.4f&amp;lon=%.4f&amp;name=%s">Water near here</a> <a href="%s" rel="noopener nofollow" target="_blank" class="evS">Source for the dates</a></p></article>') % (
            E(e['id']), e['la'], e['lo'], kd[2], kd[1], E(e['n']), E(e['cc']), E(e['town']), E(kd[0]), tag, when, mstrip, E(e['w']), note, E(e['url']), e['la'], e['lo'], E(e['n']).replace(' ', '%20'), E(e['src'])))
    nxt = next((e for e in out if e.get('from') and dt.date.fromisoformat(e['to']) >= today), None)
    lead = ('<p class="lede">Regattas, water festivals, big-wave seasons and fishing tournaments – when they happen and where to watch. Next up: <b>%s</b>, %s.</p>' % (E(nxt['n']), E(fmt(dt.date.fromisoformat(nxt['from']), dt.date.fromisoformat(nxt['to']))))) if nxt else ''
    css = ('<style>.evG{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,320px),1fr));gap:12px;margin:16px 0}.evC{padding:14px;border:1px solid #dcebe8;border-radius:16px;background:#fff}'
           '.evH{display:flex;gap:12px;align-items:flex-start}.evI{flex:0 0 44px;height:44px;border-radius:14px;display:grid;place-items:center;background:var(--c)}.evI .ic{width:24px;height:24px;color:#fff}'
           '.evC h3{margin:0;font:800 17px/1.25 Manrope,system-ui,sans-serif;color:#06343c}.evH small{display:block;margin-top:2px;font:600 12px/1.4 Manrope,system-ui,sans-serif;color:#3d5d63}.evH em{font-style:normal;color:#075e6c}'
           '.evD{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;margin:10px 0 6px}.evD b{font:800 15px Manrope,system-ui,sans-serif;color:#06343c}.evD small{font:700 12px Manrope,system-ui,sans-serif;color:#c2410c}'
           '.evM{display:flex;gap:2px;margin:0 0 8px}.evM i{flex:1 1 0;max-width:22px;height:16px;border-radius:4px;background:#e6efee;color:#6b7f83;font:700 9px/16px Manrope,system-ui,sans-serif;text-align:center;font-style:normal}.evM i.on{background:#075e6c;color:#fff}'
           '.evC p{margin:6px 0;font:500 14px/1.55 Manrope,system-ui,sans-serif;color:#24393d}.evN{font-size:13px!important;color:#3d5d63!important}.evL{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center}.evL a{font:700 13px Manrope,system-ui,sans-serif;color:#075e6c}.evL a.kgCta{color:#fff;background:#075e6c;padding:8px 14px;border-radius:999px;text-decoration:none}.evL .evS{font-weight:600;font-size:12px;color:#56696f}</style>')
    body = ('<p class="crumb"><a href="/">DipMapper</a> › <a href="/activities">To do</a> › Water events</p><h1>Water events: festivals, regattas and tournaments</h1>%s'
            '<section class="dmTabMap" data-src="/%s" aria-label="Map of the water events"><div class="tmHd"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-map"/></svg> Where they happen</h2><p>Tap a dot to jump to the event.</p></div><div class="tmMap" role="region" aria-label="Map of the water events"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>'
            '<section class="khS"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-calendar"/></svg> Coming up</h2><p>Dates marked <em>Confirmed</em> are published by the organisers or the official holiday calendar; <em>Every year</em> follows a fixed rule; <em>Usual timing</em> means the next dates are not out yet. The register is checked every night and the event websites every week.</p>'
            '<div class="evG">%s</div></section>') % (lead, mp, ''.join(cards))
    import curate_osm
    ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Water events', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'item': dict({'@type': 'Event', 'name': e['n'], 'location': {'@type': 'Place', 'name': e['town'], 'geo': {'@type': 'GeoCoordinates', 'latitude': e['la'], 'longitude': e['lo']}}}, **({'startDate': e['from'], 'endDate': e['to']} if e.get('from') else {}))} for i, e in enumerate(out)]}
    curate_osm.page('events.html', 'Water events – regattas, festivals, tournaments | DipMapper', 'When Kieler Woche, Loy Krathong, the America’s Cup and other water events happen, where to watch and what to expect.', body, ld)
    p = os.path.join(R, 'events.html'); s = open(p, encoding='utf8').read().replace('</head>', css + '</head>', 1); open(p, 'w', encoding='utf8').write(s)
    print('events: %d in the register, %d with dates' % (len(out), sum(1 for e in out if e.get('from')))); return len(out)
if __name__ == '__main__': run(check=False)
