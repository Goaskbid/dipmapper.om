"""DipMapper photos in advance: finds the Wikimedia Commons photo for every hero and card picture on the site once, with the same
rules the page uses (free licence, big enough, landscape), and stores it in water/photos/<lat>_<lon>.json. The page then shows
the picture at once instead of searching Commons on every visit. Run a share at a time by the daily refresh (time budget per
night): hero pictures first, then card pictures never checked, then the oldest; every picture is checked again once a year,
a search without a result after two months. Polite: one request at a time, identifying User-Agent, maxlag, pauses.
Usage: python3 _tools/photo_bake.py [repo dir] [minutes]"""
import json, os, re, sys, time, math, glob, html, urllib.request, urllib.parse
R = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = os.path.join(R, 'water/photos')
UA = 'DipMapperPhotos/1.0 (https://dipmapper.com; info@dipmapper.com) python-urllib'
API = 'https://commons.wikimedia.org/w/api.php'
FEAT, QI = 'incategory:Featured_pictures_on_Wikimedia_Commons', 'incategory:Quality_images'
LIC = re.compile(r'^(CC0( 1\.0)?|CC BY(-SA)? (1\.0|2\.0|2\.5|3\.0|4\.0)|Public domain( mark)?|PDM( 1\.0)?)$', re.I)  # 24.9.39: no NC/ND, no unclear licences
BAD = re.compile(r'\b(ISS\d*|landsat|modis|sentinel|satellite|astronaut|locator|supermarket|grocery|store|shop|shopping|mall|interior|bus|truck|parking|tourists|girls?|boys?|page|book|pilot|norie|table|index|text|scan|plate|engraving|drawing|lithograph|illustration|manuscript|newspaper|pdf|djvu|1[0-8]\d\d|map|karte|carte|mapa|logo|icon|flag|coat of arms|wappen|diagram|chart|stamp|coin|banknote|screenshot|poster|portrait|selfie|wedding|nude|naked|bikini|people|crowd|protest|accident|grave|tomb|document|scan|drawing)\b', re.I)
def key(n, la, lo):
    n = str(n or '').strip().lower()
    return '%s|%s|%s' % (n, '-' if la is None else '%.2f' % la, '-' if lo is None else '%.2f' % lo)
def shard(k):  # same as the page: 31-hash over UTF-16 units, 128 small files instead of one big one
    h = 0; b = k.encode('utf-16-le')
    for i in range(0, len(b), 2): h = (h * 31 + (b[i] | b[i + 1] << 8)) & 0xffffffff
    return 'nogeo-%d' % (h % 128)
def bucket(la, lo, k=''): return shard(k) if la is None or lo is None else '%d_%d' % (math.floor(la / 10) * 10, math.floor(lo / 10) * 10)
def targets():
    hero, card, seen = [], [], set()
    for f in sorted(glob.glob(os.path.join(R, '**/*.html'), recursive=True), key=lambda f: os.path.relpath(f, R).count(os.sep)):   # top-level pages first
        rel = os.path.relpath(f, R)
        if rel.split(os.sep)[0] in ('_tools', 'vendor', 'sx', 'water', '.git'): continue
        s = open(f, encoding='utf8').read()
        for m in re.finditer(r'data-heroph="([^"]*)"', s):
            for q in html.unescape(m.group(1)).split('|'):
                if q and ('h', q) not in seen: seen.add(('h', q)); hero.append((q, None, None, 1920))
        for m in re.finditer(r'<div class="dmRot"[^>]*\bdata-name="([^"]+)"[^>]*data-la="(-?[\d.]+)" data-lo="(-?[\d.]+)"', s):
            q = html.unescape(m.group(1)); la, lo = float(m.group(2)), float(m.group(3)); k = key(q, la, lo)
            if k not in seen: seen.add(k); hero.append((q, la, lo, 1280))
        for m in re.finditer(r'\bdata-pn="([^"]+)" data-la="(-?[\d.]+)" data-lo="(-?[\d.]+)"', s):   # 24.9.43: card photos (highlights, night sky, venue towns)
            q = html.unescape(m.group(1)); la, lo = float(m.group(2)), float(m.group(3)); k = key(q, la, lo)
            if k not in seen: seen.add(k); card.append((q, la, lo, 800))
        for m in re.finditer(r'<[^>]*\bdata-q="([^"]+)"[^>]*>', s):
            q = html.unescape(m.group(1)); ll = re.search(r'data-ll="(-?[\d.]+)\|(-?[\d.]+)"', m.group(0))
            la, lo = (float(ll.group(1)), float(ll.group(2))) if ll else (None, None)
            k = key(q, la, lo)
            if k not in seen: seen.add(k); card.append((q, la, lo, 800))
    for f in glob.glob(os.path.join(R, 'near/*.json')):   # every curated place on the maps gets its photo found in advance too
        try: d = json.load(open(f, encoding='utf8'))
        except Exception: continue
        for x in (d.get('p', []) if isinstance(d, dict) else d):
            try: q, la, lo = html.unescape(str(x[0])), float(x[1]), float(x[2])
            except Exception: continue
            k = key(q, la, lo)
            if k not in seen: seen.add(k); card.append((q, la, lo, 800))
    try:   # 24.9.39: every experience in the catalogue gets photos for its card
        for x in json.load(open(os.path.join(R, 'picks.json'), encoding='utf8')):
            if x.get('la') is None: continue
            k = key(x['n'], float(x['la']), float(x['lo']))
            if k not in seen: seen.add(k); card.append((x['n'], float(x['la']), float(x['lo']), 800))
    except Exception: pass
    try:   # 24.9.39: highlights on the home map (home-index.json) get photos for their cards too
        for x in json.load(open(os.path.join(R, 'home-index.json'), encoding='utf8')).get('p', []):
            if x.get('la') is None: continue
            k = key(x['n'], float(x['la']), float(x['lo']))
            if k not in seen: seen.add(k); card.insert(0, (x['n'], float(x['la']), float(x['lo']), 800))
    except Exception: pass
    tour = re.findall(r"q: '([^']+)'", open(os.path.join(R, 'dm-tour.js'), encoding='utf8').read())   # the film's photos come first
    for q in tour + ['coral reef snorkeling', 'humpback whale breaching', 'mountain lake']:
        if ('h', q) not in seen: seen.add(('h', q)); hero.insert(0, (q, None, None, 1920))
    return hero, card
def get(params):
    params.update({'action': 'query', 'format': 'json', 'prop': 'imageinfo', 'iiprop': 'url|size|extmetadata', 'iiurlwidth': '1280', 'maxlag': '5'})
    r = urllib.request.Request(API + '?' + urllib.parse.urlencode(params), headers={'User-Agent': UA})
    j = json.load(urllib.request.urlopen(r, timeout=40))
    if 'error' in j: raise RuntimeError(j['error'].get('code', 'error'))
    ps = list((j.get('query') or {}).get('pages', {}).values()); ps.sort(key=lambda p: p.get('index', 0)); return ps
GEN = set('the and with from near over under park parks water waters beach beaches lake lakes river rivers sea bay island islands indoor outdoor national nature natural reserve spring springs thermal bath baths baden pool pools falls fall waterfall cave caves coast harbour harbor port marina boat boats trip tour tours cruise cruises ferry ferries centre center aquarium museum world sealife life resort hotel club grand great little small blue green white black north south east west upper lower saint santa playa plage praia strand spiaggia lago laguna lagoon see lac swim swimming diving snorkelling snorkeling kayak kayaking rafting whale watching dolphin bar restaurant lido place area town city old new spot site view point aerial summer winter turquoise photo'.split())
def fold(s):
    import unicodedata
    return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', s or '').encode('ascii', 'ignore').decode().lower())
def toks(q): return [w for w in fold(q.split('|')[0]).split() if len(w) >= 4 and w not in GEN]
def rel(q, title):
    """24.9.43: the file name must carry a distinctive word of the place or topic – no generic 'water park' or 'beach' matches."""
    t = toks(q); ti = fold(title)
    if not t:   # only generic words ("blue lagoon", "lake beach"): every word must be in the file name
        a = [w for w in fold(q.split('|')[0]).split() if len(w) >= 4]
        return bool(a) and all(w in ti or (len(w) > 5 and w[:5] in ti) for w in a)
    return any(w in ti or (len(w) > 6 and w[:6] in ti) for w in t)
def plain(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s or ''))).strip()
def find(q, la, lo, wd):
    minw, ratio = (800, 1.1) if wd <= 800 else (1600, 1.2)
    tries = [q, q + ' ' + QI] if wd <= 800 else [q + ' ' + FEAT, q + ' ' + QI, q]
    if la is not None: tries.append('@%s|%s' % (la, lo))
    out = []
    for t in tries:
        if t.startswith('@'): ps = get({'generator': 'geosearch', 'ggsnamespace': '6', 'ggslimit': '30', 'ggsradius': '3000', 'ggscoord': t[1:]})
        else: ps = get({'generator': 'search', 'gsrnamespace': '6', 'gsrlimit': '12', 'gsrsearch': t + ' filetype:bitmap'})
        time.sleep(0.5)
        for p in ps:
            ii = (p.get('imageinfo') or [{}])[0]; md = ii.get('extmetadata') or {}
            lic = plain((md.get('LicenseShortName') or {}).get('value'))
            w, h = ii.get('width') or 0, ii.get('height') or 1
            if w < minw or w < h * ratio or not LIC.search(lic) or BAD.search(p.get('title', '')) or not rel(q, p.get('title', '')): continue
            src = ii.get('thumburl') or ii.get('url')
            if not src or 'upload.wikimedia.org' not in src: continue
            au = plain((md.get('Artist') or {}).get('value'))[:60]
            if not au and not re.match(r'(?i)public domain|pdm|cc0', lic): continue  # credit needs an author
            if any(x['p'] == ii.get('descriptionurl') for x in out): continue
            out.append({'s': src, 'p': ii.get('descriptionurl'), 'a': au or 'Public domain', 'l': lic, 't': p.get('title', '')})
            if len(out) >= 4: return out
    return out
def main(minutes=20):
    os.makedirs(OUT, exist_ok=True); t0 = time.time(); files = {}
    def load(b):
        if b not in files:
            p = os.path.join(OUT, b + '.json')
            try: files[b] = json.load(open(p, encoding='utf8'))
            except Exception: files[b] = {}
        return files[b]
    hero, card = targets(); today = time.strftime('%Y-%m-%d')
    def due(t):
        e = load(bucket(t[1], t[2], key(t[0], t[1], t[2]))).get(key(t[0], t[1], t[2]))
        if not e or e.get('v') not in (3, 4): return (0 if not e else 1, e.get('at', '') if e else '')  # v3: up to four photos – older entries are refreshed
        age = (time.time() - time.mktime(time.strptime(e['at'], '%Y-%m-%d'))) / 864e2
        if (e.get('r') and age > 365) or (not e.get('r') and age > 7) or len(e.get('r') or []) < 3 and age > 14: return (1, e['at'])
        return None
    todo = [t for t in hero + card if due(t) is not None]
    todo.sort(key=lambda t: (t[3] != 1920, due(t)))
    done = found = fails = 0
    for q, la, lo, wd in todo:
        if time.time() - t0 > minutes * 60: break
        try: r = find(q, la, lo, wd)
        except Exception as e:
            fails += 1; print('photos:', q, str(e)[:60]); time.sleep(10)
            if fails > 20: print('photos: Commons keeps failing, stopping for tonight'); break
            continue
        load(bucket(la, lo, key(q, la, lo)))[key(q, la, lo)] = {'at': today, 'v': 3, 'r': r}; done += 1; found += bool(r)
    for b, d in files.items():
        json.dump(d, open(os.path.join(OUT, b + '.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    ixp = os.path.join(R, 'water/index.json')
    try:
        ix = json.load(open(ixp, encoding='utf8')); ix['photos'] = sorted(f[:-5] for f in os.listdir(OUT) if f.endswith('.json'))
        json.dump(ix, open(ixp, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    except Exception as e: print('photos: index not updated', e)
    print('photos: %d checked tonight (%d with a photo), %d of %d pictures still to check' % (done, found, len(todo) - done, len(hero) + len(card)))
if __name__ == '__main__': main(float(sys.argv[2]) if len(sys.argv) > 2 else 20)
