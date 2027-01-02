"""DipMapper daily refresh (GitHub Actions, workflow "Daily refresh").
Also each night, inside the same job: photos found in advance (_tools/photo_bake.py, 20 min) and the nature index (_tools/nature_index.py, 15 min).
First run (or after a long outage): the complete sweep of all towns, lakes and rivers plus the open place data (about an hour).
Every other day, about 20 minutes: a rotating share of the data, so everything is re-checked many times a year without heavy runs.
1. Waterfront venues for 24 areas a day (oldest first, all six continents): restaurants, bars, cafés, ice rinks with hours and parking ->
   water/osm/<lat>_<lon>.json, shown on the swim map's "Eat & drink" layer (index: water/osm/index.json). All 576 areas are refreshed about once a month.
2. Source health: one tiny request to every data source the site depends on -> water/source-health.json (status, last good date).
   A failing source never deletes data: the last good files stay online; after seven failures in a row the register marks the
   source "needs replacement".
Polite: identifying User-Agent, one request at a time per server, pauses, hard deadlines inside the job limit."""
import json, os, sys, time, subprocess, urllib.request
T0 = time.time()
JOB0 = T0   # 24.9.60: the whole job's start – every budget below is also capped by it, so the job always ends well inside its 90-minute limit (on 23 Dec it ran into the limit and was cancelled)
def job_left(cap_from_start):
    return max(0, (JOB0 + cap_from_start * 60 - time.time()) / 60)
STATUS = {'started': time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()), 'stages': {}}
def stage(name, ok, note=''):
    """24.9.28: every night leaves its own log in the repository (water/nightly-status.json), so failures are visible without Actions access."""
    STATUS['stages'][name] = {'ok': bool(ok), 'note': str(note)[:300], 'min': round((time.time() - T0) / 60, 1)}
    print('[%s] %s %s' % (name, 'ok' if ok else 'FAILED', str(note)[:200]))
def add(*paths):
    """git add only the paths that exist – one missing folder must never stop the others from being published."""
    if not os.environ.get('GITHUB_ACTIONS'): return
    for p in paths:
        if os.path.exists(p): subprocess.run(['git', 'add', '--', p], stderr=subprocess.DEVNULL)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collect2 as C
try:  # 24.9.20: Ramsar sites and certified Dark Sky Places for the Wetlands and Dark Sky explorers (Wikidata, CC0)
    import explorer_data
    explorer_data.main()
    add('water/ramsar.json', 'water/darksky.json', 'water/wetlands.json'); stage('explorer_data', True)
except Exception as e: stage('explorer_data', False, e)
try:  # 24.9.25: photos, context and monthly climate for every curated explorer spot (our own copy)
    import explorer_enrich
    explorer_enrich.main(600)
    add('water/xs/guide-enrich.json'); stage('explorer_enrich', os.path.exists('water/xs/guide-enrich.json'))
except Exception as e: stage('explorer_enrich', False, e)
try:  # 24.9.20: country point files for the lead maps on country, fishing and bathing-water pages
    import country_points
    country_points.main('.')
    add('water/cc', 'water/xs/wet.json'); stage('country_points', True)
except Exception as e: stage('country_points', False, e)
try:  # 24.9.18: live disaster alerts (GDACS, UN/EC – tropical cyclones, quakes, tsunamis, floods, volcanoes) as the fallback the swim map reads when GDACS itself is unreachable
    j, err = None, ''
    _to, _fr = time.strftime('%Y-%m-%d', time.gmtime()), time.strftime('%Y-%m-%d', time.gmtime(time.time() - 10 * 86400))
    for _u in ['https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH?eventlist=TC;EQ;TS;FL;VO&fromdate=%s&todate=%s&alertlevel=green;orange;red' % (_fr, _to),
               'https://www.gdacs.org/gdacsapi/api/events/geteventlist/MAP?eventlist=TC;EQ;TS;FL;VO']:
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request(_u, headers={'User-Agent': 'DipMapper/1.0 (+https://dipmapper.com/about)', 'Accept': 'application/json'}), timeout=60))
            if isinstance(j, dict) and isinstance(j.get('features'), list): break
        except Exception as _e: err = str(_e)[:120]; j = None
    if isinstance(j, dict) and isinstance(j.get('features'), list):
        json.dump({'type': 'FeatureCollection', 'at': time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()), 'features': j['features']}, open('water/alerts.json', 'w'), separators=(',', ':'))
        add('water/alerts.json'); stage('alerts', True, '%d alerts' % len(j['features']))
    else: stage('alerts', False, 'no usable answer: ' + (err or str(j)[:120]))
except Exception as e: stage('alerts', False, e)
try:  # 24.9.30: weekly worldwide kite / windsurf / surf points from OpenStreetMap
    import sport_points
    sp = sport_points.run()
    add('water/xs/kite.json', 'water/xs/wind.json', 'water/xs/surf.json', 'water/xs/sail.json', '_tools/sport-points-state.json', *__import__('glob').glob('water/cur/world-*.json'))  # 24.9.51: the worldwide catalogues are kept; stage('sport-points', True, str(sp.get('res', 'not due')))
except Exception as e: stage('sport-points', False, e)
try:  # 24.9.30: author and licence for every Commons photo on static pages (water/credits + credits written into the pages)
    import commons_credits
    cc = commons_credits.run(300)
    add('water/credits', *cc['pages']); stage('photo-credits', True, '%d known, %d to go, %d pages credited' % (cc['known'], cc['left'], len(cc['pages'])))
except Exception as e: stage('photo-credits', False, e)
try:  # 24.9.33: curated water places from the OpenStreetMap copy – grows with the preload every night
    try:
        import curated_photos; curated_photos.run(); add('water/cur/photos.json')
    except Exception as e: print('curated photos: skipped tonight -', str(e)[:80])
    try:
        import pick_geofix; add(*pick_geofix.run())  # 24.9.78: rough experience positions placed where they really are
    except Exception as e: print('geofix: skipped -', str(e)[:120])
    import curate_osm
    cu = curate_osm.run()
    try:
        import curated_move; add(*curated_move.run())  # 24.9.78: links follow the directory into its per-kind folders
    except Exception as e: print('curated move: skipped -', str(e)[:120])
    import atlas_context
    ac = atlas_context.run(); add('atlas')
    import atlas_prose; atlas_prose.run()  # 24.9.39: varied card descriptions for new atlas entries
    import spot_context; spot_context.run(); add('spot')
    import eat_hub; eat_hub.run(); add('fish-restaurants.html')  # 24.9.39
    import events_build; events_build.run(); add('events.html', 'water/events.json', 'water/events-check.json', 'sx')  # 24.9.39: water events register
    import highlights_build; highlights_build.run(); add('highlights.html')  # 24.9.39
    try:
        import hotspots_build; hotspots_build.run(); add('marine-biodiversity-hotspots.html', 'water/hotspots-map.json')
        import europe_build; europe_build.run(); add('underwater-europe.html', 'water/europe-underwater-map.json')  # 25.0.3
    except Exception as e: print('hotspots skipped:', str(e)[:120])
    import zones_build; zones_build.run(); add('danger-zones.html', 'night-sky.html', 'trips.html', 'sx')  # 24.9.43: danger zones, night sky, trips page
    import hero_unify; hero_unify.run()  # 24.9.39: one hero design everywhere
    import hero_gallery; hero_gallery.run(); add('atlas', 'spot', 'curated')  # 24.9.39: hero photo + 3 rotating photos
    import knowledge_graph, glob as _g
    kg = knowledge_graph.run(); add('water/kg', 'water/cur', 'water-ontology.html', 'destinations.html', 'graph.html', *_g.glob('town-*.html'))
    import hero_unify as _hu; _hu.run()  # pages rebuilt by the graph keep the shared hero and width
    import card_prose; card_prose.run()  # 24.9.41: second paragraph on experience cards
    try:  # 24.9.43: nearest public transport and price levels feed the dossiers
        import transit_bake; transit_bake.run(240, 12); add('water/kg/transit.json')
    except Exception as e: print('transit: skipped tonight -', str(e)[:80])
    try:
        import price_level; price_level.run(); add('water/kg/price-level.json')
    except Exception as e: print('price level: skipped tonight -', str(e)[:80])
    try:
        import wiki_bake; wiki_bake.run(600, 14); add('water/kg/wiki.json')
    except Exception as e: print('wiki: skipped tonight -', str(e)[:80])
    import region_build; region_build.run(); add('curated', 'index.html', 'sx', *_g.glob('water-experiences-*.html'))  # 24.9.44: destination guides
    try:  # 25.2.1: new ranked experiences from the chapter runs, and a page for each one whose Baedeker chapter is written
        import experiences_merge, pick_pages; experiences_merge.run(); add('picks.json', *pick_pages.run())
    except Exception as e: print('experiences: not run -', str(e)[:100])
    import dossier; dossier.run(); add('highlights.html', 'curated', 'pick', 'hl', 'spot', 'home-index.json', 'fish-restaurants.html', *(_g.glob('pick-*.html') + _g.glob('town-*.html')))  # 24.9.43: Plan-your-visit dossiers
    import story_all, rank_cards; story_all.run(); rank_cards.run(); add('fish-restaurants.html', 'atlas', 'bathing-waters', 'curated', 'waters', 'fish', 'guides', *_g.glob('*.html'))  # 24.9.46: a Baedeker of water on every page
    import list_enrich, link_fix; list_enrich.run(); link_fix.run(); add('house-reef-hotels.html', 'home-index.json')  # 24.9.45
    import subprocess as _sp9; _sp9.run([sys.executable, '_tools/wild_cards.py', '.'], check=False); add('wildlife-calendar.html')  # 24.9.45 wildlife picture cards
    _hu.run(); _hu.fill(); _hu.dedupe(); add('hl', 'danger-zones.html', 'night-sky.html', 'trips.html')  # new guide pages get the shared hero and their own photo search
    import map_bind, home_v2, intro_build, atlas_map, video_embed; map_bind.run(); home_v2.run(); video_embed.run(); atlas_map.run(); intro_build.run(); add('water-atlas.html', 'wetlands-explorer.html', 'guides/index.html', 'rankings.html', 'fish-restaurants.html', 'house-reef-hotels.html', 'index.html', 'waterfront-towns.html', 'sx', *intro_build.T)
    import count_sync; add('rankings.html', 'counts.json', *count_sync.run(), *count_sync.facts())
    import onto_panel; add(*onto_panel.run())
    import photo_audit; add('water/photo-audit.json', *photo_audit.run())  # 24.9.63: every picture audited against the picture standard
    for _x in ('sky.py', 'encounters_build.py', 'trip_ideas.py', 'swim_hubs.py', 'swim_temps.py', 'explore_static.py', 'marinas_build.py', 'town_story.py', 'card_prose.py', 'fish_map.py', 'chapters.py', 'curated_redo.py', 'curated_links.py', 'link_fix.py', 'compact_facts.py', 'links_index.py', 'today_card.py', 'species_meta.py', 'meta_sync.py', 'tide.py', 'bust.py'):  # 24.9.63: night sky, in-water encounters, trip ideas, long chapters
        _sp9.run([sys.executable, '_tools/' + _x, '.'], check=False)
    add('water', 'sx', 'p', 'curated', 'swim', 'llms.txt', 'explore.html', 'dm-rel.css', *_g.glob('*.js'), *_g.glob('js/*.js'), 'sailing-explorer.html', 'night-sky.html', 'wildlife-encounters.html', 'marinas.html', *_g.glob('pick-*.html'), *(_g.glob('town-*.html') + _g.glob('wildlife-species-*.html') + _g.glob('palma.html')))
    import dive_cond; add(*dive_cond.run())  # 24.9.49: dive conditions on every dive, snorkel and wreck page  # 24.9.48: the ontology made visible on town, pick, highlight and spot pages
    try:   # 25.1: the ontology made real – water bodies, typed relations, entity registry, breadcrumbs
        import ontology_build, glob as _g2; ontology_build.run(); add('seas', 'lakes', 'rivers', 'water-bodies.html', 'water/kg', 'spot', 'waters', 'hl', 'curated', 'swim', 'atlas', *_g2.glob('town-*.html'), *_g2.glob('wildlife-species-*.html'), *_g2.glob('*.html'))
    except Exception as e: print('ontology skipped:', str(e)[:160])
    try:   # 25.1.2: F02/F04 – one hazard scope, no dated events in undated day plans
        import subprocess as _sp, sys as _sy
        _sp.run([_sy.executable, '_tools/hazard_scope_fix.py', '.'], check=False); _sp.run([_sy.executable, '_tools/dayplan_events.py', '.'], check=False); _sp.run([_sy.executable, '_tools/legacy_now.py', '.'], check=False); _sp.run([_sy.executable, '_tools/gauges_build.py', '.'], check=False, timeout=300)
        add('coastal.js', 'plan-index.json', 'water/kg', 'water/webcams', 'water/ferries', 'water/gauges', 'water/wind', 'rivers', 'spot', 'wildlife-calendar-legacy.html', *_g.glob('town-*.html'))
    except Exception as e: print('hazard scope skipped:', str(e)[:120])
    try:
        import photo_cache_check; photo_cache_check.run()   # 25.1: no unrelated pictures in the advance cache
        import nav_ia; nav_ia.run()   # 25.1: the menu in five destinations on every page, new pages included
    except Exception as e: print('menu skipped:', str(e)[:120])
    import map_clean; add('sx', '_tools/map-check.json', *map_clean.run())
    try:
        import sx_prune; sx_prune.run(); add('sx')  # 25.0: unreferenced hashed map files go, so sx/ stays under GitHub's 1,000-entry listing limit
    except Exception as e: print('sx prune skipped:', str(e)[:120])
    try:
        import type_scale; add(*type_scale.run())  # 24.9.57: every page on the one type scale (sizes written inside pages are moved here, night by night)
    except Exception as e: print('type scale skipped -', e)  # 24.9.48: one place once, area positions marked  # 24.9.48: hub maps bound to their own records; home journey
    add('curated', '_tools/curated'); stage('curated-places', cu['places'] > 0, '%s places on %s pages; graph %s instances, %s links' % (cu.get('places'), len(cu.get('pages') or []), kg.get('instances'), kg.get('links')))
except Exception as e: stage('curated-places', False, e)
try:  # 24.9.31: data-quality dashboard with defined denominators; monthly ontology/data-utilisation audit (1st of month)
    import quality_dashboard
    qd = quality_dashboard.run()
    if time.strftime('%d') == '01' or not os.path.exists('_tools/ontology/inventory.json'):
        import runpy; runpy.run_path('_tools/onto_inventory.py', run_name='__main__'); add('_tools/ontology/inventory.json')
    add('_tools/quality/dashboard.json', '_tools/quality/history.json')
    stage('data-quality', not qd['drop'], '%d metrics, %d weak%s' % (qd['metrics'], len(qd['weak']), ', place count fell >10%' if qd['drop'] else ''))
except Exception as e: stage('data-quality', False, e)
try:  # 24.9.31: Red List categories from Wikidata (CC0) instead of IUCN's own site
    import status_check
    sc = status_check.run()
    add('fish', '_tools/rights/conservation-status.json', *[p for p in sc['pages_changed'] if not p.startswith('fish/')]); stage('conservation-status', True, sc.get('skipped') or '%d species, %d with category' % (sc['species'], sc['with_status']))
except Exception as e: stage('conservation-status', False, e)
try:  # 24.9.30: copied-wording check of town guides against the Wikivoyage/Wikipedia articles they cite
    import text_overlap
    ov = text_overlap.run(25, 150)
    add('_tools/rights/overlap.json'); stage('rights-overlap', True, '%d checked, %d flagged' % (ov['checked_pages'], len(ov['flagged'])))
except Exception as e: stage('rights-overlap', False, e)
try:  # 24.9.29: press monitor – DipMapper's own configuration and archive (_tools/press/dipmapper.json -> water/press/dipmapper.json)
    import press
    pm = press.run('dipmapper', 240)
    add('water/press', '_tools/press/dipmapper-register.json', 'press-coverage.html'); stage('press', True, '%d published, %d verified' % (pm['published'], pm['verified']))
except Exception as e: stage('press', False, e)
VID_MIN = 0
try:  # 24.9.53: the explainer video is filmed again when the site changes in a major way (menu, or a headline count by 10 %), at most every 30 days.
    # It runs before the preload and the preload gives up the same minutes that night, so the job never gets closer to its 90-minute limit.
    import video_build; _v0 = time.time()
    add('media', 'index.html', 'press.html', 'video.html', 'video-sitemap.xml', 'llms.txt', 'about.html', 'capabilities.html', 'facts.html', *video_build.run())
    VID_MIN = (time.time() - _v0) / 60
except Exception as e: print('video not checked:', e)
try:  # 24.9.17: preload first (50 minutes at most since 24.9.51) so the busy public map servers are never the only source
    import preload
    preload.main(max(5, min(50 - VID_MIN, job_left(55))))  # 24.9.60: 50 minutes at most as before, but never past minute 55 of the job  # 24.9.51: 50 minutes (was 28) so the worldwide pass finishes in about half the time; the job limit stays 90
    try:
        import world; world.seed('.'); add(*world.pagelinks('.'))  # 24.9.53: the world layer – town venue files and preloaded places at once; the extract passes add the rest
    except Exception as e: print('world seed skipped -', e)
    add('water/world')
    add('water/pre', 'water/xs/sail.json', 'water/xs/kite.json', 'water/xs/wind.json', 'water/xs/surf.json', '_tools/preload-state.json')
    stage('preload', os.path.isdir('water/pre'), '%d tile files' % sum(len(f) for _, _, f in os.walk('water/pre')) if os.path.isdir('water/pre') else 'no tiles written')
except Exception as e: stage('preload', False, e)
T0 = time.time()
C.DEADLINE = time.time() + min(18, max(3, job_left(70))) * 60
OUT = 'water/osm'; os.makedirs(OUT, exist_ok=True)
targets = json.load(open('_tools/crawl-targets.json', encoding='utf8'))
def path(t): return os.path.join(OUT, '%.2f_%.2f.json' % (t['la'], t['lo']))
def age(t): p = path(t); return os.path.getmtime(p) if os.path.exists(p) else 0
def el(v):
    tg = {k: v[k] for k in C.KEEP if k in v}; tg['name'] = v['n']
    if v.get('a') == 'ice_rink': tg['leisure'] = 'ice_rink'
    else: tg['amenity'] = v.get('a', '')
    if v.get('pk'): tg['dm:parking'] = '%s m%s' % (v['pk']['m'], (' · ' + v['pk']['n']) if v['pk'].get('n') else '') + (' · fee' if v['pk'].get('fee') == 'yes' else ' · free' if v['pk'].get('fee') == 'no' else '')
    tg['dm:water'] = v.get('w', '')
    return {'type': {'n': 'node', 'w': 'way', 'r': 'relation'}.get(v['o'][0], 'node'), 'id': int(v['o'][1:]), 'lat': v['la'], 'lon': v['lo'], 'tags': tg}
FULL = len([f for f in os.listdir(OUT) if f.endswith('.json')]) < 100
BY = {}
if FULL:
    import runpy, gzip, base64
    runpy.run_path('_tools/collect2.py', run_name='__main__')
    res = json.loads(gzip.decompress(base64.b64decode(json.load(open('data-collect2.json'))['gz'])))
    BY = {a['id']: a for a in res.get('venues', [])}
done = 0
for t in (targets if FULL else sorted(targets, key=age)[:24]):
    if not FULL and time.time() > C.DEADLINE: break
    r = BY.get(t['id']) if FULL else C.venues(t)
    if not r: print('venues: no answer for', t['id'], '- the last good file stays online'); continue
    v = r['v']
    if not v and os.path.exists(path(t)): print('venues: empty answer for', t['id'], '- keeping the last good file'); continue
    food = [x for x in v if x.get('a') in ('restaurant', 'bar', 'cafe', 'pub', 'biergarten', 'ice_cream')]
    out = {'at': time.strftime('%Y-%m-%d'), 'area': t['id'], 'licence': 'OpenStreetMap contributors, ODbL 1.0',
           'bars': [el(x) for x in food if x.get('a') in ('bar', 'pub', 'biergarten') or x.get('w') == 'beach'][:80],
           'food': [el(x) for x in food][:120], 'fish': [el(x) for x in food if x.get('fish')][:80],
           'ice': [el(x) for x in v if x.get('a') == 'ice_rink'][:30]}
    json.dump(out, open(path(t), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':')); done += 1
print('venues refreshed:', done, 'areas;', C.DIAG[:5])
try:  # 24.8: restaurants and bars live on the swim map ("Eat & drink" layer), which reads this index of the venue files
    ks = sorted(f[:-5] for f in os.listdir(OUT) if f.endswith('.json') and f[0] in '-0123456789')
    json.dump({'at': time.strftime('%Y-%m-%d'), 'k': ks}, open(os.path.join(OUT, 'index.json'), 'w'), separators=(',', ':'))
    print('venue index:', len(ks), 'areas')
except Exception as e: print('venue index not written:', e)
def left(cap):  # minutes this step may use, always inside the 90-minute job limit
    return max(0, min(cap, (T0 + 78 * 60 - time.time()) / 60, job_left(80)))
try:  # 24.9.53: the coverage page – DipMapper's reach counted every night, next to the leaders' published figures
    import coverage_build; add('_tools/coverage-history.json', *coverage_build.run())  # /coverage forwards to /benchmark since 24.9.54
    import benchmark_build; add(*benchmark_build.run())  # 24.9.53: feature-by-feature benchmark with sources
except Exception as e: print('coverage not built:', e)
try:
    import photo_bake; m = left(20)
    if m > 3: photo_bake.main(m)  # photos found in advance: hero and card pictures show at once
except Exception as e: print('photos not checked:', e)
try:
    import official_beaches
    if left(10) > 4: official_beaches.main(not os.path.exists('water/og/index.json'))  # official beach programmes outside Europe, weekly
except Exception as e: print('official beaches not collected:', e)
try:
    import nature_index; m = left(15)
    if m > 3: nature_index.main(m)  # nature explorer answers at once from the index
except Exception as e: print('nature index not built:', e)
SRC = {
 'MET Norway forecast': 'https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=46.5&lon=6.6',
 'MET Norway ocean': 'https://api.met.no/weatherapi/oceanforecast/2.0/complete?lat=60.10&lon=5.00',
 'NOAA CoastWatch ERDDAP (sea temperature)': 'https://coastwatch.pfeg.noaa.gov/erddap/info/jplMURSST41/index.json',
 'PacIOOS ERDDAP (waves)': 'https://pae-paha.pacioos.hawaii.edu/erddap/info/index.json?itemsPerPage=1',
 'Environment Agency flood monitoring': 'https://environment.data.gov.uk/flood-monitoring/id/stations?_limit=1',
 'PEGELONLINE': 'https://www.pegelonline.wsv.de/webservices/rest-api/v2/stations.json?limit=1',
 'USGS water services': 'https://waterservices.usgs.gov/nwis/iv/?format=json&sites=12113390&parameterCd=00065',
 'OpenStreetMap Overpass': 'https://overpass-api.de/api/status',
 'Wikidata query service': 'https://query.wikidata.org/sparql?query=ASK%7B%7D&format=json',
 'Wikimedia Commons API': 'https://commons.wikimedia.org/w/api.php?action=query&meta=siteinfo&format=json',
 'NASA POWER climate': 'https://power.larc.nasa.gov/api/system/manager/parameters?community=RE&temporal=climatology',
 'OpenFreeMap tiles': 'https://tiles.openfreemap.org/styles/liberty',
}
reg_p = 'water/source-health.json'
reg = json.load(open(reg_p)) if os.path.exists(reg_p) else {}
for name, u in SRC.items():
    ok, code = False, ''
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': C.UA}), timeout=30); code = r.status; ok = 200 <= r.status < 300
    except Exception as e: code = str(e)[:80]
    e = reg.get(name, {}); e['checked'] = time.strftime('%Y-%m-%d'); e['status'] = 'ok' if ok else 'failing'; e['detail'] = str(code)
    if ok: e['last_ok'] = e['checked']; e['fails_in_a_row'] = 0
    else: e['fails_in_a_row'] = e.get('fails_in_a_row', 0) + 1
    e['needs_replacement'] = e['fails_in_a_row'] >= 7
    reg[name] = e; time.sleep(1)
json.dump(reg, open(reg_p, 'w'), indent=1)
print('source health:', {k: v['status'] for k, v in reg.items()})
try:  # 24.9.15: the world base (water/wb) follows the latest Wikidata collection and picks every night
    subprocess.run([sys.executable, '_tools/world_base.py', '.'], timeout=300)
except Exception as e: print('world base not rebuilt:', e)
if os.environ.get('GITHUB_ACTIONS'):
    add('water/wb', 'water/photos', 'water/nx', 'water/og', 'water/index.json')
# 25.1.3: webcams, ferry lines and wind climatology only with the job time left at the end (job capped at 90 min); each resumes next night
for _t in ('photos_build.py', 'webcams_build.py', 'ferries_build.py', 'wind_clim.py'):
    _left = job_left(80)
    if _left < 5: print('skipped for time:', _t); continue
    try:
        subprocess.run([sys.executable, '_tools/' + _t, '.'], check=False, timeout=int(min(_left - 1, 10) * 60), env=dict(os.environ, DM_BUDGET=str(int(min(_left - 2, 8) * 60))))
    except Exception as e: print(_t, 'stopped:', str(e)[:80])
if os.environ.get('GITHUB_ACTIONS'):
    add('water/webcams', 'water/ferries', 'water/wind', 'water/photos', 'spot', *__import__('glob').glob('town-*.html'))
try:
    STATUS['finished'] = time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()); STATUS['minutes'] = round((time.time() - T0) / 60, 1)
    json.dump(STATUS, open('water/nightly-status.json', 'w'), indent=1); add('water/nightly-status.json')
except Exception as e: print('status file not written -', e)
# 24.9.62: since 24 Dec the Publish step could not push ("cannot pull with rebase: You have unstaged changes") – files touched by a stage
# but not meant for publishing blocked the pull. They are listed here and set aside, so the staged refresh always gets published.
if os.environ.get('GITHUB_ACTIONS'):
    try:
        left_over = subprocess.run(['git', 'diff', '--name-only'], capture_output=True, text=True).stdout.split()
        if left_over:
            print('not published (changed but not staged): %d files, e.g. %s' % (len(left_over), ', '.join(left_over[:20])))
            subprocess.run(['git', 'stash', 'push', '--keep-index', '-q', '-m', 'unpublished'], check=False)
    except Exception as e: print('could not set aside unstaged files -', e)
# 24.9.70: publish here, robustly. Twice on 26 Dec a release deployed while the refresh ran and the workflow's plain
# "git pull --rebase" stopped on a conflict, so the whole refresh (the curated directory included) was lost. Now a
# conflicting hunk keeps the newer deployed version (-X ours = upstream during a rebase) and everything else publishes;
# what was skipped is rebuilt the next night. The workflow's own Publish step then finds nothing left to do.
if os.environ.get('GITHUB_ACTIONS'):
    def _g(*a, **k): return subprocess.run(['git'] + list(a), capture_output=True, text=True, **k)
    _g('config', 'user.name', 'dipmapper-bot'); _g('config', 'user.email', 'actions@users.noreply.github.com')
    if _g('diff', '--cached', '--quiet').returncode:
        _g('commit', '-q', '-m', 'Daily refresh')
        for _i in range(6):
            r = _g('pull', '--rebase', '-X', 'ours', '-q', 'origin', 'main')
            if r.returncode:
                print('publish: rebase stopped -', (r.stderr or r.stdout)[-300:])
                # a file deleted on one side: keep the deployed state and go on
                for _f in _g('diff', '--name-only', '--diff-filter=U').stdout.split(): _g('checkout', '--ours', '--', _f); _g('add', '--', _f)
                c = _g('-c', 'core.editor=true', 'rebase', '--continue')
                if c.returncode: _g('rebase', '--abort'); time.sleep(15); continue
            p = _g('push', '-q', 'origin', 'HEAD:main')
            if p.returncode == 0: print('publish: pushed the daily refresh'); break
            print('publish: push refused, retrying -', p.stderr[-200:]); time.sleep(15)
        else: print('publish: FAILED after 6 attempts')
