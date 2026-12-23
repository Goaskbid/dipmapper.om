"""DipMapper explainer video – rebuilt automatically when the site changes in a major way (24.9.53).

The nightly job calls run(). It compares a signature of the site (the main menu and the headline counts from counts.json)
with the one stored in media/explainer.json. When the menu changes, or a headline count moves by 10 % or more, and the
last video is at least 30 days old, it films the current pages, speaks the narration with numbers from counts.json
(two voices, Kokoro, Apache-2.0), mixes a soft pad under the voices, renders 1920x1080 and replaces media/*; then
video_embed refreshes the home, press and watch pages, the video sitemap and llms.txt. Any failure leaves the old video.
Usage: python3 _tools/video_build.py [repo] [--force] [--check]"""
import glob, html, http.server, json, os, re, shutil, socketserver, subprocess, sys, tempfile, threading, time, urllib.request
R = os.path.abspath(next((a for a in sys.argv[1:] if not a.startswith('--')), '.'))
HERE = os.path.join(R, '_tools', 'video')
MODEL = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
SCENES = ['intro', 'live', 'todo', 'towns', 'dive', 'six', 'onto', 'end']
CHAP = ['Water worth the trip', 'Live map', 'Things to do', 'Places', 'Diving and snorkelling', 'Sea life, fishing, wind and waves', 'Everything connected', 'Find your next swim']

def counts():
    c = json.load(open(os.path.join(R, 'counts.json'), encoding='utf8'))['counts']
    return {k: c[k]['value'] for k in ('experiences', 'experience_countries', 'towns', 'licence_countries') if k in c}
def menu():
    s = open(os.path.join(R, 'index.html'), encoding='utf8').read()
    nav = re.search(r'<nav[^>]*class="[^"]*dmNav[^"]*"[^>]*>(.*?)</nav>', s, re.S) or re.search(r'<header.*?</header>', s, re.S)
    return sorted({html.unescape(x).strip() for x in re.findall(r'<span class="l">([^<]+)</span>', nav.group(0) if nav else '')})
def signature(): return {'counts': counts(), 'menu': menu()}
def major(old, new):
    if not old: return 'no signature yet'
    if old.get('menu') != new['menu']: return 'menu changed'
    for k, v in new['counts'].items():
        o = old.get('counts', {}).get(k)
        if o and abs(v - o) / o >= 0.10: return '%s changed by %d %%' % (k, round(100 * (v - o) / o))
    return ''

def words(n):
    o = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen']
    t = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy', 'eighty', 'ninety']
    if n < 20: return o[n]
    if n < 100: return t[n // 10] + ('-' + o[n % 10] if n % 10 else '')
    if n < 1000: return o[n // 100] + ' hundred' + (' and ' + words(n % 100) if n % 100 else '')
    if n < 1000000: return (words(n // 1000) if n // 1000 > 1 else 'a') + ' thousand' + ((' ' if n % 1000 >= 100 else ' and ') + words(n % 1000) if n % 1000 else '')
    return str(n)
def script(c):
    e, ec, tw, lc = c['experiences'], c['experience_countries'], c['towns'], c['licence_countries']
    spoken = [
     ('af_heart', "Somewhere near you there is water worth the trip. A lake with a wooden deck. A reef you can swim to from the beach. A harbour where the fish came in this morning."),
     ('bm_george', "DipMapper finds it. Open the live map, and it shows what is around you right now: swim spots, lake baths and pools, with today's weather, the water temperature and, where it is measured, the official water quality."),
     ('af_heart', "Not sure where to start? Things to do ranks %s hand-picked water experiences in %s countries, and tells you which ones are in season this month." % (words(e), words(ec))),
     ('bm_george', "Places is the guidebook: %s beach towns, lake and river baths, thermal springs, islands, and fish restaurants by the water. Each with its story, the best month, and the way there." % words(tw)),
     ('af_heart', "Going under? Every dive and snorkel site shows the next seven days of waves and wind, the water temperature, the tide, and what you are likely to meet there, from turtles to mantas."),
     ('bm_george', "Sea life follows the seasons: whales, coral spawning and seal pups, month by month. Fishing tells you which licence you need in %s countries. And sailors, kiters and surfers get the wind, the waves and the schools nearby." % words(lc)),
     ('af_heart', "Everything is connected. A town links to its beaches, the wildlife offshore, the protected wetlands and the events on the water, so one good find leads to the next."),
     ('bm_george', "DipMapper. Water intelligence, free, on any phone. Find your next swim at dipmapper dot com.")]
    written = [t for _, t in spoken]
    written[2] = "Not sure where to start? Things to do ranks %s hand-picked water experiences in %d countries, and tells you which ones are in season this month." % (format(e, ','), ec)
    written[3] = "Places is the guidebook: %d beach towns, lake and river baths, thermal springs, islands, and fish restaurants by the water. Each with its story, the best month, and the way there." % tw
    written[5] = written[5].replace(words(lc) + ' countries', '%d countries' % lc)
    written[7] = "DipMapper. Water intelligence, free, on any phone. Find your next swim at dipmapper.com."
    cards = {'live': ('Live map', 'What is around you right now: swim spots, lake baths and pools – with today’s weather, water temperature and the official water quality.', 'dipmapper.com/spots', 'Live weather · water temperature · EU water quality'),
             'todo': ('Things to do', 'Hand-picked water experiences, ranked – and the ones in season this month first.', 'dipmapper.com/explore', '%s experiences · %d countries' % (format(e, ','), ec)),
             'towns': ('Places', 'The guidebook: beach towns, lake and river baths, thermal springs, islands and fish restaurants by the water.', 'dipmapper.com/waterfront-towns', '%d beach towns · story, best month, way there' % tw),
             'dive': ('Diving &amp; snorkelling', 'Seven days of waves and wind, the water temperature, the tide – and what you are likely to meet.', 'dipmapper.com/pick-dive-koh-tao', '7-day conditions for every dive site'),
             'onto': ('Everything connected', 'A town links to its beaches, the wildlife offshore, protected wetlands and events on the water.', 'dipmapper.com/town-barcelona', 'One good find leads to the next')}
    return spoken, written, cards

def live_scene(H, card):
    """The live-map scene, drawn from DipMapper's own data (no screenshot): the lake, every mapped water place, the official
    bathing waters with their rating, then the places to eat and drink – so it looks the same offline and in the nightly job."""
    G = json.load(open(os.path.join(HERE, 'live-region.json'), encoding='utf8')); x0, y0, x1, y1 = G['bbox']
    W_, H_ = 1080, 796; kx = W_ / (x1 - x0); ky = H_ / (y1 - y0)
    P = lambda la, lo: ((lo - x0) * kx, (y1 - la) * ky)
    def smooth(pts):
        q = [P(b, a) for a, b in pts]; n = len(q); d = 'M%.1f %.1f' % q[0]
        for i in range(n - 1):
            p0, p1, p2, p3 = q[i - 1], q[i], q[i + 1], q[(i + 2) % n]
            d += 'C%.1f %.1f %.1f %.1f %.1f %.1f' % (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])
        return d + 'Z'
    lakes = ''.join('<path d="%s"/>' % smooth(l[:-1]) for l in G['lakes'])
    pins = []; eu = []; eat = []
    for f in glob.glob(os.path.join(R, 'water', 'pre', '*', '*.json')):
        for e in json.load(open(f, encoding='utf8')).get('e', []):
            t = e[4]
            if y0 < e[2] < y1 and x0 < e[3] < x1 and (t.get('natural') or t.get('leisure') in ('bathing_place', 'beach_resort', 'marina', 'swimming_pool', 'water_park') or t.get('amenity') in ('ferry_terminal', 'boat_rental', 'public_bath')):
                pins.append(P(e[2], e[3]))
    for f in glob.glob(os.path.join(R, 'water', 'w_*.json')):
        for q in json.load(open(f, encoding='utf8')).get('p', []):
            if y0 < q[0] < y1 and x0 < q[1] < x1: eu.append((P(q[0], q[1]), q[2].title(), q[5]))
    for f in glob.glob(os.path.join(R, 'water', 'world', '*', '*.json')):
        for r in json.load(open(f, encoding='utf8')).get('e', []):
            if y0 < r[2] < y1 and x0 < r[3] < x1 and r[0] in ('fish', 'restaurant', 'cafe', 'bar', 'pub', 'beachbar', 'beergarden', 'icecream'): eat.append(P(r[2], r[3]))
    fo = G.get('focus') or [(y0 + y1) / 2, (x0 + x1) / 2]; fx, fy = P(*fo)
    exc = sorted([e for e in eu if e[2].startswith('E')] or eu, key=lambda e: (e[0][0] - fx) ** 2 + (e[0][1] - fy) ** 2)
    best = exc[0] if exc else None
    lab = ''.join('<b class="tl%s" style="left:%.0fpx;top:%.0fpx">%s</b>' % (' tlL' if (x[3:] or ['t'])[0] == 'l' else '', P(x[1], x[2])[0], P(x[1], x[2])[1], html.escape(x[0])) for x in G.get('towns', []))
    dots = ''.join('<i class="p" style="left:%.0fpx;top:%.0fpx;--d:%.2f"></i>' % (x, y, (i % 23) / 23) for i, (x, y) in enumerate(pins[:260]))
    dots += ''.join('<i class="q" style="left:%.0fpx;top:%.0fpx;--d:%.2f"></i>' % (x, y, i / max(1, len(eu))) for i, ((x, y), n, r) in enumerate(eu))
    dots += ''.join('<i class="e" style="left:%.0fpx;top:%.0fpx;--d:%.2f"></i>' % (x, y, (i % 17) / 17) for i, (x, y) in enumerate(eat[:200]))
    cardh = ''
    if best:
        (bx, by), bn, br = best
        cardh = ('<div class="sc" style="left:%.0fpx;top:%.0fpx"><b class="k">Official bathing water</b><h4>%s</h4><p class="r">Water quality: <em>excellent</em></p>'
                 '<p class="m">With today’s weather, water temperature and sunset</p><p class="s">Rating: European Environment Agency</p></div><i class="ring" style="left:%.0fpx;top:%.0fpx"></i>') % (min(max(20, bx - 150), W_ - 340), (by - 230) if by > 300 else (by + 40), html.escape(bn), bx, by)
    t, ptxt, u, num = card
    open(os.path.join(H, 'live.html'), 'w').write('''<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="base.css"><style>
.map{position:relative;width:1080px;height:796px;background:radial-gradient(ellipse at 60%% 45%%,#f6f4ec,#e6ebe0);overflow:hidden}.map:before{content:'';position:absolute;inset:0;background-image:linear-gradient(#0001 1px,transparent 1px),linear-gradient(90deg,#0001 1px,transparent 1px);background-size:60px 60px}
.map svg{position:absolute;inset:0}.map svg path{fill:#9fd0e2;stroke:#7fbfd6;stroke-width:2}
.map i{position:absolute;width:12px;height:12px;margin:-6px 0 0 -6px;border-radius:50%%;opacity:0}
.p{background:#0b8a80;box-shadow:0 0 0 2px #fff}.q{width:22px!important;height:22px!important;margin:-11px 0 0 -11px!important;background:#1d6fd6;box-shadow:0 0 0 3px #fff,0 4px 10px rgba(0,0,0,.25)}
.e{background:#f08a24;box-shadow:0 0 0 2px #fff}
.sc{position:absolute;width:300px;padding:16px 18px;background:#fff;border-radius:6px 22px 6px 22px;box-shadow:0 24px 50px -16px rgba(6,52,60,.55);opacity:0;font-family:Manrope,sans-serif;color:#06343c}
.sc p{color:#26393d!important;font-family:Manrope,sans-serif!important}.tlL{transform:translate(-130%%,-50%%)!important}.tl{position:absolute;transform:translate(-50%%,-190%%);font:700 15px Manrope,sans-serif;color:#51666b;letter-spacing:.02em;white-space:nowrap;text-shadow:0 0 4px #f3f1e8,0 0 8px #f3f1e8}
.sc .k{font-size:13px;color:#1d6fd6;text-transform:uppercase;letter-spacing:.06em}.sc h4{font:700 26px Fraunces,Georgia,serif;margin:6px 0}.sc .r{font-size:18px;margin:4px 0}.sc .r em{font-style:normal;font-weight:800;color:#0b6b3a;background:#dff5ec;padding:2px 8px;border-radius:3px 10px 3px 10px}
.sc .m{font-size:15px;color:#3b5257;margin:8px 0 4px}.sc .s{font-size:12px;color:#7a8a8e;margin:0}
.ring{position:absolute;width:60px;height:60px;margin:-30px 0 0 -30px;border:3px solid #1d6fd6;border-radius:50%%;opacity:0}
.chip{position:absolute;left:24px;bottom:24px;padding:12px 18px;background:#fff;border-left:5px solid #f08a24;border-radius:3px 14px 14px 3px;font:800 18px Manrope,sans-serif;color:#06343c;box-shadow:0 10px 24px -10px rgba(0,0,0,.4);opacity:0}
.cr{position:absolute;right:10px;bottom:6px;font:11px Manrope,sans-serif;color:#7a8a8e}
</style></head><body><div class="wave"></div><img class="logo" src="logo.webp"><div class="txt"><div class="k">DipMapper</div><h1>%s</h1><p>%s</p><div class="num">%s</div></div>
<div class="win"><div class="bar"><i></i><i></i><i></i><b>%s</b></div><div class="map"><svg viewBox="0 0 1080 796">%s</svg>%s%s%s<div class="chip">Eat, drink, stay &amp; explore</div><div class="cr">Map data © OpenStreetMap contributors · EEA</div></div></div>
<script src="anim.js"></script><script>var base=setT;setT=function(t,D){base(t,D);var f=t/D;
document.querySelectorAll('.p').forEach(function(e){var d=+e.style.getPropertyValue('--d');e.style.opacity=ease((f-0.08-d*0.22)/0.06)});
document.querySelectorAll('.q').forEach(function(e){var d=+e.style.getPropertyValue('--d'),a=ease((f-0.32-d*0.12)/0.06);e.style.opacity=a;e.style.transform='scale('+(0.4+0.6*a)+')'});
var r=document.querySelector('.ring'),c=document.querySelector('.sc'),a=ease((f-0.48)/0.08);if(c){c.style.opacity=a;c.style.transform='translateY('+(20*(1-a))+'px)'}
if(r){var k=((f-0.46)*3)%%1;r.style.opacity=f>0.46?0.8*(1-k):0;r.style.transform='scale('+(0.6+1.4*k)+')'}
var ch=document.querySelector('.chip'),b=ease((f-0.70)/0.05);ch.style.opacity=document.querySelector('.e')?b:0;
document.querySelectorAll('.e').forEach(function(e){var d=+e.style.getPropertyValue('--d');e.style.opacity=ease((f-0.74-d*0.12)/0.05)});}</script></body></html>''' % (t, ptxt, num, u, lakes, lab, dots, cardh))

def todo_scene(H, card):
    """Things to do, drawn from picks.json: every ranked experience as a dot on the world, then the top three in season."""
    P = json.load(open(os.path.join(R, 'picks.json'), encoding='utf8'))
    mon = time.strftime('%b')
    def ok(p): return p.get('se') == 'All year' or mon in str(p.get('se', '')) or mon in str(p.get('m', ''))
    top = sorted(P, key=lambda p: -float(p.get('s') or 0))
    top = [p for p in top if ok(p)][:3] or top[:3]
    W_, H_ = 1080, 796
    dots = ''.join('<i style="left:%.0fpx;top:%.0fpx;--d:%.3f"></i>' % ((float(p['lo']) + 180) / 360 * W_, (90 - float(p['la'])) / 180 * H_ * 0.92 + 20, i / len(P)) for i, p in enumerate(P) if p.get('la') not in (None, '', 'None'))
    cards_h = ''.join('<div class="rc" style="--k:%d"><b>#%d</b><div><small>%s · %s</small><h4>%s</h4><p>%s</p></div></div>' % (i, i + 1, html.escape(p.get('a', '')), html.escape(p.get('c', '')), html.escape(p['n']), html.escape(str(p.get('se') or ''))) for i, p in enumerate(top))
    t, ptxt, u, num = card
    open(os.path.join(H, 'todo.html'), 'w').write('''<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="base.css"><style>
.wm{position:relative;width:1080px;height:796px;background:#0d3b44;overflow:hidden}.wm img.l{position:absolute;left:0;top:20px;width:1080px;height:732px;opacity:.28;filter:brightness(2.2)}
.wm i{position:absolute;width:7px;height:7px;margin:-3px;border-radius:50%%;background:#ffc15a;box-shadow:0 0 8px #ffc15a;opacity:0}
.rs{position:absolute;right:26px;top:26px;width:440px;display:flex;flex-direction:column;gap:14px}
.rc{display:flex;gap:14px;align-items:flex-start;background:#fff;border-radius:6px 22px 6px 22px;padding:16px 18px;box-shadow:0 20px 40px -14px rgba(0,0,0,.5);opacity:0;font-family:Manrope,sans-serif;color:#06343c}
.rc b{font:800 22px Manrope,sans-serif;background:#ffc15a;color:#3a2600;border-radius:4px 12px 4px 12px;padding:6px 10px}.rc small{font-size:14px;color:#0b6e7f;font-weight:700;text-transform:uppercase;letter-spacing:.04em}
.rc h4{font:700 24px/1.2 Fraunces,Georgia,serif;margin:4px 0}.rc p{margin:0;font-size:15px;color:#3b5257!important}
</style></head><body><div class="wave"></div><img class="logo" src="logo.webp"><div class="txt"><div class="k">DipMapper</div><h1>%s</h1><p>%s</p><div class="num">%s</div></div>
<div class="win"><div class="bar"><i></i><i></i><i></i><b>%s</b></div><div class="wm"><img class="l" src="land-110m.svg">%s<div class="rs">%s</div></div></div>
<script src="anim.js"></script><script>var base=setT;setT=function(t,D){base(t,D);var f=t/D;
document.querySelectorAll('.wm i').forEach(function(e){e.style.opacity=ease((f-0.06-(+e.style.getPropertyValue('--d'))*0.4)/0.05)});
document.querySelectorAll('.rc').forEach(function(e){var k=+e.style.getPropertyValue('--k'),a=ease((f-0.5-k*0.09)/0.08);e.style.opacity=a;e.style.transform='translateX('+(60*(1-a))+'px)'});}</script></body></html>''' % (t, ptxt, num, u, dots, cards_h))

def need(mod, pkg):
    try: __import__(mod)
    except ImportError: subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', pkg] + (['--break-system-packages'] if sys.version_info >= (3, 11) else []), check=True)

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def translate_path(self, path):
        p = super().translate_path(path)
        if not os.path.exists(p) and os.path.exists(p + '.html'): return p + '.html'
        return p
def serve(root):
    h = lambda *a, **k: Q(*a, directory=root, **k)
    s = socketserver.ThreadingTCPServer(('127.0.0.1', 0), h); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s, s.server_address[1]

def build(force=False):
    mp = os.path.join(R, 'media', 'explainer.json')
    meta = json.load(open(mp, encoding='utf8')) if os.path.exists(mp) else {}
    sig = signature(); why = major(meta.get('sig'), sig)
    age = (time.time() - time.mktime(time.strptime(meta['date'], '%Y-%m-%d'))) / 86400 if meta.get('date') else 999
    if not force and meta.get('refilm') and os.environ.get('GITHUB_ACTIONS'): why = 'first filming with the live map tiles, photos and weather'; force = True
    if not force:
        if not why: print('video: up to date (no major change)'); return []
        if age < 30: print('video: %s, but the video is only %d days old – next check tomorrow' % (why, age)); return []
    print('video: rebuilding (%s)' % (why or 'forced'))
    for m, p in (('kokoro_onnx', 'kokoro-onnx'), ('soundfile', 'soundfile'), ('playwright', 'playwright'), ('numpy', 'numpy'), ('PIL', 'pillow')): need(m, p)
    if not shutil.which('ffmpeg'): subprocess.run(['sudo', 'apt-get', 'install', '-y', '-q', 'ffmpeg'], stdout=subprocess.DEVNULL)
    if not shutil.which('ffmpeg'): raise RuntimeError('ffmpeg not available')
    import numpy as np, soundfile as sf
    from kokoro_onnx import Kokoro
    from playwright.sync_api import sync_playwright
    cache = os.path.expanduser('~/.cache/dm-video'); os.makedirs(cache, exist_ok=True)
    for f, n in (('kokoro-v1.0.onnx', 'kokoro.onnx'), ('voices-v1.0.bin', 'voices.bin')):
        if not os.path.exists(os.path.join(cache, n)): urllib.request.urlretrieve(MODEL + f, os.path.join(cache, n))
    W = tempfile.mkdtemp(prefix='dmvid-'); H = os.path.join(W, 'h'); os.makedirs(H); os.makedirs(os.path.join(W, 'v'))
    c = sig['counts']; spoken, written, cards = script(c)
    # 1. voices
    k = Kokoro(os.path.join(cache, 'kokoro.onnx'), os.path.join(cache, 'voices.bin')); D = []
    for i, (v, t) in enumerate(spoken):
        a, sr = k.create(t, voice=v, speed=1.0, lang='en-us' if v.startswith('a') else 'en-gb'); sf.write(os.path.join(W, 's%d.wav' % i), a, sr); D.append(len(a) / sr)
    LEN = [d + 0.9 for d in D]; LEN[0] += 0.4; LEN[7] += 1.2
    # 2. assets
    for f in glob.glob(os.path.join(HERE, '*')): shutil.copy(f, H)
    for f in glob.glob(os.path.join(R, 'fonts', '*.woff2')): shutil.copy(f, H)
    shutil.copy(os.path.join(R, 'img', 'land-110m.svg'), H)
    shutil.copy(sorted(glob.glob(os.path.join(R, 'img', 'logo25-*.webp')))[0], os.path.join(H, 'logo.webp'))
    pts = []
    for f in glob.glob(os.path.join(R, 'sx', 'm-atlasworld-*.json'))[:1]: pts += [[round(p[1], 2), round(p[2], 2), 0] for p in json.load(open(f))['pts']]
    for f in glob.glob(os.path.join(R, 'sx', 'm-ramsar-*.json'))[:1]: pts += [[round(p[1], 2), round(p[2], 2), 1] for p in json.load(open(f))['pts']]
    pts += [[round(p['la'], 2), round(p['lo'], 2), 2] for p in json.load(open(os.path.join(R, 'picks.json')))]
    import random; random.Random(3).shuffle(pts)
    open(os.path.join(H, 'pts.js'), 'w').write('var PTS=' + json.dumps(pts) + ';')
    def page(n, t, p, u, num):
        return ('<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="base.css"></head><body><div class="wave"></div><img class="logo" src="logo.webp">'
                '<div class="txt"><div class="k">DipMapper</div><h1>%s</h1><p>%s</p><div class="num">%s</div></div><div class="win"><div class="bar"><i></i><i></i><i></i><b>%s</b></div>'
                '<img src="%s.jpg"></div><script src="anim.js"></script></body></html>') % (t, p, num, u, n)
    for n, (t, p, u, num) in cards.items(): open(os.path.join(H, n + '.html'), 'w').write(page(n, t, p, u, num))
    live_scene(H, cards['live'])
    todo_scene(H, cards['todo'])
    open(os.path.join(H, 'six.html'), 'w').write('<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="base.css"></head><body><div class="wave"></div><img class="logo" src="logo.webp"><div class="txt"><div class="k">DipMapper</div><h1>Sea life, fishing, wind &amp; waves</h1><p>Whales, coral spawning and seal pups month by month. Fishing licences in %d countries. Wind, waves and schools for sailors, kiters and surfers.</p><div class="num">The seasons of the water</div></div><div class="two"><div class="win"><div class="bar"><i></i><i></i><i></i><b>dipmapper.com/wildlife-calendar</b></div><img src="sealife.jpg"></div><div class="win"><div class="bar"><i></i><i></i><i></i><b>dipmapper.com/fishing</b></div><img src="fishing.jpg"></div></div><script src="anim.js"></script></body></html>' % c['licence_countries'])
    open(os.path.join(H, 'end.html'), 'w').write('<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="base.css"><style>.c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}.c img{height:120px;filter:brightness(0) invert(1)}.c h1{font-size:96px;margin:40px 0 10px}.c p{font-size:36px}.u{margin-top:40px;font:800 54px Manrope;color:#7ee0d6}.src{margin-top:70px;font-size:20px!important;color:#9fc7c2;letter-spacing:.02em}</style></head><body><div class="wave"></div><div class="c"><img src="logo.webp"><h1>Find your next swim</h1><p>Water intelligence – free, on any phone.</p><div class="u">dipmapper.com</div><p class="src">Bathing-water ratings: European Environment Agency · Map data: OpenStreetMap contributors · Forecasts: MET Norway and NOAA</p></div><script src="anim.js"></script></body></html>')
    site, sp = serve(R); hs, hp = serve(H)
    BM = os.environ.get('DM_VIDEO_BASEMAP', '')
    if BM and os.path.exists(os.path.join(BM, 'land.json')):
        for f in ('land.json', 'lakes.json'): shutil.copy(os.path.join(BM, f), H)
        bu = 'http://127.0.0.1:%d/' % hp
        STY = json.dumps({'version': 8, 'sources': {'land': {'type': 'geojson', 'data': bu + 'land.json'}, 'lakes': {'type': 'geojson', 'data': bu + 'lakes.json'}},
                          'layers': [{'id': 'bg', 'type': 'background', 'paint': {'background-color': '#a9d3e3'}}, {'id': 'land', 'type': 'fill', 'source': 'land', 'paint': {'fill-color': '#eef0e6'}},
                                     {'id': 'lakes', 'type': 'fill', 'source': 'lakes', 'paint': {'fill-color': '#a9d3e3'}}, {'id': 'shore', 'type': 'line', 'source': 'lakes', 'paint': {'line-color': '#8cc2d6', 'line-width': 1}}]})
    else: STY = json.dumps({'version': 8, 'sources': {}, 'layers': [{'id': 'bg', 'type': 'background', 'paint': {'background-color': '#bfe3ee'}}]})
    try:
        with sync_playwright() as p:
            try: b = p.chromium.launch()
            except Exception: b = p.chromium.launch(channel='chrome')
            # 3. film the real pages (live data services are left out; nothing is mocked into them)
            ctx = b.new_context(viewport={'width': 1600, 'height': 1000}, service_workers='block')
            ctx.add_init_script("localStorage.setItem('dm_loc',JSON.stringify({la:47.2698,lo:8.6436,name:'Meilen',t:Date.now()}));localStorage.setItem('dm_consent','no');localStorage.setItem('dm_tour_done','1')")
            if not os.environ.get('GITHUB_ACTIONS'):  # offline (local test): a real-looking base map from a local land and lakes outline, external services left out
                ctx.route('https://tiles.openfreemap.org/styles/**', lambda r: r.fulfill(status=200, content_type='application/json', body=STY, headers={'access-control-allow-origin': '*'}))
                ctx.route(lambda u: not u.startswith('http://127.0.0.1') and 'openfreemap.org/styles' not in u, lambda r: r.abort())
            # in the nightly job the real map tiles, today's weather and the water temperatures are filmed as they are
            pg = ctx.new_page(); base = 'http://127.0.0.1:%d' % sp
            def go(path, wait=4000):
                pg.goto(base + path); pg.wait_for_timeout(wait)
                try: pg.click('text=No thanks', timeout=800)
                except Exception: pass
                pg.evaluate("document.querySelectorAll('.dmCk,.dmConsent,#dmCons,[class*=onsent]').forEach(e=>e.remove());[...document.querySelectorAll('body *')].filter(e=>[...e.childNodes].some(n=>n.nodeType===3&&/unavailable/i.test(n.textContent))).forEach(e=>e.style.visibility='hidden')")
            def shot(n, sel=None, top=0):
                if sel: pg.evaluate("(s)=>{const e=document.querySelector(s);if(e)window.scrollTo(0,e.getBoundingClientRect().top+scrollY-%d)}" % top, sel); pg.wait_for_timeout(1800)
                pg.screenshot(path=os.path.join(H, n + '.jpg'), type='jpeg', quality=92)
            for path, n, sel, top in (('/waterfront-towns', 'towns', '.dmIntro', 30), ('/pick-dive-koh-tao', 'dive', '.dmDiveC', 20),
                                      ('/wildlife-calendar', 'sealife', '.dxS', 20), ('/fishing', 'fishing', '.dmIntro', 20), ('/town-barcelona', 'onto', '.dmOnto', 20)):
                go(path); shot(n, sel, top)
            ctx.close()
            # 4. animate every scene into its own file
            pg = b.new_page(viewport={'width': 1920, 'height': 1080})
            for i, n in enumerate(SCENES):
                pg.goto('http://127.0.0.1:%d/%s.html' % (hp, n)); pg.wait_for_timeout(800)
                if n == 'intro': pg.evaluate('window.setT=function(t,D){draw(t);document.body.style.opacity=Math.min(1,(D-t)/0.35)}')
                out = os.path.join(W, 'v', '%02d.mp4' % i)
                ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30', out], stdin=subprocess.PIPE)
                for f in range(int(round(LEN[i] * 30))):
                    pg.evaluate('setT(%f,%f)' % (f / 30, LEN[i])); ff.stdin.write(pg.screenshot(type='jpeg', quality=90))
                ff.stdin.close(); ff.wait()
                if ff.returncode: raise RuntimeError('ffmpeg failed on ' + n)
            pg.screenshot  # keep
            pg.goto('http://127.0.0.1:%d/intro.html' % hp); pg.wait_for_timeout(800); pg.evaluate('draw(7)')
            pg.screenshot(path=os.path.join(W, 'poster.png'))
            b.close()
    finally:
        site.shutdown(); hs.shutdown()
    # 5. sound: voices over a soft pad that ducks under the speech
    SR = 24000; T = sum(LEN); N = int(T * SR); t = np.arange(N) / SR
    # 24.9.53: beach music – the sea breathing in slow waves, under a relaxed plucked-guitar pattern; quiet, well below the voices
    rng = np.random.default_rng(7)
    wn = rng.standard_normal(N); k1 = int(SR / 900); sea = np.convolve(wn, np.ones(k1) / k1, 'same'); sea = np.convolve(sea, np.ones(k1) / k1, 'same')
    swell = 0.35 + 0.65 * (0.5 - 0.5 * np.cos(2 * np.pi * t / 9.0)) ** 2
    sea = sea / (np.abs(sea).max() or 1) * swell
    def pluck(f, dur):
        n = int(SR * dur); per = max(2, int(SR / f)); buf = rng.uniform(-1, 1, per); out = np.zeros(n)
        for q in range(n):
            out[q] = buf[q % per]; buf[q % per] = 0.5 * (buf[q % per] + buf[(q + 1) % per]) * 0.996
        return out * np.exp(-np.arange(n) / (SR * 0.9))
    gtr = np.zeros(N); beat = 60 / 84.0
    prog = [[196.0, 246.94, 293.66, 392.0], [164.81, 196.0, 246.94, 329.63], [130.81, 164.81, 196.0, 261.63], [146.83, 185.0, 220.0, 293.66]]   # G – Em – C – D
    cache = {}; pat = [0, 2, 1, 3, 2, 1]
    for bar in range(int(T / (beat * 6)) + 1):
        ch_ = prog[bar % 4]
        for s_ in range(6):
            t0 = (bar * 6 + s_) * beat
            if t0 >= T: break
            f = ch_[pat[s_]] if s_ else ch_[0] / 2
            if f not in cache: cache[f] = pluck(f, 2.2)
            a = cache[f]; o = int(t0 * SR); e = min(N, o + len(a)); gtr[o:e] += a[:e - o] * (0.9 if s_ == 0 else 0.55)
    k2 = int(SR / 2500); gtr = np.convolve(gtr, np.ones(k2) / k2, 'same')
    pad = 0.55 * gtr / (np.abs(gtr).max() or 1) + 0.45 * sea
    pad /= np.abs(pad).max(); pad *= 0.1 * np.minimum(1, np.minimum(t / 3, (T - t) / 4))
    vo = np.zeros(N); st = 0; starts = []
    for i, L in enumerate(LEN):
        a, sr = sf.read(os.path.join(W, 's%d.wav' % i)); off = int((st + 0.4 + (0.4 if i == 0 else 0)) * SR)
        vo[off:off + len(a)] += a[:max(0, N - off)]; starts.append((st + 0.4 + (0.4 if i == 0 else 0), len(a) / SR)); st += L
    env = np.convolve((np.abs(vo) > 0.01).astype(float), np.ones(int(0.3 * SR)) / (0.3 * SR), 'same')
    mix = vo * 0.92 + pad * (1 - 0.7 * np.clip(env * 3, 0, 1)); mix /= max(1, np.abs(mix).max() / 0.95)
    sf.write(os.path.join(W, 'mix.wav'), mix, SR)
    # 6. join, encode, captions
    open(os.path.join(W, 'list.txt'), 'w').write(''.join("file '%s'\n" % os.path.join(W, 'v', '%02d.mp4' % i) for i in range(8)))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(W, 'list.txt'), '-c', 'copy', os.path.join(W, 'silent.mp4')], check=True)
    tmp = os.path.join(W, 'final.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(W, 'silent.mp4'), '-i', os.path.join(W, 'mix.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '29',
                    '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '112k', '-shortest', tmp], check=True)
    if os.path.getsize(tmp) > 20e6: raise RuntimeError('video larger than 20 MB – kept the old one')
    def ts(x): return '%02d:%02d:%06.3f' % (int(x // 3600), int(x % 3600 // 60), x % 60)
    vt = ['WEBVTT', '']; n = 1
    for (s0, d), txt in zip(starts, written):
        parts = re.split(r'(?<=[.?:!])\s+', txt); tot = sum(len(p) for p in parts); cur = s0
        for p in parts:
            e = cur + d * len(p) / tot; vt += [str(n), '%s --> %s' % (ts(cur), ts(e)), p, '']; n += 1; cur = e
    md = os.path.join(R, 'media'); os.makedirs(md, exist_ok=True)
    shutil.move(tmp, os.path.join(md, 'dipmapper-explainer.mp4'))
    open(os.path.join(md, 'dipmapper-explainer.en.vtt'), 'w', encoding='utf8').write('\n'.join(vt))
    from PIL import Image
    Image.open(os.path.join(W, 'poster.png')).convert('RGB').resize((1280, 720)).save(os.path.join(md, 'dipmapper-explainer.jpg'), quality=84)
    secs = int(round(T)); cum = 0; chs = []
    for name, L in zip(CHAP, LEN): chs.append([name, round(cum, 1), round(cum + L, 1)]); cum += L
    meta.pop('refilm', None)
    meta.update({'title': 'DipMapper in %d seconds – water worth the trip' % secs, 'date': time.strftime('%Y-%m-%d'), 'iso': 'PT%dM%dS' % (secs // 60, secs % 60) if secs >= 60 else 'PT%dS' % secs,
                 'len': '%d:%02d' % (secs // 60, secs % 60), 'len_words': '%d seconds' % secs, 'secs': secs, 'transcript': '\n\n'.join(written), 'chapters': chs, 'sig': sig,
                 'description': 'What DipMapper does: the live map of swim spots with weather, water temperature and water quality; %s hand-picked water experiences; beach towns, lake baths and fish restaurants; seven-day dive conditions; the sea-life calendar, fishing rules and wind sports – all connected.' % format(c['experiences'], ',')})
    json.dump(meta, open(mp, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    shutil.rmtree(W, ignore_errors=True)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import video_embed; video_embed.R = R; ch = video_embed.run()
    print('video: rebuilt, %d s, %.1f MB' % (secs, os.path.getsize(os.path.join(md, 'dipmapper-explainer.mp4')) / 1e6))
    return ['media'] + ch

def run(force=False):
    try: return build(force)
    except Exception as e: print('video: not rebuilt –', str(e)[:200]); return []

if __name__ == '__main__':
    if '--check' in sys.argv: print(signature(), major(json.load(open(os.path.join(R, 'media', 'explainer.json'))).get('sig'), signature()) or 'no major change')
    else: run('--force' in sys.argv)
