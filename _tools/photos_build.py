"""v25.2.0 "amazing, audited pictures anywhere": a resumable nightly harvest of Wikimedia Commons photos for the curated
directory (324,000 cards, 1.3 % had a fixed photo). Works on 0.1° grid cells that hold cards (one geosearch per cell, up to
500 files), then audits each candidate before it may appear on a card:
  - within 350 m of the card, a real photo (jpg/png/webp, at least 800 px wide), no maps, logos, signs, plans, portraits;
  - the file title must name the place (a distinctive word of the card's name) or the card's kind (beach, lake, pool,
    pier, wreck, reef …) – a place name alone is not enough for an animal or activity (no petrol station for a whale tour);
  - licence must be CC0, public domain, CC BY or CC BY-SA (commercial use allowed), with author and licence stored for
    the small credit inside the picture.
Results: water/photos/cards.json {card id: [file, author, licence]} – used by curated_redo for the card picture.
Commons API etiquette: one request at a time, a User-Agent with contact, pause between calls, time budget per night."""
import json, os, re, sys, time, math, glob, html, urllib.request, urllib.parse
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
OUT = os.path.join(R, 'water', 'photos'); CARDS = os.path.join(OUT, 'cards.json'); STATE = os.path.join(OUT, 'state.json')
API = 'https://commons.wikimedia.org/w/api.php'
UA = 'DipMapper/25.2 (https://dipmapper.com; info@dipmapper.com) photo audit'
BAD = re.compile(r'(?i)\b(map|karte|carte|plan|logo|sign|schild|panneau|diagram|chart|coat of arms|wappen|flag|icon|seal|portrait|selfie|stamp|poster|ticket|screenshot|fuel|petrol|gas station|tankstelle|parking|parkplatz|toilet|wc|graffiti|grave|grab|bus|tram|train|car\b|auto)\b')
KIND = re.compile(r'(?i)(beach|plage|playa|praia|spiaggia|strand|lake|lago|lac|see|pool|piscine|bad|baths?|lido|river|fluss|reef|riff|wreck|wrack|pier|jetty|harbou?r|hafen|marina|bay|bucht|baie|coast|küste|cove|lagoon|lagune|island|insel|isla|waterfall|wasserfall|spring|quelle|therm|onsen|dive|diving|snorkel|kayak|canoe|sail|surf|kite|boat|boot|ferry|fähre|lighthouse|leuchtturm)')
OKLIC = re.compile(r'(?i)^(cc0|public domain|pd|cc by(-sa)? ?\d(\.\d)?( [a-z]+)?|cc-by(-sa)?-\d(\.\d)?)')
def get(params):
    q = urllib.parse.urlencode(dict(params, format='json', formatversion=2))
    with urllib.request.urlopen(urllib.request.Request(API + '?' + q, headers={'User-Agent': UA}), timeout=60) as r: return json.load(r)
def km(a, b, c, d): r = math.pi / 180; x = math.sin((c - a) * r / 2) ** 2 + math.cos(a * r) * math.cos(c * r) * math.sin((d - b) * r / 2) ** 2; return 12742 * math.asin(math.sqrt(max(0, x)))
def cards():
    out = {}
    for f in glob.glob(os.path.join(R, 'curated', '*', '*.html')) + glob.glob(os.path.join(R, 'curated', '*.html')):
        h = open(f, encoding='utf8', errors='ignore').read()
        for m in re.finditer(r'<article class="spot cuS[^"]*" id="o-([^"]+)" data-la="([-\d.]+)" data-lo="([-\d.]+)">(.{0,1500})', h, re.S):
            if 'class="cuF"' in m.group(4)[:300]: continue
            nm = re.search(r'<h2>(?:<span class="rkN"[^>]*>[^<]*</span>)?(.*?)</h2>', m.group(4), re.S)
            kd = re.search(r'<div class="kind">(.*?)</div>', m.group(4), re.S)
            out[m.group(1)] = (float(m.group(2)), float(m.group(3)), html.unescape(re.sub(r'<[^>]+>', '', nm.group(1) if nm else '')), html.unescape(re.sub(r'<[^>]+>', '', kd.group(1) if kd else '')))
    return out
STOP = set('the of de la le el del der die das and und et a an at in on am im zum zur beach lake pool bad see plage playa strand'.split())
def words(s): return [w for w in re.findall(r'[a-zà-ÿ]{4,}', s.lower()) if w not in STOP]
def audit(c, f):
    la, lo, nm, kd = c; t = f['title'].lower()
    if km(la, lo, f['lat'], f['lon']) > 0.35 or BAD.search(t) or not re.search(r'\.(jpe?g|png|webp)$', t): return False
    nameword = any(w in t for w in words(nm))
    kindword = bool(KIND.search(t))
    animal = re.search(r'(?i)whale|dolphin|shark|manta|turtle|seal|orca|penguin|wildlife', nm + ' ' + kd)
    if animal and not re.search(r'(?i)whale|wal|dolphin|delfin|shark|hai|manta|turtle|schildkr|seal|robbe|orca|penguin|pingu', t): return False
    return nameword or kindword
def run():
    os.makedirs(OUT, exist_ok=True)
    budget = int(os.environ.get('DM_BUDGET', 600)); t0 = time.time()
    done = json.load(open(CARDS)) if os.path.exists(CARDS) else {}
    st = json.load(open(STATE)) if os.path.exists(STATE) else {'cells_done': []}
    C = cards(); seen = set(st['cells_done'])
    cells = {}
    for k, c in C.items():
        if k in done: continue
        cells.setdefault('%.1f,%.1f' % (round(c[0], 1), round(c[1], 1)), []).append(k)
    todo = [x for x in sorted(cells, key=lambda x: -len(cells[x])) if x not in seen]
    got = 0
    for cell in todo:
        if time.time() - t0 > budget: break
        la, lo = map(float, cell.split(','))
        try:
            j = get({'action': 'query', 'generator': 'geosearch', 'ggscoord': '%f|%f' % (la, lo), 'ggsradius': 8000, 'ggslimit': 500, 'ggsnamespace': 6,
                     'prop': 'coordinates|imageinfo', 'iiprop': 'extmetadata|size', 'iiextmetadatafilter': 'LicenseShortName|Artist', 'colimit': 'max'})
        except Exception as e: print('photos: cell', cell, 'failed:', str(e)[:80]); time.sleep(10); continue
        files = []
        for p in (j.get('query') or {}).get('pages', []):
            co = (p.get('coordinates') or [{}])[0]; ii = (p.get('imageinfo') or [{}])[0]; md = ii.get('extmetadata') or {}
            lic = (md.get('LicenseShortName') or {}).get('value', ''); au = re.sub(r'<[^>]+>', '', (md.get('Artist') or {}).get('value', '')).strip()[:80]
            if 'lat' not in co or (ii.get('width') or 0) < 800 or not OKLIC.match(lic.strip()): continue
            files.append({'title': p['title'][5:], 'lat': co['lat'], 'lon': co['lon'], 'lic': lic, 'by': au or 'Wikimedia Commons'})
        used = set(v[0] for v in done.values())
        for k in cells[cell]:
            c = C[k]; best = None
            for f in files:
                if f['title'] in used or not audit(c, f): continue
                d = km(c[0], c[1], f['lat'], f['lon'])
                sc = d - (0.3 if any(w in f['title'].lower() for w in words(c[2])) else 0)
                if best is None or sc < best[0]: best = (sc, f)
            if best: done[k] = [best[1]['title'], best[1]['by'], best[1]['lic']]; used.add(best[1]['title']); got += 1
        seen.add(cell); time.sleep(1.5)
    st['cells_done'] = sorted(seen); json.dump(done, open(CARDS, 'w'), ensure_ascii=False, separators=(',', ':')); json.dump(st, open(STATE, 'w'))
    print('photos: %d new audited card photos (%d total), %d of %d cells left' % (got, len(done), len([x for x in todo if x not in seen]), len(cells)))
    return got
if __name__ == '__main__': run()
