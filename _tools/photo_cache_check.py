"""25.1: the advance photo cache follows the same rule as the browser – a picture is kept only if its file name carries a
distinctive word of what was asked for (so a query for the Teepott never shows a wedding car). Usage: python3 _tools/photo_cache_check.py [root]"""
import glob, json, os, re, sys, unicodedata, urllib.parse
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
GENW = set('the and with from aerial view photo beach beaches lake lakes river sea water bay coast island park tour trip boat summer winter swimming swim town harbour harbor turquoise blue green white small great little north south east west'.split())
SUBJ = re.compile(r'^(whales?|dolphins?|sharks?|mantas?|rays?|turtles?|seals?|orcas?|puffins?|manatees?|dugongs?|corals?|reefs?|diving|dive|snorkel\w*|kayak\w*|surf\w*|sardines?|penguins?|otters?|lions?|crocodiles?|fish\w*|wreck\w*|spawning|bioluminescen\w*|cichlids?|humpback|wildlife|birds?|salmon|trout)$')
SYN = re.compile(r'(eubalaena|megaptera|balaen|cetace|delphin|tursiops|rhincodon|mobula|chelonia|caretta|trichechus|underwater|marine)')
BAD = re.compile(r'(\bfuel\b|petrol|gas station|\bypf\b|\bgarage\b|supermarket|parking)')
def fold(t): return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', str(t or '')).encode('ascii', 'ignore').decode().lower())
def ok(q, title):
    qt = [w for w in fold(q).split() if len(w) >= 4 and w not in GENW]
    t = fold(title)
    if not qt:
        allw = [w for w in fold(q).split() if len(w) >= 4 and w not in ('aerial', 'view', 'photo')]
        return not allw or sum(1 for w in allw if w in t) >= min(2, len(allw))
    hit = lambda w: w in t or (len(w) > 6 and w[:6] in t)
    sub = [w for w in qt if SUBJ.match(w)]   # 25.1.2: an animal or activity query needs that subject in the file name, not just the place
    if sub and not any(hit(w) for w in sub) and not SYN.search(t): return False
    if BAD.search(t): return False
    return any(hit(w) for w in qt)
def run():
    dropped = kept = 0
    for f in glob.glob(os.path.join(R, 'water', 'photos', '*.json')):
        d = json.load(open(f, encoding='utf8')); ch = False
        for k, v in d.items():
            q = k.split('|')[0]; out = []
            for x in v.get('r') or []:
                title = x.get('t') or urllib.parse.unquote((x.get('p') or '').rsplit('File:', 1)[-1])
                if ok(q, title): out.append(x); kept += 1
                else: dropped += 1; ch = True
            if ch: v['r'] = out
        if ch: json.dump(d, open(f, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('photo cache: %d pictures kept, %d dropped (file name unrelated to the place)' % (kept, dropped))
    return dropped
if __name__ == '__main__': run()
