"""25.2.1: after the nightly directory rebuild a page can be merged away (e.g. fewer thermal baths in Denmark after a better
classifier) while other pages still link to it. Links into the directory are checked on every page:
a link to a card (#o-<id>) that moved is re-pointed to the card's new page; a link whose page no longer exists is taken out
(a tile or a lone "Part 2" disappears, a linked name stays as plain text). Idempotent; run after curated_redo."""
import glob, os, re
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
A = re.compile(r'<a href="(/curated/[^"#?]*)(#o-[^"]*)?"([^>]*)>((?:(?!</?a\b).)*?)</a>(\s?)', re.S)
J = re.compile(r'"https://dipmapper\.com(/curated/[^"#?]*)(#o-[^"]*)?"')
def run():
    pages = [f for f in glob.glob(os.path.join(R, '**', '*.html'), recursive=True) if not os.path.relpath(f, R).startswith(('_tools', '.git', 'node_modules'))]
    have = set(); where = {}
    for f in pages:
        rel = os.path.relpath(f, R).replace(os.sep, '/')
        have.add('/' + rel[:-5]); have.add('/' + rel)
        if rel.endswith('/index.html'): have.add('/' + rel[:-10]); have.add('/' + rel[:-11])
        if rel.startswith('curated/'):
            for i in re.findall(r'<article class="spot[^"]*" id="(o-[^"]+)"', open(f, encoding='utf8', errors='ignore').read()): where.setdefault(i, '/' + rel[:-5])
    n = k = 0
    for f in pages:
        s = open(f, encoding='utf8', errors='ignore').read()
        if '/curated/' not in s: continue
        def fix(m):
            nonlocal k
            u, frag = m.group(1), m.group(2) or ''
            if u in have: return m.group(0)
            k += 1
            if frag and frag[1:] in where: return '<a href="%s%s"%s>%s</a>%s' % (where[frag[1:]], frag, m.group(3), m.group(4), m.group(5))
            if frag or len(re.sub(r'<[^>]+>', '', m.group(4)).strip()) > 0 and '<b>' not in m.group(4) and 'Part ' not in m.group(4): return m.group(4) + m.group(5)
            return ''
        t = A.sub(fix, s)
        def fixj(m):
            u, frag = m.group(1), m.group(2) or ''
            if u in have: return m.group(0)
            if frag and frag[1:] in where: return '"https://dipmapper.com%s%s"' % (where[frag[1:]], frag)
            return m.group(0)
        t = J.sub(fixj, t)
        t = re.sub(r'<p><a href="/curated/[^"]*">Part 1</a>\s*</p>', '', t)   # a lone "Part 1" is no navigation
        if t != s: open(f, 'w', encoding='utf8').write(t); n += 1
    print('curated links: %d dead links fixed on %d pages' % (k, n)); return n
if __name__ == '__main__': run()
