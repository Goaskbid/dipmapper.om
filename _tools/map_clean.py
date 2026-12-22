"""DipMapper 24.9.48 – data validation for every page map (section.dmTabMap):
1. the same place twice in one category (same name, < 300 m) is kept once;
2. several different places sharing one coordinate (an area or town centre used as position) are marked as
   approximate (p[9] = 1) and fanned out in a small ring so each marker can be tapped;
3. the count in the map heading is corrected when it named the old total.
Changed data is written to a new hashed file and the page is re-pointed. Report: _tools/map-check.json.
Usage: python3 _tools/map_clean.py [repo]"""
import glob, hashlib, json, math, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
N = lambda s: re.sub(r'[^a-z0-9]', '', str(s).lower())
SKIP = ('atlas/', 'bathing-waters/', 'water/', 'sx/', '_tools/')

def clean(P):
    out, dup = [], 0
    for p in P:
        if p[1] is not None and any(q[4] == p[4] and N(q[0]) == N(p[0]) and q[1] is not None and
               math.hypot((q[1] - p[1]) * 111, (q[2] - p[2]) * 111 * math.cos(math.radians(p[1]))) < 0.3 for q in out[-400:]):
            dup += 1; continue
        out.append(list(p))
    groups = {}
    for p in out:
        if p[1] is None: continue
        groups.setdefault((round(p[1], 4), round(p[2], 4)), []).append(p)
    appr = 0
    for (la, lo), L in groups.items():
        if len({N(p[0]) for p in L}) < 2: continue
        r = 0.006 + 0.0012 * len(L)
        for k, p in enumerate(L):
            while len(p) < 9: p.append(None)
            if len(p) < 10: p.append(1)
            else: p[9] = 1
            a = 2 * math.pi * k / len(L)
            p[1] = round(la + r * math.sin(a), 5); p[2] = round(lo + r * math.cos(a) / max(.2, math.cos(math.radians(la))), 5)
            appr += 1
    return out, dup, appr

def run():
    rep, cache, pages = {}, {}, []
    for f in sorted(glob.glob(os.path.join(R, '**', '*.html'), recursive=True)):
        rel = os.path.relpath(f, R)
        if rel.startswith(SKIP): continue
        s = open(f, encoding='utf8').read()
        if 'dmTabMap' not in s: continue
        s0 = s
        for src in set(re.findall(r'<section class="dmTabMap[^"]*" data-src="([^"]+)"', s)):
            if src not in cache:
                fp = os.path.join(R, src.lstrip('/').split('?')[0])
                try: d = json.load(open(fp, encoding='utf8'))
                except Exception: cache[src] = None; continue
                P = d.get('pts') or []
                if any(len(p) > 9 and p[9] for p in P): cache[src] = None; continue   # already cleaned
                Q, dup, appr = clean(P)
                if not dup and not appr: cache[src] = None; continue
                d['pts'] = Q; body = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
                base = re.sub(r'-[0-9a-f]{8,}$', '', os.path.basename(fp)[:-5])
                new = '/sx/%s-%s.json' % (base, hashlib.md5(body.encode()).hexdigest()[:10])
                open(os.path.join(R, new.lstrip('/')), 'w', encoding='utf8').write(body)
                cache[src] = (new, len(P), len(Q), dup, appr)
                rep[src] = {'new': new, 'before': len(P), 'after': len(Q), 'duplicates': dup, 'area_positions': appr}
            c = cache[src]
            if not c: continue
            new, a, b, dup, appr = c
            s = s.replace('data-src="%s"' % src, 'data-src="%s"' % new)
            if a != b:
                m = re.search(r'(<section class="dmTabMap[^"]*" data-src="%s"[^>]*>\s*<div class="tmHd">.*?</div>)' % re.escape(new), s, re.S)
                if m:
                    hd = re.sub(r'(?<![\d,.])%s(?![\d,])' % re.escape(format(a, ',')), format(b, ','), m.group(1), count=1)
                    if hd == m.group(1): hd = re.sub(r'(?<![\d,.])%d(?![\d,])' % a, str(b), m.group(1), count=1)
                    s = s.replace(m.group(1), hd)
        if s != s0: open(f, 'w', encoding='utf8').write(s); pages.append(rel)
    if rep: json.dump(rep, open(os.path.join(R, '_tools', 'map-check.json'), 'w'), indent=1, ensure_ascii=False)
    print('map_clean: %d maps cleaned on %d pages; %d duplicates removed, %d area positions marked' % (
        len(rep), len(pages), sum(v['duplicates'] for v in rep.values()), sum(v['area_positions'] for v in rep.values())))
    return pages
if __name__ == '__main__': run()
