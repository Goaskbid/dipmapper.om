"""DipMapper 24.9.43 – the Wikipedia story of each place, baked for the dossiers (en.wikipedia.org, CC BY-SA 4.0).
A place gets an article only when a geotagged article within 10 km carries a distinctive word of the place name – never a
guess by name alone. The intro extract is stored unchanged and shown marked, with the article link and the licence.
Catch-up: a limited number per night; entries are refreshed after 180 days. Writes water/kg/wiki.json.
Usage: python3 _tools/wiki_bake.py [repo] [n]"""
import json, os, re, sys, time, unicodedata, urllib.parse, urllib.request
R = sys.argv[1] if len(sys.argv) > 1 else '.'
sys.path.insert(0, os.path.join(R, '_tools'))
API = 'https://en.wikipedia.org/w/api.php'
UA = 'DipMapperStories/1.0 (+https://dipmapper.com; info@dipmapper.com)'
GEN = set('the and with from near park parks water beach beaches lake lakes river sea bay island islands indoor outdoor national nature reserve spring springs thermal bath baths pool falls waterfall cave caves coast harbour harbor port marina boat boats trip tour tours cruise cruises ferry centre center aquarium museum world resort hotel club grand great little small blue green white black north south east west saint santa playa plage praia strand lago laguna lagoon see lac swim swimming diving snorkelling snorkeling kayak kayaking rafting whale watching dolphin place area town city old new spot site view point by at in of on'.split())
def fold(s): return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', s or '').encode('ascii', 'ignore').decode().lower())
def toks(s): return [w for w in fold(s).split() if len(w) >= 4 and w not in GEN]
def match(name, cands):
    t = toks(re.split(r',| in | at | near ', name)[0])
    if not t: return None
    best = None
    for c in cands:
        ti = fold(c['title']); hit = sum(1 for w in t if w in ti.split() or (len(w) > 6 and w[:6] in ti))
        if hit and (best is None or (hit, -c['dist']) > best[0]): best = ((hit, -c['dist']), c['title'])
    return best[1] if best else None
def get(params):
    params.update({'format': 'json', 'maxlag': '5'})
    return json.load(urllib.request.urlopen(urllib.request.Request(API + '?' + urllib.parse.urlencode(params), headers={'User-Agent': UA}), timeout=40))
def targets():
    import dossier as DS, glob
    out = []
    hi = json.load(open(os.path.join(R, 'home-index.json'), encoding='utf8'))
    for p in hi['p']:
        if p.get('la') is not None: out.append((p['n'], p['la'], p['lo']))
    for f in sorted(glob.glob(os.path.join(R, 'pick-*.html')) + glob.glob(os.path.join(R, 'pick', '*.html'))):
        s = open(f, encoding='utf8').read()
        m = re.search(r'<dl class="dmFacts"[^>]*data-la="([-\d.]+)" data-lo="([-\d.]+)"', s); nm = re.search(r'<div class="dmRot"[^>]*data-name="([^"]+)"', s)
        if m and nm: out.append((__import__('html').unescape(nm.group(1)), float(m.group(1)), float(m.group(2))))
    return out
def key(n, la, lo): return '%s|%.3f|%.3f' % (n.lower(), la, lo)
def run(n=300, minutes=12):
    p = os.path.join(R, 'water', 'kg', 'wiki.json')
    try: cache = json.load(open(p, encoding='utf8'))
    except Exception: cache = {}
    todo = [t for t in targets() if key(*t) not in cache or time.time() - cache[key(*t)].get('at', 0) > 180 * 86400][:n]
    t0 = time.time(); done = found = fails = 0
    for nm, la, lo in todo:
        if time.time() - t0 > minutes * 60 or fails > 15: break
        try:
            g = get({'action': 'query', 'list': 'geosearch', 'gscoord': '%s|%s' % (la, lo), 'gsradius': '10000', 'gslimit': '30'})
            title = match(nm, (g.get('query') or {}).get('geosearch', []))
            rec = {'at': int(time.time())}
            if title:
                e = get({'action': 'query', 'prop': 'extracts|info', 'exintro': '1', 'explaintext': '1', 'exsentences': '6', 'inprop': 'url', 'redirects': '1', 'titles': title})
                pg = next(iter(((e.get('query') or {}).get('pages') or {}).values()), {})
                x = (pg.get('extract') or '').strip()
                if len(x) > 120: rec.update({'t': pg.get('title', title), 'x': x[:1400], 'u': pg.get('fullurl') or 'https://en.wikipedia.org/wiki/' + urllib.parse.quote(title.replace(' ', '_'))}); found += 1
            cache[key(nm, la, lo)] = rec; done += 1; time.sleep(0.4)
        except Exception as x: fails += 1; print('wiki:', nm[:40], str(x)[:60]); time.sleep(5)
    json.dump(cache, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('wiki: %d places checked tonight (%d with a story), %d still to do' % (done, found, max(0, len(todo) - done)))
    return done
if __name__ == '__main__': run(int(sys.argv[2]) if len(sys.argv) > 2 else 300)
