"""DipMapper 25.1 – the menu in five destinations: Explore, Activities, Nature, When & where, Field guide.
Replaces the "Where is what" menu on every page; every link of the old menu is kept, new hubs are added.
The top bar and the phone bar stay as they are. Idempotent. Usage: python3 _tools/nav_ia.py [root]"""
import glob, os, re, sys
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
START = '<div class="dmMenu" id="dmMenu" hidden>'
def ic(n): return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg>' % n
TILES = [('/spots', 'map', 'map', 'Map', 'What is around you', ''), ('/explore', 'todo', 'star', 'Things to do', '1,000 hand-picked places', ''), ('/waterfront-towns', 'towns', 'city', 'Places', '185 towns, fish restaurants, reef hotels', ''),
         ('/wildlife-calendar', 'wild', 'whale', 'Sea life', 'Seasons, rescue centres, quiz', ''), ('/diving', 'dive', 'mask', 'Diving', 'Reefs, wrecks, house-reef hotels', ''), ('/fishing', 'fish', 'fish', 'Fishing', 'Swiss lakes · 41 countries', ''),
         ('/water-sports-explorer', 'xsport', 'surf', 'Water sports', 'Sail, kite, windsurf, surf · wind scores', '#1864ab'), ('/wetlands-explorer', 'xnat', 'leaf', 'Wetlands &amp; stars', 'Birds, Ramsar sites, dark skies', '#087f5b')]
GROUPS = [
 ('Explore', [('/water-bodies', 'Seas, lakes and rivers', 'Every place joined to the water it lies on'), ('/destinations', 'Destination finder', 'Where your activities come together'),
              ('/water-atlas', 'Water atlas', 'Beaches, bays, islands, waterfalls, hot springs'), ('/browse', 'Everything A–Z', 'Every page in one sorted list – filter, search, compare'), ('/compare', 'Compare towns', 'Up to three towns side by side, month by month')]),
 ('Activities', [('/swim/', 'Where to swim', 'Lake baths, beaches and river swims by city'), ('/wildlife-encounters', 'Wildlife encounters', 'Whale sharks, mantas, dolphins – the responsible way'),
                 ('/kayak', 'Kayak and canoe', 'Paddling waters and launch points'), ('/rafting', 'Rafting and canyoning', 'White water and gorges'), ('/house-reef-hotels', 'House-reef hotels', 'Hotels listed with a house reef – check access before you book'),
                 ('/fish-restaurants', 'Fish restaurants and bars', 'Seafood by the water, worldwide'), ('/beach-life', 'Sunsets and beach bars', 'Famous sunsets, beach bars, drive-on beaches')]),
 ('Nature', [('/marine-biodiversity-hotspots', 'Biodiversity hotspots', 'Reefs, wrecks, freediving, whale and manta seasons'), ('/underwater-europe', 'Underwater Europe', 'Snorkelling, diving, whales and dolphins'),
             ('/fish/', 'Fish species', '99 species with seasons, methods and maps'), ('/islands', 'Islands', 'Islands and how to reach them'), ('/thermal-baths-and-hot-springs', 'Thermal baths and hot springs', 'Warm water, worldwide'),
             ('/shipwrecks', 'Top 1,000 shipwrecks', 'Near the shore and offshore, on a map'), ('/marine-rescue-centres', 'Rescue centres', 'Dolphins, seals and turtles you can visit')]),
 ('When &amp; where', [('/best-water-experiences-by-month', 'Seasons', 'What is good this month – near you or worldwide'), ('/events', 'Water events', 'Regattas, festivals and races with dates'),
                       ('/rankings', 'Rankings', 'Best-of lists by country and activity'), ('/plan', 'Trip planner', 'Place and month on one page'), ('/danger-zones', 'Danger zones', 'Storm seasons, tsunami coasts, algae and crocodiles'), ('/night-sky', 'Night sky', 'Dark-sky places and the new moons')]),
 ('Field guide', [('/guides/', 'Guides', 'Where and when – written guides'), ('/water-know-how', 'Water know-how', 'Cold water, rip currents, stings, wetsuits and more'), ('/wildlife-id-guide', 'How to tell them apart', 'Whales, dolphins, seals and seabirds – with drawings'),
                  ('/fishing#need', 'Fishing: what do I need?', 'Water and fish in, method, bait and rules out'), ('/safety', 'Safety', 'Before you go into the water'), ('/water-ontology', 'Water ontology', 'How DipMapper joins places, water, wildlife and seasons'), ('/tour', 'The 10-second tour', 'Everything DipMapper does, in pictures')]),
 ('Yours', [('/saved', 'Saved', 'Your places, kept on this device'), ('/passport', 'Your water passport', 'Places you have been, with badges'), ('/animal-game', 'Guess the sea animal', 'A new animal every day')]),
 ('About', [('/about', 'About and sources', 'Who makes DipMapper and where the facts come from')])]
def menu():
    t = ''.join('<a href="%s" data-p="%s"%s><span class="pi">%s</span><b>%s</b><small>%s</small></a>' % (h, p, (' style="--pc:%s"' % c) if c else '', ic(i), b, s) for h, p, i, b, s, c in TILES)
    g = ''.join('<p class="dmMenuG">%s</p>' % n + ''.join('<a href="%s"><span><b>%s</b><small>%s</small></span></a>' % (h, b, s) for h, b, s in L) for n, L in GROUPS)
    return START + '<div class="dmMenuIn" role="dialog" aria-modal="true" aria-label="Where is what"><div class="dmMenuHd"><b>Where is what</b><button type="button" class="dmMenuX" aria-label="Close menu">×</button></div><div class="dmMenuP">' + t + '</div>' + g + '</div></div>'
def run():
    new = menu(); n = 0
    for f in glob.glob(os.path.join(R, '**', '*.html'), recursive=True):
        if '/_tools/' in f or '/.git/' in f: continue
        h = open(f, encoding='utf8', errors='surrogateescape').read()
        k = h.find(START)
        if k < 0: continue
        a = h.find('About and sources', k)
        if a < 0: continue
        e = h.find('</div></div>', a)
        if e < 0: continue
        h2 = h[:k] + new + h[e + 12:]
        if h2 != h: open(f, 'w', encoding='utf8', errors='surrogateescape').write(h2); n += 1
    print('menu: %d pages on the five destinations' % n)
    return n
if __name__ == '__main__': run()
