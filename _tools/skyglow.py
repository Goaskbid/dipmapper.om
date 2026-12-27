"""24.9.78 – how much city light washes out the night sky at a place (a proxy for the Bortle scale).
Walker's law: the sky glow from a town grows with its population and falls with distance to the power 2.5
(Walker 1977, used by the IDA). Summed over every town of 15,000 people or more within 150 km (GeoNames, CC BY 4.0,
via the geonamescache package). glow() < 1: the Milky Way core shows on a clear moonless night; 1–4: only
faintly, away from lights; above: washed out."""
import math, os, sys, subprocess, importlib
_DIR = os.path.join(os.environ.get('RUNNER_TEMP') or '/tmp', 'dm-pylib')
_G = None
def _load():
    global _G
    if _G is not None: return _G
    try: import geonamescache
    except ImportError:
        if _DIR not in sys.path: sys.path.insert(0, _DIR)
        try: import geonamescache
        except ImportError:
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--target', _DIR, 'geonamescache'], timeout=240)
            importlib.invalidate_caches(); import geonamescache
    _G = {}
    for c in geonamescache.GeonamesCache().get_cities().values():
        _G.setdefault((int(c['latitude'] // 1), int(c['longitude'] // 1)), []).append((c['latitude'], c['longitude'], c['population'], c['name']))
    return _G
def glow(la, lo):
    G = _load(); s = 0.0; top = None
    for a in range(int(la // 1) - 2, int(la // 1) + 3):
        for b in range(int(lo // 1) - 2, int(lo // 1) + 3):
            for (x, y, p, n) in G.get((a, b), ()):
                d = 6371 * 2 * math.asin(math.sqrt(math.sin(math.radians(x - la) / 2) ** 2 + math.cos(math.radians(la)) * math.cos(math.radians(x)) * math.sin(math.radians(y - lo) / 2) ** 2))
                if d > 150: continue
                v = 0.01 * p * max(d, 3) ** -2.5; s += v
                if top is None or v > top[0]: top = (v, n, d)
    return s, (top[1] if top else None)
def level(la, lo):
    """'dark', 'some' or 'bright' – and the town that lights the sky most."""
    try: g, t = glow(la, lo)
    except Exception: return 'dark', None
    return ('dark' if g < 1.0 else 'some' if g < 4.0 else 'bright'), t
if __name__ == '__main__':
    for n, la, lo in [('Pfaeffikon SZ', 47.2, 8.79), ('Vals', 46.62, 9.18), ('Zurich', 47.37, 8.54), ('Palma', 39.57, 2.65), ('Phnom Penh', 11.57, 104.93), ('Sardinia interior', 40.1, 9.3), ('Zermatt', 46.02, 7.75), ('Lake Constance Bregenz', 47.5, 9.74), ('Ufenau', 47.218, 8.778)]:
        print(n, round(glow(la, lo)[0], 3), level(la, lo))
