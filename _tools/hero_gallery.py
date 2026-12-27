"""DipMapper 24.9.39 – a hero photo plus three more rotating photos on every place page that had none yet: spot guides,
atlas pages and the water-place directory. Puts one gallery box (dm-photos.js) right after the page map (map first, then
pictures), or after the page heading where a page has no map. The photos themselves are chosen in advance by photo_bake.py
(free licence only: CC0, public domain, CC BY, CC BY-SA – never NC/ND; named author; at least 800 px wide, landscape;
no maps, logos, portraits or people shots) and shown with author and licence. Pages already carrying a gallery are left alone.
Idempotent; run after curate_osm, atlas_context and spot_context.  Usage: python3 _tools/hero_gallery.py [repo dir]"""
import glob, html, json, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
E = lambda s: html.escape(str(s), quote=True)
KIND_Q = {'wreck': 'shipwreck diving', 'water-eat': 'waterfront restaurant terrace', 'wildlife': 'bird hide wetland', 'dive-centre': 'scuba diving', 'dive-site': 'scuba diving', 'boat-rental': 'rowing boats lake', 'sailing': 'sailing boats',
          'paddle-row': 'kayaking', 'surf': 'surfing', 'kite-wind': 'kitesurfing', 'wake': 'wakeboarding', 'shop': 'surfboards',
          'marina': 'marina', 'swim': 'beach', 'pool': 'lido', 'waterpark': 'water park', 'thermal': 'thermal bath',
          'ice': 'ice skating lake', 'ferry': 'ferry', 'slipway': 'slipway boats', 'fish-food': 'seafood restaurant harbour', 'water-bar': 'beach bar'}
def phv():
    for f in sorted(glob.glob(os.path.join(R, 'pick', '*.html')))[:5]:
        m = re.search(r'dm-photos\.js\?v=([a-z0-9]+)', open(f, encoding='utf8').read())
        if m: return m.group(1)
    return '1'
def close_of(h, i):
    """end index of the element that starts at i (balanced over section/div)"""
    tag = re.match(r'<(\w+)', h[i:]).group(1); d = 0
    for m in re.compile(r'<(/?)(%s)\b[^>]*>' % tag).finditer(h, i):
        d += -1 if m.group(1) else 1
        if d == 0: return m.end()
    return -1
def box(name=None, la=None, lo=None, q=None):
    if q: return '<div class="dmRot" hidden data-q="%s" data-hero="1"></div>' % E(q)
    return '<div class="dmRot" hidden data-name="%s" data-la="%.4f" data-lo="%.4f" data-hero="1"></div>' % (E(name), la, lo)
def place(h, rot):
    m = re.search(r'<section class="dmTabMap"', h)
    if m:
        e = close_of(h, m.start())
        if e > 0: return h[:e] + rot + h[e:]
    m = re.search(r'<main\b[^>]*>', h)
    return h[:m.end()] + rot + h[m.end():] if m else None
def first_point(h):
    m = re.search(r'/spots\?lat=(-?[\d.]+)&amp;lon=(-?[\d.]+)&amp;name=([^"&]+)', h)
    if m: return html.unescape(re.sub(r'%20', ' ', m.group(3))), float(m.group(1)), float(m.group(2))
    m = re.search(r'data-la="(-?[\d.]+)" data-lo="(-?[\d.]+)"', h)
    t = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    if m and t: return re.sub(r'<[^>]+>', '', t.group(1)).strip(), float(m.group(1)), float(m.group(2))
    return None
def spot_point(f, h):
    try:
        g = json.load(open(os.path.join(R, 'water/kg/index.json'), encoding='utf8'))
    except Exception: g = None
    m = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    nm = re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else ''
    ll = re.search(r'lat=(-?[\d.]+)&amp;lon=(-?[\d.]+)', h) or re.search(r'"latitude":\s*(-?[\d.]+),\s*"longitude":\s*(-?[\d.]+)', h)
    if ll: return re.sub(r'^(Kitesurfing|Windsurfing|Surfing|Sailing|Diving|Snorkelling)( at| in)?\s+', '', nm, flags=re.I) or nm, float(ll.group(1)), float(ll.group(2))
    return None
def run():
    v = phv(); n = add = 0; miss = []
    for f in sorted(glob.glob(os.path.join(R, 'spot', '*.html')) + glob.glob(os.path.join(R, 'atlas', '*.html')) + glob.glob(os.path.join(R, 'curated', '*.html')) + glob.glob(os.path.join(R, 'curated', '*', '*.html'))):
        h0 = h = open(f, encoding='utf8').read(); rel = os.path.relpath(f, R).replace(os.sep, '/'); n += 1
        if 'class="dmRot' in h: continue
        if rel.startswith('curated/'):
            b = rel[len('curated/'):-5].replace('/', '-')  # curated/<kind>/<country> reads as <kind>-<country>
            if b == 'index': rot = box(q='lake swimming')
            else:
                k = next((k for k in sorted(KIND_Q, key=len, reverse=True) if b.startswith(k + '-')), None)
                cn = (b[len(k) + 1:] if k else b).replace('-', ' ')
                rot = box(q='%s %s' % (KIND_Q[k], cn) if k else '%s coast' % cn)
        else:
            p = spot_point(f, h) if rel.startswith('spot/') else first_point(h)
            if p: rot = box(*p)
            else:
                t = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
                if not t: miss.append(rel); continue
                rot = box(q=re.sub(r'(?i)\s+(of|around) the world$', '', html.unescape(re.sub(r'<[^>]+>', '', t.group(1))).strip()))
        h = place(h, rot)
        if not h: miss.append(rel); continue
        if 'dm-photos.js' not in h: h = h.replace('</body>', '<script src="/dm-photos.js?v=%s" defer></script></body>' % v, 1)
        if h != h0: open(f, 'w', encoding='utf8').write(h); add += 1
    print('hero galleries: %d pages checked, %d galleries added, %d without a place to anchor %s' % (n, add, len(miss), miss[:5]))
    return add
if __name__ == '__main__': run()
