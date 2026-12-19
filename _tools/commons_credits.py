"""Commons photo credits (24.9.30). Collects every Wikimedia Commons photo used on static pages, reads author and
licence from the Commons API (50 files per request, 1 request per second, time budget), stores them in
water/credits/<shard>.json (read by the photo-credit guard in dm-compliance.js) and then writes the credit into the
page itself: 'Photo: author · licence · Commons'. Photos whose licence is missing, NC or ND are taken off the page.
Shard = sum of the UTF-8 bytes of the file name (spaces, not underscores) modulo 16 – the browser uses the same rule."""
import json, os, re, glob, time, html, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = 'DipMapperCredits/1.0 (+https://dipmapper.com/sources#rights-register)'
RX = re.compile(r'<img[^>]+src="(https://(?:commons\.wikimedia\.org/wiki/Special:FilePath/[^"?#]+|upload\.wikimedia\.org/wikipedia/commons/(?:thumb/)?[0-9a-f]/[0-9a-f]{2}/[^"/?#]+)[^"]*)"[^>]*>')
def fname(u):
    m = re.search(r'Special:FilePath/([^?#]+)|commons/(?:thumb/)?[0-9a-f]/[0-9a-f]{2}/([^/?#]+)', u)
    return urllib.parse.unquote(m.group(1) or m.group(2)).replace('_', ' ') if m else None
def shard(n): return sum(n.encode('utf-8')) % 16
def clean(h):
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h or ''))).strip()
    t = re.sub(r'\s+([,.;:])', r'\1', t); t = re.sub(r'\b(from|in|at|by)\s*,\s*', r'\1 ', t); t = re.sub(r'(,\s*){2,}', ', ', t)  # 24.9.34: no "from , USA" after links are stripped
    return t.strip(' ,;:')
def fetch(names):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'imageinfo', 'iiprop': 'extmetadata', 'format': 'json', 'titles': '|'.join('File:' + n for n in names)})
    j = json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?' + q, headers={'User-Agent': UA}), timeout=40))
    norm = {x['to']: x['from'] for x in j.get('query', {}).get('normalized', [])}
    out = {}
    for p in j.get('query', {}).get('pages', {}).values():
        t = p.get('title', '').replace('File:', '', 1); src = norm.get(p.get('title'), p.get('title', '')).replace('File:', '', 1)
        md = ((p.get('imageinfo') or [{}])[0].get('extmetadata') or {})
        lic, by, lu = clean(md.get('LicenseShortName', {}).get('value')), clean(md.get('Artist', {}).get('value'))[:90], clean(md.get('LicenseUrl', {}).get('value'))
        ok = lic and not re.search(r'\b(NC|ND)\b|non-?commercial|no ?deriv', lic, re.I) and (by or re.search(r'public domain|PD|CC0', lic, re.I))
        rec = {'by': by or 'public domain', 'lic': lic, 'lu': lu} if ok else None
        out[t] = rec; out[src] = rec
    for n in names: out.setdefault(n, None)
    return out
def run(budget=300, bake=True):
    T0 = time.time(); d = os.path.join(ROOT, 'water', 'credits'); os.makedirs(d, exist_ok=True)
    store = {}
    for f in glob.glob(os.path.join(d, '*.json')): store.update(json.load(open(f)))
    pages = sorted(glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True))
    need = []
    for f in pages:
        for m in RX.finditer(open(f, errors='ignore').read()):
            n = fname(m.group(1))
            if n and n not in store and n not in need: need.append(n)
    done = 0
    for i in range(0, len(need), 50):
        if time.time() - T0 > budget: break
        try: store.update(fetch(need[i:i + 50])); done += len(need[i:i + 50])
        except Exception as e: print('commons', e); time.sleep(5)
        time.sleep(1)
    sh = {}
    for n, v in store.items(): sh.setdefault(shard(n), {})[n] = v
    for k, v in sh.items(): json.dump(v, open(os.path.join(d, '%x.json' % k), 'w'), ensure_ascii=False, separators=(',', ':'))
    changed = []
    if bake:
        for f in pages:
            s = open(f, errors='ignore').read(); orig = s
            def fig(m):
                blk = m.group(0); im = RX.search(blk)
                if not im: return blk
                n = fname(im.group(1)); c = store.get(n, 'missing')
                if c == 'missing' or re.search(r'CC[ -]?BY|CC0|Public domain|GFDL|licen', blk, re.I): return blk
                if c is None: return ''  # no usable licence: the photo goes
                cred = 'Photo: %s · %s · <a href="https://commons.wikimedia.org/wiki/File:%s" rel="noopener" target="_blank">Commons</a>' % (
                    html.escape(c['by']), ('<a href="%s" rel="noopener license" target="_blank">%s</a>' % (html.escape(c['lu']), html.escape(c['lic'])) if c['lu'] else html.escape(c['lic'])), urllib.parse.quote(n.replace(' ', '_')))
                if '<figcaption' in blk: return re.sub(r'<figcaption[^>]*>.*?</figcaption>', '<figcaption class="dmCred">' + cred + '</figcaption>', blk, count=1, flags=re.S)
                return blk.replace('</figure>', '<figcaption class="dmCred">' + cred + '</figcaption></figure>', 1)
            s = re.sub(r'<figure>(?:(?!</figure>).){0,900}?</figure>', fig, s, flags=re.S)
            if s != orig: open(f, 'w').write(s); changed.append(os.path.relpath(f, ROOT))
    left = sum(1 for n in need[done:])
    print('commons credits: %d known, %d fetched now, %d still to fetch, %d pages credited' % (len(store), done, left, len(changed)))
    return {'known': len(store), 'fetched': done, 'left': left, 'pages': changed}
if __name__ == '__main__': run()
