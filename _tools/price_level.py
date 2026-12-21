"""DipMapper 24.9.43 – general price level per country (World Bank indicator PA.NUS.PPPC.RF, price level ratio of the PPP
conversion factor to the market exchange rate; CC BY 4.0). Refreshed monthly; writes water/kg/price-level.json
{"CC": [percent of the US level, year, country name]}. Usage: python3 _tools/price_level.py [repo]"""
import json, os, sys, time, urllib.request
R = sys.argv[1] if len(sys.argv) > 1 else '.'
URL = 'https://api.worldbank.org/v2/country/all/indicator/PA.NUS.PPPC.RF?format=json&per_page=20000&mrnv=1'
def run(force=False):
    p = os.path.join(R, 'water', 'kg', 'price-level.json')
    if not force and os.path.exists(p) and time.time() - os.path.getmtime(p) < 25 * 86400: print('price level: fresh'); return 0
    j = json.load(urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'DipMapper/1.0 (+https://dipmapper.com; info@dipmapper.com)'}), timeout=60))
    out = {}
    for r in (j[1] if isinstance(j, list) and len(j) > 1 else []):
        cc = (r.get('country') or {}).get('id'); v = r.get('value')
        if cc and len(cc) == 2 and cc.isalpha() and v: out[cc.upper()] = [int(round(v * 100)), int(r.get('date') or 0), (r.get('country') or {}).get('value', '')]
    if len(out) > 100: json.dump(out, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('price level: %d countries' % len(out)); return len(out)
if __name__ == '__main__': run(True)
