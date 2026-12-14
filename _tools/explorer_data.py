"""Nightly reference lists for the Wetlands and Dark Sky explorers, from Wikidata (CC0):
  water/ramsar.json   – Wetlands of International Importance (Ramsar sites) with coordinates
  water/darksky.json  – certified International Dark Sky Places (parks, reserves, sanctuaries, communities, urban places)
Designations are resolved by their English label, so no item number is hard-coded. A list is only replaced when the new
answer is plausible (not empty, not less than half of the previous list), so a bad night never empties the explorers.
Usage: python3 _tools/explorer_data.py"""
import json, os, re, time, urllib.parse, urllib.request
UA = 'DipMapper/1.0 (+https://dipmapper.com/about; info@dipmapper.com)'
EP = 'https://query.wikidata.org/sparql'
Q = '''SELECT ?item ?itemLabel ?coord ?cc ?desLabel ?img ?site ?article ?area WHERE {
  VALUES ?dl { %s }
  ?des rdfs:label ?dl .
  { ?item wdt:P1435 ?des } UNION { ?item wdt:P31 ?des }
  ?item wdt:P625 ?coord .
  OPTIONAL { ?item wdt:P17 ?c . ?c wdt:P297 ?cc }
  OPTIONAL { ?item wdt:P18 ?img }
  OPTIONAL { ?item wdt:P856 ?site }
  OPTIONAL { ?item wdt:P2046 ?area }
  OPTIONAL { ?article schema:about ?item ; schema:isPartOf <https://en.wikipedia.org/> }
  %s
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}'''
WET = ['marsh', 'swamp', 'bog', 'fen', 'mangrove forest', 'salt marsh', 'estuary', 'river delta', 'floodplain', 'peatland', 'tidal flat']
SETS = {  # designation labels; the Wetlands list is built by wetlands() below
    'ramsar': ['"Ramsar site"@en', '"Wetland of International Importance"@en'],
    'darksky': ['"International Dark Sky Park"@en', '"International Dark Sky Reserve"@en', '"International Dark Sky Sanctuary"@en',
                '"International Dark Sky Community"@en', '"Urban Night Sky Place"@en', '"International Dark Sky Place"@en', '"Dark Sky Park"@en'],
}
def run(q):
    url = EP + '?' + urllib.parse.urlencode({'query': q, 'format': 'json'})
    r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/sparql-results+json'}), timeout=120)
    return json.load(r)['results']['bindings']
def rows(b):
    out = {}
    for x in b:
        v = lambda k: x.get(k, {}).get('value', '')
        m = re.match(r'Point\(([-\d.eE]+) ([-\d.eE]+)\)', v('coord'))
        if not m: continue
        qid = v('item').rsplit('/', 1)[-1]
        if qid in out: continue
        name = v('itemLabel')
        if re.match(r'^Q\d+$', name): continue
        img = v('img'); img = urllib.parse.unquote(img.rsplit('/', 1)[-1]) if img else ''
        wp = urllib.parse.unquote(v('article').rsplit('/', 1)[-1]) if v('article') else ''
        try: area = round(float(v('area')), 2) if v('area') else None
        except ValueError: area = None
        out[qid] = [qid, name, round(float(m.group(2)), 5), round(float(m.group(1)), 5), v('cc').lower(), v('desLabel'), img, v('site'), wp, area]
    return sorted(out.values(), key=lambda r: r[1])
def wetlands():
    """Typed wetlands (marsh, swamp, bog, fen, mangrove, salt marsh, estuary, delta, floodplain, peatland, tidal flat).
    Only places with a photo or an English Wikipedia article are kept, so the explorer shows places with substance."""
    out, ok = {}, 0
    for t in WET:
        try:
            for r in rows(run(Q % ('"%s"@en' % t, 'FILTER(BOUND(?img) || BOUND(?article))'))):
                r[5] = t; out.setdefault(r[0], r)
            ok += 1
        except Exception as e: print('explorer data: wetland type %s not refreshed - %s' % (t, str(e)[:80]))
        time.sleep(2)
    return sorted(out.values(), key=lambda r: r[1])[:20000] if ok >= len(WET) // 2 else []
def main():
    for key, labels in list(SETS.items()) + [('wetlands', None)]:
        path = 'water/%s.json' % key
        try:
            new = wetlands() if labels is None else rows(run(Q % (' '.join(labels), '')))
        except Exception as e:
            print('explorer data: %s not refreshed tonight - %s' % (key, str(e)[:100])); continue
        old = []
        try: old = json.load(open(path, encoding='utf8')).get('p', [])
        except Exception: pass
        if not new or len(new) < len(old) / 2:
            print('explorer data: %s answer looks incomplete (%d vs %d) - kept the previous list' % (key, len(new), len(old))); continue
        json.dump({'at': time.strftime('%Y-%m-%d'), 'source': 'Wikidata (CC0)', 'fields': ['qid', 'name', 'lat', 'lon', 'cc', 'designation', 'image', 'website', 'wikipedia', 'area_km2'], 'p': new},
                  open(path, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
        print('explorer data: %s %d places' % (key, len(new)))
        time.sleep(3)
if __name__ == '__main__': main()
