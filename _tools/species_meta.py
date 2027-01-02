"""25.2.1: species pages (wildlife-species-*.html) – the opening line and the search snippet named only one region while the page
itself knows more places with a published season (Search Console: "minke whale", position 12, no clicks). Both now name every
place the page lists, in one sentence. Idempotent; run nightly before meta_sync (which copies og: to twitter:)."""
import glob, html, os, re
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def run():
    n = 0
    for f in glob.glob(os.path.join(R, 'wildlife-species-*.html')):
        s = open(f, encoding='utf8').read(); o = s
        m = re.search(r'We know (\d+) places? with a published season for it: ([^<]*?)\.(?=\s|<)', s)
        g = re.search(r'<p class="lede dmAns">([^<]*?) at a glance: ([^<]*)</p>', s)
        if not (m and g): continue
        name = html.unescape(g.group(1)); places = html.unescape(m.group(2)); k = int(m.group(1))
        lede = '%s at a glance: %d places with a published season – %s. Each row below links to its source.' % (name, k, places)
        s = s.replace(g.group(0), '<p class="lede dmAns">%s</p>' % html.escape(lede, quote=False))
        short = re.sub(r' in [A-Z][^,()]*(?= \()', '', places)   # "Húsavík (May to September), Tadoussac (June to October) …"
        short = re.sub(r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\b', lambda x: x.group(1)[:3], short).replace(' to ', '–')
        d = '%s: where and when to see it – %s.' % (name, short)
        if len(d) > 165: d = d[:162].rsplit(',', 1)[0] + ' and more.'
        de = html.escape(d, quote=True)
        s = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda x: x.group(1) + de + x.group(2), s, count=1)
        s = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda x: x.group(1) + de + x.group(2), s, count=1)
        if s != o: open(f, 'w', encoding='utf8').write(s); n += 1
    print('species meta: %d pages' % n); return n
if __name__ == '__main__': run()
