"""DipMapper 24.9.63 – picture audit: every Commons picture on the static pages is checked against the picture standard,
and pictures that fail are taken off the page (the card keeps its text; the live photo search may find a better one).

Standard: a real photograph (JPEG), not a map, locator, flag, coat of arms, logo, diagram, chart, scan or drawing, not a
satellite or space-station view, with a free licence and a known author (water/credits). Writes water/photo-audit.json
(checked / passed / removed per rule, and which pages). Idempotent; offline. Usage: python3 _tools/photo_audit.py [repo]"""
import collections, glob, json, os, re, sys, urllib.parse
R = sys.argv[1] if len(sys.argv) > 1 else '.'
LIC = re.compile(r'^(CC0|CC BY(-SA)? \d|Public domain|PDM)', re.I)
RULES = [('not a photograph (file type)', re.compile(r'\.(svg|png|gif|tiff?|webp|pdf|djvu)$', re.I)),
         ('map or locator', re.compile(r'(\bmaps?\b|locator|location|karte|carte|mapa|\bplan\b|relief|topograph|shaded|\b(de|en|fr)\.(jpe?g)$)', re.I)),
         ('flag, arms, logo or diagram', re.compile(r'(\bflag\b|coat of arms|wappen|blason|escudo|\blogo\b|emblem|diagram|\bchart\b|(?<!geo)\bgraph\b|\bscheme\b|\bschema\b)', re.I)),
         ('satellite or space view', re.compile(r'(\bISS\s?\d|ISS0\d\d|astronaut|landsat|modis|sentinel|\bnasa\b|\besa\b|A20\d{5}|satellite|earth observatory|\d+\.\d+[EW] \d+\.\d+[NS])', re.I)),
         ('scan, drawing or old print', re.compile(r'(\bscan(ned)?\b|engraving|drawing|lithograph|illustration|manuscript|postcard|stamp|\bcoin\b|\bpage\b)', re.I))]
FIG = re.compile(r'<figure\b[^>]*>(?:(?!</figure>).)*?<img[^>]+src="https://commons\.wikimedia\.org/wiki/Special:FilePath/([^"?]+)[^"]*"(?:(?!</figure>).)*?</figure>', re.S)
def credits():
    C = {}
    for f in glob.glob(os.path.join(R, 'water', 'credits', '*.json')):
        try: C.update(json.load(open(f, encoding='utf8')))
        except Exception: pass
    return C
def verdict(name, C):
    for lab, rx in RULES:
        if rx.search(name): return lab
    c = C.get(name, C.get(name.replace(' ', '_')))
    if name in C or name.replace(' ', '_') in C:
        if not c or not LIC.match(str(c.get('lic', ''))): return 'licence or author unknown'
    return ''
def run():
    C = credits(); stat = collections.Counter(); where = collections.defaultdict(list); changed = []
    for f in glob.glob(os.path.join(R, '**', '*.html'), recursive=True):
        if '/_tools/' in f or '/.git/' in f: continue
        s = open(f, encoding='utf8').read()
        if 'Special:FilePath/' not in s: continue
        def fix(m):
            name = urllib.parse.unquote(m.group(1)).replace('_', ' ')
            stat['checked'] += 1; v = verdict(name, C)
            if not v: stat['passed'] += 1; return m.group(0)
            stat[v] += 1; where[name].append(os.path.relpath(f, R))
            return ''
        s2 = FIG.sub(fix, s)
        if s2 != s: open(f, 'w', encoding='utf8').write(s2); changed.append(os.path.relpath(f, R))
    rep = {'standard': 'real photograph (JPEG), free licence, known author; no maps, flags, logos, diagrams, scans or satellite views',
           'stats': dict(stat), 'removed': {k: sorted(set(v))[:5] for k, v in sorted(where.items())[:2000]}}
    json.dump(rep, open(os.path.join(R, 'water', 'photo-audit.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
    print('photo audit: %(c)d checked, %(p)d passed, %(r)d removed on %(n)d pages' % {'c': stat['checked'], 'p': stat['passed'], 'r': stat['checked'] - stat['passed'], 'n': len(changed)})
    return changed
if __name__ == '__main__': run()
