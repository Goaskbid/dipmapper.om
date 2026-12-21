"""Wildlife calendar: species A–Z and new watching places as picture cards with an in-season verdict (no link lists). Idempotent."""
import re, json, sys, html, subprocess, os
R = sys.argv[1] if len(sys.argv) > 1 else '.'
P = os.path.join(R, 'wildlife-calendar.html')
s = open(P, encoding='utf-8').read()
d = json.loads(subprocess.check_output(['node', '-e', "global.window={};require(process.argv[1]);process.stdout.write(JSON.stringify(window.DM_WILDLIFE))", os.path.abspath(os.path.join(R, 'wildlife-data.js'))]))
picks = {p['id']: p for p in json.load(open(os.path.join(R, 'picks.json')))}
E_ = lambda x: html.escape(str(x or ''), quote=True)
ICON = {'Whales': 'whale', 'Dolphins': 'dolphin', 'Seals': 'seal', 'Sea lions': 'seal', 'Turtles': 'turtle', 'Sharks': 'shark', 'Rays': 'fish', 'Seabirds': 'bird', 'Penguins': 'bird', 'Coastal fish': 'fish'}
def first(t):
    t = str(t or ''); m = re.match(r'(.+?[.!?])(\s|$)', t); return (m.group(1) if m else t)[:170]
MN = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
def sec(sid):
    i = s.find('id="%s"' % sid); a = s.rfind('<section', 0, i); b = s.find('</section>', i) + 10; return a, b
# species
sp = {x['id']: x for x in d['species']}
enc = d['encounters']
a, b = sec('species-a-z'); old = s[a:b]
if 'dmCards' not in old:
    groups = re.findall(r'<h3>(.*?)</h3><ul[^>]*>(.*?)</ul>', old, re.S)
    out = ['<section class="dmSpAZ" id="species-a-z"><p class="wsLead">Every animal we cover, with a photo, the months it is around and where to go – a green tick means you can see it this month somewhere on our map.</p>']
    n = 0
    for g, ul in groups:
        cards = []
        for href, name in re.findall(r'<a href="(/wildlife-species-[a-z0-9-]+)">(.*?)</a>', ul):
            sid = href.split('wildlife-species-')[1]; x = sp.get(sid, {})
            es = [e for e in enc if sid in (e.get('species_ids') or [])]
            ms = sorted({m for e in es for m in (e.get('months') or [])})
            places = len(es) + (x.get('extra_seasons') or 0)
            gname = re.sub(r'<[^>]+>', '', g).strip()
            cards.append('<li class="dmCard wsC" data-svm="%s"><a href="%s"><div class="dmPh" data-wp="%s"><svg class="dmPhI" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg></div><div class="dmBd"><span class="dmCn">%s%s</span><b>%s</b><p>%s</p><span class="wsV"></span><small class="wsN">%s</small></div></a></li>' % (
                ','.join(str(m - 1) for m in ms), href, E_(x.get('name') or name), ICON.get(gname, 'wave'), E_(gname),
                (' · <i>' + E_(x['scientific_name']) + '</i>') if x.get('scientific_name') else '', name, E_(first(x.get('ecology') or x.get('field_cue'))),
                ('%d watching place%s' % (places, '' if places == 1 else 's')) if places else 'Field guide'))
            n += 1
        out.append('<h3>%s</h3><ul class="dmCards wsG">%s</ul>' % (g, ''.join(cards)))
    out.append('</section>')
    s = s[:a] + ''.join(out) + s[b:]
    print('species cards', n)
# new watching places
a, b = sec('new-places'); old = s[a:b]
if 'wpG' not in old:
    blocks = re.findall(r'<h3>(.*?)</h3><ul[^>]*>(.*?)</ul>', old, re.S)
    out = ['<section class="dmNew54all" id="new-places">']; n = 0
    for h, ul in blocks:
        arts = []
        for li in re.findall(r'<li>(.*?)</li>', ul, re.S):
            m = re.search(r'<a href="/(?:p/)?pick-([a-z0-9-]+)">(.*?)</a>\s*<small>(.*?)</small>', li)
            if not m: continue
            pid, name, sm = m.groups(); p = picks.get(pid, {})
            fl = re.search(r'<img class="fl"[^>]*>', li)
            arts.append('<article class="wpC"><h3><a href="/pick-%s">%s%s</a></h3><p>%s</p>%s</article>' % (
                pid, (fl.group(0) + ' ') if fl else '', name, E_(p.get('sv') or p.get('w') or ''), ('<p class="wpS">' + sm + '</p>') if sm else ''))
            n += 1
        out.append('<h3>%s</h3><div class="wpG">%s</div>' % (h, ''.join(arts)))
    out.append('</section>')
    s = s[:a] + ''.join(out) + s[b:]
    print('place cards', n)
# stat tiles link to their sections
s = s.replace('<div class="stat"><b>65</b><span>species guides</span></div>', '<a class="stat" href="#species-a-z"><b>65</b><span>species guides</span></a>')
s = s.replace('<div class="stat"><b>60</b><span>watching places on the map</span></div>', '<a class="stat" href="#wMap"><b>60</b><span>watching places on the map</span></a>')
s = s.replace('<div class="stat"><b>123</b><span>season windows with a source</span></div>', '<a class="stat" href="#seasons-by-place"><b>123</b><span>season windows with a source</span></a>')
open(P, 'w', encoding='utf-8').write(s)
