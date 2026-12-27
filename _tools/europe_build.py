"""DipMapper 25.0.3 – underwater-europe.html: the best snorkelling, diving and whale and dolphin encounters in Europe,
each with what you see, the months, getting there and the rules of the authority in charge. Map first.
Usage: python3 _tools/europe_build.py [repo]"""
import json, os, sys
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
sys.path.insert(0, os.path.join(R, '_tools'))
import hotspots_build as HB
HB.R = R
SEC = [
 ('snorkel', 'Snorkelling in Europe', 'mask', 'You need nothing but a mask, fins and calm water. These are the places where protection has brought the fish back close to shore.', [
  ('Port-Cros, Plage de la Palud', 'fr', 43.211, 6.668, 'France\'s first underwater trail', 'Port-Cros became Europe\'s first marine national park in 1963. On its north side, a walk of about 30–40 minutes from the harbour, the Plage de la Palud has an underwater trail marked by six buoys with panels below the surface. It shows seagrass meadows, rocks and the fish of a protected sea – groupers included – to anyone who can swim with fins.', 'Free access, from 15 June to 15 September; no swimming on days of strong mistral. Boats from Hyères and Le Lavandou.'),
  ('Medes Islands', 'es', 42.05, 3.22, 'The Costa Brava\'s protected aquarium', 'Off L\'Estartit, the Medes Islands have been protected since 1983. Snorkellers find bream, groupers and octopus around the islets; glass-bottom boats show the rest.', 'Boat trips from L\'Estartit; snorkelling in marked zones; diving fees and quotas apply.'),
  ('Cabrera', 'es', 39.15, 2.94, 'An island national park south of Mallorca', 'The Cabrera Archipelago Maritime-Terrestrial National Park lies an hour by boat from Colònia de Sant Jordi. Its water is among the clearest in the Balearics; day boats stop in the harbour bay for snorkelling.', 'Visits by authorised boats; mooring and diving require a park permit.'),
  ('Gozo and Comino', 'mt', 36.05, 14.25, 'Limestone, caves and very clear water', 'The Maltese islands are a favourite of European divers and snorkellers: the Blue Lagoon of Comino, the inland sea at Dwejra and countless rocky coves with water warm enough from June to October.', 'Comino\'s Blue Lagoon has visitor limits in summer; book early or go late in the day.'),
 ]),
 ('dive', 'Diving in Europe', 'coral', 'From warm Mediterranean walls to a fissure between two continents.', [
  ('Silfra, Þingvellir', 'is', 64.256, -21.117, 'Between two tectonic plates', 'In Iceland\'s Þingvellir National Park, a UNESCO World Heritage Site, the Silfra fissure is filled with glacial meltwater so clear that divers and snorkellers can see across the crack between the North American and Eurasian plates. Water stays at about 2–4 °C all year.', 'Guided trips only; snorkellers wear drysuits (operators set a minimum age, usually 12); divers need a drysuit certification or documented drysuit experience. Park rules on thingvellir.is.'),
  ('Museo Atlántico, Lanzarote', 'es', 28.85, -13.81, 'Europe\'s first underwater museum', 'Off Playa Blanca in the bay of Las Coloradas, British sculptor Jason deCaires Taylor sank more than 300 sculptures at about 12–15 metres. The museum opened in 2016–17 and is slowly turning into a reef.', 'Visits with Lanzarote dive centres; divers need a qualification for 15 metres (a short course).'),
  ('Zenobia, Larnaca', 'cy', 34.90, 33.66, 'A ferry full of lorries on the seabed', 'The Swedish ferry sank on her maiden voyage in 1980 just off Larnaca and lies on her side between 16 and 42 metres in warm, clear water.', 'Boats from Larnaca marina; advanced and technical dives.'),
  ('Scapa Flow, Orkney', 'gb', 58.88, -3.20, 'The German fleet that scuttled itself', 'Seven ships of the German High Seas Fleet, scuttled on 21 June 1919, still lie on the bottom of the Orkney anchorage. Cold, dark and historic.', 'Dive boats from Stromness; drysuit diving; the wrecks are scheduled monuments.'),
  ('Azores', 'pt', 37.75, -25.67, 'Ocean diving in the middle of the Atlantic', 'Summer brings blue sharks, mobula rays at the Princess Alice Bank and big schools around volcanic seamounts.', 'Licensed operators only for shark and mobula trips.'),
 ]),
 ('whales', 'Whales and dolphins in Europe', 'whale', 'Europe has resident dolphins, wintering orcas and some of the best whale watching in the world – watch from a boat or the shore, swim only where it is allowed.', [
  ('Northern Norway (Alta and Skjervøy)', 'no', 70.03, 23.0, 'Orcas and humpbacks following the herring', 'From about November to late January, orcas and humpback whales follow the herring into the fjords of Troms and Finnmark. For years Skjervøy was the base; in the 2026–27 winter much of the herring moved towards Altafjord and many whales followed, so operators have adapted their trips. Snorkelling near orcas is offered by licensed operators, usually from age 14.', 'Approach rules limit boats and time in the water; check where your tour actually starts – Tromsø, Skjervøy or Alta.'),
  ('Azores dolphins', 'pt', 37.74, -25.67, 'Europe\'s classic place to swim with wild dolphins', 'Common, bottlenose and spotted dolphins live around the islands; licensed boats from São Miguel, Pico and Faial take small groups into the water with them, and sperm whales are seen all year.', 'Regional licence system for watching and swimming; the dolphins decide.'),
  ('Chanonry Point, Moray Firth', 'gb', 57.574, -4.093, 'Bottlenose dolphins from a shingle spit', 'On the Black Isle near Inverness, the bottlenose dolphins of the Moray Firth hunt salmon in the narrows a few metres from the beach, best on a rising tide in summer.', 'Watch from the shore; no swimming with the dolphins.'),
  ('Lošinj', 'hr', 44.53, 14.47, 'The Adriatic\'s resident dolphins', 'Around the island of Lošinj a resident population of bottlenose dolphins has been studied for decades; the island has a dolphin education centre and boat tours follow a code of conduct.', 'Watching only, at a distance; boats keep to the code of conduct.'),
  ('Strait of Gibraltar, Tarifa', 'es', 36.01, -5.60, 'Orcas, pilot whales and dolphins between two continents', 'Whale-watching boats from Tarifa find dolphins and pilot whales all year and, in summer, orcas that follow the bluefin tuna.', 'Spanish rules on approach distances; trips can be cancelled in strong Levante wind.'),
 ]),
]
def run():
    import curate_osm; curate_osm.R = R
    pts = []
    for k, t, i_, intro, L in SEC:
        for n, cc, la, lo, h, *_ in L: pts.append([n, la, lo, '#%s-%s' % (k, HB.slug(n)), k, h, None, cc])
    json.dump({'pts': pts, 'cats': [['snorkel', 'Snorkelling', '#0e7490', 'mask'], ['dive', 'Diving', '#1d4ed8', 'coral'], ['whales', 'Whales and dolphins', '#6741d9', 'whale']], 'ic': 'mask', 'col': '#0e7490'},
              open(os.path.join(R, 'water', 'europe-underwater-map.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    E, ic, FL = HB.E, HB.ic, HB.FL
    secs = ''.join('<h2 id="%s">%s %s</h2><p class="hsN">%s</p><div class="hsW">%s</div>' % (k, ic(i_), E(t), E(intro), ''.join('<article class="hsC" id="%s-%s"><h3>%s</h3><p class="hsK">%s %s</p><p>%s</p><p class="hsG">%s <span>%s</span></p></article>' % (k, HB.slug(n), E(h), FL(cc), E(n), E(tx), ic('shield'), E(x)) for n, cc, la, lo, h, tx, x in L)) for k, t, i_, intro, L in SEC)
    css = ('<style>.hsW{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr));margin:12px 0 28px}'
           '.hsC{background:#fff;border:1px solid #dcebe8;border-radius:18px 4px 18px 4px;padding:16px 18px}.hsC h3{margin:0 0 4px;font-size:1.08rem;line-height:1.3}'
           '.hsK{margin:0 0 8px;color:#0b6e7f;font-weight:600;display:flex;gap:6px;align-items:center;font-size:.92rem}.hsG{font-size:.92rem;color:#334155;display:flex;gap:6px;align-items:flex-start}.hsG .ic{flex:none;margin-top:3px}.hsG span{flex:1}.hsN{max-width:760px}</style>')
    body = css + ('<p class="crumb"><a href="/">DipMapper</a> › Underwater Europe</p><h1>Snorkelling, diving, whales and dolphins in Europe</h1>'
            '<section class="dmTabMap" data-src="/water/europe-underwater-map.json" aria-label="Map: underwater Europe"><div class="tmHd"><h2>%s Europe below the surface</h2><p>Tap a dot to read what you see there and when.</p></div><div class="tmMap" role="region" aria-label="Map: underwater Europe"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>'
            '<p class="lede hsN">You do not have to fly to the tropics. Europe has marine national parks where groupers swim to the shore, a fissure between two continents, wrecks from both world wars and some of the best whale watching on the planet. For the world\'s great reefs and encounters see <a href="/marine-biodiversity-hotspots">marine biodiversity hotspots</a>.</p>%s'
            '<p class="chSrc">Background: Parc national de Port-Cros (underwater trail leaflet); Côte d\'Azur France tourism (trail season); Þingvellir National Park diving rules; spain.info and PADI (Museo Atlántico); Visit Tromsø (winter whale season and the move to Altafjord); operators\' published rules. Seasons and rules change – the authority\'s own page always wins.</p>') % (ic('map'), secs)
    items = [{'@type': 'ListItem', 'position': i + 1, 'name': p[0], 'url': 'https://dipmapper.com/underwater-europe' + p[3]} for i, p in enumerate(pts)]
    curate_osm.page('underwater-europe.html', 'Snorkelling, diving, whales and dolphins in Europe',
                    'Port-Cros, Medes, Cabrera, Gozo, Silfra, Museo Atlántico, Zenobia, Scapa Flow, Azores, Norway\'s orcas, Moray Firth and Lošinj dolphins: months, access and rules.',
                    body, {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Underwater Europe', 'itemListElement': items})
    print('underwater europe: %d places' % len(pts))
if __name__ == '__main__': run()
