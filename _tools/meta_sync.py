"""v25.2.0 SEO: social/meta tags must describe the page they are on. 6,701 pages carried the twitter:title and
twitter:description of the Swiss kitesurfing page (inherited from the page shell they were generated from).
Every page's twitter:title / twitter:description / twitter:image now follow its own og: tags (or <title> and the meta
description). Runs last in the nightly job, idempotent."""
import glob, os, re, sys, html
R = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
def val(h, pat):
    m = re.search(pat, h); return m.group(1) if m else None
def run():
    n = 0
    for f in glob.glob(os.path.join(R, '**', '*.html'), recursive=True):
        rel = os.path.relpath(f, R)
        if rel.startswith(('_tools', '.git', 'node_modules')): continue
        h = open(f, encoding='utf8', errors='ignore').read()
        head_end = h.find('</head>')
        if head_end < 0 or 'twitter:' not in h[:head_end]: continue
        head = h[:head_end]; o = head
        t = val(head, r'<meta property="og:title" content="([^"]*)"') or val(head, r'<title>([^<]*)</title>')
        d = val(head, r'<meta property="og:description" content="([^"]*)"') or val(head, r'<meta name="description" content="([^"]*)"')
        im = val(head, r'<meta property="og:image" content="([^"]*)"')
        for k, v in (('title', t), ('description', d), ('image', im)):
            if v is None: continue
            head = re.sub(r'(<meta name="twitter:%s" content=")[^"]*(")' % k, lambda m: m.group(1) + v.replace('\\', '\\\\') .replace('\\\\', '\\') + m.group(2), head)
        if head != o: open(f, 'w', encoding='utf8').write(head + h[head_end:]); n += 1
    print('meta sync: %d pages corrected' % n); return n
if __name__ == '__main__': run()
