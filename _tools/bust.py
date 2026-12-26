"""24.9.72: visitors always get the newest files. Every reference "/<file>.css|js?v=<hash>" in the site's pages and scripts
gets the file's current content hash, so a browser never keeps an old stylesheet or script after a release (until now the
hashes were set once and never changed: dm-rel.css carried the same ?v on 795 pages through many releases)."""
import glob, hashlib, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = re.compile(r'(["\'(])(/(?:[\w./-]+?)\.(?:css|js))\?v=([0-9a-f]{6,16})')
H = {}
def h(path):
    if path not in H:
        f = os.path.join(R, path.lstrip('/'))
        H[path] = hashlib.md5(open(f, 'rb').read()).hexdigest()[:12] if os.path.isfile(f) else None
    return H[path]
def run():
    files = [f for f in glob.glob(os.path.join(R, '**', '*.html'), recursive=True) if '/_tools/' not in f and '/.git/' not in f]
    files += glob.glob(os.path.join(R, '*.js')) + glob.glob(os.path.join(R, 'js', '*.js'))
    # scripts first, so the pages pick up the scripts' new hashes (a script that names another script changes when that one does)
    for rnd in (0, 1):
        n = 0
        for f in (files if rnd else [x for x in files if x.endswith('.js')]):
            s = open(f, encoding='utf8', errors='surrogateescape').read()
            def sub(m):
                v = h(m.group(2)); return m.group(0) if not v else m.group(1) + m.group(2) + '?v=' + v
            s2 = REF.sub(sub, s)
            if s2 != s: open(f, 'w', encoding='utf8', errors='surrogateescape').write(s2); n += 1
        if rnd == 0: H.clear()
    print('bust: %d files point to the current versions' % n); return n
if __name__ == '__main__': run()
