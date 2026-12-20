"""DipMapper 24.9.39 – rewrites the one-line atlas card texts ("X is a lagoon in Y near Z. Wikipedia covers it in 3 languages,
number 8 of 14 …") into a short, varied description: where it is, what to look out for at this kind of place, and how well known
it is. Only facts already on the card are used (name, kind, region, country, nearest town, language count, rank); the advice
sentences are general and true for the kind of place. Idempotent – a card is rewritten once (marked data-pr).
Usage: python3 _tools/atlas_prose.py [repo dir]"""
import glob, html, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
TIPS = {
 'waterfall': ['Falls carry the most water after heavy rain or snowmelt; in a dry spell the same drop can shrink to a thread, so it is worth checking recent weather before a long drive.',
  'Rocks near falling water are slick with spray and algae – shoes with real grip matter more here than anywhere else on a walk.',
  'The spray cools the air around the plunge pool on hot days, and soft morning light usually makes for the best photographs.',
  'Plunge pools hide cold water and strong circulation under the surface; look carefully before swimming and never jump from the top.'],
 'lagoon': ['Sheltered from open water, lagoons are usually calmer and warmer than the sea or lake beside them.',
  'Shallow lagoons are bird country: herons, waders and terns feed along the edges, best seen early in the morning or at dusk.',
  'Water in a lagoon changes quickly with rain and wind; where it opens to the sea or a river, the channel often carries a current.',
  'Mangroves, reeds or salt flats often line the shore – bring something against mosquitoes if you stay into the evening.'],
 'beach': ['Beaches change with the season and the weather: storms move sand, rivers bring silt, and the calmest swims usually come on still mornings.',
  'Where there are lifeguards, swim between their flags – rip currents are invisible from the sand but common on open beaches.',
  'Early morning is the quiet hour: firm sand for walking, few people and often the calmest water of the day.',
  'Shade is rarely free on a beach. Bring water and a hat, and check local rules on dogs, fires and parking before you go.'],
 'bay': ['A bay shelters the water from the open sea, which often means calmer swims, sailing schools and boats at anchor.',
  'Bays catch the evening light differently on each shore – the side facing west is usually the one for sunsets.',
  'Wind direction decides a day in a bay: an onshore breeze brings chop to the beach, an offshore one keeps it flat but can push swimmers out.',
  'Harbours and fishing boats often share a bay with swimmers; keep clear of channels and marked moorings.'],
 'cove': ['Coves are small by nature – often reached by a path or steps, and best before the boats and day visitors arrive.',
  'Rock walls around a cove make for good snorkelling along the edges, where fish shelter in cracks and weed.',
  'On tidal coasts the beach of a small cove can disappear at high water – check the tide times before settling in.',
  'The water in a cove is often clear and calm, but swells from the open sea still roll in on windy days.'],
 'fjord': ['Fjords are drowned glacial valleys: steep walls, deep cold water and waterfalls dropping straight into the sea after rain.',
  'Boat trips show a fjord best; from the water you see hanging valleys and farms that no road reaches.',
  'Even in summer the water in a fjord stays cold, and the weather can change within an hour – bring layers.',
  'Calm mornings turn a fjord into a mirror, which is when kayakers set out.'],
 'hot-spring': ['Hot springs vary a lot in temperature; test the water slowly, and do not stay in the hottest pools for long.',
  'Mineral water can stain swimwear and jewellery – leave silver behind and rinse afterwards.',
  'Many hot springs are busiest at weekends and on cold evenings; a weekday morning is often the calmest time.',
  'Natural pools have no lifeguard and can be slippery; check local rules, and keep your head above water where advised.'],
 'island': ['Islands run to the rhythm of their ferries and boats; check the timetable for the last connection back before you set out.',
  'Small islands often have their best beaches on the side facing away from the mainland and the prevailing wind.',
  'Fresh water, shops and shade can be scarce on an island – pack what you need for the day.',
  'Seabirds and seals favour the quieter corners of islands; keep your distance during the breeding season.'],
 'lighthouse': ['Lighthouses stand where the coast is most exposed, which makes them some of the best places for wide sea views and storm watching.',
  'Some lighthouses open their towers to visitors on set days; others are working stations you admire from outside – check before you go.',
  'Dusk is a good time to come: the light over the water changes quickly, and on working lighthouses the lamp begins to turn.',
  'The rocks around a lighthouse are often wild – stay on paths, especially in wind and high seas.'],
 'marina': ['Marinas are good places to find boat hire, sailing schools and harbour cruises, along with cafés on the quay.',
  'Evening is when a marina comes alive, with crews coming back in and the harbour lights on the water.',
  'Swimming is usually not allowed inside a marina; the nearest beach is rarely far away.',
  'Charter boats and skippered trips are often booked out in high season – reserve ahead if you want to sail.'],
 'reservoir': ['Reservoirs feed drinking water or power plants, so swimming rules differ from lake to lake – look for signs at the shore.',
  'Water levels in a reservoir can rise and fall by metres over the year, which changes beaches and boat launches.',
  'Dams and inflow areas often have strong currents and cold water; keep well away from them.',
  'Many reservoirs are quiet places for walking, cycling, fishing or paddling, with trails along the shore.'],
 'spring': ['Spring water comes up from underground at a steady temperature, often cold and crystal clear all year.',
  'Springs are fragile; stay on paths and do not stir up the bottom – the clarity is the whole point.',
  'Some springs are protected or feed drinking water, so bathing may not be allowed; check signs on site.',
  'Early morning light shows the colours of a spring pool best, before the surface is stirred by wind.'],
}
MORE = {'waterfall': ['Many falls freeze into ice curtains in a hard winter, a sight that draws photographers and, with guides, ice climbers.', 'Trails to waterfalls are often steep and wet in the last stretch; allow more time for the way back up than for the way down.', 'A long exposure on a tripod turns the water silky, but the cheapest trick is simply to come on an overcast day, when there are no harsh shadows.', 'Rainbows form in the spray when the sun stands behind you – mornings or late afternoons, depending on which way the fall faces.', 'Local stories and names often cling to waterfalls – a hermit, a lost bride, a devil’s bridge; the nearest village usually knows the tale.', 'After storms, logs and stones come down with the water; keep away from the foot of the fall when the river runs brown.'], 'lagoon': ['Flamingos, spoonbills and egrets often feed in the shallowest corners, where small fish and shrimp gather.', 'Kayaks and paddleboards suit lagoons well: the water is calm, and you can reach shores without paths.', 'Fishermen in many lagoons still use fixed traps and nets; give their poles and lines a wide berth.', 'At low water some lagoons smell of salt and mud – that is the life in the sediment, not pollution.', 'Sunsets over a lagoon are often doubled in the still water; the far shore facing west is the place to be.', 'Where a lagoon meets the sea, sand bars shift every season, so last year’s beach may be this year’s channel.'], 'beach': ['Rivers, rain and storms change water quality from day to day; the official bathing-water class on the map shows the long-term record.', 'Many beaches have a quieter end – walk ten minutes past the car park and the crowd thins out.', 'Watch the flags and signs: a red flag means no swimming, and it is there for a reason.', 'Sand gets hot enough to burn bare feet by midday in summer; sandals for the walk back are worth carrying.', 'Keep to marked paths through the dunes – the grasses that hold them together are easily trampled.', 'Sunrise beaches and sunset beaches are rarely the same; which way the shore faces decides your evening.'], 'bay': ['Bays often hold the warmest water on a coast, because shallow, sheltered water heats faster than the open sea.', 'Anchored yachts are a sign of good shelter – and often of a beach bar not far away.', 'Snorkelling is usually best along the rocky sides of a bay, not in the sandy middle.', 'In a long bay the wind can be calm at one end and blowing at the other; kiters and swimmers often use different shores.', 'Ferries and fishing boats come and go in many bays; listen for engines when you swim out.', 'Look at a bay from the headland first – from above you see sandbars, reefs and the colour of deeper water.'], 'cove': ['The best time for a cove is usually the first hour after sunrise, when the water is glassy and the boats have not arrived.', 'Many coves have no lifeguard and no shade; bring water, a hat and someone to swim with.', 'Cliffs around a cove can shed stones; do not settle directly under the rock face.', 'Coves are often reached by steps cut into the rock – easy going down, a workout coming back.', 'Small coves fill quickly in August; a weekday in June or September gives you the place almost alone.', 'The water in a rocky cove is often deep close to the shore – good for swimmers, less so for small children.'], 'fjord': ['Seals rest on skerries at the mouth of many fjords, and sea eagles circle the cliffs.', 'Fjord villages often have a quay where fishing boats sell the day’s catch in the afternoon.', 'Water in fjords is layered: a thin warmer top over cold depths, which is why a dive feels colder than a swim.', 'Roads along fjords are slow and winding; ferries are part of the route and run to a timetable.', 'Midsummer light lingers for hours in northern fjords; the evening is often the best time on the water.', 'Cruise ships visit the famous fjords on set days – look at the port calendar and pick a quiet one.'], 'hot-spring': ['Hot springs feel best on cold or rainy days – the contrast is the pleasure.', 'Many springs are sacred or traditional places; local customs about clothing, washing first or silence apply.', 'Drink plenty of water; hot pools dehydrate faster than you notice.', 'Some natural springs are too hot in places to touch; the warm bathing pool is often a little downstream.', 'Sulphur springs smell of eggs; the smell washes out of skin but lingers in towels.', 'Visiting at night under the stars is magical where it is allowed – bring a torch for the path.'], 'island': ['Many islands have only a few restaurants and shops outside high season; check what is open before you go.', 'Hire a bike on small islands – distances are short and parking is often limited or forbidden.', 'The ferry deck is part of the trip: dolphins, seabirds and the view back to the coast.', 'Weather on islands changes fast and can cancel boats; leave a buffer day if you need to be back.', 'Island beaches facing the open sea get the waves; those facing the mainland are usually calmer for swimming.', 'Rare plants and nesting birds make many islands protected; stay on paths and follow local signs.'], 'lighthouse': ['Old lighthouses often keep a keeper’s cottage, sometimes turned into a museum or a small café.', 'Ships still steer by many of these lights; the beam’s rhythm – its character – is unique to each one.', 'Lighthouses are good places to spot whales, dolphins and seabirds passing along the coast.', 'Climbing a tower usually means narrow, steep spiral stairs – not for everyone, but the view rewards it.', 'Paths to headland lighthouses can be exposed to wind; secure hats and keep children close.', 'Photographs work best with the tower against a dramatic sky – stormy days included.'], 'marina': ['Morning in a marina is for coffee and watching boats being readied; afternoons bring the returning crews.', 'Many marinas have harbour walls you can walk along for views of the coast and the sunset.', 'Fresh fish is often sold right on the quay where fishing boats share the harbour.', 'Skippered day trips are an easy way onto the water without a licence.', 'Marinas host regattas and boat shows in season; check the calendar for a lively day.', 'Shower blocks and fuel docks are for berth holders; visitors use the public facilities nearby.'], 'reservoir': ['Reservoir shores are often quiet and forested, with fewer people than natural lakes nearby.', 'Fishing is popular on many reservoirs; permits are usually sold locally or online.', 'Low water in late summer can reveal old walls, roads or even villages flooded when the dam was built.', 'Wind funnels along long reservoirs in valleys; sailors and windsurfers love it, paddlers should watch it.', 'Visitor centres at many dams explain how the water is used and sometimes offer tours inside the wall.', 'Water temperature in a deep reservoir stays cool well into summer – shorter swims, more bracing.'], 'spring': ['Many springs are the source of a river; following the stream down is a short and beautiful walk.', 'Spring water has fed villages for centuries; look for old troughs, chapels and wash houses nearby.', 'Some springs are tested and safe to drink, others not – trust signs, not taste.', 'Divers and snorkellers love the clarity of large springs, where visibility can exceed 30 m.', 'Springs keep the same temperature all year, so they steam on cold mornings and feel cool in summer.', 'The bottom of a spring is often fine sand or moss that is easily stirred up – move slowly.']}
for _k, _v in MORE.items(): TIPS[_k] = TIPS[_k] + _v
PLURAL = {'waterfall': 'waterfalls', 'lagoon': 'lagoons', 'beach': 'beaches', 'bay': 'bays', 'cove': 'coves', 'fjord': 'fjords', 'hot-spring': 'hot springs',
          'island': 'islands', 'lighthouse': 'lighthouses', 'marina': 'marinas', 'reservoir': 'reservoirs', 'spring': 'springs'}
PAT = re.compile(r'^(?:You find (?P<n1>.+?), an? (?P<t1>[^,]+), in |(?P<n2>.+?)(?: is an? |: an? )(?P<t2>[a-z -]+) in )(?P<where>.+?)(?: near (?P<near>[^.]+))?\.(?: Covered by Wikipedia in one language so far\.| Wikipedia covers it in (?P<blang>\d+|one) languages? – the best known [^.]+\.| Wikipedia covers it in (?P<lang>\d+) languages?(?:, number (?P<rk>\d+) of (?P<tot>\d+) in [^.]+ by that measure)?\.)?(?P<rest>.*)$', re.S)
def h(s):
    v = 0
    for c in s: v = (v * 31 + ord(c)) & 0xffffffff
    return v
def rewrite(name_html, p_html, kind):
    m = PAT.match(p_html)
    if not m: return None
    n = m.group('n1') or m.group('n2'); where = m.group('where'); near = m.group('near'); rest = m.group('rest') or ''
    parts = [x.strip() for x in where.split(',')]
    parts = [x for i, x in enumerate(parts) if i == 0 or x != parts[i - 1]]   # "Taiwan, Taiwan" → "Taiwan"
    region, country = (parts[0], parts[-1]) if len(parts) > 1 else (None, parts[0])
    k = h(html.unescape(n)); place = (region + ', ' + country) if region else country
    v = k % 4
    if near and v == 0: s1 = '%s lies in %s, a short way from %s.' % (n, place, near)
    elif near and v == 1: s1 = 'The nearest town to %s is %s, in %s.' % (n, near, place)
    elif near and v == 2: s1 = 'Head for %s in %s to find %s.' % (near, place, n)
    else: s1 = '%s is in %s%s.' % (n, place, (' – %s is the closest town' % near) if near else '')
    tips = TIPS.get(kind, []); s2 = (tips[(k >> 3) % len(tips)] + ' ' + tips[((k >> 3) + 1 + (k >> 11) % (len(tips) - 1)) % len(tips)]) if tips else ''
    lang, rk, tot = m.group('lang'), m.group('rk'), m.group('tot'); pl = PLURAL.get(kind, kind + 's'); s3 = ''
    bl = m.group('blang')
    if bl: s3 = ('It is the best-known %s in %s on this page, with Wikipedia articles in %s languages.' % (kind.replace('-', ' '), country, bl)) if bl != 'one' else ('It is the best-known %s in %s on this page, though only one Wikipedia edition covers it so far.' % (kind.replace('-', ' '), country))
    elif rk and tot:
        rk, tot, lang = int(rk), int(tot), int(lang)
        if rk <= 3 and tot >= 5: s3 = 'Few %s in %s are written about as widely: Wikipedia has it in %d languages, number %d of the %d on this page.' % (pl, country, lang, rk, tot)
        elif lang >= 10: s3 = 'With articles in %d languages it is known well beyond %s.' % (lang, country)
        elif rk > tot * 0.6: s3 = 'It is one of the lesser-known %s on this page – a local name rather than a landmark.' % pl
        else: s3 = 'Wikipedia covers it in %d languages, placing it %d of %d here.' % (lang, rk, tot)
    elif 'one language' in p_html: s3 = 'Little has been written about it so far – a local name rather than a landmark.'
    out = ' '.join(x for x in (s1, s2, s3) if x)
    return out + rest
def upgrade(p_html, name, kind):
    """24.9.39b: cards rewritten earlier carry one advice sentence – give them two from the larger pool, chosen per place."""
    tips = TIPS.get(kind, [])
    if not tips: return p_html
    txt = p_html
    for t in tips: txt = txt.replace(' ' + t, '')
    k = h(html.unescape(name)); a = (k >> 3) % len(tips); b = (a + 1 + (k >> 11) % (len(tips) - 1)) % len(tips)
    i = txt.find('. ') + 1
    return txt[:i] + ' ' + tips[a] + ' ' + tips[b] + txt[i:] if i > 0 else txt
def run():
    pages = cards = 0
    for f in sorted(glob.glob(os.path.join(R, 'atlas', '*-*.html'))):
        b = os.path.basename(f)[:-5]; kind = next((t for t in sorted(TIPS, key=len, reverse=True) if b.startswith(t + '-')), None)
        if not kind: continue
        s0 = s = open(f, encoding='utf8').read(); c = 0
        def sub(m):
            nonlocal c
            new = rewrite(m.group(2), m.group(3), kind)
            if new is None: return m.group(0)
            c += 1; return '%s<p data-pr="1">%s</p>' % (m.group(1), new)
        s = re.sub(r'(<div class="atB"><h3><span>\d+</span>(.*?)</h3>)<p>(.*?)</p>', sub, s)
        s = re.sub(r'(<div class="atB"><h3><span>\d+</span>(.*?)</h3>)<p data-pr="1">(.*?)</p>', lambda m: m.group(1) + '<p data-pr="1">' + upgrade(m.group(3), re.sub(r'<[^>]+>', '', m.group(2)), kind) + '</p>', s)
        if s != s0: open(f, 'w', encoding='utf8').write(s); pages += 1; cards += c
    print('atlas prose: %d cards rewritten on %d pages' % (cards, pages)); return cards
if __name__ == '__main__': run()
