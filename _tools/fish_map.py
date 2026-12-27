"""24.9.78 – every fish page shows on a map where the fish lives and whether it is in season now.
The map (drawn by dm-rel.js) shades where the species has been recorded – GBIF occurrence density, CC BY 4.0, looked up
by its scientific name – and pins the countries of our fishing guides, each linking to its licences, closed seasons and
size limits. The season chip says "in season now" or when the season opens. This tool only writes the data block
(between <!--fiMap--> markers) beside the fish's story; idempotent.  Usage: python3 _tools/fish_map.py [repo]"""
import glob, html, json, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
E = lambda s: html.escape(str(s), quote=True)
MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
def run():
    C = {}; n = 0
    def coords(slug):
        if slug not in C:
            p = os.path.join(R, slug + '.html'); C[slug] = None
            if os.path.exists(p):
                s = open(p, encoding='utf8').read(); m = re.search(r'data-la="(-?[\d.]+)" data-lo="(-?[\d.]+)"', s)
                t = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
                if m: C[slug] = [float(m.group(1)), float(m.group(2)), re.sub(r'<[^>]+>', '', t.group(1)).strip() if t else slug]
        return C[slug]
    for f in sorted(glob.glob(os.path.join(R, 'fish', '*.html'))):
        s = open(f, encoding='utf8').read(); s0 = s
        if 'class="dsr dsrSt"' not in s: continue
        s = re.sub(r'<!--fiMap-->.*?<!--/fiMap-->', '', s, flags=re.S)
        sci = (re.search(r'data-sci="([^"]+)"', s) or re.search(r'data-q="([^"]+)"', s) or [None, ''])[1]
        name = (re.search(r'data-name="([^"]+)"', s) or [None, ''])[1]
        se = re.search(r'Season: ([A-Za-z, ]+?) ·\s*Best months: ([A-Za-z, ]+)', s)
        sm = [MN.index(x.strip()) + 1 for x in se.group(1).split(',') if x.strip() in MN] if se else []
        bm = [MN.index(x.strip()) + 1 for x in se.group(2).split(',') if x.strip() in MN] if se else []
        pins = []
        for slug in dict.fromkeys(re.findall(r'href="/(fishing-[a-z0-9-]+)"', s)):
            c = coords(slug)
            if c: pins.append([c[2].replace('Fishing in ', ''), c[0], c[1], '/' + slug])
        blk = '<!--fiMap--><aside class="fiMap" data-sci="%s" data-n="%s" data-s="%s" data-b="%s" data-pins="%s" aria-label="Where %s lives"></aside><!--/fiMap-->' % (
            E(sci), E(name), ','.join(map(str, sm)), ','.join(map(str, bm)), E(json.dumps(pins, ensure_ascii=False, separators=(',', ':'))), E(name))
        s = s.replace('<section class="dsr dsrSt" data-dm-section="Overview"><h2>', '<section class="dsr dsrSt fiHas" data-dm-section="Overview">' + blk + '<h2>', 1) if 'fiHas' not in s else s.replace('<section class="dsr dsrSt fiHas" data-dm-section="Overview">', '<section class="dsr dsrSt fiHas" data-dm-section="Overview">' + blk, 1)
        if s != s0: open(f, 'w', encoding='utf8').write(s); n += 1
    print('fish map: %d fish pages' % n)
    return ['fish']
if __name__ == '__main__': run()
