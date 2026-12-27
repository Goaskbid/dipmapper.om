"""DipMapper 24.9.63 – long-form chapters (Baedeker depth) placed on their pages.

Each file in _tools/chapters/<page>.html is an original chapter for that page; it is inserted near the top of the page's
content, inside the Overview tab where the page has tabs, between <!--dm-chapter--> markers. Idempotent.
Usage: python3 _tools/chapters.py [repo]"""
import glob, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
def run():
    ch = []
    for f in sorted(glob.glob(os.path.join(R, '_tools', 'chapters', '*.html'))):
        page = os.path.join(R, os.path.basename(f).replace('__', '/'))   # 24.9.78: 'swim__berlin.html' is the chapter of swim/berlin.html
        if not os.path.exists(page): page = os.path.join(R, 'p', os.path.basename(f))   # 24.9.70: the Top 200 pages live under /p/
        if not os.path.exists(page): continue
        body = open(f, encoding='utf8').read().strip()
        blk = '<!--dm-chapter--><section class="tbox w dmChapter" id="guide" data-dm-section="Overview"><div class="chA">%s</div></section><!--/dm-chapter-->' % body
        s = open(page, encoding='utf8').read()
        s2 = re.sub(r'<!--dm-chapter-->.*?<!--/dm-chapter-->', '', s, flags=re.S)
        mm0 = re.search(r'<section class="dmMini"(?:(?!<section).)*?</section>', s2, re.S) if '/town-' in '/' + os.path.basename(page) else None   # 24.9.74: on town pages the guide comes right after the map – the best text first
        if mm0:
            s2 = s2[:mm0.end()] + blk + s2[mm0.end():]
            if s2 != s: open(page, 'w', encoding='utf8').write(s2); ch.append(os.path.relpath(page, R))
            continue
        m = re.search(r'<section class="tbox[^"]*"[^>]*>(?:(?!</section>).)*?(?:At a glance|Beaches and water)', s2, re.S) or re.search(r'<section class="tbox', s2) or re.search(r'<section class="dCondBox', s2) or re.search(r'</main>', s2)
        if not m:   # 24.9.78: hub pages without boxes – the chapter follows the first block of the page (its map or list)
            m0 = re.search(r'<main[^>]*>', s2)
            if not m0: continue
            ld = re.search(r'<p class="lede">.*?</p>', s2[m0.end():], re.S)
            if ld: k = m0.end() + ld.end()
            elif '<!--dmXstatic-->' in s2: k = s2.find('<!--dmXstatic-->')
            elif '</main>' in s2: k = s2.find('</main>')
            else: continue
            s2 = s2[:k] + blk + s2[k:]
            if s2 != s: open(page, 'w', encoding='utf8').write(s2); ch.append(os.path.relpath(page, R))
            continue
        k = m.start()
        for mk in re.finditer(r'<!--(dm-[a-z]+)-->', s2[:k]):   # never inside another generator's block
            if s2.find('<!--/%s-->' % mk.group(1), mk.end()) >= k: k = mk.start(); break
        while True:   # after any generator block that already starts here, so the nightly order stays stable
            mm = re.match(r'<!--(dm-[a-z]+)-->', s2[k:])
            if not mm: break
            e2 = s2.find('<!--/%s-->' % mm.group(1), k)
            if e2 < 0: break
            k = e2 + len('<!--/%s-->' % mm.group(1))
        s2 = s2[:k] + blk + s2[k:]
        if s2 != s: open(page, 'w', encoding='utf8').write(s2); ch.append(os.path.relpath(page, R))
    try:   # 25.0.2: the researched card texts of the curated directory
        sys.path.insert(0, os.path.join(R, '_tools')); import item_texts; ch += item_texts.run()
    except Exception as e: print('item texts skipped:', str(e)[:120])
    print('chapters: %d pages' % len(ch)); return ch
if __name__ == '__main__': run()
