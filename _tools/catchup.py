"""DipMapper 24.9.63 – one-off catch-up of the worldwide map in parallel GitHub Actions jobs.

The nightly refresh reads a few OpenStreetMap extracts per night (Geofabrik regions, continents in turn), so large
parts of the world – the United States, China, India, Japan, Australia, most of South-East Asia and Russia's map layer – were
still waiting. This script lets one workflow run read all of them at once, split over parallel jobs:

  python3 _tools/catchup.py plan N        prints chunks=[...] for the workflow matrix (regions not yet read, biggest gaps first)
  python3 _tools/catchup.py work K        reads the regions of chunk K (osmium), writes out/<region>.json.gz with the
                                          water places (preload) and the world-layer places (world.py) – nothing is merged yet
  python3 _tools/catchup.py merge DIR     merges every part into water/pre and water/world one region at a time, exactly as
                                          the nightly refresh does, and records each region as read in water/pre/state.json

The same audits, caps and GitHub size guards as the nightly run apply (preload TILE_CAP and 180 MB guard, world 60 MB budget)."""
import glob, gzip, json, os, shutil, sys, tempfile, time, urllib.request
import socket
# 24.9.64: GitHub runners resolve Geofabrik to IPv6 first and have no IPv6 route ("Network is unreachable") – use IPv4
_gai = socket.getaddrinfo
socket.getaddrinfo = lambda host, port, family=0, *a, **k: _gai(host, port, socket.AF_INET if family in (0, socket.AF_UNSPEC) else family, *a, **k)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import preload, world

STATE = preload.STATE
def state():
    return json.load(open(STATE)) if os.path.exists(STATE) else {'done': {}}

def plan(n):
    st = state(); L = None
    for t in range(5):   # the region index, with retries
        try: L = preload.leaves(); break
        except Exception as e: sys.stderr.write('catch-up: region index not reachable (%s), retry %d\n' % (str(e)[:80], t + 1)); time.sleep(20 * (t + 1))
    if L is None: raise SystemExit('catch-up: Geofabrik region index unreachable')
    # 24.9.70: regions whose tiles were cut by the old 2500 cap are read again, so nothing is missing in dense areas
    capped = set()
    for f in glob.glob(os.path.join(os.path.dirname(STATE), '*', '*.json')):
        try:
            if len(json.load(open(f, encoding='utf8')).get('e', [])) >= 7990: capped.add(os.path.basename(f)[:-5])   # 25.0: tiles cut at the old 8,000 cap are read once more under the fair 12,000 cap
        except Exception: pass
    srcs = preload.load_index().get('src', {})
    reread = {i for i, ks in srcs.items() if capped & set(ks)}
    due = [(r, i, u) for r, i, u in L if not st['done'].get(i) or not st.get('world', {}).get(i) or i in reread]
    # never-read regions first, then regions without the world layer; spread continents across chunks
    due.sort(key=lambda x: (x[1] not in reread, bool(st['done'].get(x[1])), x[0], x[1]))   # 24.9.70: the cut-off regions first (badis missing there)
    n = 1   # 24.9.66: one polite job – Geofabrik refuses parallel downloads (12 jobs were all refused on 26 Dec)
    chunks = [[] for _ in range(n)]
    for k, d in enumerate(due): chunks[k % n].append([d[1], d[2]])
    os.makedirs('out', exist_ok=True)
    json.dump(chunks, open('out/plan.json', 'w'))
    keep = [k for k, c in enumerate(chunks) if c]
    sys.stderr.write('catch-up: %d regions due over %d jobs\n' % (len(due), len(keep)))
    print('chunks=' + json.dumps(keep))
    print('plan=' + json.dumps(chunks, separators=(',', ':')))

REF = [0]
def work(k, minutes=320):
    chunks = json.loads(os.environ['DM_PLAN'])
    T0 = time.time(); os.makedirs('out', exist_ok=True)
    for i, u in chunks[int(k)]:
        if time.time() - T0 > minutes * 60: print('catch-up: time budget used, %s left for the nightly run' % i); break
        tmp = tempfile.mkdtemp(prefix='dmcu')
        try:
            size = None
            for t in range(3):   # refused: back off, the server limits how often one address may download
                try: size = int(urllib.request.urlopen(urllib.request.Request(u, method='HEAD', headers={'User-Agent': preload.UA}), timeout=30).headers.get('Content-Length') or 0); break
                except Exception as e:
                    if 'refused' not in str(e) and '429' not in str(e) and '503' not in str(e): raise
                    print('catch-up: %s refused, waiting %d s' % (i, 120 * (t + 1))); time.sleep(120 * (t + 1))
            if size is None:
                REF[0] += 1
                if REF[0] >= 3: print('catch-up: the server keeps refusing – stopping, the rest waits for the next run'); break
                continue
            REF[0] = 0
            if size > preload.MAX_BYTES: print('catch-up: skip', i, size // 10**6, 'MB'); continue
            pbf = os.path.join(tmp, 'x.osm.pbf')
            with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': preload.UA}), timeout=900) as r, open(pbf, 'wb') as w:
                shutil.copyfileobj(r, w, 1 << 22)
            T = preload.process_pbf(pbf, i)
            W = world.extract(pbf, T)
            with gzip.open(os.path.join('out', i.replace('/', '__') + '.json.gz'), 'wt', encoding='utf8') as f:
                json.dump({'src': i, 'T': T, 'W': W, 'at': time.time()}, f, separators=(',', ':'))
            print('catch-up: %s %d MB -> %d water places, %d world places' % (i, size // 10**6, sum(map(len, T.values())), sum(map(len, W.values()))))
        except Exception as e:
            print('catch-up: %s failed - %s' % (i, str(e)[:120]))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        time.sleep(12)  # be gentle with the Geofabrik servers: one download at a time, pauses between

def merge(d):
    st = state(); n = 0
    # download-artifact puts every part in its own folder (parts/part-0/...), so look in all of them
    files = sorted(glob.glob(os.path.join(d, '**', '*.json.gz'), recursive=True)) if os.path.isdir(d) else []
    for f in files:
        try:
            with gzip.open(f, 'rt', encoding='utf8') as g: p = json.load(g)
            preload.merge(p['T'], p['src']); world.merge(p['W'], p['src'])
            st['done'][p['src']] = p['at']; st.setdefault('world', {})[p['src']] = p['at']; n += 1
        except Exception as e:
            print('catch-up: merge of %s failed - %s' % (f, str(e)[:120]))
    json.dump(st, open(STATE, 'w'), separators=(',', ':'), sort_keys=True)
    print('catch-up: %d regions merged' % n)
    if files and not n: sys.exit('catch-up: parts were found but none could be merged')

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'plan': plan(int(sys.argv[2]))
    elif cmd == 'work': work(sys.argv[2])
    elif cmd == 'merge': merge(sys.argv[2])
