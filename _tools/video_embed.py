"""DipMapper 24.9.53 – the explainer video ("DipMapper in 90 seconds") on the home page, right under the map, and on the
press page. Click-to-play (nothing downloads until a visitor presses play), English captions, transcript, VideoObject data.
Idempotent between <!--dmVid--> markers.  Usage: python3 _tools/video_embed.py [repo]"""
import html, json, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
V = '/media/dipmapper-explainer.mp4'; P = '/media/dipmapper-explainer.jpg'; C = '/media/dipmapper-explainer.en.vtt'
RX = re.compile(r'<!--dmVid-->.*?<!--/dmVid-->', re.S)
def meta():
    try: return json.load(open(os.path.join(R, 'media', 'explainer.json'), encoding='utf8'))
    except Exception: return None
def ld(m):
    return '<script type="application/ld+json">%s</script>' % json.dumps({
        '@context': 'https://schema.org', '@type': 'VideoObject', '@id': 'https://dipmapper.com/video#video', 'embedUrl': 'https://dipmapper.com/video', 'name': m['title'], 'description': m['description'],
        'thumbnailUrl': 'https://dipmapper.com' + P, 'contentUrl': 'https://dipmapper.com' + V, 'uploadDate': m['date'], 'duration': m['iso'],
        'inLanguage': 'en', 'transcript': m['transcript'], 'publisher': {'@id': 'https://dipmapper.com/#org'}}, ensure_ascii=False)
def player(m, cls):
    return ('<figure class="vdF"><button type="button" class="vdP" data-src="%s" data-vtt="%s" aria-label="Play the DipMapper explainer, %s">'
            '<img src="%s" alt="DipMapper explainer – Water worth the trip" width="1920" height="1080" loading="lazy" decoding="async">'
            '<span class="vdB" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg></span><span class="vdD">%s</span></button></figure>') % (V, C, m['len'], P, m['len'])
def run():
    m = meta()
    if not m: print('video_embed: no media/explainer.json'); return []
    ch = []
    f = os.path.join(R, 'index.html')
    s = open(f, encoding='utf8').read(); s0 = s; s = RX.sub('', s)
    # 24.9.53 (owner, 23 Dec 09:25): the video pops up on the first visit – a small card in the corner, never in the way; one tap plays it
    # in a lightbox with sound and captions; the tour button opens it any time. Nothing downloads until play.
    blk = ('<!--dmVid--><aside class="vdPop" id="video" hidden aria-label="DipMapper in %s"><button type="button" class="vdPopP" aria-label="Play the DipMapper video, %s">'
           '<img src="%s" alt="" width="128" height="72" loading="lazy" decoding="async"><span class="vdB" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg></span></button>'
           '<button type="button" class="vdPopT"><b>New here? See DipMapper in %s</b><small>The live map, things to do, diving and sea life – with sound and captions</small></button>'
           '<button type="button" class="vdPopX" aria-label="Close">×</button></aside>'
           '<div class="vdLb" hidden role="dialog" aria-modal="true" aria-label="DipMapper in %s"><div class="vdLbIn"><button type="button" class="vdLbX" aria-label="Close the video">×</button>'
           '<video class="vdLbV" controls playsinline preload="none" poster="%s" width="1920" height="1080"><source src="%s" type="video/mp4"><track kind="captions" srclang="en" label="English" src="%s" default></video>'
           '<p class="vdLbM"><a href="/video">Chapters, transcript and download</a></p></div></div>%s'
           '<script>(function(){var D=document,c=D.getElementById("video"),lb=D.querySelector(".vdLb"),v=lb&&lb.querySelector("video"),k="dm_vid_pop";if(!c||!lb)return;'
           'function hideC(){c.classList.remove("on");setTimeout(function(){c.hidden=true},300)}'
           'function open(e){if(e)e.preventDefault();hideC();lb.hidden=false;D.documentElement.classList.add("vdLbOn");try{v.play()}catch(x){}lb.querySelector(".vdLbX").focus()}'
           'function close(){try{v.pause()}catch(x){}lb.hidden=true;D.documentElement.classList.remove("vdLbOn")}'
           'c.querySelector(".vdPopP").onclick=open;c.querySelector(".vdPopT").onclick=open;c.querySelector(".vdPopX").onclick=hideC;'
           'lb.onclick=function(e){if(e.target===lb||e.target.closest(".vdLbX"))close()};D.addEventListener("keydown",function(e){if(e.key==="Escape"&&!lb.hidden)close()});'
           'D.querySelectorAll("a.vdQ").forEach(function(a){a.addEventListener("click",open)});'
           'D.addEventListener("focusin",function(e){if(e.target.matches&&e.target.matches("input[type=search],input[type=text]"))hideC()});'
           'try{if(localStorage.getItem(k))return;localStorage.setItem(k,"1")}catch(x){return}'
           'setTimeout(function(){c.hidden=false;requestAnimationFrame(function(){c.classList.add("on")})},2500)})();</script><!--/dmVid-->') % (
        m['len_words'], m['len'], P, m['len_words'], m['len_words'], P, V, C, ld(m))
    s = re.sub(r'<a class="hQkB vdQ"[^>]*>.*?</a>', '', s)
    q = s.find('<div class="hQk" role="group" aria-label="Quick start">')
    if q > 0:
        e = s.find('</div>', q)
        s = s[:e] + '<a class="hQkB vdQ" href="#video"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-play"/></svg><span>Watch the %s tour</span></a>' % m['len_words'].replace(' seconds', '-second') + s[e:]
    k = s.rfind('</body>')
    if k > 0: s = s[:k] + blk + s[k:]
    if s != s0: open(f, 'w', encoding='utf8').write(s); ch.append('index.html')
    f = os.path.join(R, 'press.html')
    if os.path.exists(f):
        s = open(f, encoding='utf8').read(); s0 = s; s = RX.sub('', s)
        blk = ('<!--dmVid--><section id="video" class="pkS"><h2><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-play"/></svg> Explainer video</h2>'
               '<p>DipMapper explained in %s – free to embed or show with a link to dipmapper.com. 1920 × 1080, English narration and captions.</p>%s'
               '<p class="vdDl"><a href="/video">Watch page with chapters</a> · <a href="%s" download>Download the video (MP4)</a> · <a href="%s" download>Still image (JPG)</a> · <a href="%s" download>Captions (WebVTT)</a></p>'
               '<details class="vdX"><summary>Transcript</summary><p>%s</p></details>%s</section><!--/dmVid-->') % (
            m['len_words'], player(m, 'press'), V, P, C, html.escape(m['transcript']).replace('\n\n', '</p><p>'), ld(m))
        k = s.find('<section id="facts" class="pkS">')
        if k > 0: s = s[:k] + blk + s[k:]
        s = s.replace('<a href="#facts">Facts</a>', '<a href="#video">Video</a><a href="#facts">Facts</a>', 1) if '<a href="#video">Video</a>' not in s else s
        if s != s0: open(f, 'w', encoding='utf8').write(s); ch.append('press.html')
    ch += watch(m)
    print('video_embed: %s' % (', '.join(ch) or 'unchanged')); return ch

CHAP = [('Water worth the trip', 'intro'), ('Live map', 'live'), ('Things to do', 'todo'), ('Places', 'towns'), ('Diving and snorkelling', 'dive'),
        ('Sea life, fishing, wind and waves', 'six'), ('Everything connected', 'onto'), ('Find your next swim', 'end')]
def fmt(t): t = int(t); return '%d:%02d' % (t // 60, t % 60)
def watch(m):
    """The watch page /video: the video is the main content (what Google needs to index a video), with chapters,
    transcript, downloads and VideoObject data with Clip chapters; plus video-sitemap.xml, robots.txt and llms.txt."""
    tpl = os.path.join(R, 'about.html')
    if not os.path.exists(tpl): return []
    s = open(tpl, encoding='utf8').read()
    title = 'Video: %s' % m['title']; desc = m['description']
    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(title), s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % html.escape(desc, quote=True), s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="https://dipmapper.com/video">', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % html.escape(title, quote=True), s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % html.escape(desc, quote=True), s, count=1)
    s = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="https://dipmapper.com/video">', s, count=1)
    s = re.sub(r'<meta property="og:type" content="[^"]*">', '<meta property="og:type" content="video.other"><meta property="og:video" content="https://dipmapper.com%s"><meta property="og:video:type" content="video/mp4"><meta property="og:video:width" content="1920"><meta property="og:video:height" content="1080">' % V, s, count=1)
    s = re.sub(r'<meta property="og:image" content="[^"]*">', '<meta property="og:image" content="https://dipmapper.com%s">' % P, s, count=1)
    s = re.sub(r'<meta property="og:image:width" content="\d+">', '<meta property="og:image:width" content="1280">', s, count=1)
    s = re.sub(r'<meta property="og:image:height" content="\d+">', '<meta property="og:image:height" content="720">', s, count=1)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', '', s, flags=re.S)
    ch = m.get('chapters') or []
    parts = [{'@type': 'Clip', 'name': n, 'startOffset': int(a), 'endOffset': int(b), 'url': 'https://dipmapper.com/video?t=%d' % int(a)} for n, a, b in ch]
    ldj = {'@context': 'https://schema.org', '@type': 'VideoObject', '@id': 'https://dipmapper.com/video#video', 'name': m['title'], 'description': desc,
           'thumbnailUrl': ['https://dipmapper.com' + P], 'contentUrl': 'https://dipmapper.com' + V, 'embedUrl': 'https://dipmapper.com/video',
           'uploadDate': m['date'] + 'T07:00:00+01:00', 'duration': m['iso'], 'inLanguage': 'en', 'isFamilyFriendly': True, 'transcript': m['transcript'],
           'publisher': {'@type': 'Organization', 'name': 'DipMapper', 'url': 'https://dipmapper.com/', 'logo': {'@type': 'ImageObject', 'url': 'https://dipmapper.com/img/logo25-a5bb62b7bc.webp'}},
           'about': ['swimming', 'beaches', 'lake swimming', 'scuba diving', 'snorkelling', 'marine wildlife', 'fishing', 'water sports'], 'hasPart': parts}
    bc = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': 'https://dipmapper.com/'}, {'@type': 'ListItem', 'position': 2, 'name': 'Video tour', 'item': 'https://dipmapper.com/video'}]}
    s = s.replace('</head>', '<script type="application/ld+json">%s</script><script type="application/ld+json">%s</script></head>' % (json.dumps(ldj, ensure_ascii=False), json.dumps(bc, ensure_ascii=False)), 1)
    chl = ''.join('<li><button type="button" class="vdC" data-t="%d"><b>%s</b> %s</button></li>' % (int(a), fmt(a), html.escape(n)) for n, a, b in ch)
    tr = ''.join('<p>%s</p>' % html.escape(x) for x in m['transcript'].split('\n\n'))
    main = ('<main class="shell" id="main"><nav class="dmCrumb" aria-label="Breadcrumb"><a href="/">Home</a> › <span>Video tour</span></nav>'
            '<section class="vdPage"><span class="vdK">Video tour · %s</span><h1>%s</h1><p class="lede">%s</p>'
            '<div class="vdF vdBig"><video id="vdMain" class="vdV" controls preload="metadata" playsinline poster="%s" width="1920" height="1080"><source src="%s" type="video/mp4"><track kind="captions" srclang="en" label="English" src="%s" default></video></div>'
            '<div class="vdGrid"><div><h2>Chapters</h2><ol class="vdCh">%s</ol></div><div><h2>Transcript</h2><div class="vdTr">%s</div></div></div>'
            '<h2>Share, embed, download</h2><p>Free to show or embed with a link to dipmapper.com. Journalists find logos, facts and screenshots in the <a href="/press">press kit</a>.</p>'
            '<p class="vdDl"><a href="%s" download>Video (MP4, 1920 × 1080)</a> · <a href="%s" download>Still image (JPG)</a> · <a href="%s" download>Captions (WebVTT)</a></p>'
            '<p class="vdUp">Published %s. The video is renewed when DipMapper changes in a major way.</p></section>'
            '<script>(function(){var v=document.getElementById("vdMain");document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest(".vdC");if(!b)return;v.currentTime=+b.dataset.t;v.play();});var t=+(new URLSearchParams(location.search).get("t")||0);if(t)v.addEventListener("loadedmetadata",function(){v.currentTime=t},{once:true});})();</script></main>') % (
        m['len'], html.escape(m['title']), html.escape(desc), P, V, C, chl, tr, V, P, C, m['date'])
    i = s.find('<main'); j = s.find('</main>') + 7
    s = s[:i] + main + s[j:]
    s = re.sub(r'<section class="thero[^"]*"[^>]*>.*?</section>', '', s, count=1, flags=re.S)  # the about page's own hero and lede do not belong here
    out = []
    f = os.path.join(R, 'video.html')
    if not os.path.exists(f) or open(f, encoding='utf8').read() != s: open(f, 'w', encoding='utf8').write(s); out.append('video.html')
    vs = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">\n'
          '<url><loc>https://dipmapper.com/video</loc><video:video><video:thumbnail_loc>https://dipmapper.com%s</video:thumbnail_loc><video:title>%s</video:title>'
          '<video:description>%s</video:description><video:content_loc>https://dipmapper.com%s</video:content_loc><video:duration>%d</video:duration>'
          '<video:publication_date>%sT07:00:00+01:00</video:publication_date><video:family_friendly>yes</video:family_friendly></video:video></url>\n'
          '<url><loc>https://dipmapper.com/</loc><video:video><video:thumbnail_loc>https://dipmapper.com%s</video:thumbnail_loc><video:title>%s</video:title>'
          '<video:description>%s</video:description><video:content_loc>https://dipmapper.com%s</video:content_loc><video:player_loc>https://dipmapper.com/video</video:player_loc><video:duration>%d</video:duration></video:video></url>\n</urlset>\n') % (
        P, html.escape(m['title']), html.escape(desc), V, m['secs'], m['date'], P, html.escape(m['title']), html.escape(desc), V, m['secs'])
    f = os.path.join(R, 'video-sitemap.xml')
    if not os.path.exists(f) or open(f, encoding='utf8').read() != vs: open(f, 'w', encoding='utf8').write(vs); out.append('video-sitemap.xml')
    f = os.path.join(R, 'robots.txt')
    if os.path.exists(f):
        rb = open(f, encoding='utf8').read(); line = 'Sitemap: https://dipmapper.com/video-sitemap.xml'
        if line not in rb:
            rb = rb.replace('Sitemap: https://dipmapper.com/sitemap.xml', 'Sitemap: https://dipmapper.com/sitemap.xml\n' + line, 1); open(f, 'w', encoding='utf8').write(rb); out.append('robots.txt')
    f = os.path.join(R, 'llms.txt')
    if os.path.exists(f):
        t = open(f, encoding='utf8').read()
        t2 = re.sub(r'\n## Video tour\n.*?(?=\n## |\Z)', '', t, flags=re.S)
        t2 = t2.replace('\n## Key pages\n', '\n## Video tour\n- [DipMapper in %s](https://dipmapper.com/video): %s Transcript and chapters on the page; MP4 at https://dipmapper.com%s\n\n## Key pages\n' % (m['len_words'], desc, V), 1)
        if t2 != t: open(f, 'w', encoding='utf8').write(t2); out.append('llms.txt')
    for pg, anchor in (('about.html', '<main class="shell article" id="main">'), ('capabilities.html', '<main'), ('facts.html', '<main')):
        f = os.path.join(R, pg)
        if not os.path.exists(f): continue
        t = open(f, encoding='utf8').read(); t0 = t
        t = re.sub(r'<!--dmVidL-->.*?<!--/dmVidL-->', '', t, flags=re.S)
        k = t.find(anchor); k = t.find('>', k) + 1 if k >= 0 else -1
        if k > 0:
            t = t[:k] + ('<!--dmVidL--><a class="vdStrip" href="/video"><img src="%s" alt="" width="160" height="90" loading="lazy"><span><b>Watch: DipMapper in %s</b><small>%s</small></span></a><!--/dmVidL-->' % (P, m['len_words'], 'The live map, things to do, places, diving, sea life and fishing – with chapters and transcript.')) + t[k:]
        if t != t0: open(f, 'w', encoding='utf8').write(t); out.append(pg)
    return out

if __name__ == '__main__': run()
