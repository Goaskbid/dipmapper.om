"""25.0: removes map files in sx/ that no page, script or data file points to any more.
Every map file carries a content hash in its name, so each rebuild writes a new one; without this the folder grew past
GitHub's 1,000-entry listing limit (site gate). Only top-level sx/*.json are touched (sx/sw/ is kept by swim_hubs.py),
and nothing is removed when fewer than 200 references are found (a safety stop for a broken checkout).
Usage: python3 _tools/sx_prune.py [repo] [--dry]"""
import glob, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'
KEEP = {'links.json'}


def run(dry=False):
    ref = set(); pat = re.compile(r'sx/([A-Za-z0-9._-]+\.json)')
    for f in glob.glob(os.path.join(R, '**', '*'), recursive=True):
        if not f.endswith(('.html', '.js', '.json', '.txt', '.xml')) or os.sep + 'sx' + os.sep in f or '/.git/' in f or not os.path.isfile(f): continue
        try: ref.update(pat.findall(open(f, encoding='utf8', errors='ignore').read()))
        except Exception: pass
    have = [os.path.basename(f) for f in glob.glob(os.path.join(R, 'sx', '*.json'))]
    gone = [h for h in have if h not in ref and h not in KEEP]
    if len(ref) < 200: print('sx prune: only %d references found – nothing removed' % len(ref)); return []
    if not dry:
        for h in gone: os.remove(os.path.join(R, 'sx', h))
    print('sx prune: %d map files, %d referenced, %d unreferenced %s' % (len(have), len(have) - len(gone), len(gone), 'found' if dry else 'removed'))
    return ['sx'], gone


if __name__ == '__main__':
    r = run('--dry' in sys.argv)
