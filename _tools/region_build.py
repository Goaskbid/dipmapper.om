"""DipMapper 24.9.44 – destination guides on the country pages.

Every country page of the directory (curated/<country>.html) and of the experiences (water-experiences-<country>.html)
opens with one guide that draws on all catalogues at once – experiences, highlights, beach towns, wind and wave spots,
directory places, events, hazard zones and airports – instead of one catalogue each:
  story · best of the country by theme · when to go (month by month) · getting around · know before · ready-made combinations.
Editorial introductions are hand-written for the main countries; elsewhere the opening is built from the country's own places.
Idempotent (marker <!--rg-->). Usage: python3 _tools/region_build.py [repo]"""
import datetime as dt, glob, html, json, math, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
sys.path.insert(0, os.path.join(R, '_tools'))
import dossier as DS
E = lambda s: html.escape(str(s), quote=True)
MN = DS.MN; MS = DS.MS
def ic(n): return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg>' % n
INTRO = {
 'CH': ['Switzerland swims in its rivers. On summer evenings half of Basel drifts down the Rhine with its clothes in a waterproof fish-shaped bag, Bern floats the fast green Aare from Eichholz to the Marzili, and Zurich meets at the old railway viaduct of the Letten. The lakes do the rest: wooden lake baths on stilts, paddle steamers between Lucerne and Flüelen, a funicular down to the turquoise Caumasee and glacier water at Oeschinensee that rarely reaches 15 °C.',
        'Winter belongs to the thermal baths – Vals in its quartzite, Bad Ragaz, Leukerbad under the cliffs – and to the lake baths that stay open with fondue. The water is officially tested all season, so the question is rarely whether you can swim, only where the current carries you.'],
 'IT': ['Italy has two water lives. Along 7,500 km of coast it is the beach club with its rows of umbrellas, the free spiaggia libera next door, a Spritz at seven and frittura in a paper cone. Inland it is the great lakes – Garda, Como, Maggiore – with ferries between villa towns and swims off stone platforms.',
        'The exceptional places are smaller: Cala Goloritzé below its limestone needle, the Grotta Azzurra when the swell allows, the hot cascades of Saturnia and Bagni San Filippo, and the Venetian lagoon seen from the slow vaporetto. August is full everywhere; June and September give the same water with half the people.'],
 'ES': ['Spain’s coast runs from Atlantic surf in the Basque Country to Mediterranean coves in the Balearics and volcanic beaches in the Canaries, and each has its own season. The Balearic calas are at their clearest in June and September; Galicia’s Cathedral Beach can only be walked at low tide; Tarifa belongs to the kites when the Levante blows.',
        'Eat where the boats come in – espetos grilled on the sand in Málaga, a paella for two at lunch – and leave the hottest hours for the shade. Inland reservoirs and river pools make cooler summer swims than most visitors expect.'],
 'GR': ['Greece is islands first: more than 200 inhabited ones, each with its own beaches, ferries and winds. The Ionian side is green with water like glass – Navagio, Porto Katsiki, Myrtos – the Aegean is brighter, rockier and windier, with the Meltemi blowing in July and August.',
        'Swim from rocks as much as from sand, ride the slow ferries instead of planes, and time boat trips for the morning before the wind rises. Milos’ white cliffs, the Santorini caldera and the warm lake at Vouliagmeni near Athens are the classics; the quiet bays in between are why people return.'],
 'HR': ['Croatia is a coast of a thousand islands, stone towns and water so clear that boats seem to float above the seabed. Ferries and fast catamarans link the islands; the Blue Cave of Biševo glows best in late morning, Zlatni Rat changes shape with the wind and the lakes of Plitvice spill from terrace to terrace.',
        'Pebbles rather than sand, black risotto rather than pizza, and early starts in July and August when the old towns fill up.'],
 'PT': ['Portugal faces the Atlantic, and the ocean sets the rules: cool water, big swells, great surf and the light that photographers come for. The Algarve’s golden cliffs and sea caves at Benagil, the long beaches of the Alentejo and the surf towns of Ericeira and Peniche are the mainland’s classics.',
        'The Azores add whales, volcanic hot springs and crater lakes; Madeira its natural lava pools. Grilled sardines in June, a cataplana on any evening.'],
 'DE': ['Germany has more lakes than most people expect and two very different seas. The North Sea is tides, mudflats you can walk at low water and the wide beaches of Sylt; the Baltic is calmer, with white chalk cliffs on Rügen, beach chairs and piers.',
        'Inland, Bavaria’s lakes – Königssee with its silent electric boats, Eibsee under the Zugspitze – and the river waves of Munich’s Eisbach give the country its summer. Thermal baths take over in winter.'],
 'FR': ['France has three coasts and a mountain range of lakes. The Atlantic means surf and dunes, from the Pilat to Hossegor; Brittany and Normandy tides that move the shoreline by kilometres; the Mediterranean means calanques, rocky coves and the Riviera.',
        'Inland, Annecy and the Gorges du Verdon are the jewels. Eat oysters at Arcachon, mussels in Normandy, bouillabaisse in Marseille – and plan around August, when France itself goes on holiday.'],
 'TH': ['Thailand has two coasts on different calendars. The Andaman side – Phuket, Krabi, Koh Lanta, the Similans – is calm and clear from November to April and stormy in the southwest monsoon; the Gulf islands – Koh Samui, Koh Phangan, Koh Tao – are best from February to September.',
        'Limestone towers, sea kayaks gliding into hidden lagoons, whale sharks at Richelieu Rock and grilled fish on the beach in the evening. Pick the coast by the month, not the other way round.'],
 'AU': ['Australia is a continent of beaches – more than 10,000 – and the Great Barrier Reef, the largest living structure on Earth. The north is tropical with a stinger season from November to May; the south has cold, clear water, surf and sea lions.',
        'Swim between the flags, respect the rips, and add the wildlife: humpbacks along the east coast in winter, whale sharks at Ningaloo from March to July, penguins at Phillip Island every evening.'],
 'GB': ['Britain’s water is cold, wild and endlessly varied: chalk arches on the Jurassic Coast, Cornish coves, Scotland’s white beaches that look tropical until you touch the sea, and a wild-swimming culture in lakes, rivers and tidal pools.',
        'Seabird cliffs fill with puffins from May to July, seals pup on the islands in autumn, and every harbour has its fish and chips. Bring a wetsuit, or simply bravery.'],
}
INTRO.update({'FJ': ['Fiji is 330 islands and the soft-coral capital of the world. The Mamanuca and Yasawa islands west of Viti Levu are all white sand and day-trip lagoons; Taveuni’s Rainbow Reef and the Beqa Lagoon shark dive draw divers from everywhere.', 'Kava ceremonies, kokoda in lime and coconut, and the dry season from May to October – cyclones can come from November to April.']})
INTRO.update({'AT': ['Austria has no sea and does not miss it. Its Alpine lakes are drinking-water clean and surprisingly warm: Wörthersee and the Carinthian lakes reach the mid-twenties in summer, while Hallstätter See, Wolfgangsee and Attersee mirror limestone walls in Salzkammergut light.', 'The Danube carries boats through the vineyards of the Wachau, rafts run the Salzach and the Inn, and in winter the thermal baths of Styria and Bad Gastein take over.'], 'BR': ['Brazil has 7,400 km of Atlantic coast and the largest river system on Earth. Rio’s Copacabana and Ipanema are city beaches with their own rituals; Fernando de Noronha is a protected island where visitor numbers are capped and dolphins fill the bay at dawn.', 'In the northeast the dunes of Lençóis Maranhenses hold blue rain lagoons from June to September, Bonito’s rivers are clear enough to snorkel with fish, and Iguaçu thunders on the border. Moqueca on the coast, a caipirinha everywhere.'], 'CA': ['Canada is water on a continental scale: three oceans, more lakes than the rest of the world combined and tides in the Bay of Fundy that rise up to 16 metres. Summer means canoe routes through Ontario’s lake country, Niagara from the boat and beaches on Prince Edward Island.', 'Wildlife is the other reason to come – orcas and humpbacks off Vancouver Island, belugas in Churchill in July, polar bears there in October and November.'], 'CL': ['Chile is 4,300 km of Pacific coast, cold and powerful, with the Humboldt Current bringing whales and penguins and some of the best left-hand surf in the Americas at Pichilemu.', 'The south turns into fjords, glaciers and lakes – boats cross Lago Grey to the ice in Torres del Paine – while in the far north the Atacama hides geysers at 4,300 m that steam best at sunrise.'], 'CR': ['Costa Rica fits two oceans into a day’s drive. The Pacific side has surf towns, humpbacks that come from both hemispheres and the Manuel Antonio beaches inside a national park; the Caribbean side is calmer, greener and reggae-paced.', 'Rivers carry some of Central America’s best rafting, turtles nest at Tortuguero, and the dry season from December to April is the easy time to go.'], 'DK': ['Denmark is never more than 50 km from the sea, and its 8,750 km of coastline ranges from Skagen, where two seas meet in a visible line, to the white chalk cliffs of Møns Klint.', 'Copenhagen swims in its harbour at Islands Brygge, winter bathers jump from sauna jetties all year, and Bornholm smokes its herring by the shore.'], 'FI': ['Finland has 188,000 lakes and a sauna for almost every one of them. The ritual is simple: heat, a jump into the lake or the sea, repeat – in summer under a sky that never darkens, in winter through a hole in the ice.', 'The Saimaa lake labyrinth is home to one of the rarest seals on Earth, the archipelago off Turku has 40,000 islands, and Helsinki’s public saunas sit right on the Baltic.'], 'PF': ['French Polynesia is 118 islands in an ocean the size of Europe. Bora Bora and Moorea are the postcards – turquoise lagoons, overwater bungalows, rays and blacktip reef sharks in water you can stand in.', 'The Tuamotu atolls are for divers: Rangiroa and Fakarava’s passes fill with hundreds of grey sharks, and humpback whales visit from July to October.'], 'IS': ['Iceland is fire under water. Geothermal heat warms lagoons and town pools all year, so the national pastime is an evening soak whatever the weather – from the Sky Lagoon by the Atlantic to wild hot rivers in the highlands.', 'Snorkel between two continental plates at Silfra, sail among icebergs at Jökulsárlón, watch puffins until August and whales from Húsavík; in winter the northern lights hang over the same water.'], 'IN': ['India’s water is as varied as its food. Goa has the beach-shack evenings, Kerala the slow houseboats through palm-lined backwaters, and the Andaman Islands some of the clearest water in Asia at Radhanagar and around Havelock.', 'Monsoon decides everything: the west coast is best from November to March, the Andamans until May. Fish curry by the sea is non-negotiable.'], 'MV': ['The Maldives are 1,190 coral islands in 26 atolls, built for one thing: being in the water. Every resort has a house reef, manta rays gather at cleaning stations, whale sharks cruise South Ari all year and the lagoons glow turquoise from the seaplane.', 'The northeast monsoon from December to April brings the calmest seas and clearest water; the wetter southwest months bring mantas and lower prices.'], 'ID': ['Indonesia is 17,000 islands across the Coral Triangle, the most species-rich sea on the planet. Raja Ampat and Komodo are diving legends, Bali has surf for every level and the Gili Islands turtles in front of the beach.', 'Dry season from April to October suits most islands; Komodo’s currents and Nusa Penida’s mantas and mola-molas reward divers who come prepared.'], 'JP': ['Japan’s water culture is the onsen – hot springs in mountain villages and by the sea, with rules as old as the baths. The coast adds the subtropical Okinawa and Kerama islands with “Kerama blue” water and humpbacks from January to March.', 'Summer brings beach season and fireworks festivals; autumn and spring are the gentle months for the hot springs and the coast alike.'], 'MY': ['Malaysia has two kinds of island holiday: the east-coast Perhentians, Redang and Tioman, calm and clear from March to October, and the west-coast Langkawi with its mangroves and cable car.', 'Sipadan off Borneo is one of the world’s great dives, with turtles and barracuda in tornado-sized schools; permits are limited, so book early.'], 'MU': ['Mauritius is a volcanic island ringed by a lagoon, with Le Morne’s mountain and its famous underwater “waterfall” illusion in the southwest. Kitesurfers come for the reliable trade winds, swimmers for the sheltered north and east beaches.', 'Swim with spinner dolphins at Tamarin in the morning, eat octopus curry in the evening; May to December is the dry, breezy season.'], 'MX': ['Mexico has the Caribbean on one side and the Pacific on the other, and in between cenotes – freshwater sinkholes with water so clear the divers seem to float in air. Tulum, Bacalar’s lagoon of seven colours and the reef of Cozumel are the classics.', 'Whale sharks gather off Isla Mujeres from June to September, grey whales calve in Baja’s lagoons from January to March and the Sea of Cortez is “the aquarium of the world”.'], 'NL': ['The Netherlands live with water, not against it. The North Sea coast is one long sand beach from Zeeland to the Wadden Islands, the Brouwersdam is one of Europe’s top kite spots and the Wadden Sea can be crossed on foot at low tide with a guide.', 'In Amsterdam the canals are for boats and – on hot days – for swimming at the official spots.'], 'NZ': ['New Zealand fits fjords, volcanic lakes, glaciers and two coasts into one country. Kaikōura has sperm whales all year, Milford Sound pours with waterfalls after rain, Rotorua steams with geysers and Abel Tasman is made for kayaks.', 'Summer from December to March is beach and paddling season; the water stays cool, so the hot pools are never far away.'], 'NO': ['Norway is fjords: Geiranger and Nærøy cut deep into mountains, ferries and fast boats link villages, and kayaks glide under waterfalls in the midnight sun.', 'Lofoten has white beaches and Arctic surf, the north has orcas and humpbacks in winter around Tromsø and the northern lights over the same water from September to March.'], 'PH': ['The Philippines are 7,600 islands, and almost every one has a beach. El Nido and Coron in Palawan for limestone lagoons and wrecks, Boracay for its white sand, Moalboal for the sardine run, Donsol for whale sharks from February to May.', 'Typhoons can come from July to November; the dry months from December to May are the safe bet.'], 'SC': ['The Seychelles are granite islands polished smooth by the sea, unlike anything in the tropics. Anse Source d’Argent on La Digue, Anse Lazio on Praslin and the giant tortoises of Curieuse are the icons.', 'April, May and October, November are the calm months between the trade winds – clearest water, best snorkelling.'], 'ZA': ['South Africa sits where two oceans meet. The cold Atlantic gives Cape Town its penguins at Boulders Beach and its great white sharks; the warm Indian Ocean gives Durban its surf and the reefs of Sodwana Bay.', 'Hermanus is one of the world’s best places to watch southern right whales from the cliffs, from July to November.'], 'KR': ['South Korea is a peninsula of islands and harbour markets. Jeju has volcanic beaches, lava tubes and the haenyeo – women divers who still harvest the sea without tanks.', 'Busan’s Haeundae beach fills in summer, the fish markets serve hoe straight from the tanks and the east coast is best in July and August.'], 'SE': ['Sweden has 100,000 lakes and an archipelago of 30,000 islands outside Stockholm reached by the old white Waxholm boats. Summer is short and celebrated: swimming from smooth rocks, crayfish parties in August, saunas by the water.', 'The west coast around Bohuslän has fishing villages and the best shellfish, the north the midnight sun.'], 'TW': ['Taiwan is an island of hot springs and Pacific coast. Beitou in Taipei and the mountain springs are the national bath; Kenting in the south has coral reefs and surf, Green Island one of the few saltwater hot springs on Earth.', 'Typhoon season runs from July to October; spring and autumn are the easy months.'], 'TR': ['Turkey has four seas. The Turquoise Coast between Kaş and Fethiye is the classic – the Ölüdeniz lagoon, the sunken city at Kekova, gulet cruises past Lycian tombs – while the Aegean has Bodrum and the Black Sea its green mountains and hamsi.', 'Pamukkale’s white terraces and its antique pool add warm water inland; May to October is the long season.'], 'AE': ['The UAE is the Arabian Gulf at its warmest, with water above 30 °C in summer. Dubai and Abu Dhabi offer beaches, marinas, jet skis and some of the world’s biggest aquariums and water parks; Fujairah on the east coast has reefs and diving.', 'October to April is the comfortable season – summer is very hot.'], 'US': ['The United States have every kind of water: Hawaii’s reefs and big waves, California’s kelp forests and surf, Florida’s springs with manatees in winter, the Great Lakes, Maine’s rocky coast and the Colorado through the Grand Canyon.', 'Whale watching runs on both coasts, national parks protect the most spectacular shores, and every state has its own beach culture.'], 'VN': ['Vietnam is 3,200 km of coast from the limestone towers of Ha Long Bay to the islands of Phu Quoc. Hoi An and Da Nang have long beaches and lantern-lit rivers, Nha Trang dive sites and Con Dao turtles and quiet bays.', 'The seasons differ along the coast: the north is best from April to October, the centre from February to August, the south from November to April.'], 'AL': ['Albania’s Riviera is the Ionian at its clearest, from Himara to Ksamil, where small islands lie a swim or pedalo ride offshore opposite Corfu.', 'Prices are lower than across the water, beaches less crowded outside August, and Lake Ohrid on the border is one of the oldest lakes in Europe.'], 'EC': ['Ecuador means the Galápagos: sea lions that play with your fins, marine iguanas, the only tropical penguins and hammerheads at Wolf and Darwin – all protected by strict park rules.', 'On the mainland, the Pacific coast has surf at Montañita, humpbacks off Puerto López from June to September and ceviche everywhere.'], 'SI': ['Slovenia has 47 km of sea and much more water inland: Lake Bled with its island church reached by pletna boat, Lake Bohinj in the Triglav park and the Soča, an emerald river for rafting and kayaking.', 'On the coast, Piran’s Venetian old town swims off its stone quays.'], 'BG': ['Bulgaria’s Black Sea coast has long sandy beaches from Golden Sands near Varna to Sozopol’s old town, warm water from June to September and prices well below the Mediterranean.', 'Inland, mineral springs feed spa towns.']})
REGIONS = {'caribbean': ('PR BS BZ JM CU DO KY TC VI BQ AW CW LC BB AG AI MQ GP KN VC GD TT DM VG BL MF SX HT', ['The Caribbean is many seas in one: the Bahamas with their shallow turquoise banks and pink sands, the Cayman and Bonaire reefs where whole coastlines are marine parks, Belize’s barrier reef and Blue Hole, and the volcanic Windward Islands.', 'December to April is dry and calm; the hurricane season runs from June to November, peaking from August to October.']), 'indian-ocean': ('MV SC MU RE MG KM YT', ['The Indian Ocean islands – the Maldives, the Seychelles, Mauritius, Réunion – share warm water, coral reefs and lagoons, but each has its own weather.', 'Check the monsoon: calm seas move around the ocean through the year, and the cyclone season in the south runs from November to April.']), 'south-pacific': ('FJ TO WS VU NC CK PF', ['The South Pacific is a scatter of island nations – Fiji, Tonga, Samoa, Vanuatu, the Cook Islands – where village life still meets the lagoon.', 'Tonga is one of the few places to swim with humpback whales (July to October); Fiji is soft-coral country. Cyclones can come from November to April.']), 'society-islands': ('PF', None)}
THEMES = [('swim', 'Swim', 'wave', '#0891b2'), ('nature', 'Water landscapes', 'leaf', '#15803d'), ('boat', 'On the water', 'boat', '#ea580c'),
          ('dive', 'Under the water', 'mask', '#4338ca'), ('sea', 'Wildlife', 'whale', '#db2777'), ('warm', 'Warm water', 'spa', '#a35a14')]
CATS = {'warm': ['Thermal bath', 'Hot spring', 'Sauna & swim', 'Geysers'], 'nature': ['Waterfall', 'Lagoon', 'Fjord', 'Cave swimming', 'Glow-worm boat', 'Mountain lake', 'Ice trek', 'Fountains'],
        'boat': ['Kayaking', 'Rafting', 'Scenic cruise', 'Ferry', 'Boat trip', 'Island boat trip', 'Boat rental', 'Kayak rental', 'Jet ski', 'Wind sports', 'Culinary cruise', 'Conservation paddle', 'River tubing'],
        'swim': ['Beach', 'Drive-on beach', 'Swimming', 'Pool', 'Water park', 'Surf park', 'Surfing'],
        'dive': ['Diving', 'Snorkelling', 'Snorkelling trip', 'Wreck dive', 'Snorkel trail', 'Underwater art', 'Glass-bottom boat', 'Underwater heritage', 'Submarine'],
        'sea': ['Whale watching', 'Seal watching', 'Dolphin watching', 'Seabirds', 'Marine wildlife', 'Wildlife boat trip', 'Turtle watching', 'Shore wildlife', 'Shark watch', 'Seal centre', 'Bioluminescence', 'Salmon leap', 'Aquarium', 'Penguin watching', 'Polar bear watching', 'Flamingos']}
def cat(a):
    for k, v in CATS.items():
        if a in v: return k
    return 'swim'
def months(m): return [i + 1 for i in range(12) if (m or 0) >> i & 1]
FULL = {}
def first(s, pid=None):
    t = FULL.get(pid) or (s or '')
    parts = re.split(r'(?<=[.!?])\s', t.replace('…', '').strip())
    out = parts[0]
    if not re.search(r'[.!?]$', out): return (t[:160].rsplit(' ', 1)[0] + ' …') if t else ''
    return out
def card(p, col):
    ms = months(p.get('m'))
    strip = '<span class="hlM" aria-label="Good months">%s</span>' % ''.join('<i class="%s">%s</i>' % ('on' if i + 1 in ms else '', MN[i][0]) for i in range(12)) if ms else ''
    return ('<article class="hlC rgC" id="rg-%s" data-pn="%s" data-la="%.4f" data-lo="%.4f" style="--c:%s"><div class="hlH"><div><h3><a href="%s">%s</a></h3><small>%s · %s</small></div></div>%s<p>%s</p><p class="hlL"></p></article>') % (
        E(p['id']), E(p['n']), p['la'], p['lo'], col, E(p.get('u') or '/spots?lat=%s&lon=%s&name=%s' % (p['la'], p['lo'], p['n'].replace(' ', '%20'))), E(p['n']), E(p.get('sub') or ''), E(p['a']), strip, E(first(p.get('w'), p['id'])))
def combos(L, cname):
    """Two ready-made weekends: a strong anchor and the best complementary places within 60 km."""
    L = sorted(L, key=lambda p: -(p.get('s') or 0)); out = []; used = set()
    for a in L:
        if a['id'] in used or any(DS.km(a['la'], a['lo'], b[0]['la'], b[0]['lo']) < 150 for b in out): continue
        near = sorted(((DS.km(a['la'], a['lo'], p['la'], p['lo']), p) for p in L if p is not a and p['id'] not in used), key=lambda t: t[0])
        pick, cs = [], {cat(a['a'])}
        for d, p in near:
            if d > 60: break
            if cat(p['a']) not in cs: pick.append((d, p)); cs.add(cat(p['a']))
            if len(pick) == 3: break
        if len(pick) >= 2:
            out.append((a, pick)); used.update([a['id']] + [p['id'] for _, p in pick])
        if len(out) == 2: break
    html_ = []
    for a, pick in out:
        items = [[a['n'], a.get('u') or '', a['la'], a['lo']]] + [[p['n'], p.get('u') or '', p['la'], p['lo']] for _, p in pick]
        span = max(d for d, _ in pick)
        both = set(months(a.get('m')))
        for _, p in pick: both &= set(months(p.get('m'))) if p.get('m') else both
        html_.append('<div class="rgP"><h3>%s A few days around %s</h3><p>%s – then %s. Everything lies within %s of each other in a straight line%s.</p><p><button type="button" class="dsrTrip" data-trip-items="%s">%sSave all %d to a list</button></p></div>' % (
            ic('route'), E(a.get('sub') or a['n']), E(a['n']), ', '.join('%s (%s, %s away)' % (E(p['n']), E(p['a'].lower()), DS.fk(d)) for d, p in pick), DS.fk(span),
            ('; all of it is in season in ' + DS.mlist(sorted(both))) if both and len(both) < 12 else '', E(json.dumps(items, ensure_ascii=False, separators=(',', ':'))), ic('heart'), len(items)))
    return ''.join(html_)
def guide(cc, cname, D, page_has_map, ccs=None, intro=None):
    ccs = ccs or {cc}
    L = [p for p in D.places if (p.get('cc') or '').upper() in ccs and p.get('la') is not None]
    if len(L) < 3: return ''
    towns = [t for t in D.towns if t[2] in ccs]
    spots = []
    for f in glob.glob(os.path.join(R, 'spot', '*.html')):
        s = open(f, encoding='utf8').read(4000)
        if any('/flags/%s.png' % c.lower() in s for c in ccs):
            t = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S); spots.append(('/spot/' + os.path.basename(f)[:-5], html.unescape(re.sub(r'<[^>]+>', '', t.group(1))).strip() if t else os.path.basename(f)))
    cur = [r for r in D.cur.values() if (r[5] or '').upper() in ccs]
    by = {}
    for p in L: by.setdefault(cat(p['a']), []).append(p)
    # story
    paras = intro or INTRO.get(cc)
    if not paras:
        top = sorted(L, key=lambda p: -(p.get('s') or 0))[:4]
        k = sorted(by.items(), key=lambda t: -len(t[1]))
        paras = ['%s by the water: %s.' % (cname, '; '.join('%s – %s' % ({'swim': 'swimming', 'nature': 'water landscapes', 'boat': 'time on boats and paddles', 'dive': 'snorkelling and diving', 'sea': 'wildlife', 'warm': 'warm springs'}[c], ', '.join(p['n'] for p in sorted(v, key=lambda p: -(p.get('s') or 0))[:3])) for c, v in k[:3])),
                 'The strongest places here are %s.' % ', '.join(E(p['n']) for p in top)]
    # month bars
    cnt = [sum(1 for p in L if p.get('m') and p['m'] >> i & 1) for i in range(12)]; mx = max(cnt) or 1; best = [i for i, c in enumerate(cnt) if c == mx]
    ev = [e for e in D.events if (e.get('cc') or '').upper() in ccs and e.get('from')]
    bars = ''.join('<i style="--h:%d%%" class="%s" title="%s: %d places in season"><em>%s</em><b>%d</b></i>' % (round(100 * c / mx), 'b' if i in best else '', MN[i], c, MS[i][0], c) for i, c in enumerate(cnt))
    evs = ''.join('<li><a href="/events#ev-%s">%s</a><small>%s</small></li>' % (E(e['id']), E(e['n']), dt.date.fromisoformat(e['from']).strftime('%-d %b %Y')) for e in ev[:4])
    # practical
    air = sorted([a for a in D.air if a[4] in ccs and a[6]], key=lambda a: a[0])[:5]
    ferr = sum(1 for r in cur if r[1] == 'ferry')
    hz = []
    for h in D.haz:
        n = sum(1 for p in L if any(b[0] <= p['la'] <= b[2] and b[1] <= p['lo'] <= b[3] for b in h[2]))
        if n: hz.append((h, n))
    # best of rows
    rows = []
    for key, lab, ico, col in THEMES:
        v = sorted(by.get(key, []), key=lambda p: (-((p.get('s') or 0) + (15 if p['id'].startswith('x-') else 0)), p['n']))[:4]
        if not v: continue
        rows.append('<section class="rgT"><h3 style="--c:%s">%s%s <small>%d in %s</small></h3><div class="hlG">%s</div></section>' % (col, ic(ico), lab, len(by.get(key, [])), E(cname), ''.join(card(p, col) for p in v)))
    mapb = ''
    if not page_has_map:
        pts = [[p['n'], p['la'], p['lo'], p.get('u') or '#', cat(p['a']), p['a'], months(p.get('m'))] for p in L]
        j = json.dumps({'cats': [[k, l, c, i] for k, l, i, c in THEMES if by.get(k)], 'pts': pts}, ensure_ascii=False, separators=(',', ':'))
        os.makedirs(os.path.join(R, 'sx', 'rg'), exist_ok=True)
        mk = re.sub(r'[^a-z]+', '-', cname.lower())
        open(os.path.join(R, 'sx', 'rg', mk + '.json'), 'w', encoding='utf8').write(j)
        mapb = '<section class="dmTabMap" data-src="/sx/rg/%s.json" aria-label="Map of %s"><div class="tmHd"><h2>%s Everything in %s on one map</h2><p>Tap a dot for a preview.</p></div><div class="tmMap" role="region" aria-label="Map of %s"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>' % (mk, E(cname), ic('map'), E(cname), E(cname))
    kp = '<div class="rgK"><p><b>%d</b><span>experiences and highlights</span></p><p><b>%d</b><span>places in the directory</span></p>%s%s<p><b>%s</b><span>month with the most in season</span></p></div>' % (
        len(L), len(cur), ('<p><b>%d</b><span>beach-town guides</span></p>' % len(towns)) if towns else '', ('<p><b>%d</b><span>wind and wave spots</span></p>' % len(spots)) if spots else '', MS[best[0]])
    prac = []
    if air: prac.append('<li><b>Airports with the most connections</b><span>%s</span></li>' % E(', '.join('%s (%s)' % (a[0], a[1]) for a in air)))
    fslug = 'ferry-' + re.sub(r'[^a-z]+', '-', cname.lower())
    if ferr and os.path.exists(os.path.join(R, 'curated', 'ferry', fslug[6:] + '.html')): prac.append('<li><b>Ferries and boat piers</b><span>%d mapped – boats are often the nicest way between places here; see the <a href="/curated/ferry/%s">piers and departures</a>.</span></li>' % (ferr, E(re.sub(r'[^a-z]+', '-', cname.lower()))))
    if towns: prac.append('<li><b>Where to base yourself</b><span>%s</span></li>' % ', '.join('<a href="/%s">%s</a>' % (E(t[0]), E(t[1])) for t in towns[:8]))
    if spots: prac.append('<li><b>Wind and waves</b><span>%s</span></li>' % ', '.join('<a href="%s">%s</a>' % (E(u), E(n)) for u, n in spots[:6]))
    know = ''.join('<li><b>%s</b><span>%s Season: %s. %d of the places above lie in this zone. <a href="%s" target="_blank" rel="noopener nofollow">%s</a></span></li>' % (E(h[1]), E(h[5]), E(DS.mlist(h[3])), n, E(h[7]), E(h[6])) for h, n in hz[:4])
    sl = re.sub(r'[^a-z]+', '-', cname.lower())
    body = ('<section class="rgG" data-dm-section="Overview">%s<div class="rgS">%s</div>%s'   # 24.9.70: the map comes first, then the story
            '<h2 class="rgH">%s The best of %s</h2>%s'
            '<div class="rgTw"><section class="rgW"><h2 class="rgH">%s When to go</h2><p>How many of the places above are in season, month by month%s.</p><span class="rgBars" aria-hidden="true">%s</span>%s</section>'
            '<section class="rgW"><h2 class="rgH">%s Getting around</h2><ul class="rgL">%s</ul></section></div>'
            '%s%s'
            '<p class="rgAll">%s</p></section><!--rg-->') % (
        mapb, ''.join('<p>%s</p>' % (x if '<' in x else E(x)) for x in paras), kp,
        ic('star'), E(cname), ''.join(rows),
        ic('calendar'), ' – the busiest is %s' % MN[best[0]], bars, ('<h3>Events</h3><ul class="dsrL">%s</ul>' % evs) if evs else '',
        ic('compass'), ''.join(prac) or '<li><span>Use the map above and each place’s own guide for access.</span></li>',
        ('<section class="rgW"><h2 class="rgH">%s Know before you go</h2><ul class="rgL">%s</ul></section>' % (ic('shield'), know)) if know else '',
        ('<section class="rgW"><h2 class="rgH">%s Ready-made combinations</h2>%s</section>' % (ic('route'), combos(L, cname))) if len(L) >= 4 else '',
        ' · '.join(x for x in [('<a href="/water-experiences-%s">All experiences in %s</a>' % (E(sl), E(cname))) if os.path.exists(os.path.join(R, 'water-experiences-%s.html' % sl)) else '', ('<a href="/curated/%s">All directory places in %s</a>' % (E(sl), E(cname))) if os.path.exists(os.path.join(R, 'curated', sl + '.html')) else ''] if x))
    return body
def home_dest(D, names):
    """Home page: “Plan by country” becomes destination cards – flag, how much there is, the three strongest places, best month."""
    f = os.path.join(R, 'index.html')
    if not os.path.exists(f): return 0
    s = open(f, encoding='utf8').read()
    m = re.search(r'(Plan by country</h2>(?:(?!<h2).)*?)(<div class="(?:hLinks|rgDest)">(?:(?!<div).)*?</div>)', s, re.S)
    if not m: return 0
    cards = []
    # 24.9.48: one card per country, and only for pages that ARE that country – region pages (North Pacific, Coral Sea,
    # Southern Ocean …) carry a flag too and used to repeat their whole country's places under a region name
    try: CN = json.load(open(os.path.join(R, 'water/kg/cc-names.json'), encoding='utf8'))
    except Exception: CN = {}
    import unicodedata
    slug = lambda t: re.sub(r'[^a-z0-9]+', '', unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower())
    seen = set(); keep = {}
    for b, cc in names.items():
        nm = CN.get(cc, '')
        bb = b.replace('-', '')
        if nm and (bb == slug(nm) or bb in ('unitedkingdom', 'unitedstates', 'vietnam', 'southkorea', 'czechia', 'russia', 'turkiye', 'turkey') and slug(nm)[:5] == bb[:5] or (cc == 'GB' and bb == 'unitedkingdom') or (cc == 'US' and bb == 'unitedstates')) and cc not in seen:
            seen.add(cc); keep[b] = cc
    names = keep or names
    for b, cc in sorted(names.items(), key=lambda t: -sum(1 for p in D.places if (p.get('cc') or '').upper() == t[1])):
        L = [p for p in D.places if (p.get('cc') or '').upper() == cc]
        if not L: continue
        top = sorted(L, key=lambda p: -((p.get('s') or 0) + (15 if p['id'].startswith('x-') else 0)))[:3]
        cnt = [sum(1 for p in L if p.get('m') and p['m'] >> i & 1) for i in range(12)]; mx = max(cnt) or 1
        cards.append('<a class="rgD" href="/water-experiences-%s"><span class="rgDh"><img class="fl" loading="lazy" src="/flags/%s.png" width="20" height="15" alt=""><b>%s</b><small>%d places</small></span><span class="rgDt">%s</span><span class="rgDm" aria-hidden="true">%s</span></a>' % (
            E(b), cc.lower(), E(b.replace('-', ' ').title().replace(' And ', ' and ')), len(L), E(' · '.join(p['n'] for p in top)), ''.join('<i style="--h:%d%%"></i>' % round(100 * c / mx) for c in cnt)))
    s = s[:m.start(2)] + '<div class="rgDest">%s</div>' % ''.join(cards) + s[m.end(2):]
    s = s.replace('Plan by country</h2>', 'Plan by country</h2><p>Every country opens as a guide: the story, the best places by theme, when to go, getting around and ready-made combinations.</p>', 1) if 'Every country opens as a guide' not in s else s
    open(f, 'w', encoding='utf8').write(s); return len(cards)
def run():
    DS.D = DS.Data(); D = DS.D; n = 0
    try:
        for x in json.load(open(os.path.join(R, 'picks.json'), encoding='utf8')): FULL[x['id']] = x.get('w') or ''
    except Exception: pass
    names = {}
    for f in glob.glob(os.path.join(R, 'water-experiences-*.html')):
        s = open(f, encoding='utf8').read(6000)
        m = re.search(r'/flags/([a-z]{2})\.png', open(f, encoding='utf8').read())
        if m: names[os.path.basename(f)[len('water-experiences-'):-5]] = m.group(1).upper()
    cur_cc = {}
    for r in D.cur.values():
        b = r[8].split('#')[0].split('/')[-1]; cur_cc.setdefault(r[5].upper(), set()).add(b)
    targets = []
    for f in glob.glob(os.path.join(R, 'curated', '*.html')):
        b = os.path.basename(f)[:-5]
        cc = next((c for c, v in cur_cc.items() if any(x == b or x == b + '-2' or x.endswith('-' + b) or x.endswith('-' + b + '-2') for x in v)), None) or names.get(b)
        if cc: targets.append((f, cc, b))
    for b, cc in names.items(): targets.append((os.path.join(R, 'water-experiences-%s.html' % b), cc, b))
    for f, cc, b in targets:
        if not os.path.exists(f): continue
        s = open(f, encoding='utf8').read()
        s = re.sub(r'<section class="rgG".*?</section><!--rg-->', '', s, flags=re.S)
        cname = b.replace('-', ' ').title().replace(' And ', ' and ')
        has_map = 'class="dmTabMap"' in s
        if b in ('north-pacific', 'south-atlantic'): g = ''   # ocean pages: no single country guide
        elif b in REGIONS: g = guide(cc, cname, D, has_map, set(REGIONS[b][0].split()), REGIONS[b][1])
        else: g = guide(cc, cname, D, has_map)
        if not g: open(f, 'w', encoding='utf8').write(s); continue
        m = re.search(r'<section class="dmTabMap".*?</section>', s, re.S) if has_map else None
        if m: pos = m.end()
        else:
            mm = re.search(r'<main[^>]*>(\s*<div class="(?:dmWideW|wrap)">)?', s); pos = mm.end() if mm else -1
        if pos < 0: continue
        s = s[:pos] + g + s[pos:]
        open(f, 'w', encoding='utf8').write(s); n += 1
    h = home_dest(D, names)
    print('regions: %d country pages carry a destination guide; %d destination cards on the home page' % (n, h)); return n
if __name__ == '__main__': run()
