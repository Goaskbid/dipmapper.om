"""25.0.2 – a researched, hand-written description for every curated place, activity and event card.

Each file _tools/chapters/items/<osm-id>.html (e.g. n663452095.html) holds the text for one card of the curated directory:
a headline of its own (<h3>) and 180–400 words of checked prose, then <p class="chSrc">Background: …</p>.
It is placed inside the card (article id="o-<id>") on its directory page, between <!--dmItem--> markers, before the
generated fact line, which stays as the short summary. Idempotent; run by chapters.py and the nightly refresh.
Usage: python3 _tools/item_texts.py [repo]"""
import glob, json, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else '.'


def run():
    files = sorted(glob.glob(os.path.join(R, '_tools', 'chapters', 'items', '*.html')))
    if not files: print('item texts: 0 cards'); return []
    try:
        cu = __import__('curjson').load(os.path.join(R, 'water', 'cur', 'curated.json'))
        url = {r[0]: r[8] for r in cu['p']}
    except Exception as e:
        print('item texts: no directory –', e); return []
    bypage = {}
    for f in files:
        k = os.path.basename(f)[:-5]; u = url.get(k)
        if not u: continue
        pg = u.split('#')[0].lstrip('/') + '.html'
        body = open(f, encoding='utf8').read().strip()
        # v25.2: a link the writer made to a page we do not have is kept as plain text, never as a broken link
        def _ok(u):
            u = u.split('#')[0].split('?')[0].strip('/')
            return not u or os.path.exists(os.path.join(R, u + '.html')) or os.path.exists(os.path.join(R, u, 'index.html')) or os.path.exists(os.path.join(R, u))
        body = re.sub(r'<a href="(/[^"]*)"[^>]*>(.*?)</a>', lambda m: m.group(0) if _ok(m.group(1)) else m.group(2), body, flags=re.S)
        bypage.setdefault(pg, []).append((k, body))
    ch, n = [], 0
    for pg, items in bypage.items():
        p = os.path.join(R, pg)
        if not os.path.exists(p): continue
        s = o = open(p, encoding='utf8').read()
        for k, body in items:
            i = s.find('id="o-%s"' % k)
            if i < 0: continue
            j = s.find('</article>', i)
            if j < 0: continue
            card = s[i:j]
            card = re.sub(r'<!--dmItem-->.*?<!--/dmItem-->', '', card, flags=re.S)
            if 'cuS cu2' in s[s.rfind('<article', 0, i):i]:   # v25.2 cards: the story opens with headline and first paragraph, the rest folds out
                import curated_redo
                blk = '<!--dmItem--><div class="cuStory">%s</div><!--/dmItem-->' % curated_redo.fold(body)
                m = re.search(r'<div class="kind">.*?</div>', card, re.S)
                if not m: continue
                card = card[:m.end()] + blk + card[m.end():]
                s = s[:i] + card + s[j:]; n += 1
                continue
            blk = '<!--dmItem--><div class="cuStory">%s</div><!--/dmItem-->' % body
            m = re.search(r'</div>\s*<p>', card) or re.search(r'<p>', card)
            if not m: continue
            at = m.end() - 3 if m.group(0).endswith('<p>') else m.start()
            card = card[:at] + blk + card[at:]
            s = s[:i] + card + s[j:]; n += 1
        if s != o: open(p, 'w', encoding='utf8').write(s); ch.append(pg)
    print('item texts: %d cards on %d pages' % (n, len(ch)))
    return ch


if __name__ == '__main__': run()
