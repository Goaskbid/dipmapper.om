"""DipMapper 24.9.46 – rank everything: every directory card gets its place in a ranking (#1, #2 …), ordered by a
transparent score – how much we can tell you (hours, contact, booking, access, description) and how close it is to the
water. Cards are reordered best first; anchors and ids stay. Idempotent.  Usage: python3 _tools/rank_cards.py [repo]"""
import glob, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
NOTE = '<p class="rkNote">Ranked best first: places we can tell you most about – opening hours, how to book, what it costs, access and a description – and that sit right by the water come first.</p>'
def score(card):
    s = 0
    s += 12 * len(re.findall(r'<dt', card))
    s += 10 if re.search(r'>Website<|>Operator website<', card) else 0
    s += 8 if 'href="tel:' in card else 0
    s += 8 if re.search(r'Open (every day|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|around)', card) else 0
    s += 5 if 'outdoor seating' in card or 'tables outside' in card or 'sit outdoors' in card else 0
    s += 6 if 'In its own words' in card else 0
    s += min(20, len(re.sub(r'<[^>]+>', '', (re.search(r'<p class="(?:dsrT|ehTx)">(.*?)</p>', card, re.S) or [None, ''])[1])) // 25)
    m = re.search(r' (\d+(?:\.\d+)?) (m|km) from ', card)
    if m:
        d = float(m.group(1)) / (1000 if m.group(2) == 'm' else 1)
        s += 15 if d < 0.2 else 8 if d < 0.6 else 3
    s += 4 if 'excellent' in card else 0
    return s
def rank_block(block, cls):
    pat = re.compile(r'<article class="%s"[^>]*>.*?</article>' % cls, re.S)
    cards = pat.findall(block)
    if len(cards) < 2: return block, 0
    first = pat.search(block).start(); last = list(pat.finditer(block))[-1].end()
    mid = block[first:last]
    if pat.sub('', mid).strip(): return block, 0   # other content between cards – keep the order, still number them
    cards = [re.sub(r'<span class="rkN"[^>]*>#\d+</span>', '', c) for c in cards]
    cards.sort(key=lambda c: -score(c))
    n = len(cards)
    out = []
    for i, c in enumerate(cards, 1):
        badge = '<span class="rkN" title="Rank %d of %d on this page">#%d</span>' % (i, n, i)
        c = re.sub(r'(<h[23][^>]*>|<b>)', lambda m: m.group(1) + badge, c, count=1)
        out.append(c)
    return block[:first] + ''.join(out) + block[last:], n
def run():
    tot = 0; pages = 0
    for f in sorted(glob.glob(os.path.join(R, 'curated', '*.html')) + glob.glob(os.path.join(R, 'curated', '*', '*.html'))) + [os.path.join(R, 'fish-restaurants.html')]:
        if not os.path.exists(f): continue
        s = open(f, encoding='utf8').read(); t = s
        t = re.sub(r'<span class="rkN"[^>]*>#\d+</span>', '', t)
        k = 0
        for cls in (r'spot cuS', 'ehC'):
            parts = re.split(r'(<section[^>]*>)', t)
            res = []
            for p in parts:
                if 'class="%s"' % cls.replace('\\', '') in p or re.search(r'<article class="%s"' % cls, p):
                    p, n = rank_block(p, cls); k += n
                res.append(p)
            t = ''.join(res)
        if k:
            t = t.replace(NOTE, '')
            m = re.search(r'<p class="lede">.*?</p>', t, re.S)
            if m: t = t[:m.end()] + NOTE + t[m.end():]
            tot += k; pages += 1
        if t != s: open(f, 'w', encoding='utf8').write(t)
    print('ranks: %d cards ranked on %d pages' % (tot, pages)); return tot
if __name__ == '__main__': run()
