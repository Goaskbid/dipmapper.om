"""DipMapper 24.9.45 – every in-page link must land on the thing it names.
For each internal link with a #fragment the target page is checked; when the fragment does not exist there, the link is
re-pointed to the entity's own page if one exists (/pick/<id>, /pick-<id>, /hl/<id>), otherwise the fragment is dropped.
Targets that build their cards in the browser (the fragment appears in the page's own data) are left alone.
Run after all page builders; site_gate.py fails the release when any unresolved anchor remains. Usage: python3 _tools/link_fix.py [repo]"""
import glob, os, re, sys
R = ([a for a in sys.argv[1:] if not a.startswith('--')] or ['.'])[0]
_c = {}
def target(path):
    if path in _c: return _c[path]
    p = path.rstrip('/')
    for f in (p + '.html', p + '/index.html', p):
        fp = os.path.join(R, f.lstrip('/'))
        if os.path.isfile(fp):
            s = open(fp, encoding='utf8').read(); _c[path] = (set(re.findall(r'\sid="([^"]+)"', s)), s); return _c[path]
    _c[path] = None; return None
def exists(u): return os.path.isfile(os.path.join(R, u.lstrip('/') + '.html'))
def resolve(path, frag):
    t = target(path)
    if t is None or frag in t[0] or ("'" + frag) in t[1] or ('"' + frag + '"') in t[1] or ('#' + frag) in t[1].replace('href="#' + frag, ''): return None
    for u in ('/pick/' + frag, '/pick-' + frag, '/hl/' + frag, '/hl/' + re.sub(r'^x-', '', frag)):
        if exists(u): return u
    return path
def run(check_only=False):
    bad = []; fixed = 0
    files = glob.glob(os.path.join(R, '*.html')) + glob.glob(os.path.join(R, '*', '*.html')) + glob.glob(os.path.join(R, 'curated', '*', '*.html'))
    for f in files:
        if '/_tools/' in f.replace(os.sep, '/'): continue
        s = open(f, encoding='utf8').read()
        def sub(m):
            nonlocal fixed
            path, frag = m.group(1), m.group(2)
            if "'" in frag or '+' in frag: return m.group(0)
            r = resolve(path, frag)
            if r is None: return m.group(0)
            bad.append((os.path.relpath(f, R), path + '#' + frag)); fixed += 1
            return 'href="%s"' % r
        n = re.sub(r'href="(/[^"#?]+)#([^"]+)"', sub, s)
        if n != s and not check_only: open(f, 'w', encoding='utf8').write(n)
    for jf in ('home-index.json', 'journey-index.json', 'plan-index.json'):
        fp = os.path.join(R, jf)
        if not os.path.exists(fp): continue
        s = open(fp, encoding='utf8').read()
        def subj(m):
            nonlocal fixed
            r = resolve(m.group(1), m.group(2))
            if r is None: return m.group(0)
            bad.append((jf, m.group(1) + '#' + m.group(2))); fixed += 1
            return '"%s"' % r
        n = re.sub(r'"(/[a-z0-9/_-]+)#([A-Za-z0-9_-]+)"', subj, s)
        if n != s and not check_only: open(fp, 'w', encoding='utf8').write(n)
    print('links: %d anchors %s' % (fixed, 'unresolved' if check_only else 're-pointed to the right page'))
    return bad
if __name__ == '__main__': run('--check' in sys.argv)
