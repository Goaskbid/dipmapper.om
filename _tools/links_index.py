"""24.9.76: one index of every place page (url -> name, position, country, kind, season, teaser) so that any list of links
on any page can be shown as a rich list: a map of the places, photos, flags and countries, the season strip and a teaser."""
import json, os, sys, glob, re, html
R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def run():
    H = json.load(open(os.path.join(R, 'home-index.json'), encoding='utf8'))
    L = {}
    def put(u, n, la, lo, cc, k, m, w):
        if not u or la is None or lo is None: return
        u = u.split('#')[0].replace('.html', '')
        L[u] = [n, round(la, 4), round(lo, 4), (cc or '').upper(), k or '', m, (w or '')[:150]]
    for p in H.get('p', []):
        m = p.get('m'); m = m if isinstance(m, int) else 0
        put(p.get('u'), p['n'], p.get('la'), p.get('lo'), p.get('cc'), p.get('a'), m, p.get('w'))
        if p.get('u', '').startswith('/pick-'): put('/p' + p['u'], p['n'], p.get('la'), p.get('lo'), p.get('cc'), p.get('a'), m, p.get('w'))
    for t in H.get('t', []): put(t.get('u'), t['n'], t.get('la'), t.get('lo'), t.get('cc'), 'Beach town', 0, t.get('w'))
    for w in H.get('w', []):
        m = 0
        for x in w.get('m') or []: m |= 1 << (int(x) - 1)
        if w.get('u') not in L: put(w.get('u'), w['n'], w.get('la'), w.get('lo'), w.get('cc'), 'Sea life', m, '')
    os.makedirs(os.path.join(R, 'sx'), exist_ok=True)
    json.dump(L, open(os.path.join(R, 'sx', 'links.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('links index: %d place pages' % len(L)); return len(L)
if __name__ == '__main__': run()
