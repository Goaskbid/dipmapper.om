"""Makes the explorer spot guides DipMapper's own data: for every curated spot (water/xs/guide-*.json) it stores
- monthly long-term wind, gusts, air temperature and cloud from NASA POWER (public domain), and
- the nearest English Wikipedia article with a free photo (title, 3-sentence summary, thumbnail; text CC BY-SA, credited on the page)
in water/xs/guide-enrich.json, so the pages show them instantly without asking anyone live. Refreshed every 30 days; a failed
source keeps the previous values. Usage: python3 _tools/explorer_enrich.py"""
import json, os, re, html, time, urllib.parse, urllib.request
UA = 'DipMapper/1.0 (+https://dipmapper.com/about; info@dipmapper.com)'
OUT = 'water/xs/guide-enrich.json'
def get(u, t=60):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=t))
def power(la, lo):
    j = get('https://power.larc.nasa.gov/api/temporal/climatology/point?parameters=WS10M,T2M,CLOUD_AMT&community=RE&format=JSON&latitude=%.3f&longitude=%.3f' % (la, lo))
    p = j['properties']['parameter']; M = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
    f = lambda k, s=1: [round(p[k][m] * s, 1) if p.get(k) and p[k].get(m) is not None and p[k][m] > -900 else None for m in M]
    return {'wind_kn': f('WS10M', 1.943844), 'air_c': f('T2M'), 'cloud_pct': f('CLOUD_AMT')}
def credit(name):
    """Author and licence of a Commons file – a photo is only kept when both are known and the licence allows commercial reuse."""
    j = get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'titles': 'File:' + name, 'prop': 'imageinfo', 'iiprop': 'extmetadata', 'format': 'json'}))
    pg = next(iter((j.get('query') or {}).get('pages', {}).values()), {})
    md = ((pg.get('imageinfo') or [{}])[0].get('extmetadata') or {})
    v = lambda k: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', html.unescape((md.get(k) or {}).get('value', '')))).strip()
    lic, by, lu = v('LicenseShortName'), v('Artist')[:90], v('LicenseUrl')
    if not lic or re.search(r'\b(NC|ND)\b|non-?commercial|no ?deriv', lic, re.I): return None
    if not by and not re.search(r'public domain|PD|CC0', lic, re.I): return None
    return {'by': by or 'unknown author (public domain)', 'lic': lic, 'lu': lu, 'file': 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(name.replace(' ', '_'))}
def wiki(la, lo):
    q = urllib.parse.urlencode({'action': 'query', 'generator': 'geosearch', 'ggscoord': '%.4f|%.4f' % (la, lo), 'ggsradius': 10000, 'ggslimit': 8,
        'prop': 'pageimages|extracts', 'exintro': 1, 'explaintext': 1, 'exsentences': 3, 'exlimit': 8, 'piprop': 'thumbnail|name', 'pithumbsize': 640, 'pilicense': 'free', 'format': 'json'})
    j = get('https://en.wikipedia.org/w/api.php?' + q)
    ps = sorted((v for v in (j.get('query') or {}).get('pages', {}).values() if len(v.get('extract') or '') > 60), key=lambda v: v.get('index', 99))
    if not ps: return None
    w = {'t': ps[0]['title'], 'x': ps[0]['extract'][:600], 'v': 2}
    for p in ps:  # the nearest article whose photo has a known author and an open licence
        if p.get('thumbnail') and p.get('pageimage'):
            c = credit(p['pageimage'])
            if c: w.update({'t': p['title'], 'x': p['extract'][:600], 'img': p['thumbnail']['source']}); w.update(c); break
    return w
def main(budget_s=600):
    T0 = time.time()
    try: old = json.load(open(OUT, encoding='utf8'))
    except Exception: old = {'s': {}}
    S = old.get('s', {}); n = 0
    for kind in ['sail', 'kite', 'wind', 'surf']:
        try: rows = json.load(open('water/xs/guide-%s.json' % kind, encoding='utf8'))['p']
        except Exception: continue
        for i, r in enumerate(rows):
            key = '%s:%.3f,%.3f' % (kind, r[2], r[3]); cur = S.get(key, {})
            stale = 'wiki' in cur and cur['wiki'].get('v') != 2  # 24.9.29: photos without author/licence are fetched again first
            if (not stale and time.time() - cur.get('at', 0) < 30 * 86400) or time.time() - T0 > budget_s: continue
            try: cur['clim'] = power(r[2], r[3])
            except Exception as e: print('enrich: POWER failed for', r[0], str(e)[:60])
            try:
                w = wiki(r[2], r[3])
                if w: cur['wiki'] = w
            except Exception as e: print('enrich: Wikipedia failed for', r[0], str(e)[:60])
            cur['at'] = time.time(); S[key] = cur; n += 1; time.sleep(1)
    json.dump({'source': 'NASA POWER (public domain); Wikipedia text (CC BY-SA 4.0); photos from Wikimedia Commons, each with its author and licence', 'at': time.strftime('%Y-%m-%d'), 's': S}, open(OUT, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('explorer enrich: %d spots refreshed, %d stored' % (n, len(S)))
if __name__ == '__main__': main()
