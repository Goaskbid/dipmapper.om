"""24.9.78 – the directory moved to one folder per kind (curated/<kind>/<country>), because GitHub lists at most 1,000
entries in a folder. This rewrites every link to the old flat address (/curated/<kind>-<country>) across the site and the
data files, so no internal link ever lands on a 404. Idempotent: once the links are moved there is nothing left to do.
Usage: python3 _tools/curated_move.py [repo]   (the nightly refresh runs it right after curate_osm)"""
import os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
sys.path.insert(0, os.path.join(R, '_tools'))
def run():
    import curate_osm
    K = sorted(curate_osm.CAT, key=len, reverse=True)
    rx = re.compile(r'(/curated/)(%s)-(?=[a-z0-9])' % '|'.join(re.escape(k) for k in K))
    ch = []
    for d, ds, fs in os.walk(R):
        rel = os.path.relpath(d, R)
        if rel.startswith(('.git', '_tools', 'vendor', 'node_modules')) or rel.startswith(os.path.join('curated', 'm')): ds[:] = []; continue
        ds[:] = [x for x in ds if x not in ('.git', 'vendor', 'node_modules')]
        for f in fs:
            if not f.endswith(('.html', '.json', '.js', '.xml', '.txt')) or f == 'register.json': continue
            p = os.path.join(d, f)
            try: s = open(p, encoding='utf8').read()
            except Exception: continue
            if '/curated/' not in s: continue
            t = rx.sub(lambda m: m.group(1) + m.group(2) + '/', s)
            if t != s: open(p, 'w', encoding='utf8').write(t); ch.append(os.path.relpath(p, R))
    print('curated move: links rewritten in %d files' % len(ch))
    return ch
if __name__ == '__main__': run()
