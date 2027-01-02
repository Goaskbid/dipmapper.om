"""Curated water places from OpenStreetMap (24.9.33).
Promotes every well-documented water place in DipMapper's nightly OpenStreetMap copy (water/pre) into the curated
directory: dive centres and dive sites, boat rental, sailing, paddling and rowing clubs, surf, kite and wind spots,
wakeboard and water-ski parks, water-sports shops, marinas and bathing places. A place qualifies when it is named and
OpenStreetMap holds enough facts about it (website, phone, opening hours, operator, fee, access, …).
Each place gets a description written from those facts plus DipMapper's own context (nearest town guide, nearest
official bathing water and its EEA class, protected wetlands, other curated places close by) – nothing is invented.
Data licence: OpenStreetMap contributors, ODbL 1.0 (offered in LICENSE.txt). Runs nightly; reads local files only.
Usage: python3 _tools/curate_osm.py [root]"""
import json, os, re, sys, glob, math, time, html, hashlib, collections
R = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and __name__ == '__main__' else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = time.strftime('%Y-%m-%d')
E = lambda s: html.escape(str(s), quote=True)
INFO = ('website', 'contact:website', 'phone', 'contact:phone', 'opening_hours', 'operator', 'fee', 'description', 'addr:street',
        'email', 'contact:email', 'wheelchair', 'supervised', 'lifeguard', 'access', 'depth', 'maxdepth', 'surface', 'capacity', 'wikipedia', 'wikidata')
CAT = {  # id: (label plural, label singular, icon, colour, min facts)
    'dive-centre': ('Dive centres', 'dive centre', 'mask', '#4338ca', 2), 'dive-site': ('Dive sites', 'dive site', 'coral', '#4338ca', 0),
    'boat-rental': ('Boat rental', 'boat rental', 'ship', '#ea580c', 2), 'sailing': ('Sailing clubs and schools', 'sailing club or school', 'boat', '#ea580c', 2),
    'paddle-row': ('Canoe, kayak, SUP and rowing', 'paddling or rowing base', 'kayak', '#ea580c', 2), 'surf': ('Surf spots and schools', 'surf spot or school', 'surf', '#0891b2', 2),
    'kite-wind': ('Kite, windsurf and wing spots', 'kite, windsurf or wing spot', 'wind', '#ea580c', 1), 'wake': ('Wakeboard and water-ski', 'wakeboard or water-ski place', 'wave', '#ea580c', 2),
    'shop': ('Water-sports shops', 'water-sports shop', 'bag', '#475569', 2), 'marina': ('Marinas and harbours', 'marina', 'ship', '#ea580c', 3),
    'swim': ('Bathing places and beaches', 'bathing place', 'swim', '#0891b2', 2),
    # 24.9.36: more of DipMapper's categories
    'pool': ('Swimming pools and lidos', 'swimming pool', 'swim', '#0891b2', 2), 'waterpark': ('Water parks', 'water park', 'wave', '#0891b2', 1),
    'thermal': ('Thermal baths and hot springs', 'thermal bath or hot spring', 'spa', '#a35a14', 1), 'ice': ('Ice rinks and natural ice', 'ice rink', 'snow', '#475569', 1),
    'fish-food': ('Fish and seafood by the water', 'fish restaurant', 'bowl', '#0e7490', 1), 'water-bar': ('Beach, lake and harbour bars', 'waterfront bar', 'sunrise', '#c2410c', 1),
    'ferry': ('Ferry piers and boat departures', 'ferry pier', 'ship', '#ea580c', 1), 'slipway': ('Boat ramps and slipways', 'boat ramp', 'boat', '#ea580c', 1),
    # 24.9.51: wider spectrum – wrecks, waterfront restaurants and wildlife watching
    'wreck': ('Wrecks', 'wreck', 'ship', '#4338ca', 0), 'water-eat': ('Waterfront restaurants', 'waterfront restaurant', 'bowl', '#0e7490', 1),
    'wildlife': ('Wildlife watching', 'wildlife watching place', 'binoculars', '#6741d9', 0),
    # 24.9.53: from the world layer (water/world)
    'water-stay': ('Hotels and campsites by the water', 'place to stay by the water', 'suitcase', '#7048e8', 1), 'lighthouse': ('Lighthouses', 'lighthouse', 'flag', '#1864ab', 0),
    'waterfall': ('Waterfalls', 'waterfall', 'drop', '#1864ab', 0), 'island': ('Islands and islets', 'island', 'palm', '#2b8a3e', 0), 'aquarium': ('Aquariums and maritime museums', 'aquarium or maritime museum', 'fish', '#1864ab', 0),
    # 24.9.63: the rest of the world layer – nature, sights and access by the water
    'bay': ('Bays and coves', 'bay or cove', 'wave', '#1864ab', 0), 'cape': ('Capes and headlands', 'cape or headland', 'flag', '#1864ab', 0), 'spring': ('Springs', 'spring', 'drop', '#1864ab', 0),
    'cave': ('Sea and lake caves', 'sea or lake cave', 'eye', '#1864ab', 0), 'viewpoint': ('Viewpoints over the water', 'viewpoint over the water', 'eye', '#1864ab', 0), 'pier': ('Piers and jetties', 'pier or jetty', 'ship', '#ea580c', 0),
    'castle': ('Castles and forts by the water', 'castle or fort by the water', 'flag', '#1864ab', 0), 'fishing': ('Fishing spots', 'fishing spot', 'fish', '#0e7490', 0), 'sauna': ('Saunas by the water', 'sauna by the water', 'spa', '#a35a14', 0),
    'putin': ('Canoe put-ins and take-outs', 'canoe put-in', 'kayak', '#ea580c', 0)}
WMAP = {'bay': 'bay', 'cape': 'cape', 'spring': 'spring', 'cave': 'cave', 'viewpoint': 'viewpoint', 'pier': 'pier', 'city': 'castle', 'fishing': 'fishing', 'sauna': 'sauna', 'putin': 'putin',
        'divecentre': 'dive-centre', 'divesite': 'dive-site', 'surfschool': 'surf', 'kite': 'kite-wind', 'paddlehire': 'paddle-row', 'paddleclub': 'paddle-row', 'watersports': 'shop', 'boathire': 'boat-rental',
        'sailing': 'sailing', 'cablepark': 'wake', 'waterpark': 'waterpark', 'marina': 'marina', 'slipway': 'slipway', 'ferry': 'ferry', 'fish': 'fish-food', 'beachbar': 'water-bar', 'birdhide': 'wildlife', 'boattour': 'wildlife', 'lighthouse': 'lighthouse', 'waterfall': 'waterfall', 'island': 'island', 'aquarium': 'aquarium', 'maritime': 'aquarium',
        'hotel': 'water-stay', 'guesthouse': 'water-stay', 'hostel': 'water-stay', 'camp': 'water-stay', 'restaurant': 'water-eat', 'cafe': 'water-eat', 'snack': 'water-eat', 'icecream': 'water-eat', 'bar': 'water-bar', 'pub': 'water-bar', 'beergarden': 'water-bar'}
# 24.9.63: quantity AND quality – every named water place is listed; only food, drink and stays still need a fact
#          (and, from the world layer, must be within 150 m of the water). Order and card depth follow the facts.
def MINF(c): return 1 if c in ('water-eat', 'water-bar', 'water-stay', 'shop', 'fish-food') else 0
def cat_of(t):
    a, l, sp, sh = t.get('amenity'), t.get('leisure'), t.get('sport', ''), t.get('shop')
    if t.get('historic') == 'wreck' or t.get('seamark:type') == 'wreck': return 'wreck'
    if l == 'bird_hide' or (t.get('tourism') in ('attraction', 'viewpoint', 'information') and WILD.search(t.get('name', ''))): return 'wildlife'
    if a in ('restaurant', 'fast_food', 'bar', 'pub', 'cafe', 'biergarten'):
        if FISH.search(t.get('cuisine', '')): return 'fish-food'
        if (WATERFRONT.search(t.get('name', '')) or t.get('dm:water')) and not sp: return 'water-eat' if a in ('restaurant', 'fast_food') else 'water-bar'
    if a == 'dive_centre' or sh == 'scuba_diving': return 'dive-centre'
    if 'scuba_diving' in sp or 'free_diving' in sp:
        return 'dive-centre' if (sh or a or t.get('club') or t.get('office') or t.get('addr:street') or t.get('opening_hours')) else 'dive-site'
    if a == 'boat_rental': return 'boat-rental'
    if sh in ('water_sports', 'surf', 'kite', 'boat'): return 'shop'
    if any(x in sp for x in ('kitesurf', 'kiteboard', 'windsurf', 'wingfoil')): return 'kite-wind'
    if 'surfing' in sp: return 'surf'
    if 'sailing' in sp: return 'sailing'
    if any(x in sp for x in ('canoe', 'kayak', 'rowing', 'paddle', 'raft', 'stand_up')): return 'paddle-row'
    if any(x in sp for x in ('water_ski', 'wakeboard')): return 'wake'
    if l == 'water_park': return 'waterpark'
    # 25.1.3: "bad"/"bains" alone mean bath, not hot spring – Strandbad, Flussbad, Frauenbad were filed as thermal baths "fed by warm water"
    if t.get('natural') == 'hot_spring' or t.get('bath:type') in ('thermal', 'onsen', 'hot_spring') or (a == 'public_bath' and re.search(r'(?i)therm|terme|termal|spa\b|onsen|hot spring|bains? chauds?|bains thermaux|heilbad|kurbad|solbad|lázně|lazne|kupel|fürdő|furdo|hamam|hammam|آبگرم|گوگرد', t.get('name', ''))): return 'thermal'
    if a == 'public_bath':
        if l == 'swimming_pool' or 'swimming' in sp or re.search(r'(?i)hallenbad|schwimmbad|schwimmhalle|piscine|pool|lehrschwimm', t.get('name', '')): return 'pool'
        return 'swim'   # lake, river and sea baths (Strandbad, Seebad, Flussbad, Badi, havsbad, lido) – kept in the directory as places to swim
    if l == 'ice_rink' or 'ice_skating' in sp: return 'ice'
    if a == 'ferry_terminal': return 'ferry'
    if l == 'slipway': return 'slipway'
    if l == 'swimming_pool' or (l == 'sports_centre' and 'swimming' in sp): return 'pool'
    if l == 'marina': return 'marina'
    if l in ('beach_resort', 'bathing_place', 'swimming_area') or t.get('natural') == 'beach' or 'swimming' in sp: return 'swim'
    return None
FISH = re.compile(r'(?i)seafood|fish|sushi|oyster|lobster|crab|poke')
WATERFRONT = re.compile(r'(?i)\b(beach|plage|playa|praia|spiaggia|strand|lido|marina|harbou?r|hafen|porto|seeterrasse|seebad|seeblick|lakeside|lakeview|lakefront|seaside|seafront|waterfront|riverside|riverfront|pier|quay|quai|wharf|bootshaus|boathouse|chiringuito|beach ?club|beach ?bar|strandbar|strandcaf[eé]|bord de mer|bord du lac|am see|au lac|al mare|sul lago|lungomare)\b')
WILD = re.compile(r'(?i)whale|dolphin|seal|sea lion|turtle|manatee|orca|puffin|penguin|bird ?(hide|watch|observ)|vogel(beobachtung|warte|turm)|observatoire|wildlife|crocodile|flamingo|otter')
def km(a, b, c, d):
    p = math.pi / 180; x = math.sin((c - a) * p / 2); y = math.sin((d - b) * p / 2)
    return 12742 * math.asin(math.sqrt(x * x + math.cos(a * p) * math.cos(c * p) * y * y))
def slug(s): return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', s.lower())).strip('-')[:60]
DAYS = {'Mo': 'Mon', 'Tu': 'Tue', 'We': 'Wed', 'Th': 'Thu', 'Fr': 'Fri', 'Sa': 'Sat', 'Su': 'Sun', 'PH': 'public holidays', 'off': 'closed'}
MON = {'Jan': 'Jan', 'Feb': 'Feb', 'Mar': 'Mar', 'Apr': 'Apr', 'May': 'May', 'Jun': 'Jun', 'Jul': 'Jul', 'Aug': 'Aug', 'Sep': 'Sep', 'Oct': 'Oct', 'Nov': 'Nov', 'Dec': 'Dec'}
def hours(oh):
    if oh.strip() == '24/7': return 'open around the clock'
    s = re.sub(r'\b(Mo|Tu|We|Th|Fr|Sa|Su|PH|off)\b', lambda m: DAYS[m.group(1)], oh)
    s = s.replace('-', '–').replace(';', ';').replace(',', ', ')
    return re.sub(r'\s+', ' ', s)[:160]
def phone(p): return p.split(';')[0].strip()
def web(t):
    w = (t.get('website') or t.get('contact:website') or '').split(';')[0].strip()
    if w and not w.startswith('http'): w = 'https://' + w
    return w if re.match(r'^https?://[^\s"<>]+$', w) else ''
def pick(key, opts): return opts[int(hashlib.md5(key.encode()).hexdigest(), 16) % len(opts)]
try: PHOTOS = json.load(open(os.path.join(R, 'water', 'cur', 'photos.json'), encoding='utf8')).get('p', {})
except Exception: PHOTOS = {}
try: INTROS = json.load(open(os.path.join(R, '_tools', 'curated', 'intros.json'), encoding='utf8'))
except Exception: INTROS = {}
def load_geo():
    p = os.path.join(R, '_tools', 'curated', 'geo.json')
    try: return p, json.load(open(p))
    except Exception: return p, {}
_CCN = None
def country_name(cc):
    """24.9.58: names come from a table in the repository first, so page addresses never depend on an optional package (on 23 Dec the nightly ran without it and renamed 767 pages to country codes)."""
    global _CCN
    if _CCN is None:
        try: _CCN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cc_names.json'), encoding='utf8'))
        except Exception: _CCN = {}
    if cc.upper() in _CCN: return _CCN[cc.upper()]
    try:
        import pycountry; c = pycountry.countries.get(alpha_2=cc.upper()); return getattr(c, 'common_name', None) or c.name
    except Exception: return cc.upper()
CN_FIX = {'Russian Federation': 'Russia', 'Korea, Republic of': 'South Korea', 'Viet Nam': 'Vietnam', 'Türkiye': 'Turkey', 'Iran, Islamic Republic of': 'Iran', 'Taiwan, Province of China': 'Taiwan'}
def build():
    G_path, G = load_geo()
    rows = {}
    for f in glob.glob(os.path.join(R, 'water', 'pre', '*', '*.json')):
        try: es = json.load(open(f)).get('e', [])
        except Exception: continue
        for e in es:
            if len(e) < 5: continue
            t = e[4] or {}; n = (t.get('name') or '').strip()
            if not n or len(n) < 3: continue
            c = cat_of(t)
            if not c: continue
            facts = sum(1 for i in INFO if t.get(i))
            if facts < MINF(c): continue
            rid = e[0][0] + str(e[1])
            rows[rid] = {'id': rid, 'c': c, 'n': n[:90], 'la': round(e[2], 5), 'lo': round(e[3], 5), 't': {k: v for k, v in t.items() if k in INFO or k in ('sport', 'amenity', 'leisure', 'shop', 'natural', 'shower', 'toilets', 'drinking_water', 'nudism', 'club', 'cuisine', 'outdoor_seating', 'historic', 'seamark:type', 'tourism', 'wreck:type', 'wreck:date_sunk', 'seamark:wreck:category', 'wreck:visible_at_low_tide', 'wreck:visible_at_high_tide', 'reservation')}, 'facts': facts}
    # 24.9.39: fish restaurants and waterfront bars from the town venue files (water/osm – every venue there is within sight of water)
    WK = {'beach': 'on the beach', 'lake': 'by the lake', 'river': 'on the river', 'harbour': 'on the harbour', 'sea': 'by the sea', 'coast': 'on the coast', 'marina': 'at the marina'}
    for f in glob.glob(os.path.join(R, 'water', 'osm', '*.json')):
        try: d = json.load(open(f, encoding='utf8'))
        except Exception: continue
        for grp, c in (('fish', 'fish-food'), ('bars', 'water-bar'), ('food', None)):
            for v in d.get(grp, []):
                t = dict(v.get('tags') or {}); n = (t.get('name') or '').strip()
                if not n or len(n) < 3 or v.get('lat') is None: continue
                cc = c or ('fish-food' if re.search(r'fish|seafood|sushi|oyster', t.get('cuisine', '')) else 'water-bar' if t.get('amenity') in ('bar', 'pub', 'biergarten', 'cafe') else None)
                if not cc: continue
                rid = v.get('type', 'node')[0] + str(v.get('id'))
                if rid in rows: continue
                t['dm:near'] = WK.get(t.get('dm:water', ''), '')
                rows[rid] = {'id': rid, 'c': cc, 'n': n[:90], 'la': round(v['lat'], 5), 'lo': round(v['lon'], 5), 't': t, 'facts': sum(1 for i in INFO if t.get(i))}
    # 24.9.53: the world layer – named places by the water get a directory entry with a written description
    for f in glob.glob(os.path.join(R, 'water', 'world', '*', '*.json')):
        try: es = json.load(open(f, encoding='utf8')).get('e', [])
        except Exception: continue
        for x in es:
            c = WMAP.get(x[0]); n = (x[1] or '').strip()
            if not c or len(n) < 3: continue
            if c in ('water-eat', 'water-bar', 'water-stay') and not (0 <= x[4] <= 150): continue
            rid = x[10] if x[10][:1] in 'nwr' else ''
            if not rid or rid in rows: continue
            t = {'name': n}
            if x[7]: t['opening_hours'] = x[7]
            if x[8]: t['website'] = x[8]
            if x[11]: t['cuisine'] = x[11]
            if 'o' in x[9]: t['outdoor_seating'] = 'yes'
            if 'w' in x[9]: t['wheelchair'] = 'yes'
            if x[12]: t['wikidata'] = x[12]
            wp = (x[5] or '').split('|')
            if 0 <= x[4] <= 1000 and wp[0]: t['dm:near'] = ('right at %s' if x[4] < 60 else '%d m from %%s' % x[4]) % ('%s (%s)' % (wp[0], wp[1]) if len(wp) > 1 else wp[0])
            rows[rid] = {'id': rid, 'c': c, 'n': n[:90], 'la': x[2], 'lo': x[3], 't': t, 'facts': sum(1 for i in INFO if t.get(i))}
    # 24.9.35: worldwide catalogues (water/cur/world-*.json, weekly Overpass by sport) – the same rules, so every continent fills at once
    for f in glob.glob(os.path.join(R, 'water', 'cur', 'world-*.json')):
        try: es = json.load(open(f)).get('e', [])
        except Exception: continue
        for rid, la, lo, t in es:
            if rid in rows: continue
            n = (t.get('name') or '').strip(); c = cat_of(t)
            if not n or len(n) < 3 or not c: continue
            facts = sum(1 for i in INFO if t.get(i))
            if facts < MINF(c): continue
            rows[rid] = {'id': rid, 'c': c, 'n': n[:90], 'la': la, 'lo': lo, 't': t, 'facts': facts}
    # countries: offline GeoNames lookup (reverse_geocoder, CC BY) cached per place so the nightly job needs no extra package
    todo = [r for r in rows.values() if r['id'] not in G]
    if todo:
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import rgload; rg = rgload.load()
            res = rg.search([(r['la'], r['lo']) for r in todo], mode=1)
            for r, g in zip(todo, res): G[r['id']] = [g['cc'].lower(), g['name'].split(' (')[0].split(' / ')[0], g.get('admin1', '')]
        except Exception as ex:
            print('curate: offline geocoder missing, new places wait for the next run with it –', str(ex)[:60])
    os.makedirs(os.path.dirname(G_path), exist_ok=True); json.dump(G, open(G_path, 'w'), ensure_ascii=False, separators=(',', ':'))
    for r in list(rows.values()):
        g = G.get(r['id'])
        if not g: rows.pop(r['id']); continue
        r['cc'], r['town'], r['adm'] = g
    # duplicates: same name within 300 m → keep the richer one
    byn = collections.defaultdict(list)
    for r in rows.values(): byn[slug(r['n'])].append(r)
    for L in byn.values():
        L.sort(key=lambda r: -r['facts'])
        for i, a in enumerate(L):
            for b in L[:i]:
                if b['id'] in rows and a['id'] in rows and km(a['la'], a['lo'], b['la'], b['lo']) < 0.3: rows.pop(a['id'], None)
    return list(rows.values())
def context():
    NI = json.load(open(os.path.join(R, 'near-index.json')))
    towns = NI.get('towns', [])
    ram = json.load(open(os.path.join(R, 'water', 'ramsar.json')))['p']
    eea = {}
    def bw(cc):
        if cc not in eea:
            try: eea[cc] = [p for p in json.load(open(os.path.join(R, 'water', 'cc', cc + '.json')))['p'] if p[2] == 'b']
            except Exception: eea[cc] = []
        return eea[cc]
    return towns, ram, bw
QUAL = {'E': 'excellent', 'G': 'good', 'S': 'sufficient', 'P': 'poor'}
ACT = {'scuba_diving': 'scuba diving', 'free_diving': 'freediving', 'canoe': 'canoeing', 'kayak': 'kayaking', 'rowing': 'rowing', 'sailing': 'sailing', 'surfing': 'surfing', 'kitesurfing': 'kitesurfing',
       'windsurfing': 'windsurfing', 'wingfoil': 'wing foiling', 'water_ski': 'water-skiing', 'wakeboarding': 'wakeboarding', 'swimming': 'swimming', 'stand_up_paddleboarding': 'stand-up paddling', 'paddle': 'paddling', 'raft': 'rafting', 'rafting': 'rafting', 'hydrospeed': 'hydrospeed'}
KTIP = {
    # 24.9.63: tips for the world-layer kinds
    'bay': ['Bays are calmest when the wind blows off the land; with an onshore wind, waves and floating weed collect on the beach.', 'In a bay with boats moored, swim close to shore and away from the mooring field.', 'Small coves are often reached on foot only – check the path before carrying gear down.', 'Water in an enclosed bay warms faster in summer than the open sea.'],
    'cape': ['Headlands catch the wind and the current: the water just off a cape is rarely the place to swim.', 'Capes are some of the best places to watch for dolphins, whales and seabirds passing along the coast.', 'Cliff edges on headlands crumble – keep back from the edge, especially after rain.', 'Sunrise or sunset from a cape is often the best light of the day on that coast.'],
    'spring': ['Spring water is not automatically safe to drink – only where it is signed as drinking water.', 'Springs keep the same temperature all year, which is why they feel cold in summer and warm in winter.', 'Many springs are protected sources: no washing, soap or swimming in the basin.', 'Karst springs swell quickly after heavy rain and can turn brown for a day or two.'],
    'cave': ['Sea caves are entered at calm sea and falling tide only; swell can fill them in seconds.', 'Never enter a water cave without a light and someone outside who knows you are in.', 'Bats roost in many caves – keep noise and light low, and stay out in their breeding season where signed.', 'Many caves are on private land or in reserves: check access first.'],
    'viewpoint': ['The best light over water is in the hour after sunrise and before sunset.', 'Viewpoints are good places to read the water before you go in: wind lines, currents and boat traffic show from above.', 'Mornings are usually clearer than afternoons on hot days, before haze builds.', 'Bring binoculars: from a high point you often spot birds, seals or dolphins that you miss at the shore.'],
    'pier': ['Jumping from piers is banned in many towns – look for the signs, and never jump where boats come in.', 'Piers are a classic place to fish without a boat; local rules on licences still apply.', 'At low tide check the depth under a pier before you jump or dive.', 'Swell breaking under a pier makes the water near the pillars dangerous.'],
    'castle': ['Castles by the water often have a small harbour or bathing place below the walls.', 'Many water castles close in winter or open only at weekends – check the season before you travel.', 'Moats and castle harbours are not for swimming unless signed.', 'The view back to a water castle is often best from the water – a boat trip or a paddle along the walls.'],
    'fishing': ['Almost everywhere a fishing licence or day ticket is required, sold locally or online; on the sea, rules vary by country.', 'Closed seasons and minimum sizes protect spawning fish – check them for the species you target.', 'Take all line and hooks home: lost line kills birds and other animals.', 'Fishing near bathing places and harbour entrances is often banned in summer.'],
    'sauna': ['Cool off slowly: get in the water feet first, and keep it short after a hot round.', 'In winter, ice holes at sauna places are kept open – stay at the ladder and never swim under the ice.', 'Drink water between rounds; alcohol and saunas do not mix.', 'Many lake saunas are booked by the hour – reserve ahead for weekends.'],
    'putin': ['Check the water level and the next weir or rapid before you launch – the put-in is the last easy place to change your mind.', 'Plan the take-out first and leave a car or bike there, or use a shuttle.', 'Wear a buoyancy aid on rivers; cold water is the main risk, even in summer.', 'Respect closed zones for birds in spring – many rivers have seasonal paddling bans.'],
 'fish-food': ['Ask what came in today – the best fish by the water is usually whatever is not on the printed menu.', 'Tables by the water go first at sunset; book or come early on summer evenings.', 'Whole fish is often priced by weight – ask before ordering so the bill holds no surprise.', 'Kitchens in small harbour places can close between lunch and dinner; check the hours before a long walk.'],
 'water-bar': ['Sunset is the busy hour; come a little earlier for a table at the front.', 'Many bars by the water are seasonal and close in winter or in bad weather.', 'Swimwear is fine at some beach bars and not at others – a shirt solves it either way.', 'Ask about music nights and events; waterfront bars often host them in season.'],  # 24.9.39: what to expect at each kind of place – general and true, one or two per card, varied by place
 'dive-centre': ['Most centres ask for your certification card and logbook, and a refresher dive if your last one was a while ago.', 'Book the boat dives a day ahead in season; shore dives and courses are often easier to fit in at short notice.', 'Ask which sites suit the day’s wind and visibility – the crew knows where the water is clearest right now.', 'Rental kit is usually available, but a mask that fits your own face makes every dive better.'],
 'dive-site': ['Conditions change with wind, swell and tide; plan the dive with someone who knows the site that week.', 'Dive with a buddy and a surface marker buoy where boats pass – entry points are not always closed to traffic.', 'Look but do not touch: corals, sponges and seagrass recover slowly from a careless fin.', 'Visibility is often best in the morning, before wind stirs up the water.'],
 'boat-rental': ['Many small boats need no licence; larger engines do. Ask what yours needs before you set off.', 'Check the forecast and the time you have to be back – the wind usually picks up in the afternoon.', 'Life jackets come with the boat; wear them, especially with children aboard.', 'Booking ahead pays off on summer weekends, when the best boats go early.'],
 'sailing': ['Clubs and schools often offer taster sessions, so a first day on the water need not mean a full course.', 'Light morning winds suit beginners; stronger afternoon breezes are when the experienced crews head out.', 'Ask about guest moorings and club racing evenings – visitors are often welcome to crew.', 'Bring soft-soled shoes, a windproof layer and sun protection, even on a cloudy day.'],
 'paddle-row': ['Calm mornings are the paddler’s friend; wind and boat traffic tend to build later in the day.', 'Hire bases usually provide a buoyancy aid – keep it on, even close to shore.', 'Stay clear of weirs, dams and busy shipping lanes; ask locally for a safe route.', 'A dry bag for your phone and keys turns a wet surprise into a non-event.'],
 'surf': ['Waves change with swell, wind and tide – check a forecast and watch the break for a while before paddling out.', 'Beginners do best on smaller days in the white water, with a soft board and a lesson.', 'Respect the line-up: the surfer closest to the peak has the wave.', 'Rip currents run out where waves are not breaking; surf schools use them – swimmers should avoid them.'],
 'kite-wind': ['Wind direction matters more than strength here: side-shore winds are the safest for most riders.', 'Launch and land in the marked zone and give swimmers plenty of room.', 'If you are learning, book a school – they know the local rules, shallows and gusts.', 'Gusty, offshore days are for watching from the beach, not for going out.'],
 'wake': ['Cable parks run sessions by the hour; beginners usually start on the slow, straight cable.', 'Helmet and impact vest are standard – rent them if you have none.', 'Morning sessions are often quieter and the water calmer.', 'Watching the regulars for ten minutes teaches more than any instructions on the dock.'],
 'shop': ['Shops near the water often rent as well as sell – a good way to try gear before buying.', 'Ask the staff about local conditions; they hear every day where the water was good.', 'Repairs, wax, spare fins and leashes are the things you only miss when you are already at the beach.', 'Opening hours can be seasonal; out of season, call before making a special trip.'],
 'marina': ['Marinas are the place for harbour cruises, skippered day trips and boats for hire.', 'Visitor berths fill up fast in summer; skippers should call the harbour office ahead.', 'Evening is when a marina comes alive, with crews back in and dinner on the quay.', 'Swimming inside a marina is usually not allowed – the nearest beach is rarely far.'],
 'swim': ['Water quality and temperature change through the season; after heavy rain, give it a day or two before swimming.', 'Swim where others swim and where you can see the bottom near the entry – the safest spot is usually the obvious one.', 'Early morning is the quiet hour, with the calmest water and the clearest view.', 'Bring water shoes if the shore is rocky or covered in shells.'],
 'pool': ['Public pools often keep set times for lanes, families and courses – check before you go.', 'Outdoor pools have short seasons in cooler countries; indoor ones run all year.', 'Lunchtime and weekday evenings are when lap swimmers come; mornings at weekends belong to families.', 'Bring a padlock coin and flip-flops – most changing areas expect both.'],
 'waterpark': ['Water parks are busiest on hot weekends and school holidays; weekday mornings are the calmest.', 'Many slides have height limits for children – check before promising a ride.', 'Online tickets are often cheaper and skip the queue at the gate.', 'Sun cream wears off quickly on slides; reapply at every break.'],
 'thermal': ['Warm water works best with breaks – drink water and step out to cool down from time to time.', 'Mineral water can tarnish silver; leave jewellery in the locker.', 'Cold, grey days are when warm pools feel best – and often when they are busiest.', 'Many thermal baths have quiet zones and sauna areas with their own rules and prices.'],
 'ice': ['Rinks usually rent skates; thick socks make rental boots far more comfortable.', 'Public sessions alternate with hockey and figure skating, so check the timetable.', 'Natural ice is only safe where it is officially opened – never step onto it unchecked.', 'Gloves help more than you think, especially for the first few laps.'],
 'ferry': ['Ferries are a cheap way to see a lake or coast from the water – often the best sightseeing boat in town.', 'Timetables thin out in winter and late in the evening; check the last connection back.', 'Sit on the open deck for the views and the wind in your face.', 'Bikes are usually allowed on board, sometimes for a small extra fare.'],
 'slipway': ['Check the ramp at low water before launching – algae and steep drops catch people out.', 'Some slipways charge a launch fee or need a permit; ask at the harbour office.', 'Leave space for others: rig and prepare the boat away from the ramp.', 'Parking for the car and trailer is often the real bottleneck on busy days.']}
MOREK = {'fish-food': ['Grilled whole fish, a squeeze of lemon and a view of the boats is the classic order; ask how it is cooked best today.', 'Seafood platters are made for sharing; one between two is often enough.', 'Lunch is often cheaper than dinner and the light on the water is better.', 'Tell the waiter about allergies early – shellfish stocks turn up in unexpected dishes.'], 'water-bar': ['Happy hours often line up with sunset; ask at the bar.', 'Bring cash for small beach bars – not every hut takes cards.', 'Loungers in front of a beach bar may be part of a deal with a drink; ask before you settle.', 'On windy days the sheltered side of the terrace is worth the walk.'], 'dive-centre': ['Good centres brief every dive properly and ask about your experience – take that as a good sign, not a hassle.', 'Nitrox, private guides and photo courses are worth asking about if you dive a lot.', 'Leave 24 hours between your last dive and a flight.', 'Many centres offer a first “try dive” in a pool or shallow bay for complete beginners.'], 'dive-site': ['Mark the entry and exit points before you go in; currents can make the way back longer.', 'A torch shows colours that daylight filters out below ten metres.', 'Night dives at a familiar site reveal a completely different crowd of animals.', 'Respect local rules on anchoring and buoys – they protect the reef you came to see.'], 'boat-rental': ['Ask for a short chart briefing: shallows, no-go zones and the best bays to anchor.', 'Fuel is often charged separately; ask how it is measured at return.', 'A cool box with water and lunch turns a boat hour into a whole day.', 'Electric boats are quiet and need no licence on many lakes – ideal for families.'], 'sailing': ['Summer camps for children are often booked out early in the year.', 'Some clubs welcome visitors at weekend races – a fine way to learn from experienced crews.', 'Charter a boat with a skipper if you want the experience without the responsibility.', 'Gloves save your hands on the first long day with ropes.'], 'paddle-row': ['Paddle into the wind first, so the way back is easier when you are tired.', 'Sunscreen on the backs of your hands and knees – they burn first on the water.', 'Guided sunset tours are the gentlest introduction for first-timers.', 'Many bases store your own board or kayak for a seasonal fee.'], 'surf': ['Check the tide: some breaks only work at mid or high tide.', 'Lessons usually include board and wetsuit, so you can travel light.', 'Respect locals and take turns; a friendly greeting in the water goes a long way.', 'Wax, leash, sun cream – the three things beginners forget most often.'], 'kite-wind': ['Thermal winds often build in the afternoon on lakes and coasts; mornings are for setting up.', 'A buddy on the beach is worth more than any safety gadget.', 'Third-party insurance is required at many spots and clubs.', 'Watch the clouds: a dark line on the horizon means a squall and changing wind.'], 'wake': ['Kids’ sessions and beginner hours are often cheaper.', 'Bring a towel and a change of clothes – you will fall in, everyone does.', 'Two-tower cables are easier for beginners than full-size systems.', 'Watching from the terrace is half the fun for friends who do not ride.'], 'shop': ['Local shops know which spots are working this week – ask.', 'End-of-season sales bring good prices on boards and suits.', 'Rental before buying saves money on gear that does not suit you.', 'Fin and leash repairs are often done on the spot.'], 'marina': ['Restaurants on the quay change menus with the catch; ask for the dish of the day.', 'A harbour walk at night with lights on the water is free entertainment.', 'Ferry and excursion boats often leave from the same quays.', 'Ask the harbour office about guest berths, fuel and the weather report.'], 'swim': ['Do not swim out alone in cold water; it takes strength faster than you think.', 'In late summer, warm still water can grow blue-green algae – if the water looks like pea soup, stay out.', 'A bright swim cap makes you easy to see for boats and paddlers.', 'Leave valuables at home – an open lawn by the water has no lockers.'], 'pool': ['Lane lines are sorted by speed; choose the one that fits you.', 'Many pools sell season cards that pay off after a few visits.', 'Saunas inside pools often have separate entry and their own rules.', 'Outdoor pools often close early on cool or stormy days.'], 'waterpark': ['Bring a waterproof pouch for your locker key and phone.', 'Arrive at opening time and do the biggest slides first, before queues form.', 'Food inside parks is pricey; check whether you may bring your own.', 'Swim nappies are compulsory for small children in most parks.'], 'thermal': ['Short soaks with breaks are better for your circulation than one long session.', 'Robes and towels can usually be rented, but your own are more comfortable.', 'Evening hours with lights and fewer families are the calmest.', 'Check whether swimwear or nudity is the rule in sauna areas.'], 'ice': ['Lessons for beginners are often offered on weekend mornings.', 'Children’s helmets are a good idea on busy rinks.', 'Outdoor rinks close in thaw weather; check before setting off.', 'Hot drinks at the rinkside café are part of the ritual.'], 'ferry': ['Arrive a few minutes early on summer weekends; boats fill up.', 'Some routes have a faster boat and a slower, more scenic one.', 'Tickets are often cheaper as part of a day pass for local transport.', 'Watch the docking manoeuvre – a small show of skill every time.'], 'slipway': ['Rinse the trailer after salt water to save it from rust.', 'A helper to guide you while reversing makes it twice as easy.', 'Check depth at the end of the ramp before launching heavier boats.', 'Respect quiet hours near houses when launching early in the morning.']}
for _k, _v in MOREK.items(): KTIP[_k] = KTIP[_k] + _v
PAGE_TIPS = set()   # 24.9.78: a tip is said once per page, never on card after card
def ktip(r, n=1):
    L = KTIP.get(r['c'], [])
    if not L: return []
    h = 0
    for ch in r['id']: h = (h * 31 + ord(ch)) & 0xffffffff
    step = 1 + 2 * ((h >> 7) % 3)  # odd step: never repeats a tip within one card (pools of 8)
    return list(dict.fromkeys(L[(h + i * step) % len(L)] for i in range(min(n, len(L)))))
def describe(r, towns, ram, bw, near_same):
    t, c, n = r['t'], r['c'], r['n']
    where = ', '.join(x for x in dict.fromkeys((r['town'], r['adm'])) if x) or 'this area'   # 24.9.78: never "in , Region"
    lead = {
        'dive-centre': pick(r['id'], ['%s is a dive centre in %s.', '%s runs dives and courses from %s.', 'Divers heading out around %s can book with %s.']),
        'dive-site': pick(r['id'], ['%s is a mapped dive site near %s.', 'Divers enter the water at %s, close to %s.', '%s is one of the dive entries around %s.']),
        'boat-rental': pick(r['id'], ['%s hires out boats in %s.', 'At %s in %s you can rent a boat.', 'Boats can be hired from %s, %s.']),
        'sailing': pick(r['id'], ['%s is a sailing base in %s.', 'Sailors meet at %s in %s.', '%s, in %s, is a sailing club or school.']),
        'paddle-row': pick(r['id'], ['%s is a paddling and rowing base in %s.', 'Paddlers and rowers start from %s in %s.', '%s in %s is set up for boats you paddle or row.']),
        'surf': pick(r['id'], ['%s is a surf spot or school near %s.', 'Surfers head to %s near %s.', '%s is on the surf map around %s.']),
        'kite-wind': pick(r['id'], ['%s is a kite, windsurf or wing spot near %s.', 'Riders launch at %s near %s.', '%s is a wind-sports spot close to %s.']),
        'wake': pick(r['id'], ['%s offers wakeboarding or water-skiing in %s.', 'At %s in %s you can ride behind a boat or a cable.', '%s is a wake and ski spot in %s.']),
        'shop': pick(r['id'], ['%s is a water-sports shop in %s.', 'Gear for the water: %s in %s.', '%s sells water-sports equipment in %s.']),
        'marina': pick(r['id'], ['%s is a marina in %s.', 'Boats berth at %s in %s.', '%s is a harbour for leisure boats in %s.']),
        'swim': pick(r['id'], ['%s is a place to swim in %s.', 'You can swim at %s in %s.', '%s is a bathing place in %s.']),
        'pool': pick(r['id'], ['%s is a swimming pool in %s.', '%s is a pool for lengths in %s.', '%s, in %s, is a pool you can swim in.']),
        'waterpark': pick(r['id'], ['%s is a water park in %s.', '%s offers slides and pools in %s.', '%s, in %s, is a water park.']),
        'thermal': pick(r['id'], ['%s is a thermal bath or hot spring in %s.', '%s offers warm water in %s.', '%s, near %s, is fed by warm water.']),
        'ice': pick(r['id'], ['%s is an ice rink in %s.', 'You can skate at %s in %s.', '%s, in %s, is a place to skate.']),
        'fish-food': pick(r['id'], ['%s serves fish and seafood in %s.', 'For the day’s catch in %s, try %s.', '%s, in %s, puts fish on the menu within sight of the water.']),
        'water-bar': pick(r['id'], ['%s is a bar by the water in %s.', 'Drinks with a view of the water: %s in %s.', '%s, in %s, is a place for a drink close to the water.']),
        'ferry': pick(r['id'], ['%s is a ferry pier in %s.', 'Boats leave from %s in %s.', '%s, in %s, is a departure point for boats.']),
        'slipway': pick(r['id'], ['%s is a boat ramp in %s.', 'Boats go into the water at %s in %s.', '%s, in %s, is a slipway.']),
        'wreck': pick(r['id'], ['%s is a mapped wreck near %s.', 'The wreck of %s lies off %s.', '%s is a wreck on the charts near %s.']),
        'water-eat': pick(r['id'], ['%s is a restaurant by the water in %s.', 'For a meal with a view of the water in %s, there is %s.', '%s, in %s, serves food close to the water.']),
        'wildlife': pick(r['id'], ['%s is a place to watch wildlife near %s.', 'Wildlife watchers stop at %s near %s.', '%s, near %s, is set up for watching animals.']),
        'water-stay': pick(r['id'], ['%s is a place to stay by the water in %s.', 'For a bed close to the water in %s, there is %s.', '%s, in %s, puts you a short walk from the water.']),
        'lighthouse': pick(r['id'], ['%s is a lighthouse near %s.', 'The light of %s marks the coast near %s.', '%s stands on the shore near %s.']),
        'waterfall': pick(r['id'], ['%s is a waterfall near %s.', 'Water drops over %s near %s.', '%s, near %s, is a mapped waterfall.']),
        'island': pick(r['id'], ['%s is an island off %s.', 'Off %s lies %s.', '%s is an island near %s.']),
        'aquarium': pick(r['id'], ['%s shows life under water in %s.', 'For the sea indoors in %s, visit %s.', '%s, in %s, is about the sea and its ships.']),
        'bay': pick(r['id'], ['%s is a bay on the shore near %s.', '%s opens to the water near %s.', '%s, near %s, is a sheltered bay or cove.']),
        'cape': pick(r['id'], ['%s is a headland near %s.', '%s pushes out into the water near %s.', '%s, near %s, is a cape with open views.']),
        'spring': pick(r['id'], ['%s is a spring near %s.', 'Water rises from the ground at %s near %s.', '%s, near %s, is a mapped spring.']),
        'cave': pick(r['id'], ['%s is a cave at the water near %s.', '%s opens into the rock near %s.', '%s, near %s, is a sea or lake cave.']),
        'viewpoint': pick(r['id'], ['%s is a viewpoint over the water near %s.', 'The view from %s takes in the water near %s.', '%s, near %s, is a lookout above the water.']),
        'pier': pick(r['id'], ['%s is a pier or jetty in %s.', '%s reaches out over the water in %s.', '%s, in %s, is a pier you can walk out on.']),
        'castle': pick(r['id'], ['%s is a castle or fort by the water near %s.', '%s guards the shore near %s.', '%s, near %s, is a fortification on the water.']),
        'fishing': pick(r['id'], ['%s is a fishing spot near %s.', 'Anglers cast from %s near %s.', '%s, near %s, is a mapped fishing place.']),
        'sauna': pick(r['id'], ['%s is a sauna by the water in %s.', 'Sweat, then jump in: %s in %s.', '%s, in %s, is a sauna close to the water.']),
        'putin': pick(r['id'], ['%s is a put-in for canoes and kayaks near %s.', 'Paddlers launch at %s near %s.', '%s, near %s, is a canoe put-in or take-out.'])}[c]
    sw = lead.startswith('Divers heading') or lead.startswith('For the day') or lead.startswith('For a meal') or lead.startswith('For a bed') or lead.startswith('Off ') or lead.startswith('For the sea')
    s = [lead.replace('%s', '{A}', 1).replace('%s', '{B}', 1).format(A=where if sw else n, B=n if sw else where)]
    if t.get('dm:near'): s.append('It sits %s.' % t['dm:near'])
    if c == 'wreck':
        wt = t.get('wreck:type') or t.get('seamark:wreck:category') or ''
        if wt: s.append('Charted as: %s.' % wt.replace('_', ' ').replace('dangerous', 'a dangerous wreck').replace('non-a dangerous', 'a non-dangerous wreck'))
        if t.get('wreck:date_sunk') and re.match(r'^\d{4}', t['wreck:date_sunk']): s.append('It sank in %s.' % t['wreck:date_sunk'][:4])
        if t.get('wreck:visible_at_low_tide') == 'yes' or t.get('wreck:visible_at_high_tide') == 'yes': s.append('Parts of it show above the water at low tide, so it can be seen without diving.')
        s.append('Diving wrecks takes training and often a permit; many are protected sites and nothing may be taken.')
    if c in ('dive-site', 'wreck') and t.get('dm:dc'): s.append('Nearest dive centre in this directory: %s.' % t['dm:dc'])
    if c == 'wildlife': s.append('Keep your distance, stay quiet and on the paths – animals that are disturbed leave.')
    if t.get('cuisine'): s.append('Kitchen: %s.' % ', '.join(x.strip().replace('_', ' ') for x in t['cuisine'].split(';')[:3]))
    if t.get('outdoor_seating') == 'yes': s.append('There are tables outside.')
    if t.get('dm:parking'): s.append('Nearest parking: %s.' % t['dm:parking'])
    extra_tips = ktip(r, 2 if r.get('facts', 0) >= 4 else 3)
    acts = [ACT[a.strip()] for a in re.split(r'[;,]', t.get('sport', '')) if a.strip() in ACT]
    if len(acts) > 1: s.append('Mapped activities: %s.' % ', '.join(dict.fromkeys(acts)))
    if t.get('operator') and slug(t['operator']) not in slug(n): s.append('It is run by %s.' % t['operator'][:80].rstrip('.'))
    if t.get('opening_hours'): s.append(pick(r['id'] + 'h', ['Opening hours as mapped: %s.', 'Mapped hours: %s.']) % hours(t['opening_hours']))
    fee = t.get('fee')
    if fee == 'no': s.append('Access is free of charge.')
    elif fee == 'yes': s.append('There is a charge to use it.')
    if t.get('supervised') == 'yes' or t.get('lifeguard') == 'yes': s.append('Lifeguards or supervision are mapped here.')
    w = t.get('wheelchair')
    if w == 'yes': s.append('It is listed as wheelchair accessible.')
    elif w == 'limited': s.append('Wheelchair access is limited.')
    am = [x for x, k in (('showers', 'shower'), ('toilets', 'toilets'), ('drinking water', 'drinking_water')) if t.get(k) == 'yes']
    if am: s.append('On site: %s.' % ', '.join(am))
    dp = t.get('maxdepth') or t.get('depth')
    if dp and re.match(r'^\d+(\.\d+)?\s*m?$', dp): s.append('Mapped depth: %s m.' % re.sub(r'\s*m$', '', dp))
    if t.get('surface') in ('sand', 'pebblestone', 'gravel', 'grass', 'rock', 'concrete', 'wood'): s.append('The ground is %s.' % {'pebblestone': 'pebbles'}.get(t['surface'], t['surface']))
    d = t.get('description', '')
    if d and len(d) <= 220 and re.match(r'^[\x20-\x7e’–]+$', d) and not re.search(r'\b(null|undefined|NaN|fixme|todo)\b', d, re.I): s.append('Mapper\'s note: “%s”' % d.strip().rstrip('.') + '.')
    ctx = []
    tn = sorted(((km(r['la'], r['lo'], x[3], x[4]), x) for x in towns), key=lambda z: z[0])[:1]
    if tn and tn[0][0] <= 40: ctx.append(['/' + tn[0][1][0], 'i-city', 'Town guide: ' + tn[0][1][1], '%d km away' % max(1, round(tn[0][0]))])
    b = sorted(((km(r['la'], r['lo'], p[0], p[1]), p) for p in bw(r['cc'])), key=lambda z: z[0])[:1]
    if b and b[0][0] <= 3 and b[0][1][4] in QUAL:
        nm = re.sub(r'\s+P[mM]\d+$', '', b[0][1][3] or '').strip(); dd = ('%d m away' % round(b[0][0] * 1000)) if b[0][0] < 1 else '%.1f km away' % b[0][0]
        s.append(('The nearest official bathing water, %s (%s), was rated %s by the European Environment Agency.' % (nm, dd, QUAL[b[0][1][4]])) if nm and '?' not in nm else ('The nearest official bathing water is %s and was rated %s by the European Environment Agency.' % (dd, QUAL[b[0][1][4]])))
    rm = sorted(((km(r['la'], r['lo'], p[2], p[3]), p) for p in ram if p[4] == r['cc']), key=lambda z: z[0])[:1]
    if rm and rm[0][0] <= 15: s.append('%s, a protected wetland of international importance (Ramsar), lies %d km away.' % (rm[0][1][1], max(1, round(rm[0][0]))))
    s.extend(extra_tips)
    if near_same: s.append('Within 2 km there %s %d more %s in this directory.' % ('is' if near_same == 1 else 'are', near_same, 'place' if near_same == 1 else 'places'))
    return ' '.join(s), ctx
def card(r, desc, ctx):
    t = r['t']; c = CAT[r['c']]
    dl = []
    addr = ' '.join(x for x in (t.get('addr:street', ''),) if x)
    if addr: dl.append(('Address', addr + ', ' + r['town']))
    else: dl.append(('Where', ', '.join(x for x in dict.fromkeys((r['town'], r['adm'])) if x) or '–'))
    if t.get('opening_hours'): dl.append(('Opening', hours(t['opening_hours'])))
    ph = phone(t.get('phone') or t.get('contact:phone') or '')
    if ph: dl.append(('Phone', '<a href="tel:%s">%s</a>' % (E(re.sub(r'[^\d+]', '', ph)), E(ph))))
    if t.get('operator'): dl.append(('Operator', E(t['operator'][:80])))
    links = ['<a href="https://dipmapper.com/?lat=%.4f&amp;lon=%.4f&amp;name=%s">Live conditions in DipMapper</a>' % (r['la'], r['lo'], E(r['n']).replace(' ', '+'))]
    w = web(t)
    if w: links.append('<a href="%s" rel="noopener nofollow" target="_blank">Website</a>' % E(w))
    links.append('<a href="https://www.google.com/maps/dir/?api=1&amp;destination=%.5f,%.5f" rel="noopener" target="_blank">Route</a>' % (r['la'], r['lo']))
    links.append('<a href="/graph?id=p:%s">Everything linked</a>' % r['id'])
    cx = ''.join('<a class="cuX" href="%s"><svg class="ic" aria-hidden="true"><use href="/icons.svg#%s"/></svg><b>%s</b><small>%s</small></a>' % (E(u), ic, E(a), E(b)) for u, ic, a, b in ctx)
    q = str(t.get('wikidata', '')).split(';')[0].strip(); ph = PHOTOS.get(q)
    fig = ('<figure class="cuF"><img src="https://commons.wikimedia.org/wiki/Special:FilePath/%s?width=640" alt="%s" loading="lazy" decoding="async" width="640" height="400"></figure>' % (E(ph), E(r['n']))) if ph else ''
    return ('<article class="spot cuS" id="o-%s" data-la="%.5f" data-lo="%.5f">' + fig.replace('%', '%%') + '<h2>%s</h2><div class="kind">%s · %s</div><p>%s</p><dl>%s</dl>%s<div class="links">%s</div>'
            '<p class="src">Facts: <a href="https://www.openstreetmap.org/%s/%s" rel="noopener nofollow" target="_blank">OpenStreetMap contributors</a> (ODbL) · context: DipMapper · refreshed nightly</p></article>') % (
        r['id'], r['la'], r['lo'], E(r['n']), E(c[1]), E(r['town']), E(desc),
        ''.join('<dt>%s</dt><dd>%s</dd>' % (k, v if k in ('Phone', 'Operator') else E(v)) for k, v in dl), ('<div class="cuXs">%s</div>' % cx) if cx else '',
        ''.join(links), {'n': 'node', 'w': 'way', 'r': 'relation'}[r['id'][0]], r['id'][1:])
def shell():
    h = open(os.path.join(R, 'kitesurfing-switzerland.html'), encoding='utf8').read()
    i = h.find('<main'); j = h.find('</main>') + 7
    t = h.find('<section class="thero'); i = t if 0 < t < i else i   # 24.9.39: the shell page now has the shared hero – never copy it
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', h[:i], flags=re.S)
    return head, h[j:]
def page(path, title, desc, body, ld, noindex=False):
    head, tail = shell(); url = 'https://dipmapper.com/' + path[:-5].replace('/index', '/')
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title), head, count=1)
    head = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % E(desc), head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, head, count=1)
    if noindex: head = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex,follow">', head, count=1)
    head = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % E(title), head, count=1)
    head = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % E(desc), head, count=1)
    head = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % url, head, count=1)
    head = head.replace('</head>', '<script type="application/ld+json">%s</script><style>.cuXs{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%%,220px),1fr));gap:8px;margin:8px 0}.cuX{display:flex;flex-direction:column;gap:2px;padding:8px 12px;border:1px solid #dcebe8;border-radius:12px 4px 12px 4px;text-decoration:none;color:#06343c}.cuX .ic{width:16px;height:16px;color:#0b6e7f}.cuX b{font:700 14px/1.3 Manrope,system-ui,sans-serif}.cuX small{font:600 12px/1.3 Manrope,system-ui,sans-serif;color:#3d5d63}.cuT{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%%,240px),1fr));gap:8px;margin:16px 0}.cuT a{display:flex;align-items:center;gap:12px;padding:12px;border:1px solid #dcebe8;border-radius:16px 4px 16px 4px;background:#fff;text-decoration:none;color:#06343c}.cuT a i{flex:0 0 40px;height:40px;border-radius:12px 4px 12px 4px;display:grid;place-items:center;background:var(--c)}.cuT a i .ic{width:22px;height:22px;color:#fff;fill:#fff}.cuT a b{font:700 16px/1.3 Manrope,system-ui,sans-serif;display:block}.cuT a small{font:600 12px Manrope,system-ui,sans-serif;color:#3d5d63}.cuK{display:flex;flex-wrap:wrap;gap:16px;margin:8px 0 16px}.cuK p{margin:0}.cuK b{display:block;font:800 24px Manrope,system-ui,sans-serif;color:#06343c}.cuK span{font:600 12px Manrope,system-ui,sans-serif;color:#3d5d63}</style></head>' % json.dumps(ld, ensure_ascii=False).replace('</', '<\\/'), 1)
    os.makedirs(os.path.dirname(os.path.join(R, path)), exist_ok=True)
    open(os.path.join(R, path), 'w', encoding='utf8').write(head + '<main id="main"><div class="wrap">' + body + '</div></main>' + tail)
def country_text(cn, L, cats, regions):
    top = cats.most_common(3); web_n = sum(1 for r in L if web(r['t'])); oh = sum(1 for r in L if r['t'].get('opening_hours'))
    fr = sum(1 for r in L if r['t'].get('fee') == 'no'); wc = sum(1 for r in L if r['t'].get('wheelchair') in ('yes', 'limited'))
    s = ['The directory knows %d water places in %s.' % (len(L), cn),
         'The largest groups are %s.' % ', '.join('%s (%d)' % (CAT[c][0].lower(), n) for c, n in top)]
    if regions: s.append('They cluster in %s%s.' % (', '.join(x for x, _ in regions[:3]), ' and ' + regions[3][0] if len(regions) > 3 else ''))
    s.append('%d list a website and %d have mapped opening hours, so you can check before you travel.' % (web_n, oh))
    if fr: s.append('%d are mapped as free to use.' % fr)
    if wc: s.append('%d are marked fully or partly wheelchair accessible.' % wc)
    s.append('Open a kind of place to see every entry on a map with its facts and what lies around it.')
    return ' '.join(s)
def mapblock(slugname, label, recs):
    if len(recs) > 60000:   # 25.0.3: the overview map stays small and fast (GitHub file rule <25 MB): fair pick per 0.25° cell
        cells = collections.defaultdict(list)
        for r in recs: cells[(round(r['la'] * 4), round(r['lo'] * 4))].append(r)
        lists = [v for v in cells.values()]; out = []; k = 0
        while len(out) < 60000 and lists:
            nxt = []
            for v in lists:
                if k < len(v): out.append(v[k]); nxt.append(v)
                if len(out) >= 60000: break
            lists = nxt; k += 1
        recs = out
    cats = sorted({r['c'] for r in recs})
    def fx(t):  # 24.9.51: facts the result list can filter on (open now, outdoor tables, wheelchair, free, website)
        f = {}
        if t.get('opening_hours'): f['oh'] = t['opening_hours'][:120]
        if t.get('outdoor_seating') == 'yes': f['out'] = 1
        if t.get('wheelchair') == 'yes': f['wc'] = 1
        if t.get('fee') == 'no': f['free'] = 1
        if t.get('cuisine'): f['cu'] = t['cuisine'].replace('_', ' ')[:40]
        if t.get('website') or t.get('contact:website'): f['web'] = 1
        return f or None
    j = {'pts': [[r['n'], r['la'], r['lo'], r.get('u', '#o-' + r['id']), r['c'], CAT[r['c']][1], None, (r['cc'] or '').lower(), r['town'], None, None, fx(r['t'])] for r in recs],
         'cats': [[c, CAT[c][0], CAT[c][3], CAT[c][2]] for c in cats], 'ic': CAT[cats[0]][2] if len(cats) == 1 else 'pin', 'col': CAT[cats[0]][3] if len(cats) == 1 else '#0b6e7f'}
    os.makedirs(os.path.dirname(os.path.join(R, 'curated', 'm', slugname + '.json')), exist_ok=True)
    json.dump(j, open(os.path.join(R, 'curated', 'm', slugname + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    return '<section class="dmTabMap" data-src="/curated/m/%s.json" aria-label="Map: %s"><div class="tmHd"><h2><svg class="ic" aria-hidden="true" focusable="false"><use href="/icons.svg#i-map"/></svg> On the map</h2><p>Every place on this page – tap a dot to jump to it.</p></div><div class="tmMap" role="region" aria-label="Map: %s"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>' % (slugname, E(label), E(label))
def run():
    recs = build(); towns, ram, bw = context()
    byc = collections.defaultdict(list)
    for r in recs: byc[r['cc']].append(r)
    grid = collections.defaultdict(list)
    for r in recs:
        k = (round(r['la'] * 50), round(r['lo'] * 50)); grid[k].append(r)
    # 24.9.51: dive sites and wrecks name their nearest dive centre (what divers ask first)
    dcs = [r for r in recs if r['c'] == 'dive-centre']
    for r in recs:
        if r['c'] in ('dive-site', 'wreck') and dcs:
            k = (round(r['la'] * 50), round(r['lo'] * 50))
            best = min(((km(r['la'], r['lo'], o['la'], o['lo']), o) for o in dcs if abs(o['la'] - r['la']) < 0.5 and abs(o['lo'] - r['lo']) < 0.7), default=None, key=lambda z: z[0])
            if best and best[0] <= 30: r['t']['dm:dc'] = '%s, %s away' % (best[1]['n'], ('%d m' % round(best[0] * 1000)) if best[0] < 1 else '%.0f km' % best[0] if best[0] >= 10 else '%.1f km' % best[0])
    def near_count(r):
        k = (round(r['la'] * 50), round(r['lo'] * 50)); n = 0
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for o in grid.get((k[0] + dx, k[1] + dy), []):
                    if o is not r and km(r['la'], r['lo'], o['la'], o['lo']) <= 2: n += 1
        return n
    # 24.9.73: value per place – every place names what is right next to it (other kinds within 3 km), so a list entry
    # answers "what else can I do there" instead of only repeating its own name and town
    SING = {'dive-centre': 'dive centre', 'dive-site': 'dive site', 'boat-rental': 'boat rental', 'sailing': 'sailing club', 'paddle-row': 'paddling', 'surf': 'surf spot', 'kite-wind': 'kite spot', 'wake': 'wakeboard park', 'shop': 'water-sports shop', 'marina': 'marina', 'swim': 'bathing place', 'pool': 'pool', 'waterpark': 'water park', 'thermal': 'thermal bath', 'ice': 'ice rink', 'fish-food': 'seafood restaurant', 'water-bar': 'bar by the water', 'ferry': 'ferry pier', 'slipway': 'slipway', 'wreck': 'wreck', 'water-eat': 'waterfront restaurant', 'wildlife': 'wildlife watching', 'water-stay': 'stay by the water', 'lighthouse': 'lighthouse', 'waterfall': 'waterfall', 'island': 'island', 'aquarium': 'aquarium', 'bay': 'bay', 'cape': 'cape', 'spring': 'spring', 'cave': 'cave', 'viewpoint': 'viewpoint', 'pier': 'pier', 'castle': 'castle', 'fishing': 'fishing spot', 'sauna': 'sauna', 'putin': 'canoe put-in'}
    def near_line(r):
        k = (round(r['la'] * 50), round(r['lo'] * 50)); best = {}
        for dx in (-2, -1, 0, 1, 2):
            for dy in (-2, -1, 0, 1, 2):
                for o in grid.get((k[0] + dx, k[1] + dy), []):
                    if o is r or o['c'] == r['c'] or o['n'] == r['n']: continue
                    d = km(r['la'], r['lo'], o['la'], o['lo'])
                    if d <= 3 and (o['c'] not in best or d < best[o['c']][0]): best[o['c']] = (d, o)
        L = sorted(best.values(), key=lambda z: z[0])[:3]
        if not L: return ''
        f = lambda d: ('%d m' % (round(d * 10) * 100 or 100)) if d < 1 else '%.1f km' % d
        return 'Close by: ' + '; '.join('%s (%s, %s)' % (o['n'], SING.get(o['c'], CAT[o['c']][0].lower()), f(d)) for d, o in L) + '.'
    pages = []; hub = []
    for cc, L in sorted(byc.items(), key=lambda z: -len(z[1])):
        if len(L) < 3: continue
        cn = CN_FIX.get(country_name(cc), country_name(cc)); cs = slug(cn)
        cats = collections.Counter(r['c'] for r in L); tiles = []; left = []
        for c, nrec in cats.most_common():
            if nrec < 3: left += [r for r in L if r['c'] == c]; continue
            sub = sorted([r for r in L if r['c'] == c], key=lambda r: (-r['facts'], r['n']))
            parts = [sub[i:i + 120] for i in range(0, len(sub), 120)]
            for pi, part in enumerate(parts):
                # 24.9.78: one folder per kind (curated/<kind>/<country>) – GitHub lists at most 1,000 entries per folder
                ps = '%s/%s%s' % (c, cs, '' if pi == 0 else '-%d' % (pi + 1)); path = 'curated/%s.html' % ps
                for r in part: r['u'] = '/curated/%s#o-%s' % (ps, r['id'])
                cards = []
                for r in part:
                    d, ctx = describe(r, towns, ram, bw, near_count(r)); nl = near_line(r); d = (d + ' ' + nl).strip() if nl else d; cards.append(card(r, d, ctx))
                regions = collections.Counter(r['adm'] for r in sub if r['adm']).most_common(3)
                web_n = sum(1 for r in sub if web(r['t'])); oh_n = sum(1 for r in sub if r['t'].get('opening_hours'))
                title = '%s in %s%s' % (CAT[c][0], cn, '' if pi == 0 else ' (part %d)' % (pi + 1))
                lede = ('%d %s in %s with the facts that matter before you go – hours, contact, access and what is close by. '
                        'Most are in %s. %d have a website and %d mapped opening hours.') % (nrec, CAT[c][0].lower(), cn, ', '.join(x for x, _ in regions) or cn, web_n, oh_n)
                nav = '<p class="crumb"><a href="/">DipMapper</a> › <a href="/curated/">Water places</a> › <a href="/curated/%s">%s</a> › %s</p>' % (cs, E(cn), E(CAT[c][0]))
                pn = ''.join('<a href="/curated/%s/%s%s">Part %d</a> ' % (c, cs, '' if k == 0 else '-%d' % (k + 1), k + 1) for k in range(len(parts))) if len(parts) > 1 else ''
                intro = INTROS.get(c, '')
                body = nav + '<h1>%s</h1>' % E(title) + mapblock(ps, title, part) + '<p class="lede">%s</p>' % E(lede) + ('<section class="khS cuI"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg> Before you go</h2><p>%s</p></section>' % (CAT[c][2], E(intro)) if intro and pi == 0 else '') + ('<p>%s</p>' % pn if pn else '') + '<section>' + ''.join(cards) + '</section>' + \
                       '<section class="khS"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-book"/></svg> How this list is made</h2><p>Every place here is named in OpenStreetMap and carries enough facts there to help you decide – a website, phone, opening hours, operator, fee or access. DipMapper adds the context: the nearest town guide, the nearest official bathing water and its European Environment Agency rating, protected wetlands and other places close by. Facts can change; the operator\'s own page and local signs always win. Data: OpenStreetMap contributors, ODbL 1.0 – reuse it under that licence.</p></section>'
                desc = ('%d %s in %s%s with opening hours, contacts, access and nearby context on a map – from OpenStreetMap.' % (len(part), CAT[c][0].lower(), cn, '' if pi == 0 else ', part %d' % (pi + 1)))[:168]
                ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': title, 'numberOfItems': len(part), 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': r['n'], 'url': 'https://dipmapper.com' + r['u']} for i, r in enumerate(part[:50])]}
                words = sorted(len((describe(r, towns, ram, bw, 0)[0] + ' ' + near_line(r)).split()) for r in part)
                thin = words[len(words) // 2] < 30  # median description under 30 words: kept for visitors, not offered to search engines
                page(path, title[:68], desc, body, ld, noindex=thin); pages.append(path)
            tiles.append((c, nrec, '/curated/%s/%s' % (c, cs)))
        # country page
        cp = 'curated/%s.html' % cs
        tl = '<div class="cuT">' + ''.join('<a href="%s"><i style="--c:%s"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg></i><span><b>%s</b><small>%d places</small></span></a>' % (u, CAT[c][3], CAT[c][2], E(CAT[c][0]), n) for c, n, u in tiles) + '</div>'
        regions = collections.Counter(r['adm'] for r in L if r['adm']).most_common(5)
        body = '<p class="crumb"><a href="/">DipMapper</a> › <a href="/curated/">Water places</a> › %s</p><h1>Water places in %s</h1>' % (E(cn), E(cn)) + mapblock(cs, 'Water places in ' + cn, L) + \
               '<div class="cuK">' + ''.join('<p><b>%s</b><span>%s</span></p>' % (a, b) for a, b in [(len(L), 'places'), (len(tiles), 'kinds of place'), (len(set(r['adm'] for r in L)), 'regions')]) + '</div>' + \
               '<p class="lede">Where to dive, sail, paddle, surf, rent a boat or swim in %s – %d places with the facts you need, most of them in %s.</p>' % (E(cn), len(L), E(', '.join(x for x, _ in regions) or cn)) + tl + \
               '<section class="khS"><h2>%s at a glance</h2><p>%s</p></section>' % (E(cn), E(country_text(cn, L, cats, regions))) + \
               (('<h2>More places in %s</h2><section>' % E(cn)) + ''.join(card(r, (describe(r, towns, ram, bw, near_count(r))[0] + ' ' + near_line(r)).strip(), describe(r, towns, ram, bw, near_count(r))[1]) for r in left) + '</section>' if left else '')
        page(cp, ('Water places in %s – dive, sail, paddle, swim' % cn)[:68], ('%d places to dive, sail, paddle, surf, rent a boat or swim in %s, on a map with hours, contacts and nearby context.' % (len(L), cn))[:168], body,
             {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Water places in ' + cn})
        pages.append(cp); hub.append((cs, cn, len(L), tiles))
        for r in L: r.setdefault('u', '/curated/%s#o-%s' % (cs, r['id']))
    # hub
    allr = [r for r in recs if r.get('u')]
    tl = '<div class="cuT">' + ''.join('<a href="/curated/%s"><i style="--c:#0b6e7f"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-globe"/></svg></i><span><b>%s</b><small>%d places · %d kinds</small></span></a>' % (cs, E(cn), n, len(t)) for cs, cn, n, t in hub) + '</div>'
    kinds = collections.Counter(r['c'] for r in allr)
    body = '<p class="crumb"><a href="/">DipMapper</a> › Water places</p><h1>Water places: dive, sail, paddle, surf, swim</h1>' + mapblock('all', 'All water places', allr) + \
           '<div class="cuK">' + ''.join('<p><b>%d</b><span>%s</span></p>' % (n, CAT[c][0].lower()) for c, n in kinds.most_common()) + '</div>' + \
           '<p class="lede">%d places from %d countries, each with the facts that help you decide and the context around it. The directory grows every night with DipMapper\'s copy of OpenStreetMap.</p>' % (len(allr), len(hub)) + tl
    page('curated/index.html', 'Water places worldwide – dive, sail, paddle, surf, swim', ('%d water places from %d countries on one map: dive centres and sites, boat rental, sailing, paddling, surf, kite and bathing places.' % (len(allr), len(hub)))[:168], body,
         {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': 'Water places worldwide'})
    pages.append('curated/index.html')
    keep = {os.path.relpath(p, 'curated') for p in pages}  # only after a complete run: remove pages whose places are gone (never before – a failed run keeps the site intact)
    mk = {x[:-5] for x in keep} | {'all'}
    for d, ds, fs in os.walk(os.path.join(R, 'curated')):
        rel = os.path.relpath(d, os.path.join(R, 'curated'))
        for c in fs:
            x = c if rel == '.' else os.path.join(rel, c)
            if x.startswith(os.path.join('m', 't') + os.sep): continue  # map tiles: rewritten below
            if x.startswith('m' + os.sep):
                if c.endswith('.json') and x[2:-5] not in mk and x[2:-5] != 'index': os.remove(os.path.join(d, c))
            elif c.endswith('.html') and x not in keep: os.remove(os.path.join(d, c))
    for d, ds, fs in sorted(os.walk(os.path.join(R, 'curated')), reverse=True):  # folders left empty by the move
        if not ds and not fs and d != os.path.join(R, 'curated'): os.rmdir(d)
    # 24.9.78: every directory place on the home map – 5-degree tiles (curated/m/t/<lat>/<lon>.json), loaded for the view only
    import shutil as _sh
    TD = os.path.join(R, 'curated', 'm', 't'); _sh.rmtree(TD, ignore_errors=True)
    tl5 = collections.defaultdict(list)
    for r in allr: tl5[(int(math.floor(r['la'] / 5)) * 5, int(math.floor(r['lo'] / 5)) * 5)].append(r)
    KT = {c: [CAT[c][0], CAT[c][2], CAT[c][3]] for c in CAT}
    for (a5, o5), L5 in tl5.items():
        os.makedirs(os.path.join(TD, str(a5)), exist_ok=True)
        L5 = sorted(L5, key=lambda r: -r['facts'])
        json.dump({'k': {c: KT[c] for c in {r['c'] for r in L5}}, 'p': [[r['n'], round(r['la'], 5), round(r['lo'], 5), r['u'], r['c'], r['facts'], r['town'] or ''] for r in L5]},
                  open(os.path.join(TD, str(a5), '%d.json' % o5), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('curated tiles: %d' % len(tl5))
    os.makedirs(os.path.join(R, 'water', 'cur'), exist_ok=True)  # compact instance list for the knowledge graph (ODbL)
    import curjson; curjson.save(os.path.join(R, 'water', 'cur', 'curated.json'), {'licence': 'OpenStreetMap contributors, ODbL 1.0', 'at': TODAY, 'fields': ['id', 'kind', 'name', 'lat', 'lon', 'cc', 'town', 'region', 'url', 'facts', 'sport', 'flags'],
               'p': [[r['id'], r['c'], r['n'], r['la'], r['lo'], r['cc'], r['town'], r['adm'], r['u'], r['facts'], r['t'].get('sport', ''),
                      ''.join(k for k, tg in (('s', 'shower'), ('t', 'toilets'), ('l', 'lifeguard'), ('w', 'wheelchair'), ('f', 'fee')) if r['t'].get(tg) == 'yes' or (tg == 'lifeguard' and r['t'].get('supervised') == 'yes'))] for r in allr]})
    json.dump({'built': TODAY, 'places': len(allr), 'countries': len(hub), 'kinds': dict(kinds), 'pages': len(pages)}, open(os.path.join(R, '_tools', 'curated', 'summary.json'), 'w'), indent=1)
    print('curated from OSM: %d places, %d countries, %d pages' % (len(allr), len(hub), len(pages)))
    return {'places': len(allr), 'pages': pages}
if __name__ == '__main__': run()
