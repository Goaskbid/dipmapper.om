"""DipMapper 24.9.43 – "Plan your visit" dossiers for every place, activity and venue.

Each dossier is built only from facts we hold, never from guesses:
  * the place's own description, months, prices, booking contacts and notes (picks, highlights, OpenStreetMap tags);
  * nearest airports (OurAirports, public domain), beach-town guides, mapped public-transport stops (OpenStreetMap,
    baked nightly by transit_bake.py), parking distance;
  * sunrise/sunset and daylight computed for the place and its time zone; Milky Way core months, new moons and
    aurora latitude computed astronomically; certified dark-sky places (Wikidata, CC0);
  * hazard regions and seasons from the DipMapper hazard register (dm-risk.js, sources named per entry);
  * water events from the events register, waterfront restaurants and bars from OpenStreetMap,
    and the other curated places around it (so places can be combined into one trip).
Where a fact is missing, the sentence is left out – nothing is filled in.

Targets (idempotent – each run replaces its own blocks):
  pick-*.html, pick/*.html   → <section class="dsr"> after the mini map, old one-line h2 notes folded into it,
                               activity-correct advice in .dmPlan88;
  highlights.html            → a folded "Plan this trip" dossier on every card;
  curated/fish-food-*.html, curated/water-bar-*.html, fish-restaurants.html eat hub
                             → a real teaser plus When / What to order / Booking / Cost / Getting there rows.
Usage: python3 _tools/dossier.py [repo]"""
import datetime as dt, glob, hashlib, html, json, math, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
E = lambda s: html.escape(str(s), quote=True)
MN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
MS = [m[:3] for m in MN]
P = lambda *a: os.path.join(R, *a)
def J(p, d=None):
    try: return json.load(open(P(p), encoding='utf8'))
    except Exception: return d
def H(s): return int(hashlib.md5(s.encode('utf8')).hexdigest()[:8], 16)
def pick(seed, arr, k=0): return arr[(H(seed) + k * 7) % len(arr)]
def km(a, b, c, d):
    p = math.pi / 180; x = math.sin((c - a) * p / 2); y = math.sin((d - b) * p / 2)
    return 12742 * math.asin(math.sqrt(x * x + math.cos(a * p) * math.cos(c * p) * y * y))
def bearing(a, b, c, d):
    p = math.pi / 180; y = math.sin((d - b) * p) * math.cos(c * p); x = math.cos(a * p) * math.sin(c * p) - math.sin(a * p) * math.cos(c * p) * math.cos((d - b) * p)
    return ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'][int(((math.degrees(math.atan2(y, x)) + 360) % 360 + 22.5) // 45) % 8]
def fk(d): return ('%d m' % (round(d * 1000 / 10) * 10)) if d < 1 else ('%.1f km' % d) if d < 10 else ('%d km' % round(d))
def ic(n): return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg>' % n
def mlist(ms):
    ms = sorted(set(ms))
    if len(ms) == 12: return 'all year'
    if not ms: return ''
    runs, cur = [], [ms[0]]
    for m in ms[1:]:
        if m == cur[-1] + 1: cur.append(m)
        else: runs.append(cur); cur = [m]
    runs.append(cur)
    if len(runs) > 1 and runs[0][0] == 1 and runs[-1][-1] == 12: runs = [runs[-1] + runs[0]] + runs[1:-1]
    return ', '.join(MN[r[0] - 1] if len(r) == 1 else '%s to %s' % (MN[r[0] - 1], MN[r[-1] - 1]) for r in runs)

class Grid:
    def __init__(s, items, f=lambda x: (x[0], x[1])):
        s.g = {}; s.f = f
        for it in items:
            la, lo = f(it)
            if la is None or lo is None: continue
            s.g.setdefault((int(math.floor(la)), int(math.floor(lo))), []).append(it)
    def near(s, la, lo, rkm, n=99):
        dla = int(rkm / 111) + 1; dlo = int(rkm / (111 * max(0.2, math.cos(math.radians(la))))) + 1; out = []
        for a in range(int(math.floor(la)) - dla, int(math.floor(la)) + dla + 1):
            for b in range(int(math.floor(lo)) - dlo, int(math.floor(lo)) + dlo + 1):
                bb = ((b + 180) % 360) - 180
                for it in s.g.get((a, bb), []):
                    x, y = s.f(it); d = km(la, lo, x, y)
                    if d <= rkm: out.append((d, it))
        out.sort(key=lambda t: t[0]); return out[:n]

# ---------- astronomy ----------
def sun_alt(t, la, lo):  # t: unix seconds
    rad = math.pi / 180; Jd = t / 86400 + 2440587.5 - 2451545; M = rad * (357.5291 + 0.98560028 * Jd)
    L = M + rad * (1.9148 * math.sin(M) + 0.02 * math.sin(2 * M) + 0.0003 * math.sin(3 * M)) + rad * 102.9372 + math.pi
    dec = math.asin(math.sin(L) * math.sin(rad * 23.4397)); ra = math.atan2(math.sin(L) * math.cos(rad * 23.4397), math.cos(L))
    H_ = rad * (280.16 + 360.9856235 * Jd) - rad * -lo - ra
    return math.asin(math.sin(rad * la) * math.sin(dec) + math.cos(rad * la) * math.cos(dec) * math.cos(H_)) / rad
def obj_alt(t, la, lo, ra_deg, dec_deg):
    rad = math.pi / 180; Jd = t / 86400 + 2440587.5 - 2451545
    H_ = rad * (280.16 + 360.9856235 * Jd) + rad * lo - rad * ra_deg
    return math.asin(math.sin(rad * la) * math.sin(rad * dec_deg) + math.cos(rad * la) * math.cos(rad * dec_deg) * math.cos(H_)) / rad
YEAR = dt.date.today().year + (1 if dt.date.today().month >= 11 else 0)
def sun_times(la, lo, tz, month):
    """(sunrise, sunset, daylight hours) on the 21st of the month in local time; None where the sun does not rise/set."""
    try:
        from zoneinfo import ZoneInfo
        z = ZoneInfo(tz) if tz else None
    except Exception: z = None
    d0 = dt.datetime(YEAR, month, 21, tzinfo=dt.timezone.utc) - dt.timedelta(hours=lo / 15)  # local midnight (solar)
    t0 = d0.timestamp(); prev = sun_alt(t0, la, lo); rise = sset = None; up = 0
    for i in range(1, 24 * 30 + 1):
        t = t0 + i * 120; a = sun_alt(t, la, lo)
        if a > -0.83: up += 2
        if prev <= -0.83 < a and rise is None: rise = t
        if prev > -0.83 >= a: sset = t
        prev = a
    f = (lambda t: dt.datetime.fromtimestamp(t, z).strftime('%H:%M')) if z else None
    return (f(rise) if f and rise else None, f(sset) if f and sset else None, up / 60.0)
_mw = {}
def milky_way_months(la):
    k = int(round(la))
    if k in _mw: return _mw[k]
    out = []
    for m in range(1, 13):
        t0 = dt.datetime(YEAR, m, 15, tzinfo=dt.timezone.utc).timestamp(); ok = 0
        for i in range(0, 72):
            t = t0 + i * 1200
            if sun_alt(t, k, 0) < -18 and obj_alt(t, k, 0, 266.4, -28.94) > 10: ok += 20
        if ok >= 60: out.append(m)
    _mw[k] = out; return out
def new_moons(n=3, start=None):
    start = start or dt.date.today(); k = math.floor((start.year + (start.timetuple().tm_yday / 365.25) - 2000) * 12.3685) - 1; out = []
    while len(out) < n:
        T = k / 1236.85; JDE = 2451550.09766 + 29.530588861 * k + 0.00015437 * T * T
        rad = math.pi / 180; M = rad * (2.5534 + 29.10535670 * k); Mp = rad * (201.5643 + 385.81693528 * k); F = rad * (160.7108 + 390.67050284 * k); Ec = 1 - 0.002516 * T
        JDE += -0.40720 * math.sin(Mp) + 0.17241 * Ec * math.sin(M) + 0.01608 * math.sin(2 * Mp) + 0.01039 * math.sin(2 * F) + 0.00739 * Ec * math.sin(Mp - M) - 0.00514 * Ec * math.sin(Mp + M)
        d = dt.date(2000, 1, 1) + dt.timedelta(days=int(JDE - 2451544.5))
        if d >= start: out.append(d)
        k += 1
    return out

# ---------- data ----------
class Data:
    def __init__(s):
        s.air = J('water/kg/airports.json', {'a': []})['a']; s.airG = Grid(s.air, lambda a: (a[2], a[3]))
        s.tz = J('water/kg/tz.json', {})
        towns = J('water/kg/towns.json', {}) or {}
        s.towns = [(k, v['name'], v['cc'], v['la'], v['lo']) for k, v in towns.items() if v.get('la') is not None]
        s.townG = Grid(s.towns, lambda t: (t[3], t[4]))
        ds = J('water/darksky.json', {'p': []}); s.dark = ds.get('p', []); s.darkG = Grid(s.dark, lambda p: (p[2], p[3]))
        s.haz = J('water/kg/hazards.json', {'r': []})['r']
        s.events = (J('water/events.json', {'e': []}) or {}).get('e', []); s.evG = Grid(s.events, lambda e: (e['la'], e['lo']))
        hi = J('home-index.json', {'p': []}); s.places = [p for p in hi['p'] if p.get('la') is not None]; s.plG = Grid(s.places, lambda p: (p['la'], p['lo']))
        s.transit = J('water/kg/transit.json', {}) or {}
        s.food = J('_tools/dossier_food.json', {'dish': {}, 'drink': {}})
        s.price = J('water/kg/price-level.json', {}) or {}
        s.wiki = J('water/kg/wiki.json', {}) or {}
        s.full = {x['id']: x.get('w') or '' for x in (J('picks.json', []) or [])}
        s.venues = []; s.vid = {}
        for f in glob.glob(P('water/osm/*.json')):
            d = J(os.path.relpath(f, R), {}) or {}
            for grp in ('fish', 'food', 'bars'):
                for v in d.get(grp, []):
                    la = v.get('lat') or (v.get('center') or {}).get('lat'); lo = v.get('lon') or (v.get('center') or {}).get('lon')
                    t = v.get('tags') or {}
                    if la is None or not t.get('name'): continue
                    key = v['type'][0] + str(v['id'])
                    if key in s.vid: continue
                    r = {'k': key, 'la': la, 'lo': lo, 't': t, 'g': grp}; s.venues.append(r); s.vid[key] = r
        s.venG = Grid(s.venues, lambda v: (v['la'], v['lo']))
        cu = __import__('curjson').load(os.path.join(R, 'water', 'cur', 'curated.json'), {'p': []}) or {'p': []}
        s.cur = {r[0]: r for r in cu.get('p', [])}
        s.vpage = {}
        for f in glob.glob(P('curated/fish-food/*.html')) + glob.glob(P('curated/water-bar/*.html')):
            for m in re.finditer(r'id="o-([nwr]\d+)"', open(f, encoding='utf8').read()): s.vpage.setdefault(m.group(1), '/curated/' + os.path.relpath(f, P('curated'))[:-5].replace(os.sep, '/') + '#o-' + m.group(1))
    def nx(s, la, lo, rkm=15):
        """Wikidata nature points (lakes, islands, beaches, waterfalls, reserves …) within rkm, loaded per 5° tile."""
        if not hasattr(s, '_nx'): s._nx = {}
        keys = {(int(math.floor(a / 5) * 5), int(math.floor(b / 5) * 5)) for a in (la - 0.2, la + 0.2) for b in (lo - 0.3, lo + 0.3)}
        out = []
        for ta, tb in keys:
            if (ta, tb) not in s._nx: s._nx[(ta, tb)] = Grid([x for x in (J('water/nx/%d/%d_%d.json' % (ta, ta, tb), []) or []) if x[1] in NXT and x[4]], lambda x: (x[2], x[3]))
            out.extend(s._nx[(ta, tb)].near(la, lo, rkm, 400))
        out.sort(key=lambda t: t[0]); return out
    def bw(s, la, lo):
        if not hasattr(s, '_bw'): s._bw = {}
        ta = int(math.floor(la / 2) * 2); tb = int(math.floor(lo / 2) * 2); res = []
        for a in (ta - 2, ta, ta + 2):
            for b in (tb - 2, tb, tb + 2):
                if (a, b) not in s._bw: s._bw[(a, b)] = J('water/w_%d_%d.json' % (a, b), {}) or {}
                d = s._bw[(a, b)]
                for r in d.get('p', []): res.append((r, d.get('y', [])))
        return res
    def tzof(s, la, lo):
        k = '%.1f,%.1f' % (la, lo)
        if k in s.tz: return s.tz[k]
        a = s.airG.near(la, lo, 400, 1)
        return a[0][1][7] if a and len(a[0][1]) > 7 else None
    def cc(s, la, lo, hint=None):
        if hint: return hint
        t = s.townG.near(la, lo, 40, 1)
        if t: return t[0][1][2]
        a = s.airG.near(la, lo, 300, 1)
        return a[0][1][4] if a else None
D = None

GROUPS = [
    ('beach', r'beach|lagoon|drive-on|cove|island$'),
    ('aquarium', r'aquarium|seal centre|marine mammal|underwater art|submarine'),
    ('waterfall', r'waterfall|salmon leap|fjord|canyon'),
    ('paddle', r'kayak|canoe|paddle|rafting|tubing|sup\b|conservation paddle'),
    ('dive', r'diving|dive|snorkel|wreck|underwater heritage|cave swim'),
    ('park', r'water park|surf park|pool|fountain'),
    ('thermal', r'thermal|hot spring|sauna|geyser|spa'),
    ('wild', r'whale|dolphin|seal|bird|turtle|penguin|polar|flamingo|shark|wildlife|glow|biolum'),
    ('boat', r'cruise|ferry|boat|glass-bottom|jet ski|culinary'),
    ('wind', r'surf|kite|wind|sail'),
    ('swim', r'swim|lake|river|ice'),
]
def group(a):
    a = (a or '').lower()
    for g, rx in GROUPS:
        if re.search(rx, a): return g
    return 'swim'

WHY = {
 'beach': ['A beach rewards the slow day: arrive before the heat, find the stretch where the sand shelves gently, and let the hours run by tide and shade rather than by a timetable.',
           'What makes a beach memorable is rarely the photo you saw – it is the colour of the water at nine in the morning, the walk to the far end where the crowd thins out, and the café that stays open long enough for the sunset.',
           'Beaches change by the hour. Low tide opens rock pools and sandbars, the afternoon wind sorts the kitesurfers from the swimmers, and the last light turns the water from turquoise to silver.'],
 'aquarium': ['A good aquarium is a journey through habitats you would need years of diving to see: kelp forest, coral wall, open ocean, the dark of the deep sea. Go slowly, sit in front of the big tank for ten minutes, and watch how the fish arrange themselves.',
              'The best moments in an aquarium are the unplanned ones – a ray gliding over your head in the tunnel, a keeper answering questions at feeding time, an octopus deciding to come out after all.',
              'Aquariums are at their best early on a weekday, when school groups have not arrived and the big windows are free. Ask at the entrance for the feeding and talk times and plan the visit around them.'],
 'waterfall': ['Waterfalls are moody: in the melt or after rain they thunder and soak you from fifty metres away, in a dry spell they turn into lacy curtains you can walk up to. Both are worth it – just check the season before a long drive.',
               'The approach is half the experience – the rising roar, the cool air that reaches you before you see the water, and then the first view of the drop. Morning light often throws a rainbow into the spray.',
               'A waterfall looks different from every angle. Walk the full trail if there is one: the view from the top, the side and the pool below tell three different stories about the same water.'],
 'paddle': ['From a kayak or raft you see a landscape the way the water sees it – low, quiet and close. Cliffs feel taller, caves become reachable, and wildlife lets you come nearer than on foot.',
            'Paddling sets its own pace. Go out early when the water is glassy and the wind has not started, stop on a little beach nobody else can reach, and come back with the breeze behind you.',
            'A guided trip is the easy way in: the guide reads the water, knows the hidden corners and handles the gear, so you can concentrate on the scenery and the rhythm of the paddle.'],
 'dive': ['Under the surface the place becomes another world – fish schools that part around you, corals in colours that vanish in photos, and the silence that every diver comes back for.',
          'Visibility, current and temperature decide the day. Ask the local dive shop what has been seen this week; they know which site is clear and which is worth the boat ride.',
          'Even a snorkel from the shore can be extraordinary here. Float, breathe slowly and look closely – the small things, a shrimp in an anemone or a ray in the sand, are often the most memorable.'],
 'park': ['Water parks are about rhythm: hit the biggest slides at opening time, eat early, and keep the calm pools and lazy rivers for the hot middle of the day when the queues grow.',
          'This is a day built for groups – families, friends, school classes – where everyone finds their own level, from toddler pools to slides that start with a trap door.',
          'Indoor halls make these places weather-proof, which also makes them busiest on rainy days and in school holidays. A sunny weekday is the secret.'],
 'thermal': ['Warm water outside on a cold day is one of life’s great pleasures – steam rising, cold air on your face, the body slowly unwinding. Evenings and winter are the best time to come.',
             'Thermal water has drawn people for centuries, often since Roman times. Soak, rest, repeat: several short sessions with breaks do more for you than one long one.',
             'Most thermal baths have quiet zones, saunas and outdoor pools with views. Plan half a day, not an hour – the slowing down is the point.'],
 'wild': ['Wildlife does not keep timetables, which is exactly what makes the moment when it appears so strong – a blow on the horizon, a fin breaking the surface, a colony of birds wheeling over the cliffs.',
          'Season matters more than anything else here. Come in the right months and sightings are close to certain; come outside them and you may only see water. The month strip shows when.',
          'Good operators keep their distance, switch off engines and follow a code of conduct – and they usually have the best sightings, because the animals stay relaxed.'],
 'boat': ['From the water a place shows its best side – the harbour front, the cliffs, the bays that roads never reach. Sit on the open deck, on the side facing the shore.',
          'A boat trip turns a view into a journey: the town shrinking behind you, the light changing on the water, and the arrival somewhere you could not have reached on foot.',
          'Ferries and harbour boats are the local’s way to travel and often the cheapest sightseeing there is. Take the slow boat if there is a choice.'],
 'wind': ['Wind and waves set the agenda here. Watch the forecast, talk to the local school or shop, and be ready to go when the conditions line up – that is when the place shows what it is famous for.',
          'Even if you do not ride, watching is a show: kites in the air, sails flicking across the bay, surfers lining up for the set. The beach café is the grandstand.',
          'Lessons are the quickest and safest way in; schools choose the right spot and time for your level, and the gear is included.'],
 'swim': ['Swimming in open water is freedom: no lanes, no walls, just the colour of the water beneath you and the shore to look back at. Mornings bring the calmest water and the clearest light.',
          'Lake and river water changes through the season – cold and clear in early summer, warm and softer by August. Ask locals where they swim; there is usually a favourite jetty or rock.',
          'The best swims are the simple ones: towel, a bottle of water, and a place where the bottom is visible as you wade in.'],
}
TIPS = {
 'beach': ('Enjoy the beach well', ['Swim where lifeguards are on duty and stay between the flags; flags and signs show the conditions of the day.', 'Low tide and high tide can turn a beach into two different places – check the tide times before you go, especially for walks and rock pools.', 'Shade is scarce at midday: bring a hat, water and sun cream, or plan the swim for the morning and late afternoon.', 'Take your rubbish home and keep off the dunes – they protect the beach from the next storm.'], [('/rip-currents', 'Rip currents'), ('/jellyfish-and-stings', 'Jellyfish')]),
 'aquarium': ('Make the most of the visit', ['Book online where possible – timed tickets skip the queue at weekends and in holidays.', 'Ask for feeding times and keeper talks at the entrance and plan your route around them.', 'Weekday mornings and the last two hours before closing are the quietest.', 'Flash photography stresses many animals and is usually not allowed; turn it off before you start.'], [('/best-public-aquariums', 'Best aquariums')]),
 'waterfall': ('Visit the falls well', ['Water levels decide everything: snowmelt and the rainy season bring the big flow, the dry season can leave a trickle. Check recent reports before a long trip.', 'Rocks near waterfalls are wet and covered in algae – wear shoes with grip and stay behind railings and out of fenced areas.', 'Swim only where it is clearly allowed and calm. Plunge pools have strong currents and cold water, and levels can rise suddenly after rain upstream.', 'Bring a waterproof jacket and a cover for your camera or phone; the spray reaches further than you think.'], [('/cold-water-swimming', 'Cold water'), ('/reading-the-forecast', 'Reading the forecast')]),
 'paddle': ('Paddle it well', ['Paddle into the wind first, so the way back is easier when you are tired.', 'Wear a buoyancy aid, tell someone your route and keep a phone in a dry bag.', 'Morning water is usually calmer; afternoon wind and boat traffic build up.', 'Respect closed zones and nesting areas – keep your distance from birds and seals.'], [('/kayak', 'Kayak and SUP'), ('/reading-the-forecast', 'Reading the forecast')]),
 'dive': ('Dive and snorkel it well', ['Dive with a local centre the first time – they know currents, entry points and what has been seen this week.', 'Use reef-safe sun protection or a rash vest; never touch or stand on coral.', 'Leave 24 hours between your last dive and a flight.', 'Snorkellers: wear fins, stay close to the shore or the boat, and use a bright buoy where boats pass.'], [('/diving', 'Diving'), ('/jellyfish-and-stings', 'Jellyfish')]),
 'park': ('Plan the day', ['Arrive at opening time and ride the big slides first, before the queues build.', 'Check height limits for children before you promise them a slide.', 'Bring a waterproof pouch for the locker key, phone and card.', 'Weekdays outside school holidays are noticeably quieter.'], [('/water-parks', 'Water parks')]),
 'thermal': ('Soak it well', ['Drink water between sessions – warm water and saunas dehydrate more than you notice.', 'Short soaks with breaks are kinder to your circulation than one long one; listen to your body.', 'Check whether swimwear or nudity is the rule in the sauna areas before you go in.', 'Evenings and weekdays are the calmest; many baths have late opening nights.'], [('/thermal-baths', 'Thermal baths')]),
 'wild': ('Watch wildlife well', ['Go in the season – the month strip shows when sightings are most likely.', 'Choose operators that keep their distance and follow a code of conduct; they usually find the animals more reliably.', 'Bring binoculars, a windproof layer and seasickness tablets for boat trips.', 'Morning trips often have calmer seas and softer light.'], [('/wildlife-calendar', 'Wildlife calendar')]),
 'boat': ('Ride it well', ['Sit on the open deck on the shore side for the best view.', 'Arrive a little early in summer – boats and ferries fill up.', 'Bring a layer: it is windier and cooler on the water than on land.', 'Check the last return boat before you settle in for lunch on the other side.'], [('/ferry', 'Ferries')]),
 'wind': ('Ride it well', ['Check the forecast for wind direction as well as strength – onshore and offshore wind change everything.', 'Take lessons with a licensed school if you are new; they choose the right spot for the day.', 'Respect the local rules on right of way and stay out of swimming zones.', 'Never go out alone, and tell someone when you plan to be back.'], [('/reading-the-forecast', 'Wind and waves'), ('/wetsuit-guide', 'Wetsuits')]),
 'swim': ('Swim it well', ['Enter slowly in cold water and swim parallel to the shore until you know how it feels.', 'Look for posted water-quality results and algae warnings.', 'A bright swim buoy makes you visible to boats and paddlers.', 'Never swim alone in remote places, and stay out after storms when rivers run high.'], [('/cold-water-swimming', 'Cold water'), ('/lake-swimming-safety', 'Lake safety')]),
}
BOOK = {
 'beach': 'Beaches need no ticket, but loungers, parking and beach clubs often do – in high season the good spots go before ten.',
 'aquarium': 'Timed online tickets are usually cheaper or at least faster than the ticket desk; family and combination tickets are worth comparing.',
 'waterfall': 'Most waterfalls are free; national parks may charge entry or parking, and guided canyon or boat trips need booking.',
 'paddle': 'Rentals and guided tours fill up on summer weekends; book a day or two ahead, and ask whether the price includes wetsuit and transport.',
 'dive': 'Book dives a day ahead and bring your certification card and logbook; boats leave early.',
 'park': 'Online day tickets are often cheaper than at the gate, and evening tickets cost less still.',
 'thermal': 'Day tickets are usually sold at the door; spa treatments and evening events need booking.',
 'wild': 'Tours run on fixed departures and sell out in peak season – book early, and ask about the policy if no animals are seen.',
 'boat': 'Scheduled boats sell tickets at the pier; for popular cruises and sunset trips book ahead in summer.',
 'wind': 'Lessons and rental are booked through the local schools; in peak season reserve a few days ahead.',
 'swim': 'Free to swim in most places; lidos and bathing establishments charge a small entry.',
}
def hz_for(la, lo):
    out = []
    for h in D.haz:
        if any(b[0] <= la <= b[2] and b[1] <= lo <= b[3] for b in h[2]): out.append(h)
    return out
def ohours(oh):
    """Readable opening hours for common OSM patterns; returns (text, latest closing hour or None)."""
    if not oh: return None, None
    if oh.strip() == '24/7': return 'open around the clock', 24
    DN = {'Mo': 'Monday', 'Tu': 'Tuesday', 'We': 'Wednesday', 'Th': 'Thursday', 'Fr': 'Friday', 'Sa': 'Saturday', 'Su': 'Sunday', 'PH': 'public holidays'}
    parts, last = [], None
    for seg in oh.split(';'):
        seg = seg.strip()
        m = re.match(r'^((?:(?:Mo|Tu|We|Th|Fr|Sa|Su|PH)(?:-(?:Mo|Tu|We|Th|Fr|Sa|Su))?,?)+)\s+(.+)$', seg)
        if not m:
            if re.match(r'^\d\d:\d\d', seg): days, times = 'every day', seg
            else: continue
        else:
            days = ', '.join((DN[d.split('-')[0]] + (' to ' + DN[d.split('-')[1]] if '-' in d else '')) for d in m.group(1).strip(',').split(',') if d.split('-')[0] in DN); times = m.group(2)
        if times.strip() == 'off': parts.append('closed ' + days); continue
        tt = re.findall(r'(\d\d):(\d\d)-(\d\d):(\d\d)', times)
        if not tt: continue
        for a in tt:
            c = int(a[2]) + (24 if int(a[2]) < int(a[0]) else 0); last = max(last or 0, c)
        parts.append('%s %s' % (days, ', '.join('%s:%s–%s:%s' % a for a in tt)))
    return ('; '.join(parts) if parts else None), last

def near_places(la, lo, rkm, skip_name, n):
    out = []
    for d, p in D.plG.near(la, lo, rkm, 40):
        if p['n'].lower() == (skip_name or '').lower() or d < 0.05: continue
        out.append((d, p))
        if len(out) >= n: break
    return out

def plural(n, k):
    k = k.lower()
    if k.endswith('ing') or k in ('seabirds', 'marine wildlife', 'shore wildlife', 'flamingos', 'geysers', 'fountains', 'bioluminescence'):
        return ('%d %s spots' % (n, k)) if n > 1 else 'one %s spot' % k
    if n == 1: return 'one ' + k
    if k.endswith('y') and not k.endswith('ay'): return '%d %sies' % (n, k[:-1])
    if k.endswith(('ch', 'sh', 's', 'x')): return '%d %ses' % (n, k)
    return '%d %ss' % (n, k)
def story_setting(name, la, lo, kind, seed):
    s = []
    t = D.townG.near(la, lo, 60, 1)
    a = D.airG.near(la, lo, 250, 3)
    if t:
        d, tw = t[0]
        if d < 1.5 and (tw[1].lower() in name.lower() or name.lower() in tw[1].lower()): pass
        elif d < 1.5: s.append('%s is right in %s.' % (name, tw[1]))
        else: s.append(pick(seed, ['{n} lies {d} {dir} of {t}.', 'From {t} it is {d} {dir} to {n}.', '{n} is {d} {dir} of {t} – close enough for a half-day trip.']).format(n=name, d=fk(d), dir=bearing(tw[3], tw[4], la, lo), t=tw[1]))
    elif a:
        d, ap = a[0]; s.append('%s lies %s %s of %s, the nearest town with an airport.' % (name, fk(d), bearing(ap[2], ap[3], la, lo), ap[5] or ap[0]))
    around = near_places(la, lo, 50, name, 30)
    if around:
        kinds = {}
        for d, p in around: kinds[p['a']] = kinds.get(p['a'], 0) + 1
        top = sorted(kinds.items(), key=lambda x: -x[1])[:3]
        ks = ', '.join(plural(n, k) for k, n in top)
        if len(around) == 1:
            p1 = around[0][1]; s.append('One more of our curated places lies within 50 km: %s (%s, %s away).' % (E(p1['n']), E(p1['a'].lower()), fk(around[0][0])))
        else: s.append(pick(seed, ['Within 50 km there are %d more places in our catalogue – %s among them – so it is easy to build several days around it.' % (len(around), ks),
                             'It does not stand alone: %d more of our curated places lie within 50 km, including %s.' % (len(around), ks),
                             'Plan more than one stop – the surroundings hold %d further places we cover within 50 km, among them %s.' % (len(around), ks)], 1))
    return ' '.join(s)

def when_block(name, la, lo, months, kind, seed):
    ps = []
    if months:
        ml = mlist(months)
        if ml == 'all year': ps.append(pick(seed, ['It works all year; the season only changes the mood, the crowds and the price.', 'There is no closed season here – pick your month by weather and crowds.']))
        else: ps.append(pick(seed, ['The best months are %s.', 'Come in %s – that is when it is at its best.', 'Our season for it: %s.']) % ml)
    tz = D.tzof(la, lo); su, sw = sun_times(la, lo, tz, 6), sun_times(la, lo, tz, 12)
    south = la < 0
    summer, winter = (sw, su) if south else (su, sw)
    sm, wm = (('December', 'June') if south else ('June', 'December'))
    if summer[1] and winter[1]:
        ps.append('Sunset is around %s in late %s and around %s in late %s (local time), with %s and %s hours of daylight.' % (summer[1], sm, winter[1], wm, round(summer[2], 1) if summer[2] % 1 else int(summer[2]), round(winter[2], 1) if winter[2] % 1 else int(winter[2])))
    elif summer[2] >= 23.9: ps.append('In late %s the sun does not set at all here – the midnight sun makes evening trips possible at any hour.' % sm)
    elif winter[2] <= 0.1: ps.append('In late %s the sun does not rise – polar night, with the best chances for northern lights.' % wm)
    evs = [(d, e) for d, e in D.evG.near(la, lo, 200, 6) if e.get('from')]
    if evs:
        d, e = evs[0]
        a = dt.date.fromisoformat(e['from'])
        ps.append('Worth timing: <a href="/events#ev-%s">%s</a> takes place %s away on %s.' % (E(e['id']), E(e['n']), fk(d), a.strftime('%-d %B %Y')))
    hz = [h for h in hz_for(la, lo) if h[0] in ('storm', 'algae') and len(h[3]) < 12]
    for h in hz[:2]:
        ps.append('Season to watch: %s, %s%s.' % (E(h[1]), mlist(h[3]), (' (peak ' + mlist(h[4]) + ')') if h[4] else ''))
    return ' '.join(ps)

def getting_block(name, la, lo, address, seed, parking=None):
    lines = []
    ap = D.airG.near(la, lo, 400, 6)
    big = [x for x in ap if x[1][6]]
    if ap:
        d, a = ap[0]
        txt = 'Nearest airport: <b>%s</b> (%s), %s away in a straight line' % (E(a[0]), E(a[1]), fk(d))
        if big and big[0][1] is not a and big[0][0] < d * 2.5 + 60: txt += '; the larger hub is %s (%s), %s' % (E(big[0][1][0]), E(big[0][1][1]), fk(big[0][0]))
        lines.append(txt + '.')
    else: lines.append('There is no airport with scheduled flights within 400 km – this is a place for the overland journey.')
    tr = D.transit.get('%.3f,%.3f' % (la, lo))
    if tr:
        nm, kd, m = tr[0], tr[1], tr[2]
        lines.append('Closest public transport: %s <b>%s</b>, about %s on foot (%s).' % ({'train': 'the station', 'tram': 'the tram stop', 'ferry': 'the ferry pier', 'bus': 'the bus stop', 'subway': 'the metro station'}.get(kd, 'the stop'), E(nm), fk(m / 1000.0), 'roughly %d min' % max(1, round(m / 80))))
    t = D.townG.near(la, lo, 40, 1)
    if t and (t[0][1][1].lower() in name.lower() or name.lower() in t[0][1][1].lower()): t = None
    if t and t[0][0] > 1.5: lines.append('Base yourself in <a href="/%s">%s</a>, %s away, where our town guide covers beaches, food and the weather.' % (E(t[0][1][0]), E(t[0][1][1]), fk(t[0][0])))
    elif t: lines.append('Our <a href="/%s">%s town guide</a> covers where to stay, eat and swim nearby.' % (E(t[0][1][0]), E(t[0][1][1])))
    if parking: lines.append('Parking is mapped %s from the entrance.' % E(parking))
    if address: lines.append('Address or starting point: %s.' % E(address))
    q = '%.5f,%.5f' % (la, lo)
    btn = ''.join('<a class="dsrGo" href="https://www.google.com/maps/dir/?api=1&amp;destination=%s&amp;travelmode=%s" target="_blank" rel="noopener">%s%s</a>' % (q, m, ic(i), l) for m, i, l in (('transit', 'ferry', 'Public transport'), ('driving', 'car', 'By car'), ('walking', 'walk', 'On foot')))
    return ' '.join(lines), '<p class="dsrGos">%s</p>' % btn

def eat_block(la, lo, seed, cc):
    v = [(d, x) for d, x in D.venG.near(la, lo, 12, 6)]
    dish = (D.food['dish'].get(cc or '') or [])
    out = []
    if v:
        li = []
        for d, x in v[:4]:
            t = x['t']; cu = (t.get('cuisine') or '').replace('_', ' ').replace(';', ', ')
            what = {'fish': 'fish and seafood', 'bars': 'drinks by the water', 'food': 'food by the water'}[x['g']]
            href = D.vpage.get(x['k'])
            nm = ('<a href="%s">%s</a>' % (E(href), E(t['name']))) if href else E(t['name'])
            li.append('<li>%s<small>%s · %s%s</small></li>' % (nm, fk(d), E(cu) if cu else what, ' · terrace' if t.get('outdoor_seating') == 'yes' else ''))
        out.append('<ul class="dsrL">%s</ul>' % ''.join(li))
    if dish: out.append('<p>%s</p>' % pick(seed, ['A national classic by the water: %s. Ask whether today’s menu has it.', 'Look out for %s – one of the country’s classics by the water.', 'If you see %s on a board, order it; it is one of the dishes this country eats by the sea.']) % E(pick(seed, dish, 2)))
    if not v and not dish: return ''
    if not v: out.insert(0, '<p>OpenStreetMap lists no waterfront restaurant or bar within 12 km of this point yet. That is a gap in the mapped data, not proof that there is nowhere to eat – the sections on this page and the live map show what is known.</p>')
    return ''.join(out)

def sky_block(la, lo, seed):
    s = []
    dk = D.darkG.near(la, lo, 300, 1)
    if dk:
        d, p = dk[0]
        s.append('The nearest certified dark-sky place is <b>%s</b> (%s), %s away.' % (E(p[1]), E(p[5]), fk(d)))
    try:
        import skyglow; _lv, _tn = skyglow.level(la, lo)   # 24.9.78: city light – no Milky Way promised where towns wash it out
    except Exception: _lv, _tn = 'dark', None
    mw = milky_way_months(la)
    if mw and _lv == 'bright': s.append('The Milky Way does not show here: the lights of %s wash out the night sky – for the galaxy, drive to the nearest dark-sky place (%s at this latitude).' % (E(_tn or 'the towns around'), mlist(mw)))
    elif mw and _lv == 'some': s.append('The core of the Milky Way rises high enough in %s, but the glow of %s dims it – look from a dark shore away from the lights.' % (mlist(mw), E(_tn or 'nearby towns')))
    elif mw: s.append('The bright core of the Milky Way rises high enough after dark in %s, and the sky here is dark enough to see it.' % mlist(mw))
    if abs(la) >= 60: s.append('This far %s, %s lights are possible on clear, dark nights from September to March.' % ('north' if la > 0 else 'south', 'northern' if la > 0 else 'southern'))
    elif abs(la) >= 54: s.append('On nights with strong solar activity the %s lights can reach this latitude – look low over the %s horizon.' % ('northern' if la > 0 else 'southern', 'northern' if la > 0 else 'southern'))
    nm = new_moons(3)
    s.append('Darkest nights (new moon): %s.' % ', '.join(d.strftime('%-d %b %Y') for d in nm))
    return ' '.join(s) + '</p><p class="dsrS"><a href="/night-sky">Dark-sky places and the new moons of the year</a>'

def toks_in(a, b):
    fa = set(w for w in re.sub(r'[^a-z0-9]+', ' ', a.lower()).split() if len(w) > 3)
    return bool(fa & set(re.sub(r'[^a-z0-9]+', ' ', b.lower()).split()))
NXT = {'Q23397': ('lake', 'lakes'), 'Q23442': ('island', 'islands'), 'Q131681': ('reservoir', 'reservoirs'), 'Q40080': ('beach', 'beaches'), 'Q34038': ('waterfall', 'waterfalls'),
       'Q179049': ('nature reserve', 'nature reserves'), 'Q187223': ('lagoon', 'lagoons'), 'Q39715': ('lighthouse', 'lighthouses'), 'Q170321': ('wetland', 'wetlands'), 'Q46169': ('national park', 'national parks'), 'Q177380': ('hot spring', 'hot springs')}
CLS = {'E': 'excellent', 'G': 'good', 'S': 'sufficient', 'P': 'poor'}
def nature_block(name, la, lo, seed):
    out = []
    pts, seenn = [], set()
    for d, x in D.nx(la, lo, 15):
        if x[4].lower() in name.lower() or (d < 0.3 and toks_in(x[4], name)) or x[4].lower() in seenn: continue
        seenn.add(x[4].lower()); pts.append((d, x))
    if pts:
        cnt = {}
        for d, x in pts: cnt[x[1]] = cnt.get(x[1], 0) + 1
        parts = ['%d %s' % (n, NXT[q][1]) if n > 1 else 'one %s' % NXT[q][0] for q, n in sorted(cnt.items(), key=lambda t: -t[1])[:4]]
        close = ', '.join('%s (%s, %s)' % (E(x[4]), NXT[x[1]][0], fk(d)) for d, x in pts[:3])
        out.append(pick(seed, ['Within 15 km the map holds %s. Closest: %s.', 'The landscape around it is full of water: %s within 15 km – the nearest are %s.', 'Look around and you find %s within 15 km, starting with %s.']) % (', '.join(parts[:-1]) + (' and ' + parts[-1] if len(parts) > 1 else parts[0]), close))
    best = None
    for r, ys in D.bw(la, lo):
        d = km(la, lo, r[0], r[1])
        if d <= 10 and (best is None or d < best[0]): best = (d, r, ys)
    if best:
        d, r, ys = best; cl = [CLS.get(c) for c in (r[5] or '')]
        nm = r[2].title() if r[2].isupper() else r[2]
        if cl and cl[0]:
            same = all(c == cl[0] for c in cl if c)
            yrs = [str(y) for y, c in zip(ys, cl) if c]
            out.append('The nearest officially monitored bathing water, %s (%s away, %s), was rated <b>%s</b> %s.' % (E(nm), fk(d), {'c': 'coastal', 'l': 'lake', 'r': 'river'}.get(r[4], 'water'), cl[0], ('in every season from %s to %s' % (yrs[-1], yrs[0])) if same and len(yrs) > 1 else 'in %s' % (ys[0] if ys else 'the latest season')))
    return '<p>%s</p>' % ' '.join(out) if out else ''
def safety_block(la, lo, kind, notes):
    hz = hz_for(la, lo); s = []
    for h in hz[:3]:
        s.append('<li><b>%s</b> – %s%s <a href="%s" target="_blank" rel="noopener nofollow">%s</a></li>' % (E(h[1]), E(h[5]), (' Season: %s.' % mlist(h[3])) if len(h[3]) < 12 else '', E(h[7]), E(h[6])))
    body = ('<ul class="dsrL dsrH">%s</ul>' % ''.join(s)) if s else '<p>Our seasonal hazard register has no entry for this spot. That is not a live all-clear – check current warnings with the national weather service, and take the usual care with water, weather and sun.</p>'
    if notes: body = '<p>%s</p>' % notes + body
    return body + '<p class="dsrS"><a href="/danger-zones">All danger zones and seasons</a></p>'

_CLIM = None
def clim_near(la, lo, maxkm=40):
    """Recycle the spot guide's NASA POWER climatology (wind, air, cloud) for any place near a sail/kite/wind/surf spot."""
    global _CLIM
    if _CLIM is None:
        _CLIM = []
        try:
            import json as _j, os as _o
            e = _j.load(open(_o.path.join(R, 'water/xs/guide-enrich.json'))).get('s', {})
            names = {}
            for k in ('sail', 'kite', 'wind', 'surf'):
                try:
                    for r in _j.load(open(_o.path.join(R, 'water/xs/guide-%s.json' % k))).get('p', []): names['%s:%.3f,%.3f' % (k, r[2], r[3])] = r[0]
                except Exception: pass
            for k, v in e.items():
                c = (v or {}).get('clim') or {}
                if not c.get('wind_kn'): continue
                a, b = k.split(':', 1)[1].split(',')
                _CLIM.append((float(a), float(b), c, names.get(k, '')))
        except Exception: _CLIM = []
    best = None
    for a, b, c, n in _CLIM:
        d = km(la, lo, a, b)
        if d <= maxkm and (best is None or d < best[0]): best = (d, c, n)
    return best
def year_block(name, la, lo, months):
    tz = D.tzof(la, lo); mw = set(milky_way_months(la))
    try:
        import skyglow
        if skyglow.level(la, lo)[0] == 'bright': mw = set()   # 24.9.78: city sky – no Milky Way column
    except Exception: pass
    hz = [h for h in hz_for(la, lo) if len(h[3]) < 12]
    evm = {}
    for d, e in D.evG.near(la, lo, 200, 10):
        if e.get('from'): evm.setdefault(dt.date.fromisoformat(e['from']).month, []).append(e['n'])
        else:
            for _m in e.get('mo') or []: evm.setdefault(_m, []).append(e['n'])   # 24.9.78: yearly festivals whose exact date is not out yet
    rows = []
    for m in range(1, 13):
        r, st, dl = sun_times(la, lo, tz, m)
        rows.append((m, st, dl))
    if not any(x[1] for x in rows) and not months: return ''
    cols = []
    if months: cols.append(('Season', lambda m: ('y', '●') if m in months else ('', '')))
    cols.append(('Sunset', lambda m: ('', rows[m - 1][1] or ('—' if rows[m - 1][2] < 0.1 else '☀'))))
    cols.append(('Light', lambda m: ('', '%d h' % int(round(rows[m - 1][2])))))
    if mw: cols.append(('Milky Way', lambda m: ('mw', '✦') if m in mw else ('', '')))
    for h in hz[:2]: cols.append((E(h[1].split('–')[0].replace(' season', '').strip()[:18]), (lambda h: lambda m: ('hz pk', '!') if m in h[4] else ('hz', '!') if m in h[3] else ('', ''))(h)))
    if evm: cols.append(('Events', lambda m: ('ev', '★') if m in evm else ('', '')))
    cl = clim_near(la, lo)
    if cl:
        wk = cl[1]['wind_kn']; ac = cl[1].get('air_c') or []
        cols.append(('Wind', lambda m: ('wd' if (wk[m - 1] or 0) >= 12 else '', '%d kn' % round(wk[m - 1])) if wk[m - 1] is not None else ('', '')))
        if ac: cols.append(('Air', lambda m: ('', '%d°' % round(ac[m - 1])) if ac[m - 1] is not None else ('', '')))
    head = '<tr><td></td>%s</tr>' % ''.join('<th scope="col">%s</th>' % c[0] for c in cols)
    body = ''.join('<tr><th scope="row">%s</th>%s</tr>' % (MS[m - 1], ''.join('<td class="%s">%s</td>' % c[1](m) for c in cols)) for m in range(1, 13))
    out = [body]; th = head
    note = 'Sunset on the 21st of each month, local time%s.' % ('' if tz else ' (UTC)')
    if evm: note += ' Events within 200 km: ' + '; '.join('%s (%s)' % (', '.join(E(x) for x in v), MN[k - 1]) for k, v in sorted(evm.items())) + '.'
    if cl: note += ' Wind and air: long-term monthly averages (NASA POWER) at %s, %s away – bold means a kiteable average of 12 knots or more.' % (E(cl[2] or 'the nearest wind spot'), fk(cl[0]))
    return '<div class="dsrY"><table><thead>%s</thead><tbody>%s</tbody></table></div><p class="dsrS">%s</p>' % (th, ''.join(out), note)
PAIRS = {'swim': {'dive': 'snorkel the same water', 'boat': 'see the shore from the water', 'warm': 'warm up after a cold swim', 'sea': 'add wildlife to a beach day', 'nature': 'a walk to the water before the swim'},
         'dive': {'swim': 'a lazy beach afternoon after the dives', 'boat': 'a surface day between dives', 'sea': 'more marine life, from above', 'warm': 'rest the body after diving', 'nature': 'a land day without decompression worries'},
         'boat': {'swim': 'a swim stop on the way', 'dive': 'look under the water you sailed on', 'warm': 'warm up after the wind', 'sea': 'wildlife on the same water', 'nature': 'the same landscape from land'},
         'warm': {'swim': 'a cold dip before the warm one', 'boat': 'a day on the water, an evening in warm water', 'nature': 'a walk, then a soak', 'dive': 'a soak after diving days', 'sea': 'wildlife by day, warm water by night'},
         'sea': {'swim': 'a swim after the boat trip', 'boat': 'more time on the same water', 'dive': 'meet the animals under water too', 'warm': 'warm up after a cold boat ride', 'nature': 'the landscape the animals live in'},
         'nature': {'swim': 'a swim near the walk', 'boat': 'the same water from a boat', 'warm': 'a soak after the walk', 'dive': 'the coast from below', 'sea': 'animals in the same landscape'}}
def pcat(a):
    import region_build as RB
    return RB.cat(a)
def whole(t, n=260):  # 24.9.78: never a sentence cut in half – whole sentences up to about n characters
    t = re.sub(r'\s*…$', '', (t or '').strip()); ss = re.split(r'(?<=[.!?])\s+', t); out = ''
    for x in ss:
        if not re.search(r'[.!?]$', x): break
        if out and len(out) + len(x) > n: break
        out = (out + ' ' + x).strip()
    return out
def combine_block(name, la, lo, seed, a='', months=None):
    ns = near_places(la, lo, 80, name, 30)
    if not ns: return ''
    me = pcat(a) if a else None; months = set(months or [])
    comp, alt = [], []
    for d, p in ns:
        c = pcat(p['a'])
        if me and c == me:
            if len(alt) < 1: alt.append((d, p, 'Alternative – another ' + (p['a'].lower() + (' spot' if p['a'].lower().endswith('ing') else '')) + ' nearby'))
        elif len(comp) < 3 and not any(pcat(x[1]['a']) == c for x in comp):
            comp.append((d, p, 'Pairs well – ' + ((PAIRS.get(me) or {}).get(c) or 'a different side of the same trip')))
    pick_ = (comp + alt)[:4] or [(d, p, 'Nearby') for d, p in ns[:4]]
    li = []
    for d, p, why in pick_:
        pm = set(i + 1 for i in range(12) if (p.get('m') or 0) >> i & 1)
        both = months & pm
        if both and len(both) < 12: why += '; in season together ' + mlist(sorted(both))
        li.append('<li><span><a href="%s">%s</a><small> · %s · %s (straight line)</small><span class="dsrWhy">%s</span>%s</span></li>' % (E(p.get('u') or ('/spots?lat=%s&amp;lon=%s' % (p['la'], p['lo']))), E(p['n']), E(p['a']), fk(d), E(why), ('<span class="dsrW">%s</span>' % E(whole(D.full.get(p.get('id')) or p['w']))) if p.get('w') else ''))
    items = json.dumps([[name, '', la, lo]] + [[p['n'], p.get('u') or '', p['la'], p['lo']] for d, p, w in pick_], ensure_ascii=False, separators=(',', ':'))
    return '<ul class="dsrL">%s</ul><p><button type="button" class="dsrTrip" data-trip-items="%s">%sSave all %d to a list</button></p>' % (''.join(li), E(items), ic('heart'), len(pick_) + 1)


def _txt(x): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x or ''))).strip()
def _sec(page, sid, stop=3000):
    i = page.find('id="%s"' % sid)
    return page[i:i + stop] if i >= 0 else ''
def _join(xs):
    xs = [x for x in xs if x]
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1] if xs else ''
def baedeker(o):
    """A readable portrait in the manner of an old travel guide: arrival, the water, what to see, eating, the seasons,
    beyond the town. Every sentence carries a fact from the page, the catalogue or open data – nothing generic."""
    n, la, lo = o['n'], o['la'], o['lo']; pg = o.get('page') or ''; nt = o.get('notes') or {}
    out = []
    # 1 arrival and setting
    lede = _txt(re.search(r'<p class="lede">(.*?)</p>', pg, re.S).group(1)) if re.search(r'<p class="lede">(.*?)</p>', pg, re.S) else ''
    if not lede:
        m = re.search(r'id="main".{0,4000}?<p style="margin:18px 0 0[^>]*>(.*?)</p>', pg, re.S)
        lede = _txt(m.group(1)) if m else ''
    water = _txt((re.search(r'<dt[^>]*>\s*Water\s*</dt>\s*<dd[^>]*>(.*?)</dd>', _sec(pg, 'glance'), re.S) or [None, ''])[1]) if pg else ''
    if not water:
        m = re.search(r'id="beaches".*?<b>([^<]+)</b>', pg, re.S); water = _txt(m.group(1)) if m else ''
    ap = D.airG.near(la, lo, 400, 3)
    arr = []
    if ap:
        d, a = ap[0]; big = [x for x in D.airG.near(la, lo, 400, 12) if x[1][6]]
        if not a[6] and big and big[0][0] < d * 1.6 + 60:
            arr.append('most travellers fly into %s (%s), %s away; %s (%s) is closer at %s' % (big[0][1][0], big[0][1][1], fk(big[0][0]), a[0], a[1], fk(d)))
        else: arr.append('most travellers arrive through %s (%s), %s away' % (a[0], a[1], fk(d)))
    cruise = re.search(r'Cruise port</[^>]+>\s*(.*?)</', pg, re.S)
    ct = _txt(cruise.group(1)) if cruise else ''
    if ct: arr.append('cruise passengers land at the port – ' + ct[0].lower() + ct[1:].rstrip('.'))
    p1 = (o.get('w') or lede or nt.get('what') or '').strip()
    if water: p1 += (' ' if p1 else '') + 'Its water is the %s.' % water
    if arr: j_ = '; '.join(arr); p1 += ' ' + j_[0].upper() + j_[1:] + '.'
    if p1: out.append(('Arrival', p1))
    # 2 the water
    beaches = [_txt(x) for x in re.findall(r'<li[^>]*>(.*?)</li>', re.split(r"Don(?:'|&#x27;|&#39;|’)t miss", _sec(pg, 'beaches', 2500))[0], re.S)][:5]
    w = []
    if beaches: w.append('The swimming runs from %s.' % (_join(beaches) if len(beaches) < 3 else '%s and %s to %s' % (beaches[0], beaches[1], _join(beaches[2:]))))
    best = None
    for r, ys in D.bw(la, lo):
        d = km(la, lo, r[0], r[1])
        if d <= 10 and (best is None or d < best[0]): best = (d, r, ys)
    if best and best[1][5] and best[1][5][0] in CLS:
        nm = best[1][2].title() if best[1][2].isupper() else best[1][2]
        w.append('The nearest officially tested bathing water, %s, %s away, was rated %s in the last season%s.' % (nm, fk(best[0]), CLS[best[1][5][0]], ' and the seasons before' if len(set(best[1][5])) == 1 and len(best[1][5]) > 1 else ''))
    pts = []; seenn = set()
    for d, x in D.nx(la, lo, 15):
        if x[4].lower() in n.lower() or x[4].lower() in seenn: continue
        seenn.add(x[4].lower()); pts.append((d, x))
    isl = [x for d, x in pts if x[1] == 'Q23442'][:2]; lh = [x for d, x in pts if x[1] == 'Q39715'][:1]; wl = [x for d, x in pts if x[1] in ('Q170321', 'Q179049', 'Q46169')][:1]; fl = [x for d, x in pts if x[1] == 'Q34038'][:1]; lk = [x for d, x in pts if x[1] in ('Q23397', 'Q131681')][:2]
    extra = []
    if isl: extra.append('the island%s of %s offshore' % ('s' if len(isl) > 1 else '', _join([x[4] for x in isl])))
    if lh: extra.append('%s on the shore' % lh[0][4])
    if wl: extra.append('the protected %s' % wl[0][4])
    if fl: extra.append(fl[0][4] if re.search(r'(?i)fall|foss|cascad|wasserfall', fl[0][4]) else 'the waterfall %s' % fl[0][4])
    if lk and not beaches: extra.append(_join([x[4] for x in lk]))
    if extra: w.append('Within 15 km lie %s.' % _join(extra))
    if nt.get('good'): w.append(nt['good'])
    if w: out.append(('The water', ' '.join(w)))
    # 3 what to see
    see = [_txt(x) for x in re.findall(r'<li[^>]*>(.*?)</li>', _sec(pg, 'see', 1600).split('Eat and drink')[0], re.S)][:5]
    see = [x for x in see if x]
    if see: out.append(('What to see', 'Beyond the water: %s.' % _join([see[0][0].upper() + see[0][1:]] + see[1:])))
    # 4 eating
    eat = re.search(r'Eat and drink</[^>]+>\s*(?:<[^>]+>\s*)*([^<]{30,})', _sec(pg, 'eat', 2500))
    night = re.search(r'Nights out</[^>]+>\s*(?:<[^>]+>\s*)*([^<]{20,})', _sec(pg, 'eat', 2500))
    e = []
    if eat: e.append(_txt(eat.group(1)))
    nt_ = _txt(night.group(1)) if night else ''
    if nt_: e.append('After dark: ' + nt_[0].lower() + nt_[1:])
    cc = D.cc(la, lo, o.get('cc'))
    dish = D.food['dish'].get(cc or '') or []
    if dish and not e: e.append('The classic by the water in this country is %s.' % pick(n, dish))
    v = D.venG.near(la, lo, 3, 3)
    if v: e.append('On the map close by: %s.' % _join(['%s (%s)' % (x['t']['name'], (x['t'].get('cuisine') or {'fish': 'fish', 'bars': 'bar', 'food': 'food'}[x['g']]).replace('_', ' ').split(';')[0]) for d, x in v]))
    if e: out.append(('Eating and evenings', ' '.join(e)))
    # 5 seasons
    se = []
    bm = re.search(r'Best time</dt>\s*<dd[^>]*>(.*?)</dd>', _sec(pg, 'glance'), re.S)
    if bm: se.append('The best months are %s.' % _txt(bm.group(1)).replace('Also good:', '– also good:'))
    elif o.get('months'): se.append(('It works in every month of the year.' if len(set(o['months'])) == 12 else 'The best months are %s.' % mlist(o['months'])))
    fest = [(_txt(a), _txt(b), _txt(c)) for a, b, c in re.findall(r'<li[^>]*>\s*([^<]{3,20}?)\s*<b>(.*?)</b>\s*(.*?)</li>', _sec(pg, 'fest', 2000), re.S)][:3]
    if fest: se.append(' '.join('In %s the town celebrates %s%s.' % (a, b, (' – ' + c) if c else '') for a, b, c in fest))
    tz = D.tzof(la, lo); su, sw = sun_times(la, lo, tz, 6), sun_times(la, lo, tz, 12)
    if su[1] and sw[1]: se.append('Midsummer light lasts until about %s, midwinter until %s.' % ((su if la >= 0 else sw)[1], (sw if la >= 0 else su)[1]))
    evs = [(d, x) for d, x in D.evG.near(la, lo, 150, 3) if x.get('from')]
    if evs: se.append('%s is held %s away on %s.' % (evs[0][1]['n'], fk(evs[0][0]), dt.date.fromisoformat(evs[0][1]['from']).strftime('%-d %B %Y')))
    hz = [h for h in hz_for(la, lo) if len(h[3]) < 12]
    if hz: se.append('Keep an eye on the %s (%s).' % (hz[0][1][0].lower() + hz[0][1][1:] if not hz[0][1][:2].isupper() else hz[0][1], mlist(hz[0][3])))
    if se: out.append(('Seasons', ' '.join(se)))
    # 6 beyond
    ns = [(d, p) for d, p in near_places(la, lo, 60, n, 6) if p.get('w')][:3]
    if ns:
        out.append(('Beyond', ' '.join('%s – %s, %s away: %s' % (p['n'], p['a'].lower(), fk(d), re.split(r'(?<=[.!?])\s', (D.full.get(p['id']) or p['w']).replace('…', '').strip())[0].rstrip('.') + '.') for d, p in ns)))
    base = ''.join('<p><b class="dsrLead">%s.</b> %s</p>' % (E(h), E(t)) for h, t in out)
    try:   # 24.9.46: the Baedeker of water – activities, wildlife, risks and a day here, every name linked to its page
        import story_all as SA
        SA.DS = sys.modules[__name__]
        global _ONTO
        if '_ONTO' not in globals() or _ONTO is None: _ONTO = SA.Onto()
        pts = [(la, lo)]; seed = n + (o.get('a') or '')
        ex = [('A day here', SA.p_day(_ONTO, pts, o.get('cc'), seed, n)), ('Activities', SA.p_activities(_ONTO, pts, seed, {o.get('url'), o.get('u'), n})), ('Wildlife', SA.p_wildlife(_ONTO, pts, seed)), ('Fishing', SA.p_fishwaters(_ONTO, pts, seed)), ('Risks', SA.p_risks(_ONTO, pts, seed))]
        base += ''.join('<p><b class="dsrLead">%s.</b> %s</p>' % (E(h), t) for h, t in ex if t)
    except Exception as e: print('baedeker extras:', str(e)[:80])
    return base
_ONTO = None

def dossier(o, full=True):
    """o: dict n, a, la, lo, cc, w, months, url, phone, email, price, address, notes{what,good,when,get,plan,local}."""
    n, la, lo, seed = o['n'], o['la'], o['lo'], o['n'] + o.get('a', '')
    g = group(o.get('a'))
    cc = D.cc(la, lo, o.get('cc'))
    nt = o.get('notes') or {}
    wh = nt.get('what')
    if wh and not wh.lower().startswith(n.lower()[:8]): wh = '%s – %s' % (n, wh[0].lower() + wh[1:] if wh[:2] != wh[:2].upper() else wh)
    story = baedeker(o)
    when = ' '.join(x for x in [when_block(n, la, lo, o.get('months') or [], o.get('a'), seed), nt.get('when')] if x)
    gt, gbtn = getting_block(n, la, lo, o.get('address'), seed, o.get('parking'))
    if nt.get('get'): gt = E(nt['get']) + ' ' + gt
    bk = []
    if o.get('price'): bk.append('Price: <b>%s</b>.' % E(o['price']))
    bk.append(BOOK[g])
    if nt.get('plan'): bk.append(E(nt['plan']))
    pl = D.price.get(cc or '')
    if pl: bk.append('Overall prices in %s run at about %d%% of the US level (World Bank, %s, CC BY 4.0) – a guide to what meals and tickets will feel like.' % (E(pl[2]), pl[0], pl[1]))
    if o.get('url'): bk.append('<a class="dsrGo" href="%s" target="_blank" rel="noopener">%sOperator website</a>' % (E(o['url']), ic('link')))
    if o.get('phone'): bk.append('<a class="dsrGo" href="tel:%s">%sCall %s</a>' % (E(re.sub(r'[^+\d]', '', o['phone'])), ic('phone'), E(o['phone'])))
    if o.get('email'): bk.append('<a class="dsrGo" href="mailto:%s">%sEmail</a>' % (E(o['email']), ic('mail')))
    eat = eat_block(la, lo, seed, cc)
    sky = sky_block(la, lo, seed)
    saf = safety_block(la, lo, g, E(nt.get('good')) if nt.get('good') else '')
    comb = combine_block(n, la, lo, seed, o.get('a'), o.get('months'))
    wk = D.wiki.get('%s|%.3f|%.3f' % (n.lower(), la, lo)) or {}
    wq = ('<blockquote class="dsrWp" lang="en"><p>%s</p><footer>From Wikipedia, <a href="%s" target="_blank" rel="noopener">“%s”</a>, text unchanged, <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a></footer></blockquote>' % (E(wk['x']), E(wk['u']), E(wk['t']))) if wk.get('x') else ''
    B = [('story', 'book', 'The story of %s' % n, '%s%s' % (story, wq)),
         ('year', 'calendar', 'Month by month', year_block(n, la, lo, o.get('months') or [])),
         ('when', 'calendar', 'When to go', '<p>%s</p>' % when),
         ('get', 'compass', 'Getting there', '<p>%s</p>%s' % (gt, gbtn)),
         ('book', 'ticket', 'Tickets, booking and cost', '<p>%s</p>' % ' '.join(bk)),
         ('eat', 'bowl', 'Eat and drink nearby', eat),
         ('nature', 'leaf', 'Water and nature around', nature_block(n, la, lo, seed)),
         ('sky', 'moon', 'Night sky', '<p>%s</p>' % sky),
         ('safe', 'shield', 'Safety and conditions', saf),
         ('comb', 'pin', 'Combine it with', comb)]
    blocks = ''.join('<div class="dsrB dsr-%s"><h3>%s%s</h3>%s</div>' % (k, ic(i), t, b) for k, i, t, b in B if b and b != '<p></p>')
    if full:
        return '<section class="dsr" data-dm-section="Overview" data-ds="1" data-n="%s" data-la="%s" data-lo="%s"><h2>' % (E(n), la, lo) + '%sPlan your visit</h2><div class="dsrG">%s</div><p class="dsrSrc">Built from our catalogue and open data: airports from OurAirports (public domain), places and venues from OpenStreetMap contributors (ODbL), dark-sky places from Wikidata (CC0), hazard seasons from the official sources linked. Sun and moon times are computed for this spot. Check opening hours and conditions locally.</p></section><!--/dsr-->' % (ic('compass'), blocks)
    return blocks

# ---------- pick pages ----------
NOTE_MAP = {'what it is': 'what', 'good to know': 'good', 'when to go': 'when', 'getting there': 'get', 'plan around': 'plan', 'local conditions': 'local', 'access': 'get', 'before you go': 'good', 'know before': 'good'}
def strip_tags(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()
def dd(s, label):
    m = re.search(r'<dt>%s</dt><dd>(.*?)</dd>' % re.escape(label), s, re.S)
    return m.group(1) if m else None
def pick_pages():
    files = sorted(glob.glob(P('pick-*.html'))) + sorted(glob.glob(P('pick', '*.html'))); n = 0
    for f in files:
        s = open(f, encoding='utf8').read()
        m = re.search(r'<dl class="dmFacts"[^>]*data-la="([-\d.]+)" data-lo="([-\d.]+)"', s)
        nm = re.search(r'<div class="dmRot"[^>]*data-name="([^"]+)"', s)
        if not m or not nm: continue
        la, lo = float(m.group(1)), float(m.group(2)); name = html.unescape(nm.group(1))
        ms = re.search(r'<dl class="dmFacts"[^>]*data-ms="([\d,]*)"', s)
        months = [int(x) for x in ms.group(1).split(',') if x] if ms else []
        act = strip_tags(dd(s, 'Activity') or '')
        cc = (re.search(r'/flags/([a-z]{2})\.png', dd(s, 'Country') or '') or [None, None])[1]
        price = strip_tags(dd(s, 'Prices') or '') or None
        off = re.search(r'href="(https?://[^"]+)"', dd(s, 'Official information') or '')
        tel = re.search(r'href="tel:([^"]+)"', dd(s, 'Contact') or '')
        mail = re.search(r'href="mailto:([^"]+)"', dd(s, 'Contact') or '')
        # old notes (folded into the dossier so nothing is lost)
        s = re.sub(r'<section class="dsr".*?</section><!--/dsr-->', '', s, flags=re.S)
        notes = {}
        old = re.search(r'<!--dsr-notes (.*?)-->', s)
        if old:
            try: notes = json.loads(html.unescape(old.group(1)))
            except Exception: notes = {}
        def take(mm):
            k = NOTE_MAP.get(strip_tags(mm.group(1)).lower())
            if not k: return mm.group(0)
            t = strip_tags(mm.group(2))
            if k == 'what' and t and t in strip_tags(re.search(r'<p class="lede">(.*?)</p>', s, re.S).group(1) if re.search(r'<p class="lede">(.*?)</p>', s, re.S) else ''): t = ''
            notes[k] = (notes.get(k, '') + ' ' + t).strip() if t and t not in notes.get(k, '') else notes.get(k, '')
            return ''
        s = re.sub(r'<h2>([^<]{3,40})</h2>\s*<p>(.*?)</p>', take, s)
        if notes.get('local', '').startswith('Daylight'): notes.pop('local')
        if notes.get('local'): notes['when'] = (notes.get('when', '') + ' ' + notes.pop('local')).strip()
        s = re.sub(r'<!--dsr-notes .*?-->', '', s)
        o = {'page': s, 'n': name, 'a': act, 'la': la, 'lo': lo, 'cc': (cc or '').upper() or None, 'months': months, 'price': price,
             'url': off.group(1) if off else None, 'phone': tel.group(1) if tel else None, 'email': mail.group(1) if mail else None, 'notes': notes}
        sec = '<!--dsr-notes %s-->' % E(json.dumps(notes, ensure_ascii=False)) + dossier(o)
        anchor = re.search(r'</section>(?=\s*<section class="dmPlan88")', s) or re.search(r'(<section class="dmMini".*?</section>)', s, re.S)
        if not anchor: continue
        pos = anchor.end()
        s = s[:pos] + sec + s[pos:]
        # activity-correct advice
        g = group(act); title, tips, links = TIPS[g]
        lk = ''.join('<a href="%s">%s</a>' % (u, t) for u, t in links if os.path.exists(P(u.strip('/') + '.html')))
        new = '<section class="dmPlan88"><h2>%s %s</h2><ul class="dmAdapt">%s</ul>%s</section>' % (ic('compass'), title, ''.join('<li><span>%s</span></li>' % E(t) for t in tips), ('<p class="khMore">%s Know-how: %s</p>' % (ic('lifebuoy'), lk)) if lk else '')
        s = re.sub(r'<section class="dmPlan88">.*?</section>', new.replace('\\', '\\\\'), s, count=1, flags=re.S)
        s = consolidate(s, g)
        open(f, 'w', encoding='utf8').write(s); n += 1
    return n

# ---------- page consolidation (24.9.44): one place for "around here", live widgets grouped and chosen by type ----------
SECT = r'<(section|div) class="(%s)[ "][^>]*>'
def grab(s, cls):
    """Remove and return the first top-level block with this class (balanced on its own tag name)."""
    m = re.search(SECT % cls, s)
    if not m: return s, ''
    tag = m.group(1); i = m.start(); depth = 0; pos = i
    for t in re.finditer(r'<(/?)%s\b[^>]*>' % tag, s[i:]):
        depth += -1 if t.group(1) else 1
        if depth == 0: pos = i + t.end(); break
    return s[:i] + s[pos:], s[i:pos]
def unwrap(s):
    for k in ('dsrMore', 'dsrLive'):
        s = re.sub(r'<details class="%s"[^>]*><summary>.*?</summary>(.*?)</details><!--/%s-->' % (k, k), lambda m: m.group(1), s, flags=re.S)
    return s
def consolidate(s, g):
    s = unwrap(s)
    live, more = [], []
    for c in ('dmDip', 'dmToday', 'btl'):
        s, b = grab(s, c)
        if b: live.append(b)
    for c in ('dmKG', 'dmOsm', 'gxS') + (() if g == 'wild' else ('dmBio',)):
        s, b = grab(s, c)
        if b: more.append(b)
    add = ''
    if live:
        add += '<details class="dsrLive" data-dm-section="Conditions"%s><summary>%s<span><b>Live now</b><small>%s</small></span></summary>%s</details><!--/dsrLive-->' % (
            ' open' if g in ('swim', 'beach', 'wind', 'paddle') else '', ic('sunrise'), 'weather, water and light today – and whether it is a good day to go', ''.join(live))
    if more:
        add += '<details class="dsrMore" data-dm-section="Nearby"><summary>%s<span><b>More around here</b><small>lakes, islands and reserves on a live map, the region at a glance, piers and services</small></span></summary>%s</details><!--/dsrMore-->' % (ic('map'), ''.join(more))
    k = s.find('<!--/dsr-->')
    if k < 0: return s
    j = s.find('</section>', s.find('<section class="dmPlan88"', k)) + 10 if '<section class="dmPlan88"' in s[k:k + 400] else k + 11
    return s[:j] + add + s[j:]

# ---------- highlight guide pages (/hl/<slug>.html) + a link on every highlight card ----------
def hl_slug(p): return re.sub(r'^x-', '', p['id'])
def highlights():
    import curate_osm
    os.makedirs(P('hl'), exist_ok=True); keep = set(); n = 0
    tok = None
    for g in ('pick-park-alpamare.html', 'trips.html'):
        if os.path.exists(P(g)):
            mm = re.search(r'/dm-photos\.js\?v=([0-9a-f]+)', open(P(g), encoding='utf8').read())
            if mm: tok = mm.group(1); break
    hi = J('home-index.json', {'p': []}); changed = False
    for p in hi['p']:
        if not p['id'].startswith('x-') or p.get('la') is None: continue
        sl = hl_slug(p); u = '/hl/' + sl; keep.add(sl + '.html')
        if p.get('u') != u: p['u'] = u; changed = True
        months = [i + 1 for i in range(12) if (p.get('m') or 0) >> i & 1]
        cc = (p.get('cc') or '').lower()
        flag = ('<img class="fl" src="/flags/%s.png" width="20" height="15" alt="" loading="lazy"> ' % cc) if cc and os.path.exists(P('flags', cc + '.png')) else ''
        strip = '<span class="dmStrip"><span class="dmMs" aria-label="%s">%s</span></span> <small>%s</small>' % (E(mlist(months)), ''.join('<i%s>%s</i>' % (' class="y"' if i + 1 in months else '', MN[i][0]) for i in range(12)), E(mlist(months)))
        g = group(p['a']); title, tips, links = TIPS[g]
        lk = ''.join('<a href="%s">%s</a>' % (u2, t) for u2, t in links if os.path.exists(P(u2.strip('/') + '.html')))
        o = {'n': p['n'], 'a': p['a'], 'la': p['la'], 'lo': p['lo'], 'cc': p.get('cc'), 'months': months, 'w': p.get('w')}
        body = ('<p class="crumb"><a href="/">DipMapper</a> › <a href="/highlights">Highlights</a> › %s</p><h1>%s</h1><p class="lede">%s</p>'
                '<div class="dmRot" hidden data-name="%s" data-la="%s" data-lo="%s" data-hero="1"></div>'
                '<section class="dmMini" data-la="%s" data-lo="%s" data-z="11" data-name="%s"><div class="dmMiniMap" role="img" aria-label="Map of %s"></div><p class="dmMiniBar"><a class="dmMiniB" href="/spots?lat=%s&amp;lon=%s&amp;name=%s">%s Live conditions here</a><a class="dmMiniB" href="https://www.google.com/maps/dir/?api=1&amp;destination=%s,%s" target="_blank" rel="noopener">%s Directions</a></p></section>'
                '<dl class="dmFacts" data-ms="%s" data-la="%s" data-lo="%s"><dt>Activity</dt><dd>%s</dd><dt>Where</dt><dd>%s%s</dd><dt>Best months</dt><dd>%s</dd></dl>'
                '%s<section class="dmPlan88"><h2>%s %s</h2><ul class="dmAdapt">%s</ul>%s</section>') % (
            E(p['n']), E(p['n']), E(p.get('w') or ''), E(p['n']), p['la'], p['lo'],
            p['la'], p['lo'], E(p['n']), E(p['n']), p['la'], p['lo'], E(p['n']).replace(' ', '%20'), ic('map'), p['la'], p['lo'], ic('compass'),
            ','.join(map(str, months)), p['la'], p['lo'], E(p['a']), flag, E(p.get('sub') or ''), strip,
            dossier(o), ic('compass'), title, ''.join('<li><span>%s</span></li>' % E(t) for t in tips), ('<p class="khMore">%s Know-how: %s</p>' % (ic('lifebuoy'), lk)) if lk else '')
        ld = {'@context': 'https://schema.org', '@type': 'TouristAttraction', 'name': p['n'], 'description': p.get('w') or '', 'geo': {'@type': 'GeoCoordinates', 'latitude': p['la'], 'longitude': p['lo']}, 'url': 'https://dipmapper.com' + u}
        desc = (p.get('w') or p['n'])[:155]
        tt = '%s – %s guide' % (p['n'], p['a'].lower())
        if len(tt) > 56: tt = p['n'][:56]
        curate_osm.page('hl/%s.html' % sl, tt + ' | DipMapper', desc, body, ld)
        f = P('hl', sl + '.html'); t = open(f, encoding='utf8').read()
        if tok and 'dm-photos.js' not in t: t = t.replace('</body>', '<script src="/dm-photos.js?v=%s" defer></script></body>' % tok, 1); open(f, 'w', encoding='utf8').write(t)
        n += 1
    for f in os.listdir(P('hl')):
        if f.endswith('.html') and f not in keep: os.remove(P('hl', f))
    if changed: json.dump(hi, open(P('home-index.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    f = P('highlights.html')
    if os.path.exists(f):
        s = open(f, encoding='utf8').read(); s = re.sub(r'<details class="dsrD".*?</details>', '', s, flags=re.S); s = re.sub(r'<a class="kgCta dsrHL"[^>]*>.*?</a> ', '', s)
        by = {p['n']: p for p in hi['p'] if p['id'].startswith('x-')}
        def one(m):
            nm = html.unescape(m.group(1)); p = by.get(nm)
            if not p: return m.group(0)
            return m.group(0) + '<a class="kgCta dsrHL" href="/hl/%s">%sFull guide: getting there, eat nearby, night sky</a> ' % (hl_slug(p), ic('compass'))
        s = re.sub(r'<article class="hlC" id="[^"]+" data-pn="([^"]+)"[^>]*>.*?<p class="hlL">', one, s, flags=re.S)
        s = s.replace('class="kgCta" href="/spots?lat=', 'class="hlLive" href="/spots?lat=')
        open(f, 'w', encoding='utf8').write(s)
    return n

# ---------- venue cards ----------
TEASE = {
 'fish': ['{n} is where {town} goes for fish{by}; the kitchen lists {cuw}.', 'At {n}{by}, the kitchen works with {cuw} – come for the plate, stay for the view.', '{n}: {cuw}{by} in {town}, the kind of place you remember for one dish and one evening.'],
 'food': ['{n} puts {cuw} on the table{by} in {town}.', 'Eat with the water in view at {n}{by} – {cuw}.', '{n} in {town}: {cuw}, a table{by}.'],
 'bars': ['{n} is a drink{by} in {town} – the place for the hour when the light goes golden.', 'For a glass{by}, {town} has {n}.', '{n}: a bar{by}, made for sundowners in {town}.'],
}
WHYV = {'sea': ' by the sea', 'lake': ' by the lake', 'river': ' on the river', 'harbour': ' on the harbour'}
def venue_rows(v, cc, town):
    t = v['t']; la, lo = v['la'], v['lo']; seed = v['k']
    rows = []
    hrs, last = ohours(t.get('opening_hours'))
    tz = D.tzof(la, lo); su = sun_times(la, lo, tz, 1 if la < 0 else 7); sw = sun_times(la, lo, tz, 7 if la < 0 else 1)
    w = []
    if hrs: w.append('Open %s.' % E(hrs))
    if last is not None and su[1]:
        ss = int(su[1][:2]) + int(su[1][3:]) / 60
        if last >= ss + 0.5: w.append('It stays open past the summer sunset (about %s), so a table at golden hour is possible.' % su[1])
        elif last <= 17: w.append('It closes in the afternoon – this is a lunch place, not a sunset one.')
        else: w.append('Summer sunset is about %s, close to closing time; come early for the light.' % su[1])
    elif su[1] and sw[1]: w.append('Sunset is around %s in summer and %s in winter – time the visit for the golden hour.' % (su[1], sw[1]))
    if t.get('outdoor_seating') == 'yes': w.append('There is outdoor seating.')
    if w: rows.append(('calendar', 'When to go', ' '.join(w)))
    dish = D.food['dish'].get(cc or '') or []; drink = D.food['drink'].get(cc or '')
    if v['g'] == 'bars' and drink: rows.append(('glass', 'What to order', 'Locally the order of the hour is %s.' % E(drink)))
    elif dish:
        cu = (t.get('cuisine') or '').replace('_', ' ').replace(';', ', ')
        cg = _cuisine(t)
        rows.append(('bowl', 'What to order', ('The kitchen is %s. ' % E(_join(cg)) if cg else '') + 'A national classic by the water: %s – ask whether it is on today.' % E(pick(seed, dish))))
    bk = []
    if t.get('reservation') in ('required', 'yes', 'recommended'): bk.append({'required': 'Reservations are required.', 'yes': 'Takes reservations.', 'recommended': 'Booking is recommended.'}[t['reservation']])
    elif t.get('reservation') == 'no': bk.append('No reservations – just turn up.')
    ph = t.get('phone') or t.get('contact:phone'); web = t.get('website') or t.get('contact:website')
    if ph: bk.append('<a class="dsrGo" href="tel:%s">%sCall %s</a>' % (E(re.sub(r'[^+\d]', '', ph.split(';')[0])), ic('phone'), E(ph.split(';')[0])))
    if web: bk.append('<a class="dsrGo" href="%s" target="_blank" rel="noopener nofollow">%sWebsite</a>' % (E(web), ic('link')))
    if t.get('email'): bk.append('<a class="dsrGo" href="mailto:%s">%sEmail</a>' % (E(t['email']), ic('mail')))
    if not ph and not web: bk.append('No phone or website is listed – walk in, and come early at peak times.')
    rows.append(('ticket', 'Booking', ' '.join(bk)))
    cost = []
    if t.get('website:menu'): cost.append('<a href="%s" target="_blank" rel="noopener nofollow">See the menu and prices</a>.' % E(t['website:menu']))
    pay = [k.split(':')[1].replace('_', ' ') for k in t if k.startswith('payment:') and t[k] == 'yes']
    if pay: cost.append('Pays with: %s.' % E(', '.join(pay[:4])))
    if t.get('payment:cash') == 'only' or t.get('payment:cards') == 'no': cost.append('Cash only.')
    pl = D.price.get(cc or '')
    if pl: cost.append('Overall prices in %s run at about %d%% of the US level (World Bank, %s, CC BY 4.0) – a guide to what meals and tickets will feel like.' % (E(pl[2]), pl[0], pl[1]))
    if cost: rows.append(('coin', 'Cost', ' '.join(cost)))
    g = []
    if t.get('dm:parking'): g.append('Parking %s away.' % E(t['dm:parking']))
    tr = D.transit.get('%.3f,%.3f' % (la, lo))
    if tr: g.append('Public transport: %s, %s on foot.' % (E(tr[0]), fk(tr[2] / 1000.0)))
    ap = D.airG.near(la, lo, 300, 1)
    if ap: g.append('Nearest airport: %s (%s), %s.' % (E(ap[0][1][0]), E(ap[0][1][1]), fk(ap[0][0])))
    if t.get('wheelchair') in ('yes', 'limited', 'no'): g.append({'yes': 'Wheelchair accessible.', 'limited': 'Wheelchair access is limited.', 'no': 'Not wheelchair accessible.'}[t['wheelchair']])
    q = '%.5f,%.5f' % (la, lo)
    g.append('<a class="dsrGo" href="https://www.google.com/maps/dir/?api=1&amp;destination=%s&amp;travelmode=transit" target="_blank" rel="noopener">%sRoute</a>' % (q, ic('compass')))
    rows.append(('compass', 'Getting there', ' '.join(g)))
    return rows
KWHEN = {'swim': 'swim', 'pool': 'swim', 'waterpark': 'park', 'thermal': 'thermal', 'dive-centre': 'dive', 'dive-site': 'dive', 'boat-rental': 'boat', 'ferry': 'boat', 'marina': 'boat',
         'sailing': 'wind', 'kite-wind': 'wind', 'surf': 'wind', 'paddle-row': 'paddle', 'wake': 'wind', 'ice': 'swim', 'slipway': 'boat', 'shop': 'wind'}
def place_rows(r):
    """Compact plan rows for any directory place: light, getting there, water and nature, combine, safety, night sky."""
    rid, kind, name, la, lo = r[0], r[1], r[2], r[3], r[4]; seed = rid; rows = []
    tz = D.tzof(la, lo); su = sun_times(la, lo, tz, 1 if la < 0 else 7); sw = sun_times(la, lo, tz, 7 if la < 0 else 1)
    if su[1] and sw[1]: rows.append(('calendar', 'Light', 'Sunset about %s in midsummer (%d h of daylight) and %s in midwinter (%d h).' % (su[1], round(su[2]), sw[1], round(sw[2]))))
    g = []
    tr = D.transit.get('%.3f,%.3f' % (la, lo))
    if tr: g.append('Public transport: %s, %s on foot.' % (E(tr[0]), fk(tr[2] / 1000.0)))
    ap = D.airG.near(la, lo, 300, 1)
    if ap: g.append('Nearest airport: %s (%s), %s.' % (E(ap[0][1][0]), E(ap[0][1][1]), fk(ap[0][0])))
    t = D.townG.near(la, lo, 40, 1)
    if t: g.append('Town guide: <a href="/%s">%s</a>, %s.' % (E(t[0][1][0]), E(t[0][1][1]), fk(t[0][0])))
    if g: rows.append(('compass', 'Getting there', ' '.join(g)))
    nb = nature_block(name, la, lo, seed)
    if nb: rows.append(('leaf', 'Around it', re.sub(r'^<p>|</p>$', '', nb)))
    ns = near_places(la, lo, 40, name, 2)
    if ns: rows.append(('pin', 'Combine with', ' · '.join('<a href="%s">%s</a> (%s, %s)' % (E(p.get('u') or '/spots?lat=%s&amp;lon=%s' % (p['la'], p['lo'])), E(p['n']), E(p['a'].lower()), fk(d)) for d, p in ns)))
    hz = hz_for(la, lo)
    if hz: rows.append(('shield', 'Season to watch', '; '.join('%s (%s)' % (E(h[1]), mlist(h[3])) for h in hz[:2]) + ' – <a href="/danger-zones">details</a>.'))
    dk = D.darkG.near(la, lo, 150, 1)
    if dk: rows.append(('moon', 'Night sky', 'Certified dark sky at %s, %s away – best around new moon (<a href="/night-sky">dates</a>).' % (E(dk[0][1][1]), fk(dk[0][0]))))
    return rows
GENCU = {'pizza', 'burger', 'ice cream', 'coffee shop', 'sandwich', 'kebab', 'friture', 'fast food', 'chicken', 'international', 'american', 'cake', 'breakfast', 'local'}
def _cuisine(t):
    cs = [c.strip().replace('_', ' ') for c in re.split(r'[;,]', t.get('cuisine') or '') if c.strip()]
    good = [c for c in cs if c.lower() not in GENCU]
    return good[:3]
def venue_teaser(v, town):
    """24.9.46: a Baedeker-style portrait of the venue – where it sits, what the water and the town around it are,
    what to order and when the light is best; every named place links to its page."""
    t = v['t']; seed = v['k']; la, lo = v['la'], v['lo']; nm = E(t['name'])
    cc = D.cc(la, lo)
    tw = None
    try:
        import story_all as SA
        SA.DS = sys.modules[__name__]
        global _ONTO
        if _ONTO is None: _ONTO = SA.Onto()
        tt = _ONTO.town_near(la, lo, 15)
        loc = (t.get('addr:city') or t.get('addr:town') or t.get('addr:village') or town or '').strip()
        # 24.9.47: the venue's own locality wins; the town guide is linked only when it is that same place
        if tt and (not loc or tt[1][1].lower() == loc.lower()): tw = '<a href="/%s">%s</a>' % (tt[1][0], E(tt[1][1]))
        elif loc: tw = E(loc)
    except Exception: pass
    twn = tw or E(town or 'the area')
    water = None
    for d, x in D.nx(la, lo, 1.5):
        if x[1] in ('Q23397', 'Q40080', 'Q131681', 'Q46831', 'Q283202', 'Q4022') and x[4]: water = (d, x[4]); break
    by = WHYV.get(t.get('dm:water'), ' by the water')
    cu = _cuisine(t)
    kind = {'fish': 'fish restaurant', 'food': 'restaurant', 'bars': 'bar'}[v['g']]
    out = []
    if water: out.append(pick(seed, ['%s is a %s in %s, %s from %s.', 'In %s%s, %s sits %s from %s.'][:1]) % (nm, kind, twn, fk(water[0]), E(water[1])))
    else: out.append(pick(seed, ['%s is a %s%s in %s.', 'In %s, %s is a %s%s.'][:1]) % (nm, kind, by, twn))
    if cu: out.append(pick(seed, ['The kitchen is %s.', 'On the menu: %s cooking.', 'Expect %s cooking.']) % E(_join(cu)))
    dish = (D.food['dish'].get(cc or '') or [])
    drink = D.food['drink'].get(cc or '') or ''
    if isinstance(drink, list): drink = pick(seed, drink)
    if v['g'] == 'bars' and drink: out.append('The local order of the evening is %s.' % E(drink))
    elif dish and v['g'] != 'bars': out.append(pick(seed, ['Ask whether they have %s today – the classic of this coast.', 'If it is on the board, order %s.', 'The dish this country does best by the water is %s; ask for it.']) % E(pick(seed, dish)))
    if t.get('outdoor_seating') == 'yes': out.append(pick(seed, ['There are tables outside.', 'You can sit outdoors.', 'In good weather the tables are outside.']))
    ns = [(d, p) for d, p in D.plG.near(la, lo, 8, 3) if d > 0.05][:1]
    if ns: out.append('From here it is %s to %s.' % (fk(ns[0][0]), '<a href="%s">%s</a>' % (E(ns[0][1].get('u') or '#'), E(ns[0][1]['n'])) if ns[0][1].get('u') else E(ns[0][1]['n'])))
    if t.get('description'):
        dsc = t['description'].strip()
        if dsc.isupper(): dsc = dsc.capitalize()
        dsc = dsc[:300]
        if len(t['description']) > 300: dsc = dsc[:dsc.rfind('.') + 1] if '.' in dsc else ''
        if dsc: out.append('In its own words: “%s”' % E(dsc.rstrip()))
    return ' '.join(out)
GENERIC = []
try:
    sys.path.insert(0, os.path.join(R, '_tools')); import curate_osm as _co
    for _k in ('fish-food', 'water-bar'): GENERIC += list(_co.KTIP.get(_k, [])) + list(_co.MOREK.get(_k, []))
except Exception as _x: print('dossier: tip pools not loaded', _x)
def venue_cards():
    files = glob.glob(P('curated/*.html')) + [f for f in glob.glob(P('curated/*/*.html')) if '/m/' not in f]; n = 0
    for f in files:
        s = open(f, encoding='utf8').read()
        s = re.sub(r'<div class="dsrV">.*?</div><!--/dsrV-->', '', s, flags=re.S)
        def one(m):
            nonlocal n
            key = m.group(1); v = D.vid.get(key)
            if not v:
                r = D.cur.get(key)
                if not r: return m.group(0)
                rows = place_rows(r)
                if not rows: return m.group(0)
                dl = '<div class="dsrV"><dl>%s</dl></div><!--/dsrV-->' % ''.join('<dt>%s%s</dt><dd>%s</dd>' % (ic(i), t, b) for i, t, b in rows)
                n += 1
                return re.sub(r'(<div class="links">)', lambda mm: dl + mm.group(1), m.group(0), count=1) if '<div class="links">' in m.group(0) else m.group(0).replace('</article>', dl + '</article>')
            town = (re.search(r'<div class="kind">[^·<]*·\s*([^<]+)</div>', m.group(0)) or [None, None])[1]
            town = html.unescape(town).strip() if town else None
            cc = D.cc(v['la'], v['lo'])
            rows = venue_rows(v, cc, town)
            dl = '<div class="dsrV"><p class="dsrT">%s</p><dl>%s</dl></div><!--/dsrV-->' % (venue_teaser(v, town), ''.join('<dt>%s%s</dt><dd>%s</dd>' % (ic(i), t, b) for i, t, b in rows))
            body = m.group(0)
            for tip in GENERIC:
                body = body.replace(' ' + tip, '').replace(tip + ' ', '')
            body = re.sub(r'(<div class="kind">.*?</div>)', lambda mm: mm.group(1) + dl, body, count=1, flags=re.S)
            if 'data-pn=' not in body[:120] and town:
                body = body.replace('<article class="spot cuS"', '<article class="spot cuS" data-pn="%s"' % E(town), 1)
            n += 1; return body
        s = re.sub(r'<article class="spot cuS"(?: data-pn="[^"]*")? id="o-([nwr]\d+)".*?</article>', one, s, flags=re.S)
        open(f, 'w', encoding='utf8').write(s)
    return n

def other_pages():
    """Town guides and wind/wave spot guides get the same dossier (after the mini map, or after the spot description)."""
    n = 0
    SPA = {'kite': 'Kitesurfing', 'wind': 'Windsurfing', 'sail': 'Sailing', 'surf': 'Surfing'}
    for f in sorted(glob.glob(P('town-*.html'))) + sorted(glob.glob(P('spot', '*.html'))):
        s = open(f, encoding='utf8').read()
        h = re.search(r'<div class="dmRot"[^>]*data-name="([^"]+)" data-la="([-\d.]+)" data-lo="([-\d.]+)"', s)
        if not h: continue
        s = re.sub(r'<section class="dsr".*?</section><!--/dsr-->', '', s, flags=re.S)
        base = os.path.basename(f)[:-5]
        act = SPA.get(base.split('-')[0], 'Beach town') if '/spot/' in f.replace(os.sep, '/') else 'Beach town'
        cc = (re.search(r'/flags/([a-z]{2})\.png', s) or [None, None])[1]
        o = {'page': s, 'n': html.unescape(h.group(1)), 'a': act, 'la': float(h.group(2)), 'lo': float(h.group(3)), 'cc': cc.upper() if cc else None, 'months': []}
        if act == 'Beach town':
            ms = re.search(r'aria-label="Best months: ([^"]+)"', s)
        sec = dossier(o)
        m = re.search(r'<section class="dmMini".*?</section>', s, re.S) or re.search(r'<section class="spX">.*?</section>', s, re.S)
        if not m: continue
        s = s[:m.end()] + sec + s[m.end():]
        open(f, 'w', encoding='utf8').write(s); n += 1
    return n
def eat_hub():
    f = P('fish-restaurants.html')
    if not os.path.exists(f): return 0
    s = open(f, encoding='utf8').read(); s = re.sub(r'<p class="ehTx">.*?</p><dl class="ehW">.*?</dl>', '', s, flags=re.S); n = [0]
    def one(m):
        body = m.group(0); k = re.search(r'#o-([nwr]\d+)"', body)
        v = D.vid.get(k.group(1)) if k else None
        if not v and k and D.cur.get(k.group(1)):  # 25.0: venues that only the curated directory knows (no OSM venue file) still get their portrait
            r = D.cur[k.group(1)]; v = {'k': r[0], 'la': r[3], 'lo': r[4], 't': {'name': r[2]}, 'g': 'fish' if r[1] == 'fish-food' else 'bars'}
        if not v: return body
        town = (re.search(r'</small>', body) and re.search(r'png"[^>]*>\s*([^·<]+)·', body))
        town = html.unescape(town.group(1)).strip() if town else None
        rows = [r for r in venue_rows(v, D.cc(v['la'], v['lo']), town) if r[1] in ('When to go', 'What to order', 'Booking')]
        add = '<p class="ehTx">%s</p><dl class="ehW">%s</dl>' % (venue_teaser(v, town), ''.join('<dt>%s%s</dt><dd>%s</dd>' % (ic(i), t, b) for i, t, b in rows))
        body = re.sub(r'(<a href="/curated/)', lambda mm: add + mm.group(1), body, count=1)
        if town: body = re.sub(r'data-pn="[^"]*"', 'data-pn="%s"' % E(town), body, count=1)
        n[0] += 1; return body
    s = re.sub(r'<article class="ehC".*?</article>', one, s, flags=re.S)
    open(f, 'w', encoding='utf8').write(s); return n[0]
_PH = {}
def og_photo(name, la, lo):
    try:
        import photo_bake as PB
    except Exception: return None
    k = PB.key(name, la, lo); b = PB.bucket(la, lo, k)
    if b not in _PH: _PH[b] = J('water/photos/%s.json' % b, {}) or {}
    for x in ((_PH[b].get(k) or {}).get('r') or []):
        if x.get('s') and x.get('t') and PB.rel(name, x['t']) and 'upload.wikimedia.org' in x['s']: return x['s'].split('?')[0]
    return None
def og_pages():
    """24.9.44: a shared link shows the place's own photo (licence and author stay on the page) – where a name-matched one exists."""
    n = 0
    for f in glob.glob(P('pick-*.html')) + glob.glob(P('pick', '*.html')) + glob.glob(P('hl', '*.html')) + glob.glob(P('town-*.html')) + glob.glob(P('spot', '*.html')):
        s = open(f, encoding='utf8').read()
        h = re.search(r'<div class="dmRot"[^>]*data-name="([^"]+)" data-la="([-\d.]+)" data-lo="([-\d.]+)"', s)
        if not h: continue
        u = og_photo(html.unescape(h.group(1)), float(h.group(2)), float(h.group(3)))
        if not u: continue
        t = re.sub(r'<meta property="og:image" content="[^"]*"', '<meta property="og:image" content="%s"' % E(u), s, count=1)
        t = re.sub(r'<meta name="twitter:image" content="[^"]*"', '<meta name="twitter:image" content="%s"' % E(u), t, count=1)
        if t != s: open(f, 'w', encoding='utf8').write(t); n += 1
    return n
def run():
    global D
    D = Data()
    a = pick_pages() + other_pages(); b = highlights(); c = venue_cards() + eat_hub()
    o = og_pages(); print('dossier: %d pages show their own photo when shared' % o)
    print('dossier: %d place, town and spot pages, %d highlight cards, %d venue cards' % (a, b, c))
    return a + b + c
if __name__ == '__main__': run()
