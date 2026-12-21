"""DipMapper 24.9.45 – list pages without coordinates (house-reef hotels) get place, photo and context from the ontology:
each entry's resort area is matched to a known place (airport town, beach-town guide or catalogue area); the card then carries
the area's photo, a link to its guide and the best dive and snorkel places within 60 km with their months.
Idempotent. Usage: python3 _tools/list_enrich.py [repo]"""
import html, json, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
sys.path.insert(0, os.path.join(R, '_tools'))
import dossier as DS, region_build as RB
E = lambda s: html.escape(str(s), quote=True)
def run():
    DS.D = DS.Data(); D = DS.D
    names = {'north malé atoll': (4.35, 73.55), 'south malé atoll': (3.95, 73.45), 'south ari atoll': (3.6, 72.85), 'north ari atoll': (4.1, 72.85), 'baa atoll': (5.15, 73.0), 'lhaviyani atoll': (5.35, 73.5), 'gaafu alifu atoll': (0.6, 73.3), 'gaafu dhaalu atoll': (0.4, 73.2), 'raa atoll': (5.6, 72.95), 'faafu atoll': (3.15, 72.9), 'haa alifu atoll': (6.95, 72.95), 'laamu atoll': (1.95, 73.4), 'noonu atoll': (5.85, 73.3), 'makadi bay': (26.99, 33.9), 'el quseir': (26.1, 34.28), 'mamanuca islands': (-17.65, 177.15), 'southern red sea': (24.5, 35.2), 'bunaken': (1.62, 124.76), 'sape': (-8.57, 119.0), 'wakatobi': (-5.5, 123.7), 'cebu': (10.3, 123.9), 'dauin': (9.19, 123.27), 'mabul': (4.25, 118.63), 'moalboal': (9.95, 123.4), 'davui': (-18.45, 178.13), 'beqa lagoon': (-18.4, 178.1), 'drawaqa': (-17.2, 177.2), 'yasawa islands': (-16.9, 177.4), 'matangi': (-16.75, -179.9), 'taveuni': (-16.85, -179.95), 'milne bay': (-10.5, 150.5), 'nacula': (-16.9, 177.4), 'savusavu': (-16.78, 179.33), 'vanua levu': (-16.6, 179.2), 'coraya bay': (25.33, 34.74)}
    for a in D.air: names.setdefault((a[5] or '').lower(), (a[2], a[3]))
    for t in D.towns: names[t[1].lower()] = (t[3], t[4])
    for r in D.cur.values():
        if r[6]: names.setdefault(r[6].lower(), (r[3], r[4]))
    for v in D.venues:
        c = (v['t'].get('addr:city') or '').lower()
        if c: names.setdefault(c, (v['la'], v['lo']))
    for p in D.places:
        if p.get('sub') and p.get('la') is not None: names.setdefault(p['sub'].split(',')[0].strip().lower(), (p['la'], p['lo']))
    f = os.path.join(R, 'house-reef-hotels.html')
    if not os.path.exists(f): return 0
    s = open(f, encoding='utf8').read(); n = 0
    s = re.sub(r'<p class="hrX">.*?</p>', '', s, flags=re.S)
    def one(m):
        nonlocal n
        li = m.group(0); sm = re.search(r'</a>\s*([^<·]+?)\s*·', li) or re.search(r'loading="lazy">\s*([^<·]+?)\s*·', li)
        if not sm: return li
        parts = [x.strip() for x in sm.group(1).split(',')]
        ll = None; town = None
        for x in parts + list(reversed(parts)):
            x = re.sub(r'\s+(atoll|island|islands)$', '', x, flags=re.I) if x.lower() not in names else x
            if x.lower() in names: ll = names[x.lower()]; town = x; break
        if not ll: return li
        la, lo = ll
        near = [(d, p) for d, p in D.plG.near(la, lo, 60, 40) if RB.cat(p['a']) in ('dive',) or p['a'] in ('Whale watching', 'Dolphin watching', 'Turtle watching', 'Shark watch', 'Marine wildlife')][:2]
        extra = ''
        if near:
            extra = '<p class="hrX"><b>Dive and snorkel nearby:</b> ' + ' · '.join('<a href="%s">%s</a> (%s, %s%s)' % (E(p.get('u') or '#'), E(p['n']), E(p['a'].lower()), DS.fk(d), (', best ' + DS.mlist([i + 1 for i in range(12) if (p.get('m') or 0) >> i & 1])) if p.get('m') and (p['m'] & 4095) != 4095 else '') for d, p in near) + '</p>'
        li = re.sub(r'^<li ', '<li data-pn="%s" data-la="%.4f" data-lo="%.4f" ' % (E(town), la, lo), li, count=1) if 'data-pn=' not in li else li
        n += 1
        return li.replace('</li>', extra + '</li>', 1)
    s = re.sub(r'<li data-q="[^"]*">.*?</li>|<li data-pn="[^"]*" data-la="[^"]*" data-lo="[^"]*" data-q="[^"]*">.*?</li>', one, s, flags=re.S)
    s = s.replace('href="#"', 'href="/diving"')
    open(f, 'w', encoding='utf8').write(s)
    print('lists: %d house-reef hotels placed, with area photo and nearby dives' % n); return n
if __name__ == '__main__': run()
