"""Makes the explorer spot guides DipMapper's own data: for every curated spot (water/xs/guide-*.json) it stores
- monthly long-term wind, gusts, air temperature and cloud from NASA POWER (public domain), and
- the nearest English Wikipedia article with a free photo (title, 3-sentence summary, thumbnail; text CC BY-SA, credited on the page)
in water/xs/guide-enrich.json, so the pages show them instantly without asking anyone live. Refreshed every 30 days; a failed
source keeps the previous values. Usage: python3 _tools/explorer_enrich.py"""
import json, os, time, urllib.parse, urllib.request
UA = 'DipMapper/1.0 (+https://dipmapper.com/about; info@dipmapper.com)'
OUT = 'water/xs/guide-enrich.json'
def get(u, t=60):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=t))
def power(la, lo):
    j = get('https://power.larc.nasa.gov/api/temporal/climatology/point?parameters=WS10M,T2M,CLOUD_AMT&community=RE&format=JSON&latitude=%.3f&longitude=%.3f' % (la, lo))
    p = j['properties']['parameter']; M = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
    f = lambda k, s=1: [round(p[k][m] * s, 1) if p.get(k) and p[k].get(m) is not None and p[k][m] > -900 else None for m in M]
    return {'wind_kn': f('WS10M', 1.943844), 'air_c': f('T2M'), 'cloud_pct': f('CLOUD_AMT')}
def wiki(la, lo):
    q = urllib.parse.urlencode({'action': 'query', 'generator': 'geosearch', 'ggscoord': '%.4f|%.4f' % (la, lo), 'ggsradius': 10000, 'ggslimit': 8,
        'prop': 'pageimages|extracts', 'exintro': 1, 'explaintext': 1, 'exsentences': 3, 'exlimit': 8, 'piprop': 'thumbnail', 'pithumbsize': 640, 'pilicense': 'free', 'format': 'json'})
    j = get('https://en.wikipedia.org/w/api.php?' + q)
    ps = sorted((v for v in (j.get('query') or {}).get('pages', {}).values() if v.get('thumbnail') and len(v.get('extract') or '') > 60), key=lambda v: v.get('index', 99))
    return {'t': ps[0]['title'], 'img': ps[0]['thumbnail']['source'], 'x': ps[0]['extract'][:600]} if ps else None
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
            if time.time() - cur.get('at', 0) < 30 * 86400 or time.time() - T0 > budget_s: continue
            try: cur['clim'] = power(r[2], r[3])
            except Exception as e: print('enrich: POWER failed for', r[0], str(e)[:60])
            try:
                w = wiki(r[2], r[3])
                if w: cur['wiki'] = w
            except Exception as e: print('enrich: Wikipedia failed for', r[0], str(e)[:60])
            cur['at'] = time.time(); S[key] = cur; n += 1; time.sleep(1)
    json.dump({'source': 'NASA POWER (public domain); Wikipedia (text CC BY-SA, free photos)', 'at': time.strftime('%Y-%m-%d'), 's': S}, open(OUT, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('explorer enrich: %d spots refreshed, %d stored' % (n, len(S)))
if __name__ == '__main__': main()
