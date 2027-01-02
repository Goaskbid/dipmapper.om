"""25.1.2: "add many more webcams" – public webcams from OpenStreetMap (ODbL), harvested once a week for the whole world,
kept in small 10° tiles (water/webcams/t_<lat>_<lon>.json) so every conditions panel shows nearby cams instantly, and listed
as plain links on the town guides (crawlable, no embedding: each cam opens on its operator's site).
Overpass is asked in 30°x30° blocks, one request at a time with a pause (usage policy: no parallel heavy queries)."""
import json, os, re, sys, time, math, glob, html, urllib.request, urllib.parse
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT = os.path.join(R, 'water', 'webcams'); STATE = os.path.join(OUT, 'state.json')
EP = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']
UA = 'DipMapper/25.1 (+https://dipmapper.com; info@dipmapper.com)'
Q = ('[out:json][timeout:170];(nwr["contact:webcam"~"^https?://"]({b});nwr["webcam"~"^https?://"]({b});'
     'nwr["surveillance:type"="webcam"]["website"~"^https?://"]({b});nwr["surveillance:type"="webcam"]["url"~"^https?://"]({b}););out center tags;')
def ask(b):
    d = urllib.parse.urlencode({'data': Q.format(b=b)}).encode()
    for u in EP:
        try:
            with urllib.request.urlopen(urllib.request.Request(u, d, {'User-Agent': UA}), timeout=190) as r: return json.load(r)
        except Exception as e: last = e; time.sleep(20)
    raise last
def host(u):
    try: return urllib.parse.urlparse(u).netloc.replace('www.', '')[:60]
    except Exception: return ''
def harvest(st, budget=int(os.environ.get("DM_BUDGET", 600))):
    """Works through the 30° blocks within a time budget per daily run and resumes the next day (daily job limit)."""
    part = os.path.join(OUT, 'partial.json'); os.makedirs(OUT, exist_ok=True)
    if not st.get('todo'):
        st['todo'] = ['%d,%d' % (la, lo) for la in range(-60, 90, 30) for lo in range(-180, 180, 30)]
        json.dump({}, open(part, 'w'))
    cams = json.load(open(part)) if os.path.exists(part) else {}; t0 = time.time()
    while st['todo'] and time.time() - t0 < budget:
        la, lo = map(int, st['todo'][0].split(','))
        b = '%d,%d,%d,%d' % (la, lo, min(la + 30, 85), lo + 30)
        try: j = ask(b)
        except Exception as e: print('webcams: block', b, 'failed, retried next run:', str(e)[:80]); break
        for e in j.get('elements', []):
            t = e.get('tags', {}); c = e.get('center') or e
            u = t.get('contact:webcam') or t.get('webcam') or t.get('url') or t.get('website') or ''
            u = u.split(';')[0].strip()
            if not re.match(r'^https?://', u) or 'lat' not in c: continue
            n = t.get('name:en') or t.get('name') or t.get('description') or t.get('operator') or ('Webcam ' + host(u))
            cams['%s|%.4f|%.4f' % (u, c['lat'], c['lon'])] = [n[:90], round(c['lat'], 5), round(c['lon'], 5), u[:400], host(u)]
        st['todo'].pop(0); json.dump(cams, open(part, 'w'), separators=(',', ':')); time.sleep(8)
    json.dump(st, open(STATE, 'w'))
    if st['todo']: print('webcams: %d blocks left for the next run' % len(st['todo'])); return None
    os.remove(part); return list(cams.values())
def write_tiles(cams):
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(os.path.join(OUT, 't_*.json')): os.remove(f)
    T = {}
    for c in cams: T.setdefault('t_%d_%d' % (math.floor(c[1] / 10) * 10, math.floor(c[2] / 10) * 10), []).append(c)
    for k, v in T.items(): json.dump({'src': 'OpenStreetMap contributors (ODbL)', 'c': v}, open(os.path.join(OUT, k + '.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    return T
def km(a, b, c, d): r = math.pi / 180; x = math.sin((c - a) * r / 2) ** 2 + math.cos(a * r) * math.cos(c * r) * math.sin((d - b) * r / 2) ** 2; return 12742 * math.asin(math.sqrt(x))
def pages(T):
    """Static list on the town guides: up to 6 cams within 30 km, as plain outbound links."""
    idx = json.load(open(os.path.join(R, 'plan-index.json')))['towns']; n = 0
    for t in idx:
        f = os.path.join(R, t['id'] + '.html')
        if not os.path.exists(f): continue
        near = []
        for dy in (-10, 0, 10):
            for dx in (-10, 0, 10):
                for c in T.get('t_%d_%d' % (math.floor(t['la'] / 10) * 10 + dy, math.floor(t['lo'] / 10) * 10 + dx), []):
                    d = km(t['la'], t['lo'], c[1], c[2])
                    if d <= 30: near.append((d, c))
        near.sort(key=lambda x: x[0]); seen = set(); li = []
        for d, c in near:
            if c[3] in seen: continue
            seen.add(c[3]); E = lambda s: html.escape(str(s), quote=True)
            li.append('<li><a href="%s" target="_blank" rel="noopener nofollow"><span class="dmCamI"><svg aria-hidden="true"><use href="/icons.svg#i-camera"/></svg></span><span><b>%s</b><small>%s · %s</small></span><em>Watch live</em></a></li>' % (E(c[3]), E(c[0]), 'right here' if d < 1 else '%.1f km' % d if d < 10 else '%d km' % round(d), E(c[4])))
            if len(li) == 6: break
        h = open(f, encoding='utf8').read(); o = h
        h = re.sub(r'<!--dmCams-->.*?<!--/dmCams-->', '', h, flags=re.S)
        if li:
            blk = ('<!--dmCams--><section class="tbox dmCamsS" id="webcams" data-dm-section="Conditions"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-camera"/></svg> Live webcams near %s</h2>'
                   '<ul class="dmCams">%s</ul><p class="note">Public webcams mapped in OpenStreetMap (© OpenStreetMap contributors, ODbL), checked weekly. Each cam belongs to its operator and opens on their site; a cam can be offline.</p></section><!--/dmCams-->') % (html.escape(t['n']), ''.join(li))
            m = re.search(r'<section class="tbox w dmDip"', h) or re.search(r'<section[^>]*id="safety"', h)
            if m: h = h[:m.start()] + blk + h[m.start():]
            else: h = h.replace('</main>', blk + '</main>', 1)
        if h != o: open(f, 'w', encoding='utf8').write(h); n += 1
    return n
def run(force=False):
    st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    if force or st.get('todo') or time.time() - st.get('t', 0) > 6.5 * 86400:
        cams = harvest(st)
        if cams is not None and len(cams) < 500 and st.get('n', 0) > 1000: print('webcams: harvest too small (%d) – keeping the last set' % len(cams)); cams = None
        if cams is not None:
            write_tiles(cams); st = {'t': time.time(), 'n': len(cams), 'built': time.strftime('%Y-%m-%d'), 'todo': []}; json.dump(st, open(STATE, 'w'))
    T = {}
    for f in glob.glob(os.path.join(OUT, 't_*.json')): T[os.path.basename(f)[:-5]] = json.load(open(f))['c']
    n = pages(T); print('webcams: %d cams in %d tiles, town guides updated: %d' % (sum(len(v) for v in T.values()), len(T), n)); return n
if __name__ == '__main__': run('--force' in sys.argv)
