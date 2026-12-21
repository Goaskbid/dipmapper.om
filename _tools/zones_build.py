"""DipMapper 24.9.43 – two crawlable guide pages built nightly from open data:
  danger-zones.html – every hazard region of the register (storm seasons, tsunami coasts, shark-incident regions,
                      algae and sargassum seasons, crocodiles) with months, what to do, the official source, the curated
                      places that lie inside it, and the live GDACS alerts baked by the nightly run;
  night-sky.html    – certified dark-sky places (Wikidata, CC0) with Milky Way months, the nearest water place we cover,
                      new-moon dates for the next twelve months, aurora latitudes and the water that glows at night.
Usage: python3 _tools/zones_build.py [repo]"""
import datetime as dt, hashlib, html, json, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
sys.path.insert(0, os.path.join(R, '_tools'))
import dossier as DS
E = lambda s: html.escape(str(s), quote=True)
def ic(n): return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg>' % n
KIND = {
 'storm': ('Storm seasons', 'storm', '#c2410c',
   ['Tropical storms are the one hazard you can plan around almost to the week. Every ocean basin has its season, and inside it a peak when the sea is warmest and the storms strongest. Outside the peak, most days are perfectly fine – inside it, a single system can close beaches, cancel boat trips and ground flights for days, and the swell it sends ahead can make a calm-looking bay dangerous hundreds of kilometres away.',
    'The practical rule: book flexible in the peak months, buy travel insurance before a storm is named (afterwards it is no longer covered), and follow the national weather service rather than social media. Hotels in storm regions have plans; listen to them. The days after a storm are often the worst for swimming – runoff, debris and strong rip currents linger.']),
 'tsunami': ('Tsunami coasts', 'wave', '#6741d9',
   ['Tsunamis are rare, fast and – this is the hopeful part – survivable if you know the signs. On these coasts a strong earthquake, or a long rolling one, is the warning itself. So is the sea suddenly pulling back and baring the seabed, or a roar from the ocean. Do not wait for a siren: walk inland or uphill at once, and stay there for hours, because the first wave is often not the largest.',
    'Most tsunami coasts mark evacuation routes with blue signs and the safe height above sea level. Take one minute on arrival to look where the nearest route leads from your hotel and your favourite beach – it is the most useful minute of the holiday.']),
 'shark': ('Shark-incident regions', 'shark', '#b4231a',
   ['Shark bites are extremely rare, even in the regions on this list – you face far greater risks on the drive to the beach. They are listed because local authorities run specific programmes there: nets, drumlines, listening stations, closures after sightings, or rules that limit swimming to protected zones.',
    'The habits that lower the odds further are simple: swim at patrolled beaches, avoid dawn and dusk, stay out of murky water after heavy rain and away from river mouths, fishing piers and schools of bait fish, and follow closures without argument. Apps and official sighting feeds in these regions are excellent – use them.']),
 'algae': ('Algae, red tide and sargassum', 'leaf', '#2f9e44',
   ['Warm, calm weeks can turn water green, streaky or soupy. Cyanobacteria ("blue-green algae") can make people and especially dogs ill; red tide irritates eyes and lungs and kills fish; sargassum seaweed is harmless in the water but piles up and smells of rotten eggs on the beach. None of them is a reason to cancel a trip – they are a reason to choose the right beach on the day.',
    'Look before you swim: if you cannot see your feet in knee-deep water, or the surface has a scum or paint-like film, stay out and keep dogs out too. Official bathing-water services post warnings; on sargassum coasts, beaches facing away from the swell and offshore islands are often clean while the main strip is covered.']),
 'croc': ('Crocodile country', 'croc', '#7c4a03',
   ['Saltwater crocodiles are the one animal on this page that treat people as prey. They live in rivers, estuaries, mangroves and along beaches – including water that looks perfectly inviting. Where signs warn, never swim, never clean fish at the water’s edge, and stand back from the bank.',
    'Locals follow simple rules and enjoy the water for a lifetime: swim only in designated, enclosed or officially croc-managed spots, camp well back from the water, and never return to the same spot at the edge at the same time each day.']),
}
def months_strip(ms, peak):
    return '<span class="hlM" aria-label="Months">%s</span>' % ''.join('<i class="%s">%s</i>' % ('pk' if i + 1 in peak else 'on' if i + 1 in ms else '', DS.MS[i][0]) for i in range(12))
def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:60]

DZ_ARTICLE = [
 ('Reading the water', 'Every coast in the world has its own temper. The Mediterranean in August is a bathtub; the same sea in a November mistral throws waves over the harbour walls of Marseille. The Caribbean that sparkles for postcards in March can be closed for a week in September while a hurricane passes four hundred kilometres away and sends its swell ahead. None of this is secret – lifeguards, fishermen and harbour masters read it every morning – but a visitor arriving for ten days rarely has the time to learn it. This page is that knowledge, gathered in one place: where the water asks for more respect, in which months, and what the people who live there do about it.'),
 ('The sea you cannot see: rip currents', 'On surf beaches the quietest-looking gap between the breaking waves is often the dangerous one. A rip current is water that waves have pushed up the beach finding its way back out – a river running seaward, darker, smoother, sometimes carrying foam and sand. It does not pull you under; it pulls you out, and it is exhaustion from swimming straight back against it that turns a scare into a tragedy. Lifesaving associations in the United States, Australia and Europe agree on the same answer: do not fight it, float, swim parallel to the beach until the pull stops, then come in at an angle – and raise an arm so a lifeguard can see you. Swim between the flags wherever there are flags; they are placed there that morning, for that day\'s sea.'),
 ('Storm seasons – the hazard you can plan around', 'Tropical storms are the one danger you can see coming months in advance. Every ocean basin has its season and inside it a peak: August to October in the Atlantic and Caribbean, July to October for typhoons in the western Pacific, January to March for the cyclones of northern Australia, the South Pacific and the islands off Madagascar. Outside the peak most days are simply sunny. Inside it, travel is still possible – prices are lower and beaches emptier – but book flexible, take insurance before a storm has a name, and follow the national weather service, not social media. The worst swimming days are often the ones just after a storm: runoff, debris and rips linger after the sky has cleared.'),
 ('When the sea steps back: tsunamis', 'Around the Pacific Ring of Fire, in the Indian Ocean and along parts of the Mediterranean the coast carries tsunami signs, and they are worth reading once on arrival. The natural warnings matter more than any siren: an earthquake that makes it hard to stand, a sea that suddenly draws back and leaves fish on the sand, a roar from the ocean. Any one of them means walk to high ground or the upper floors of a solid building at once, without waiting for an official alert, and stay there for hours – the first wave is often not the largest.'),
 ('Sharks, in proportion', 'Serious shark incidents are rare, far rarer than drowning, and they cluster in a handful of regions – parts of Florida, Western Australia, New South Wales, South Africa, Réunion and a few others listed below. The local advice is consistent: avoid dawn and dusk, murky water after rain, river mouths, and places where people are fishing or where bait fish are jumping; swim where others swim and where there are lifeguards. Where an island or a state has restricted swimming outside netted or guarded zones, as Réunion has, it has done so for a reason.'),
 ('Things that drift: jellyfish, algae and sargassum', 'In the tropical north of Australia the box jellyfish and the tiny Irukandji arrive with the warm months, roughly from October or November to May; locals swim inside stinger nets, wear full-length lycra suits, and keep vinegar on the beach for box-jellyfish stings. Across the Caribbean, mats of brown sargassum seaweed now wash in most springs and summers, worst on east-facing coasts – harmless to swim beside at sea, unpleasant and smelly when it rots on the sand. On Florida\'s Gulf coast red tide can make the air sting; in Europe\'s lakes late summer brings blue-green algae, which is the moment to keep children and dogs out of green, soupy water and to check the official bathing-water notice.'),
 ('Crocodile country', 'In northern Australia and in parts of South-East Asia, Africa and the Americas the largest danger in fresh and brackish water is not the water itself. Saltwater crocodiles live in rivers, estuaries, billabongs and along beaches that look perfectly inviting. The rule there is short: swim only where a sign or a ranger says it is safe, keep well back from the water\'s edge, and never clean fish or camp next to it.'),
 ('Before you go in', 'Most of what keeps people safe by the water is unglamorous. Cold water – anything under about 15 °C – takes the breath away in the first minute; get in slowly and keep the head up until the gasp passes. Never swim alone where no one can see you, never swim after drinking, and treat a closed beach as closed. And remember what this page is: a map of seasons and of where care pays off, drawn from official sources. It is not a forecast and not a guarantee – the lifeguard on the beach that morning always knows more than we do.'),
]
def dz_article(D):
    import datetime
    mo = datetime.date.today().month; MNL = ['January','February','March','April','May','June','July','August','September','October','November','December']
    now = []
    for h in getattr(D, 'haz', []) or []:
        try:
            months, peak = h[3], h[4]
            if mo in months: now.append(('<li><b>%s</b> %s</li>' % (E(h[1]), 'peak now' if mo in peak else 'in season')))
        except Exception: pass
    box = ('<aside class="dzNow"><h3>%s In %s</h3><p>These zones are in season this month – the cards below say what to do.</p><ul>%s</ul></aside>' % (ic('calendar'), MNL[mo-1], ''.join(now[:14]))) if now else ''
    return '<article class="khS dzArt" id="article"><h2>%s The world\'s danger zones by the water – and how locals live with them</h2>%s%s</article>' % (ic('book'), box, ''.join('<h3>%s</h3><p>%s</p>' % (E(t), E(x)) for t, x in DZ_ARTICLE))
def danger(D):
    places = D.places; cards = {}; pts = []
    for h in D.haz:
        k, name, boxes, ms, peak, what, src, url = h
        inside = [p for p in places if any(b[0] <= p['la'] <= b[2] and b[1] <= p['lo'] <= b[3] for b in boxes)]
        inside.sort(key=lambda p: -(p.get('s') or 0))
        la = (boxes[0][0] + boxes[0][2]) / 2; lo = (boxes[0][1] + boxes[0][3]) / 2
        sid = 'dz-' + slug(name); pts.append([name, round(la, 3), round(lo, 3), '#' + sid, k, KIND[k][0], ms if len(ms) < 12 else []])
        lk = ''.join('<li><a href="%s">%s</a><small>%s</small></li>' % (E(p.get('u') or '/spots?lat=%s&amp;lon=%s' % (p['la'], p['lo'])), E(p['n']), E(p['a'])) for p in inside[:5])
        season = ('All year' if len(ms) == 12 else DS.mlist(ms)[:1].upper() + DS.mlist(ms)[1:]) + ((' · peak ' + DS.mlist(peak)) if peak else '')
        cards.setdefault(k, []).append(
            '<article class="hlC dzC" id="%s" data-nocv="1" style="--c:%s"><div class="hlH"><span class="hlI">%s</span><div><h3>%s</h3><small>%s</small></div></div>%s<p>%s</p>%s<p class="hlL"><a class="kgCta" href="%s" target="_blank" rel="noopener nofollow">Source: %s</a></p></article>' % (
                sid, KIND[k][2], ic(KIND[k][1]), E(name), E(season), months_strip(ms, peak), E(what),
                ('<p class="dzIn"><b>%d of our curated places lie in this zone</b>, among them:</p><ul class="dsrL">%s</ul>' % (len(inside), lk)) if inside else '', E(url), E(src)))
    j = json.dumps({'cats': [[k, v[0], v[2], v[1]] for k, v in KIND.items()], 'pts': pts}, ensure_ascii=False, separators=(',', ':'))
    mp = 'sx/m-dangers-%s.json' % hashlib.md5(j.encode()).hexdigest()[:10]
    for f in os.listdir(os.path.join(R, 'sx')):
        if f.startswith('m-dangers-') and f != os.path.basename(mp): os.remove(os.path.join(R, 'sx', f))
    open(os.path.join(R, mp), 'w', encoding='utf8').write(j)
    al = DS.J('water/alerts.json', {}) or {}
    live = []
    for f in (al.get('features') or [])[:12]:
        pr = f.get('properties') or {}
        if pr.get('alertlevel', '').lower() in ('orange', 'red') or pr.get('eventtype') in ('TC', 'TS'):
            live.append('<li><b>%s</b><small>%s · %s alert</small></li>' % (E(pr.get('name') or pr.get('eventname') or 'Event'), E((pr.get('fromdate') or '')[:10]), E((pr.get('alertlevel') or '').title())))
    livebox = ('<section class="khS"><h2>%s Live now: alerts from GDACS</h2><p>Orange and red alerts and tropical cyclones from the Global Disaster Alert and Coordination System (UN and European Commission), as of %s. The swim map shows them live.</p><ul class="dsrL">%s</ul></section>' % (ic('siren'), E((al.get('at') or '')[:10]), ''.join(live))) if live else ''
    jumps = ''.join('<a class="hlJ" href="#%s" style="--c:%s"><b>%s</b><small>%d region%s</small></a>' % (k, v[2], v[0], len(cards.get(k, [])), '' if len(cards.get(k, [])) == 1 else 's') for k, v in KIND.items() if cards.get(k))
    secs = ''.join('<section class="khS hlS" id="%s"><h2>%s %s <small>%d</small></h2>%s<div class="hlG">%s</div></section>' % (k, ic(v[1]), v[0], len(cards[k]), ''.join('<p>%s</p>' % E(t) for t in v[3]), ''.join(cards[k])) for k, v in KIND.items() if cards.get(k))
    body = ('<p class="crumb"><a href="/">DipMapper</a> › <a href="/water-know-how">Know-how</a> › Danger zones</p><h1>Danger zones by the water: storms, tsunamis, sharks, algae and crocodiles</h1>'
            '<p class="lede">Where and when the sea and lakes ask for extra care – each zone with its season, what to do, the official source and the places we cover inside it. Nothing here is a reason to stay at home; it is the knowledge that lets you choose the right week and the right beach.</p>'
            '<section class="dmTabMap" data-src="/%s" aria-label="Map of the danger zones"><div class="tmHd"><h2>%s Where they are</h2><p>One colour per hazard – tap a dot for the zone.</p></div><div class="tmMap" role="region" aria-label="Map of the danger zones"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>'
            '%s<div class="hlJs">%s</div>%s%s'
            '<section class="khS"><h2>%s Read more</h2><p>Practical guides: <a href="/rip-currents">rip currents</a>, <a href="/jellyfish-and-stings">jellyfish and stings</a>, <a href="/blue-green-algae">blue-green algae</a>, <a href="/lake-swimming-safety">lake safety</a>, <a href="/cold-water-swimming">cold water</a> and the <a href="/sea-risk-calendar">sea-risk calendar</a> month by month. Every place page now has its own safety block that names the zones it lies in.</p></section>') % (mp, ic('map'), dz_article(D), jumps, livebox, secs, ic('shield'))
    ld = {'@context': 'https://schema.org', '@type': 'Article', 'headline': 'Danger zones by the water', 'about': [v[0] for v in KIND.values()]}
    import curate_osm
    curate_osm.page('danger-zones.html', 'Danger zones by the water – storm seasons, tsunami coasts, sharks, algae | DipMapper', 'Where and when storms, tsunamis, shark incidents, algae blooms and crocodiles call for care by the water – seasons, what to do, official sources.', body, ld)
    return len(D.haz)
def night(D):
    nm = DS.new_moons(13); cards = []; pts = []
    for p in sorted(D.dark, key=lambda p: (p[4] or 'zz', p[1])):
        qid, name, la, lo, cc, des, img, web, wiki, area = p
        mw = DS.milky_way_months(la); near = [x for x in D.plG.near(la, lo, 150, 2)]
        tz = D.tzof(la, lo); sj = DS.sun_times(la, lo, tz, 6); sd = DS.sun_times(la, lo, tz, 12)
        sid = 'ds-' + slug(name)
        pts.append([name, round(la, 3), round(lo, 3), '#' + sid, 'sky', 'Dark-sky place', mw])
        txt = ['%s is a certified %s%s.' % (E(name), E(des), (' covering about %s km²' % format(int(area), ',')) if area else '')]
        if mw: txt.append('The core of the Milky Way stands high enough after dark in %s.' % DS.mlist(mw))
        if abs(la) >= 54: txt.append('At this latitude auroras are possible on strong nights.')
        if sj[1] and sd[1]: txt.append('Darkness falls late in midsummer (sunset about %s in late June) and early in winter (about %s in late December).' % (sj[1], sd[1]))
        if near:
            d, q = near[0]
            txt.append('Water nearby: <a href="%s">%s</a> (%s, %s away)%s.' % (E(q.get('u') or '/spots?lat=%s&amp;lon=%s' % (q['la'], q['lo'])), E(q['n']), E(q['a'].lower()), DS.fk(d), (' and <a href="%s">%s</a>' % (E(near[1][1].get('u') or '#'), E(near[1][1]['n']))) if len(near) > 1 and near[1][1].get('u') else ''))
        links = []
        if web: links.append('<a class="kgCta" href="%s" target="_blank" rel="noopener nofollow">Website</a>' % E(web))
        if wiki: links.append('<a href="https://en.wikipedia.org/wiki/%s" target="_blank" rel="noopener">Wikipedia</a>' % E(wiki))
        links.append('<a href="/dark-sky-explorer?lat=%s&amp;lon=%s">Tonight’s darkness</a>' % (la, lo))
        cards.append('<article class="hlC" id="%s" data-pn="%s" data-la="%.4f" data-lo="%.4f" style="--c:#312e81"><div class="hlH"><span class="hlI">%s</span><div><h3>%s</h3><small>%s%s</small></div></div>%s<p>%s</p><p class="hlL">%s</p></article>' % (
            sid, E(name), la, lo, ic('star'), E(name), ('<img class="fl" src="/flags/%s.png" width="20" height="15" alt="" loading="lazy"> ' % E(cc)) if cc and os.path.exists(os.path.join(R, 'flags', cc + '.png')) else '', E(des), months_strip(mw, []), ' '.join(txt), ' '.join(links)))
    glow = [p for p in D.places if any(w in (p['a'] + ' ' + p['n']).lower() for w in ('biolum', 'glow', 'aurora', 'northern light'))]
    gl = ''.join('<li><a href="%s">%s</a><small>%s · %s</small></li>' % (E(p.get('u') or '#'), E(p['n']), E(p['a']), E(p.get('sub') or p.get('cc') or '')) for p in glow)
    j = json.dumps({'cats': [['sky', 'Dark-sky place', '#312e81', 'star']], 'pts': pts}, ensure_ascii=False, separators=(',', ':'))
    mp = 'sx/m-nightsky-%s.json' % hashlib.md5(j.encode()).hexdigest()[:10]
    for f in os.listdir(os.path.join(R, 'sx')):
        if f.startswith('m-nightsky-') and f != os.path.basename(mp): os.remove(os.path.join(R, 'sx', f))
    open(os.path.join(R, mp), 'w', encoding='utf8').write(j)
    moons = ''.join('<li><b>%s</b><small>%s</small></li>' % (d.strftime('%-d %b'), d.strftime('%Y')) for d in nm)
    body = ('<p class="crumb"><a href="/">DipMapper</a> › <a href="/activities">To do</a> › Night sky</p><h1>Night sky by the water: dark-sky places, Milky Way months and new moons</h1>'
            '<p class="lede">A lake that turns into a mirror for the stars, a beach where the Milky Way rises out of the sea, a bay that glows blue when you trail your hand through it – the night is half of what water places can give. These are the certified dark-sky places of the world, when the Milky Way shows there, the darkest nights of the coming year and the water that lights up on its own.</p>'
            '<section class="dmTabMap" data-src="/%s" aria-label="Map of the dark-sky places"><div class="tmHd"><h2>%s Where the sky is darkest</h2><p>Every certified dark-sky place – tap a dot for the details.</p></div><div class="tmMap" role="region" aria-label="Map of dark-sky places"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>'
            '<section class="khS"><h2>%s The darkest nights of the next year</h2><p>New moon is when the sky is darkest. The nights two or three days either side are nearly as good – the moon sets early in the evening or rises late. Pick one of these dates for a lake or beach far from town lights and give your eyes twenty minutes to adapt, without looking at a phone.</p><ul class="dsMoon">%s</ul></section>'
            '<section class="khS"><h2>%s How to read the sky here</h2><p>The bright core of the Milky Way sits in the southern sky. From mid-northern latitudes it shows from spring to late summer, best in the second half of the night in spring and right after dark in July and August; in the southern hemisphere it rises almost overhead in the winter months and stays up for most of the night. The month strip on every card is computed for that place: the months when the core is at least ten degrees above the horizon during full astronomical darkness.</p>'
            '<p>North of about 60° (and south of about −60°) the northern and southern lights are part of the sky on many clear nights between September and March; between 54° and 60° they appear on nights of strong solar activity, low over the polar horizon. Water doubles them: a still lake or a wet beach reflects the aurora and the stars.</p></section>'
            '<section class="khS hlS" id="glow"><h2>%s Water that glows</h2><p>Bioluminescent bays and glow-worm caves are the night-time water experiences in our catalogue. They are darkest – and brightest – on new-moon nights.</p><ul class="dsrL">%s</ul></section>'
            '<section class="khS hlS" id="places"><h2>%s Certified dark-sky places <small>%d</small></h2><p>Certification comes from DarkSky International and means a place protects its night: shielded lighting, outreach, and a sky dark enough to show the Milky Way with the naked eye. Every card shows the Milky Way months for its latitude, the nearest water place in our catalogue and a link to tonight’s darkness forecast.</p><div class="hlG">%s</div></section>'
            '<p class="note">Places: Wikidata (CC0), checked nightly. Milky Way months, new moons and sun times are computed by DipMapper.</p>') % (mp, ic('map'), ic('moon'), moons, ic('star'), ic('sparkle'), gl, ic('star'), len(cards), ''.join(cards))
    ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Dark-sky places', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'Place', 'name': p[1], 'geo': {'@type': 'GeoCoordinates', 'latitude': p[2], 'longitude': p[3]}}} for i, p in enumerate(D.dark)]}
    import curate_osm
    curate_osm.page('night-sky.html', 'Night sky by the water – dark-sky places, Milky Way months, new moons | DipMapper', 'Certified dark-sky places of the world with Milky Way months, the nearest water, new-moon dates and the water that glows at night.', body, ld)
    return len(cards)
def trips():
    body = ('<p class="crumb"><a href="/">DipMapper</a> › Your trips</p><h1>Your trips: collect, combine and share water experiences</h1>'
            '<p class="lede">Put beaches, dives, boat trips, thermal baths, harbour restaurants, festivals and night-sky places into one trip – or several, one for every holiday you are dreaming about. See them on a map in a sensible order, find the months that suit all of them, and send the trip to friends by WhatsApp with a photo card.</p>'
            '<div id="dmTrips" data-nocv="1"><p class="tmLoad">Loading your trips …</p></div>'
            '<section class="khS"><h2>%s How trips work</h2><p>Every place, experience, venue, event and highlight on DipMapper has an <b>Add to trip</b> button. Your trips stay in this browser – no account, nothing sent to us. A trip you share travels inside the link, so whoever opens it sees the same catalogue, map and months, and can keep it as their own.</p>'
            '<p>Good combinations start from one anchor: a whale season, a festival date or a dark-sky week around new moon. Add what lies within a day’s drive – every place page lists what combines well with it – and the trip shows the route from stop to stop and the months when everything is in season.</p></section>') % ic('suitcase')
    import curate_osm
    curate_osm.page('trips.html', 'Your trips – collect, combine and share water experiences | DipMapper', 'Build trip lists of beaches, dives, boat trips, thermal baths, restaurants and events, see them on a map with the best months, and share them by WhatsApp.', body, {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': 'DipMapper trips', 'applicationCategory': 'TravelApplication'})
    f = os.path.join(R, 'trips.html'); t = open(f, encoding='utf8').read()
    m = re.search(r'/dm-place\.js\?v=[0-9a-f]+', t); ph = [x for x in os.listdir(R) if x == 'dm-photos.js']
    tok = None
    for g in ('pick-park-alpamare.html', 'highlights.html'):
        mm = re.search(r'/dm-photos\.js\?v=([0-9a-f]+)', open(os.path.join(R, g), encoding='utf8').read()) if os.path.exists(os.path.join(R, g)) else None
        if mm: tok = mm.group(1); break
    if tok and 'dm-photos.js' not in t: t = t.replace('</body>', '<script src="/dm-photos.js?v=%s" defer></script></body>' % tok, 1)
    open(f, 'w', encoding='utf8').write(t)
    return 1
def run():
    DS.D = DS.Data(); a = danger(DS.D); b = night(DS.D); trips()
    print('zones: %d danger zones, %d dark-sky places' % (a, b)); return a + b
if __name__ == '__main__': run()
