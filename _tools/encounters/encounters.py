# -*- coding: utf-8 -*-
"""Editorial register of in-water wildlife encounters (24.9.63). Each record: where, which animals, how (swim/snorkel/dive/cage/boat),
wild or captive, the usual months, who regulates it, the rules that matter, and an honest welfare flag.
Flags: 'responsible' (wild, regulated, no feeding), 'regulated' (wild, strict permits/quotas), 'debated' (legal but criticised –
feeding, crowding or close approach of large whales), 'restricted' (in-water access not allowed or only by special permit),
'captive' (animals kept in captivity). A flag describes the activity, never a particular business. No operator is named."""
E = []
def a(id, name, place, cc, la, lo, species, mode, months, flag, authority, text, rules, level='easy', wild=True):
    E.append(dict(id=id, name=name, place=place, cc=cc, la=la, lo=lo, species=species, mode=mode, months=months, flag=flag,
                  authority=authority, text=text, rules=rules, level=level, wild=wild))
A = list(range(1, 13))
# ---- whale sharks
a('ningaloo-whale-sharks', 'Swimming with whale sharks at Ningaloo', 'Exmouth and Coral Bay, Western Australia', 'AU', -21.93, 114.13, ['whale-shark', 'humpback-whale', 'reef-manta-ray'], ['snorkel'], [3, 4, 5, 6, 7], 'responsible', 'Western Australia Department of Biodiversity, Conservation and Attractions (Ningaloo Marine Park)',
  'Every autumn the plankton and krill spawn along Ningaloo Reef draw whale sharks close to the outer edge of a fringing reef that lies only a few hundred metres off the beach. A spotter plane finds the animals; small groups slip into the open water beside them and swim alongside – it is fast, blue-water snorkelling, not a reef paddle. From August the same licensed boats switch to humpback whales, and manta rays are seen most of the year.',
  'Licensed tour operators only. Stay at least 3 m from the head and body and 4 m from the tail; no touching, no flash, no scuba. Groups are limited in size and time beside each shark.', 'moderate')
a('isla-mujeres-whale-sharks', 'Whale sharks off Isla Mujeres and Holbox', 'Yucatán Peninsula, Mexico', 'MX', 21.55, -86.75, ['whale-shark'], ['snorkel'], [6, 7, 8, 9], 'regulated', 'CONANP – Mexico\'s national commission for protected natural areas (Whale Shark Biosphere Reserve)',
  'In early summer one of the largest whale-shark gatherings on Earth forms where plankton blooms and the spawn of little tunny cloud the water north-east of the Yucatán. Boats leave Cancún, Isla Mujeres and Holbox before dawn for the open sea; dozens of sharks can feed at the surface at once, sometimes with mantas among them.',
  'Only permitted boats inside the reserve. Two swimmers and one guide in the water at a time, life jackets or wetsuits, no touching, no scuba, keep 2 m away. A reserve wristband fee applies.', 'moderate')
a('donsol-whale-sharks', 'Whale sharks of Donsol', 'Sorsogon, Luzon, Philippines', 'PH', 12.91, 123.59, ['whale-shark'], ['snorkel'], [12, 1, 2, 3, 4, 5], 'responsible', 'Donsol municipal tourism office and WWF-Philippines (community-run interaction programme)',
  'Donsol is the counter-model to feeding sites: the sharks come on their own to the plankton-rich bay, and local fishermen-turned-spotters find them from outrigger boats. Visibility is often murky and sightings are never guaranteed, which is exactly why the encounter is honest.',
  'Register at the visitor centre and go with an accredited Butanding Interaction Officer. Six swimmers per shark, no flash, no touching, no scuba.', 'moderate')
a('oslob-whale-sharks', 'Oslob whale-shark feeding site', 'Cebu, Philippines', 'PH', 9.46, 123.38, ['whale-shark'], ['snorkel'], A, 'debated', 'Municipality of Oslob',
  'At Oslob whale sharks are hand-fed with shrimp every morning, so they are seen almost daily a few metres from the shore. Researchers have documented changed behaviour, longer stays and propeller injuries in the sharks that visit; many marine biologists recommend Donsol, Southern Leyte or the Maldives instead.',
  'Feeding is part of the activity – that is why we flag it. No sunscreen in the water, keep the distance the wardens ask for.', 'easy')
a('south-ari-whale-sharks', 'Whale sharks of South Ari Atoll', 'South Ari Atoll, Maldives', 'MV', 3.48, 72.84, ['whale-shark'], ['snorkel', 'dive'], A, 'regulated', 'Maldives Ministry of Environment (South Ari Marine Protected Area)',
  'Along the outer reef of South Ari young whale sharks patrol the shallows all year – one of the few places where they are resident rather than seasonal. Boats from local islands and resorts search the reef in the morning; when one is found you snorkel beside it over the reef edge.',
  'Inside the marine protected area: keep 3 m away, no touching, no flash, no more than a few minutes per group; boats must slow down near sharks.', 'easy')
a('mafia-whale-sharks', 'Whale sharks of Mafia Island', 'Mafia Island, Tanzania', 'TZ', -7.92, 39.65, ['whale-shark'], ['snorkel'], [10, 11, 12, 1, 2, 3], 'regulated', 'Mafia Island Marine Park',
  'From October the sharks gather in the calm, plankton-rich water off Kilindoni, a short boat ride from the marine park\'s lodges, often in small numbers and close to shore.',
  'Marine-park fee. Keep 3 m away, no touching or riding, small groups only.', 'easy')
a('tofo-whale-sharks-mantas', 'Whale sharks and mantas at Tofo', 'Inhambane, Mozambique', 'MZ', -23.85, 35.55, ['whale-shark', 'giant-manta-ray', 'reef-manta-ray', 'humpback-whale'], ['snorkel', 'dive'], A, 'responsible', 'Marine Megafauna Foundation research area (Inhambane province)',
  'Tofo sits on one of Africa\'s richest stretches of coast for big animals: whale sharks cruise the surf zone, reef mantas visit cleaning stations on Manta Reef, and humpbacks pass from June to October. Launches are through the surf from the beach – part of the adventure.',
  'Snorkel ocean safaris follow a local code of conduct: 3 m from sharks, 4 m from tails, no touching. Manta Reef is a deep dive for certified divers.', 'moderate')
a('la-paz-whale-sharks', 'Whale sharks of the Bay of La Paz', 'Baja California Sur, Mexico', 'MX', 24.2, -110.32, ['whale-shark', 'california-sea-lion'], ['snorkel'], [10, 11, 12, 1, 2, 3, 4], 'regulated', 'CONANP and the La Paz harbour master (whale-shark refuge zone)',
  'Juvenile whale sharks spend the winter in the shallow, plankton-green water just off El Mogote, minutes from La Paz. Access is limited to licensed boats in a marked zone with time slots.',
  'Permitted boats and certified guides only; limited swimmers per shark; a few minutes per group; 2 m distance.', 'easy')
a('gladden-spit-whale-sharks', 'Whale sharks at Gladden Spit', 'Placencia, Belize', 'BZ', 16.5, -87.98, ['whale-shark'], ['dive', 'snorkel'], [3, 4, 5, 6], 'regulated', 'Gladden Spit and Silk Cayes Marine Reserve',
  'Around the full moons of spring huge schools of cubera and dog snapper spawn at the reef\'s elbow, and whale sharks arrive to feed on the eggs. It is a deep-water dive at a single site, timed to the lunar calendar.',
  'Reserve permit; limited number of boats and divers per day; full-moon windows only.', 'advanced')
a('cenderawasih-whale-sharks', 'Whale sharks at the fishing platforms of Cenderawasih Bay', 'West Papua, Indonesia', 'ID', -2.75, 134.75, ['whale-shark'], ['snorkel', 'dive'], A, 'debated', 'Teluk Cenderawasih National Park',
  'Whale sharks gather under the bagan lift-net platforms of local fishermen, who toss them baitfish. The encounters are extraordinary but rest on feeding, which is why the activity is debated.',
  'National-park permit; keep away from the nets; feeding is part of the activity.', 'moderate')
# ---- manta rays
a('hanifaru-mantas', 'Feeding manta rays at Hanifaru Bay', 'Baa Atoll UNESCO Biosphere Reserve, Maldives', 'MV', 5.18, 73.09, ['reef-manta-ray', 'whale-shark'], ['snorkel'], [5, 6, 7, 8, 9, 10, 11], 'regulated', 'Baa Atoll Biosphere Reserve Office (Hanifaru Bay Marine Protected Area)',
  'Hanifaru is a small, funnel-shaped bay where the southwest-monsoon current traps plankton against the reef. On the right days – often around new and full moon, when tides are strongest – dozens and occasionally more than a hundred reef mantas feed in cyclones, sometimes with whale sharks. It is an ecological event, not an attraction with opening hours.',
  'Snorkelling only: scuba diving in the bay has been banned since 2012. Rangers limit the number of visitors and the time in the water, a protected-area fee applies, and you go with a licensed guide.', 'easy')
a('kona-manta-night', 'Manta ray night snorkel and dive off Kona', 'Kona coast, Hawaii, USA', 'US', 19.73, -156.05, ['reef-manta-ray'], ['snorkel', 'dive'], A, 'responsible', 'Hawaii Division of Aquatic Resources; local manta tour standards',
  'After dark, lights placed on the sea floor and on surfboard floats attract plankton – and the plankton attracts reef mantas that somersault centimetres below the swimmers. It is one of the most reliable manta encounters anywhere, all year round.',
  'Snorkellers hold a light board and keep arms and legs still on the surface; divers kneel on the sand. No touching – it removes the mantas\' protective mucus.', 'easy')
a('nusa-penida-mantas', 'Manta Point and Manta Bay, Nusa Penida', 'Nusa Penida, Bali, Indonesia', 'ID', -8.79, 115.53, ['reef-manta-ray'], ['snorkel', 'dive'], A, 'regulated', 'Nusa Penida Marine Protected Area',
  'Below the limestone cliffs of Nusa Penida reef mantas visit cleaning stations in open, often surgy water. Day boats from Bali and Lembongan come in numbers, so early starts are calmer.',
  'Marine-park fee; the water is cold for the tropics and currents and swell can be strong – suitable for confident swimmers and certified divers.', 'moderate')
a('komodo-mantas', 'Mantas in Komodo National Park', 'Flores, Indonesia', 'ID', -8.56, 119.55, ['reef-manta-ray'], ['snorkel', 'dive'], A, 'regulated', 'Komodo National Park (UNESCO World Heritage)',
  'Tidal currents race between the islands of Komodo and feed some of the richest reefs of Indonesia; at sites such as Karang Makassar mantas glide over rubble channels in the current.',
  'National-park entry fees; strong currents – dive with experienced local guides.', 'advanced')
a('yap-mantas', 'Resident manta rays of Yap', 'Yap, Federated States of Micronesia', 'FM', 9.52, 138.13, ['reef-manta-ray'], ['dive'], [12, 1, 2, 3, 4], 'responsible', 'Yap State government',
  'Yap\'s channels host resident reef mantas all year; in the northern winter mating trains of several males follow a female through the cleaning stations of Mi\'l Channel.',
  'Divers stay low behind the rock line at cleaning stations and do not swim above the mantas.', 'moderate')
a('lady-elliot-mantas', 'Mantas and turtles at Lady Elliot Island', 'Southern Great Barrier Reef, Australia', 'AU', -24.11, 152.71, ['reef-manta-ray', 'green-turtle', 'loggerhead-turtle', 'humpback-whale'], ['snorkel', 'dive'], A, 'responsible', 'Great Barrier Reef Marine Park Authority (Green Zone)',
  'A tiny coral cay inside a no-take Green Zone, Lady Elliot has one of the largest reef-manta populations on the reef, most numerous in the cooler months of May to August, when humpbacks also pass. Turtles nest on the beach from November to March.',
  'Green Zone: no fishing or collecting. Keep 3 m from mantas, do not chase.', 'easy')
a('socorro-mantas', 'Giant oceanic mantas of the Revillagigedo Islands', 'Socorro, Mexico (Pacific)', 'MX', 18.79, -110.97, ['giant-manta-ray', 'humpback-whale'], ['dive'], [11, 12, 1, 2, 3, 4, 5], 'regulated', 'Revillagigedo National Park (CONANP, UNESCO World Heritage)',
  'Four volcanic islands 400 km out in the Pacific, reached only by liveaboard: giant oceanic mantas approach divers with apparent curiosity, alongside sharks, dolphins and – from January to April – singing humpbacks.',
  'Liveaboard only, with national-park permits; open-ocean conditions, strong currents and surge – advanced divers.', 'advanced')
a('raja-ampat-mantas', 'Manta Sandy and the mantas of Raja Ampat', 'Dampier Strait, Raja Ampat, Indonesia', 'ID', -0.58, 130.67, ['reef-manta-ray', 'giant-manta-ray'], ['dive', 'snorkel'], [10, 11, 12, 1, 2, 3, 4], 'regulated', 'Raja Ampat Marine Protected Area network',
  'In the Dampier Strait reef mantas line up over a sandy cleaning station; further south, at Misool, oceanic mantas visit. Raja Ampat\'s reefs are among the most species-rich on Earth.',
  'Raja Ampat marine-park tag (entry permit); divers stay behind the marked rope line at Manta Sandy.', 'moderate')
# ---- dolphins
a('kaikoura-dolphins', 'Swimming with dusky dolphins at Kaikoura', 'Kaikoura, New Zealand', 'NZ', -42.42, 173.70, ['dusky-dolphin', 'nz-fur-seal', 'sperm-whale'], ['snorkel'], [10, 11, 12, 1, 2, 3, 4], 'regulated', 'New Zealand Department of Conservation (marine mammal permits)',
  'A submarine canyon comes within a few kilometres of the shore at Kaikoura and brings deep-ocean life close: sperm whales year-round, and big pods of acrobatic dusky dolphins that sometimes circle swimmers. The water is cool – thick wetsuits are provided.',
  'Permitted operators only. Dolphins decide: swimmers enter only when a pod is resting or social, never into a pod with calves. No touching.', 'moderate')
a('bimini-dolphins', 'Wild Atlantic spotted dolphins of Bimini', 'Bimini, Bahamas', 'BS', 25.73, -79.28, ['common-bottlenose-dolphin'], ['snorkel'], [5, 6, 7, 8, 9], 'responsible', 'Bahamas Department of Marine Resources',
  'On the shallow sandbanks west of Bimini, wild Atlantic spotted and bottlenose dolphins come to boats in calm summer weather. Nothing is fed; the dolphins choose whether to stay.',
  'Passive swimming only, no chasing or touching; the encounter ends when the dolphins leave.', 'easy')
a('sataya-dolphins', 'Spinner dolphins at Sataya Reef ("Dolphin House")', 'Marsa Alam, Egypt', 'EG', 24.2, 35.66, ['spinner-dolphin'], ['snorkel'], A, 'debated', 'Red Sea Protectorates (Egyptian Environmental Affairs Agency)',
  'A horseshoe reef in the far south of the Egyptian Red Sea where spinner dolphins rest in the lagoon by day. Popularity has brought crowding; resting dolphins disturbed by too many swimmers is the reason for the flag, and zones and times are now managed.',
  'Follow the protectorate zoning: swimming is allowed only in marked areas and at set times; never block a dolphin\'s path, no touching.', 'easy')
a('port-phillip-dolphins', 'Dolphin and seal swims in Port Phillip Bay', 'Mornington Peninsula, Victoria, Australia', 'AU', -38.27, 144.75, ['common-bottlenose-dolphin'], ['snorkel'], [10, 11, 12, 1, 2, 3, 4], 'regulated', 'Victoria Department of Energy, Environment and Climate Action (licensed swim tours)',
  'Inside the bay\'s narrow entrance, resident bottlenose and Burrunan dolphins and Australian fur seals at Chinaman\'s Hat are visited by licensed boats from Sorrento and Queenscliff.',
  'Licensed tours only; swimmers hold a rope line or float; no feeding, no touching.', 'easy')
a('akaroa-dolphins', 'Hector\'s dolphins in Akaroa Harbour', 'Banks Peninsula, New Zealand', 'NZ', -43.80, 172.97, ['hectors-dolphin'], ['snorkel'], [11, 12, 1, 2, 3, 4], 'regulated', 'Department of Conservation (Banks Peninsula Marine Mammal Sanctuary)',
  'Hector\'s dolphins – the world\'s smallest, and found only in New Zealand – feed in the drowned volcanic crater of Akaroa. Encounters are short and gentle.',
  'Permitted operators; swimmers stay together and let the dolphins approach.', 'easy')
a('azores-dolphins', 'Dolphin swims in the Azores', 'Pico and São Miguel, Azores, Portugal', 'PT', 38.53, -28.53, ['common-dolphin', 'common-bottlenose-dolphin', 'sperm-whale'], ['snorkel'], [5, 6, 7, 8, 9, 10], 'regulated', 'Azores Regional Government (licensed whale-watching and dolphin-swim operators)',
  'Volcanic islands in mid-Atlantic, with deep water close to shore: lookouts on the cliffs (the old whaling vigias) guide boats to common, bottlenose and spotted dolphins; sperm whales are seen from the boat.',
  'Swimming with dolphins only on licensed trips; swimming with whales is not permitted in the Azores.', 'easy')
a('mauritius-dolphins', 'Spinner dolphins of Tamarin Bay', 'West coast, Mauritius', 'MU', -20.33, 57.36, ['spinner-dolphin', 'common-bottlenose-dolphin'], ['snorkel'], A, 'debated', 'Mauritius Ministry of Blue Economy (Marine Mammal Watching Regulations)',
  'Spinner dolphins rest in the bays of the west coast in the morning. Large numbers of boats chasing the pods have been criticised for years; regulations now set distances and boat limits, but enforcement is uneven.',
  'Boats keep their distance, swimmers enter quietly and never chase; swimming with whales is prohibited in Mauritius.', 'easy')
a('hawaii-spinners-rule', 'Hawaiian spinner dolphins – look, do not swim', 'Hawaii, USA', 'US', 20.8, -156.33, ['spinner-dolphin'], ['boat'], A, 'restricted', 'NOAA Fisheries (50-yard approach rule, 2021)',
  'Spinner dolphins rest by day in Hawaii\'s sheltered bays after hunting offshore at night. Since 2021 US federal law forbids swimming with or approaching them within 50 yards (45 m), in the water or by boat – watch them from shore or from a distance.',
  'No swimming or approach within 50 yards; tours offering "swim with wild spinner dolphins" in Hawaii are breaking the law.', 'easy')
# ---- whales
a('tonga-humpbacks', 'Swimming with humpback whales in Vava\'u', 'Vava\'u, Tonga', 'TO', -18.65, -173.98, ['humpback-whale'], ['snorkel'], [7, 8, 9, 10], 'debated', 'Tonga Ministry of Tourism (licensed whale-swim operators)',
  'Humpbacks migrate from Antarctica to the sheltered waters of Vava\'u to give birth and mate. Licensed boats put small groups in the water with mothers and calves – an overwhelming experience that biologists debate because of repeated close approaches to resting animals.',
  'Licensed operators only; four swimmers plus a guide at a time; no approach of a mother and calf that moves away; no touching.', 'moderate')
a('moorea-humpbacks', 'Humpback whales off Moorea and Rurutu', 'Society and Austral Islands, French Polynesia', 'PF', -17.49, -149.83, ['humpback-whale'], ['snorkel'], [8, 9, 10, 11], 'debated', 'French Polynesia Environment Department (DIREN) – marine mammal sanctuary rules',
  'All of French Polynesia\'s 5 million km² is a marine mammal sanctuary. From August humpbacks raise their calves close to the reefs of Moorea, Tahiti and especially Rurutu; licensed boats offer in-water observation.',
  'Licensed operators; boats stay 100 m away, swimmers approach calmly to no closer than 30 m and the whale decides; no diving with scuba.', 'moderate')
a('silver-bank-humpbacks', 'Humpbacks of the Silver Bank', 'Silver Bank Sanctuary, Dominican Republic', 'DO', 20.4, -69.7, ['humpback-whale'], ['snorkel'], [1, 2, 3, 4], 'debated', 'Sanctuary for the Marine Mammals of the Dominican Republic',
  'Thousands of North Atlantic humpbacks breed on this shallow bank 130 km offshore every winter. A handful of liveaboards hold permits for "soft in-water encounters", where swimmers float and wait for whales to come.',
  'Permitted liveaboards only; passive floating, no chasing; strict limits on time and distance.', 'moderate')
a('skjervoy-orcas', 'Snorkelling with orcas in Northern Norway', 'Skjervøy and Kvænangen, Norway', 'NO', 70.03, 20.97, ['killer-whale', 'humpback-whale'], ['snorkel'], [11, 12, 1], 'debated', 'Norwegian Directorate of Fisheries (guidelines for whale watching)',
  'In the polar night, herring overwinter in the fjords north of Tromsø, and orcas and humpbacks follow them. Swimmers in drysuits slip into 4–6 °C water in twilight. The rapid growth of boats in recent years has led to new guidelines and calls for limits.',
  'Drysuits and an experienced guide are essential; boats must not cut off or chase whales; swimmers enter ahead of the animals\' path, never into feeding herring balls.', 'advanced')
a('sunshine-coast-humpbacks', 'Swimming with humpbacks on the Sunshine Coast', 'Mooloolaba, Queensland, Australia', 'AU', -26.68, 153.12, ['humpback-whale'], ['snorkel'], [7, 8, 9, 10], 'regulated', 'Queensland Department of Environment (whale-swim permits)',
  'Queensland licenses a few operators to let swimmers hold a rope line while migrating humpbacks pass along the coast. The whales decide how close they come.',
  'Permitted operators only; swimmers on a line or float; no approach to whales with calves under a set size.', 'moderate')
a('ribbon-reefs-minkes', 'Dwarf minke whales of the Ribbon Reefs', 'Northern Great Barrier Reef, Australia', 'AU', -15.0, 145.7, ['minke-whale'], ['snorkel', 'dive'], [6, 7], 'regulated', 'Great Barrier Reef Marine Park Authority (dwarf minke whale permit system)',
  'For a few weeks in the southern winter, inquisitive dwarf minke whales approach liveaboards on the outer Ribbon Reefs and circle snorkellers holding a surface rope – one of the very few places where a whale seeks out swimmers.',
  'Permitted liveaboards only; snorkellers hold the rope, no swimming towards the whales.', 'moderate')
a('mirissa-blue-whales', 'Blue whales off Mirissa – from the boat', 'Mirissa, Sri Lanka', 'LK', 5.95, 80.46, ['blue-whale', 'sperm-whale', 'spinner-dolphin'], ['boat'], [12, 1, 2, 3, 4], 'restricted', 'Sri Lanka Department of Wildlife Conservation',
  'The continental shelf drops off steeply south of Sri Lanka, bringing blue whales within reach of day boats. Swimming with whales is not allowed here; the encounter is from the boat, which should keep its distance and speed limits.',
  'In-water encounters are prohibited. Choose boats that respect the distance rules – crowding has been a problem.', 'easy')
a('dominica-sperm-whales', 'Sperm whales of Dominica', 'Dominica', 'DM', 15.3, -61.4, ['sperm-whale'], ['boat'], [11, 12, 1, 2, 3], 'restricted', 'Government of Dominica (Sperm Whale Reserve, 2023)',
  'A resident family of sperm whales lives off Dominica\'s west coast, studied for two decades. The 2023 sperm-whale reserve, the first of its kind, limits boats; in-water encounters are allowed only by special permit.',
  'Whale watching from licensed boats; swimming only with a government permit.', 'easy')
a('san-ignacio-gray-whales', 'Friendly gray whales of Laguna San Ignacio', 'Baja California Sur, Mexico', 'MX', 26.83, -113.17, ['gray-whale'], ['boat'], [1, 2, 3, 4], 'regulated', 'El Vizcaíno Biosphere Reserve (CONANP, UNESCO World Heritage)',
  'In the calving lagoons of Baja some gray-whale mothers bring their calves to the small pangas, close enough to touch. You stay in the boat – swimming is not allowed – and the whales choose.',
  'Licensed local pangas only, set boat numbers and times; no swimming.', 'easy')
# ---- seals and sea lions
a('los-islotes-sea-lions', 'Sea lions of Los Islotes', 'Espíritu Santo Archipelago, Baja California Sur, Mexico', 'MX', 24.6, -110.4, ['california-sea-lion'], ['snorkel', 'dive'], [9, 10, 11, 12, 1, 2, 3, 4, 5], 'regulated', 'Archipiélago Espíritu Santo National Park (CONANP)',
  'Young California sea lions at this rocky islet play with snorkellers – nibbling fins, twisting around them in the water. The colony\'s breeding season brings closures and calmer behaviour in summer.',
  'National-park wristband; stay outside the marked line by the rookery; do not touch the pups.', 'easy')
a('galapagos-sea-lions', 'Snorkelling with sea lions in the Galápagos', 'Galápagos Islands, Ecuador', 'EC', -0.9, -89.6, ['california-sea-lion', 'green-turtle'], ['snorkel', 'dive'], A, 'regulated', 'Galápagos National Park Directorate',
  'Galápagos sea lions, marine iguanas, turtles and penguins share the same snorkelling coves – wildlife here has little fear of people, which is exactly what the strict rules protect.',
  'All visits with certified naturalist guides; keep 2 m from all animals; national-park entry fee.', 'easy')
a('lundy-seals', 'Grey seals of Lundy', 'Lundy Island, Bristol Channel, UK', 'GB', 51.18, -4.67, ['gray-seal'], ['snorkel', 'dive'], [6, 7, 8, 9], 'regulated', 'Lundy Marine Conservation Zone (Natural England, Landmark Trust)',
  'England\'s first marine reserve: a granite island where curious young grey seals approach snorkellers and divers in the clear summer water.',
  'Keep low and still, let seals approach; do not enter haul-out areas or approach during the autumn pupping season.', 'moderate')
a('farne-seals', 'Diving with seals at the Farne Islands', 'Seahouses, Northumberland, UK', 'GB', 55.63, -1.63, ['gray-seal', 'atlantic-puffin'], ['dive', 'snorkel'], [6, 7, 8, 9], 'regulated', 'National Trust and Natural England (Farne Islands)',
  'Thousands of grey seals and, in early summer, tens of thousands of puffins: the Farnes are one of Britain\'s wildlife spectacles, and seals here are famously playful underwater.',
  'Boats from Seahouses; keep away from pupping beaches from October.', 'moderate')
a('duiker-island-seals', 'Cape fur seals off Hout Bay', 'Cape Town, South Africa', 'ZA', -34.06, 18.33, ['cape-fur-seal'], ['snorkel'], A, 'regulated', 'Table Mountain National Park (Marine Protected Area)',
  'A short boat ride from Hout Bay, thousands of Cape fur seals live on Duiker Island; snorkellers in thick wetsuits meet them in the kelp, in 12–16 °C Atlantic water.',
  'MPA permit through the operator; thick wetsuits; no touching.', 'moderate')
a('baird-bay-sea-lions', 'Australian sea lions of the Eyre Peninsula', 'Baird Bay and Jurien Bay, Australia', 'AU', -33.13, 134.37, ['australian-sea-lion'], ['snorkel'], [9, 10, 11, 12, 1, 2, 3, 4, 5], 'regulated', 'South Australia and Western Australia marine park authorities',
  'The Australian sea lion is one of the rarest sea lions in the world; at a handful of licensed sites the young animals are curious and playful in the shallows.',
  'Licensed tours only; stay in shallow water, let the sea lions approach.', 'easy')
# ---- sharks
a('gansbaai-white-sharks', 'Cage diving off Gansbaai', 'Gansbaai, Western Cape, South Africa', 'ZA', -34.58, 19.35, [], ['cage'], A, 'debated', 'South African Department of Forestry, Fisheries and the Environment (cage-diving permits)',
  'For decades "Shark Alley" was the world\'s best-known place to see great white sharks. Since 2017, when orcas began hunting them, white sharks have become rare here; trips now often see bronze whaler and other sharks instead. Bait is used to attract the sharks, which is why the activity is debated.',
  'Permit holders only; no scuba, cage at the surface; chum use is regulated.', 'easy')
a('neptune-islands-white-sharks', 'Great white sharks of the Neptune Islands', 'Port Lincoln, South Australia', 'AU', -35.33, 136.12, [], ['cage'], A, 'debated', 'South Australian Department for Environment and Water (Neptune Islands Group Marine Park)',
  'The only place in Australia where white-shark cage diving is permitted. Some operators attract sharks with berley (fish scent), others with music only; both are licensed. Surface and sea-floor cages are offered.',
  'Licensed operators only; limited days per operator.', 'easy')
a('guadalupe-closed', 'Guadalupe Island – white-shark diving closed', 'Guadalupe Island, Mexico', 'MX', 29.03, -118.28, [], ['cage'], [], 'restricted', 'CONANP (Guadalupe Island Biosphere Reserve)',
  'Once the clearest-water white-shark site in the world, Guadalupe was closed to cage diving by the Mexican authorities in 2023. We keep it here so nobody books a trip that no longer exists legally.',
  'No permits issued for tourist cage diving.', 'advanced')
a('fuvahmulah-tiger-sharks', 'Tiger sharks of Fuvahmulah', 'Fuvahmulah, Maldives', 'MV', -0.29, 73.42, [], ['dive'], A, 'debated', 'Maldives Ministry of Environment (all sharks protected since 2010)',
  'A single-island atoll on the equator where tiger sharks gather year-round off the harbour – thresher, hammerhead and oceanic whitetip sharks also pass. The sharks are drawn by fish scraps from the harbour and by divers, which is why the activity is debated.',
  'Experienced local guides only; divers kneel in a line and keep arms in; the open ocean currents are strong – advanced divers.', 'advanced')
a('tiger-beach-sharks', 'Tiger Beach', 'Little Bahama Bank, Bahamas', 'BS', 26.88, -79.0, [], ['dive'], [10, 11, 12, 1], 'debated', 'Bahamas shark sanctuary (all sharks protected since 2011)',
  'On a shallow sand bank north of Grand Bahama, tiger, lemon and Caribbean reef sharks circle divers kneeling on the sand. Encounters are baited.',
  'Liveaboards and experienced operators; strict buddy and arms-in rules.', 'advanced')
a('beqa-bull-sharks', 'Bull sharks of Beqa Lagoon', 'Pacific Harbour, Viti Levu, Fiji', 'FJ', -18.29, 178.08, [], ['dive'], A, 'debated', 'Fiji Shark Reef Marine Reserve',
  'Up to eight shark species, above all bull sharks, come to a feeding dive at the Shark Reef Marine Reserve. Fees fund the reserve and local villages, which gave up fishing rights – a conservation model built on feeding, and debated for that reason.',
  'Reserve fee; divers stay behind a coral wall during the feed.', 'moderate')
a('playa-bull-sharks', 'Bull sharks of Playa del Carmen', 'Riviera Maya, Mexico', 'MX', 20.63, -87.07, [], ['dive'], [11, 12, 1, 2, 3], 'debated', 'Quintana Roo state environmental authorities',
  'Pregnant female bull sharks gather off Playa del Carmen in winter. Some dives use bait to keep them close; others do not – ask before booking.',
  'Deep, open-water dive for experienced divers.', 'advanced')
a('malapascua-threshers', 'Thresher sharks of Monad Shoal', 'Malapascua, Cebu, Philippines', 'PH', 11.33, 124.10, [], ['dive'], A, 'responsible', 'Municipality of Daanbantayan (Monad Shoal marine sanctuary)',
  'At dawn, pelagic thresher sharks rise from the deep to cleaning stations on a sunken island – one of the only places in the world where they are seen reliably. No bait is used.',
  'Sanctuary fee; no lights or flash; divers stay at the rope line on the plateau.', 'moderate')
a('cocos-hammerheads', 'Hammerhead schools of Cocos Island', 'Cocos Island National Park, Costa Rica', 'CR', 5.53, -87.06, [], ['dive'], [6, 7, 8, 9, 10, 11], 'regulated', 'Costa Rica National System of Conservation Areas (UNESCO World Heritage)',
  'Thirty-six hours by boat into the Pacific, Cocos is a pinnacle in the open ocean where schools of hundreds of scalloped hammerheads pass over the cleaning stations, especially in the rainy season.',
  'Liveaboard only; strong currents, deep dives, nitrox recommended – advanced divers.', 'advanced')
a('darwin-wolf-hammerheads', 'Hammerheads and whale sharks at Darwin and Wolf', 'Northern Galápagos, Ecuador', 'EC', 1.67, -91.99, ['whale-shark'], ['dive'], [6, 7, 8, 9, 10, 11], 'regulated', 'Galápagos National Park Directorate (Darwin and Wolf marine sanctuary)',
  'The two remote northern islands of the Galápagos hold one of the highest shark biomasses on Earth. From June to November large, pregnant female whale sharks pass as well.',
  'Liveaboard only; strong current and surge – advanced divers.', 'advanced')
a('aliwal-raggies', 'Ragged-tooth sharks of Aliwal Shoal', 'Umkomaas, KwaZulu-Natal, South Africa', 'ZA', -30.27, 30.83, [], ['dive'], [6, 7, 8, 9, 10, 11], 'regulated', 'Aliwal Shoal Marine Protected Area (Ezemvelo KZN Wildlife)',
  'A fossilised sand dune 5 km offshore where ragged-tooth (sand tiger) sharks gather in the southern winter to mate – slow, toothy and calm. Launches go through the surf.',
  'MPA permit; no touching; surf launches can be rough.', 'moderate')
a('brothers-oceanic-whitetips', 'Oceanic whitetips of the Brothers and Elphinstone', 'Egyptian Red Sea', 'EG', 26.31, 34.86, [], ['dive'], [10, 11, 12], 'regulated', 'Red Sea Protectorates (Egyptian Environmental Affairs Agency)',
  'In autumn oceanic whitetip sharks patrol the walls of the offshore reefs; they are bold and inquisitive, so divers stay together near the reef and avoid the surface.',
  'Liveaboard from Marsa Alam or Hurghada; no snorkelling with oceanic whitetips; stay in groups and ascend near the reef.', 'advanced')
# ---- turtles
a('akumal-turtles', 'Green turtles of Akumal Bay', 'Riviera Maya, Mexico', 'MX', 20.39, -87.32, ['green-turtle'], ['snorkel'], A, 'regulated', 'CONANP (Akumal marine refuge)',
  'Green turtles graze on the seagrass of a shallow bay south of Playa del Carmen. Overcrowding led to a protected refuge with guided snorkelling and limited access.',
  'Guided snorkelling in marked areas only; life jackets; no sunscreen except reef-safe; keep 3 m away.', 'easy')
a('gili-turtles', 'Turtles of the Gili Islands', 'Gili Trawangan, Meno and Air, Lombok, Indonesia', 'ID', -8.35, 116.04, ['green-turtle', 'hawksbill-turtle'], ['snorkel', 'dive'], A, 'regulated', 'Gili Matra Marine Recreation Park',
  'Green and hawksbill turtles are seen on almost every snorkel off the three small islands, often a few metres from the beach – currents can be strong between the islands.',
  'Marine-park fee; do not touch or ride turtles; watch for boat traffic.', 'easy')
a('apo-island-turtles', 'Apo Island marine sanctuary', 'Negros Oriental, Philippines', 'PH', 9.07, 123.27, ['green-turtle', 'hawksbill-turtle'], ['snorkel', 'dive'], A, 'responsible', 'Apo Island Protected Landscape and Seascape (community-managed since 1982)',
  'A small volcanic island whose community created one of the world\'s first no-take marine sanctuaries in the 1980s. Turtles graze close to the beach; the reef recovered so well that the island became a model for marine protection.',
  'Sanctuary fee; snorkelling in marked zones; no fins on the coral.', 'easy')
a('abu-dabbab-dugong', 'Turtles and dugongs at Abu Dabbab', 'Marsa Alam, Egypt', 'EG', 25.34, 34.74, ['green-turtle', 'dugong'], ['snorkel', 'dive'], A, 'regulated', 'Red Sea Protectorates (Egyptian Environmental Affairs Agency)',
  'A sandy bay with seagrass meadows where green turtles graze daily and, more rarely, a dugong feeds – one of the few places a dugong may be seen from the beach.',
  'Keep 5 m from dugongs and 3 m from turtles, no chasing; only a few people near an animal at a time.', 'easy')
# ---- manatees
a('crystal-river-manatees', 'Swimming with manatees in Crystal River', 'Citrus County, Florida, USA', 'US', 28.89, -82.59, ['florida-manatee'], ['snorkel'], [11, 12, 1, 2, 3], 'regulated', 'US Fish and Wildlife Service (Crystal River National Wildlife Refuge)',
  'In winter hundreds of manatees gather in the 22 °C spring water of Kings Bay. It is the only place in the United States where swimming with manatees is legal.',
  'Passive observation only: float at the surface, no touching unless the refuge rules for that season allow it, never enter the roped sanctuaries, no chasing.', 'easy')
# ---- captive
a('captive-dolphin-programmes', 'Captive dolphin-swim programmes', 'Many resorts and marine parks worldwide', '', 0, 0, ['common-bottlenose-dolphin'], ['swim'], A, 'captive', 'National zoo and marine-park licensing (varies by country)',
  'Swim-with-dolphin pools at resorts and marine parks keep dolphins in captivity; animal-welfare organisations, many scientists and several countries oppose them. We list the category, never individual businesses, so the difference to a wild encounter is clear.',
  'If you go anyway: know that the animals are captive; prefer wild, regulated encounters listed above.', 'easy', wild=False)
