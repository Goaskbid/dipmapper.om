#!/usr/bin/env python3
"""25.2.1: splits the site into three folders for Cloudflare Workers static assets
(free plan: max 20,000 files per Worker). /water/* and /curated/* get their own Worker, the rest one more.
Usage: python3 _tools/cf/split.py <site-root> <out-dir>. Hard links, so it is fast and uses no extra disk."""
import os, sys, shutil
ROOT, OUT = sys.argv[1], sys.argv[2]
SKIP_TOP = {'.git', '.github', '_tools', 'node_modules'}
SKIP_EXT = ('.zip', '.py', '.md', '.sh', '.yml', '.yaml')
LIMIT = 20000
parts = {'water': 'water', 'curated': 'curated'}
count = {'site': 0, 'water': 0, 'curated': 0}
def put(part, rel):
    dst = os.path.join(OUT, part, rel); os.makedirs(os.path.dirname(dst), exist_ok=True)
    try: os.link(os.path.join(ROOT, rel), dst)
    except OSError: shutil.copy2(os.path.join(ROOT, rel), dst)
    count[part] += 1
for dp, dns, fns in os.walk(ROOT):
    rel_dir = os.path.relpath(dp, ROOT)
    top = rel_dir.split(os.sep)[0]
    if rel_dir == '.':
        dns[:] = [d for d in dns if d not in SKIP_TOP and (d == '.well-known' or not d.startswith('.'))]
    for f in fns:
        if (f.startswith('.') and top != '.well-known') or f.endswith(SKIP_EXT) or f in ('CNAME',): continue
        rel = os.path.normpath(os.path.join(rel_dir, f))
        put(parts.get(top, 'site') if rel_dir != '.' else 'site', rel)
# every Worker answers unknown URLs with the site's own 404 page; the section front pages also sit in the main Worker,
# so /curated (no slash) still finds its way to /curated/
for part in ('water', 'curated'):
    if os.path.exists(os.path.join(ROOT, '404.html')): put(part, '404.html')
    if os.path.exists(os.path.join(ROOT, part, 'index.html')): put('site', os.path.join(part, 'index.html'))
for k, v in count.items():
    print('%s: %d files' % (k, v))
    if v > LIMIT - 500: print('::error::%s has %d files – too close to the 20,000-file limit of one free Worker; split it further' % (k, v)); sys.exit(1)
