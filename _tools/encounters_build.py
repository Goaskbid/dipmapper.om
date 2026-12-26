"""DipMapper 24.9.63 – in-water wildlife encounters: data file, hub page, and the links into species and town pages.

Reads the editorial register _tools/encounters/encounters.py and writes:
  water/encounters.json                 – the records (also used by the trip ideas and the destination search)
  sx/m-encounters.json                  – points for the shared map component
  wildlife-encounters.html              – the hub: map first, filters, one card per encounter, a field guide on ethics
  wildlife-species-*.html               – "Where to meet it in the water" (between <!--dm-enc--> markers)
  town-*.html                           – "In the water with wild animals near here" (within 400 km, same markers)
Idempotent. Usage: python3 _tools/encounters_build.py [repo]"""
import html, json, math, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
P = lambda *a: os.path.join(R, *a)
E = lambda s: html.escape(str(s), quote=True)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'encounters'))
import encounters as REG
MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
MF = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
def ic(n): return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-%s"/></svg>' % n
def km(a, b, c, d):
    p = math.pi / 180; x = math.sin((c - a) * p / 2); y = math.sin((d - b) * p / 2)
    return 12742 * math.asin(math.sqrt(x * x + math.cos(a * p) * math.cos(c * p) * y * y))
FLAG = {'responsible': ('Wild & responsible', '#2b8a3e', 'leaf', 'Wild animals, regulated, no feeding – the animals choose to stay.'),
        'regulated': ('Wild, permits & limits', '#1971c2', 'shield', 'Wild animals with permits, quotas or ranger control. Go with a licensed operator.'),
        'debated': ('Wild, but debated', '#e67700', 'alert', 'Legal, but criticised – feeding, crowding or close approach of large whales. Read why before you book.'),
        'restricted': ('Look, don\'t swim', '#c92a2a', 'eye', 'Swimming with the animals is not allowed (or only by special permit). Watch from the boat or the shore.'),
        'captive': ('Captive animals', '#5f3dc4', 'ticket', 'Animals kept in captivity – listed so the difference is clear, never recommended.')}
MODE = {'snorkel': ('Snorkel', 'mask'), 'dive': ('Dive', 'mask'), 'cage': ('Cage', 'shield'), 'boat': ('From the boat', 'boat'), 'swim': ('Swim', 'swim')}
GROUP = [('Whale sharks', ['whale-shark']), ('Manta rays', ['reef-manta-ray', 'giant-manta-ray']), ('Dolphins', ['dusky-dolphin', 'common-bottlenose-dolphin', 'spinner-dolphin', 'hectors-dolphin', 'common-dolphin']),
         ('Whales', ['humpback-whale', 'killer-whale', 'minke-whale', 'blue-whale', 'sperm-whale', 'gray-whale']), ('Seals & sea lions', ['california-sea-lion', 'gray-seal', 'cape-fur-seal', 'australian-sea-lion', 'nz-fur-seal']),
         ('Turtles', ['green-turtle', 'hawksbill-turtle', 'loggerhead-turtle']), ('Manatees & dugongs', ['florida-manatee', 'dugong'])]
def group_of(e):
    if e['mode'] == ['cage'] or (not e['species'] and 'dive' in e['mode']): return 'Sharks'
    for g, ids in GROUP:
        if e['species'] and e['species'][0] in ids: return g
    return 'Sharks' if 'shark' in e['id'] or 'hammerhead' in e['id'] or 'thresher' in e['id'] else 'Other'
def months(ms):
    if not ms: return 'not currently possible'
    if len(ms) == 12: return 'all year'
    # contiguous wrap-around range
    s = sorted(ms); runs = []; cur = [s[0]]
    for m in s[1:]:
        if m == cur[-1] + 1: cur.append(m)
        else: runs.append(cur); cur = [m]
    runs.append(cur)
    if len(runs) > 1 and runs[0][0] == 1 and runs[-1][-1] == 12: runs = [runs[-1] + runs[0]] + runs[1:-1]
    return ', '.join(MF[r[0] - 1] + ('–' + MF[r[-1] - 1] if len(r) > 1 else '') for r in runs)
def mbar(ms):
    return '<span class="enM" aria-label="Months: %s">%s</span>' % (E(months(ms)), ''.join('<i class="%s">%s</i>' % ('on' if i + 1 in ms else '', MN[i][0]) for i in range(12)))

def card(e, sp_names):
    f = FLAG[e['flag']]; g = group_of(e)
    sp = ''.join('<a href="/wildlife-species-%s">%s</a>' % (s, E(sp_names.get(s, s.replace('-', ' ')))) for s in e['species'] if s in sp_names)
    modes = ' · '.join(MODE[m][0] for m in e['mode'])
    trip = json.dumps([[e['name'], '/wildlife-encounters#' + e['id'], e['la'], e['lo']]]) if e['cc'] else ''
    return ('<article class="hlC enC fl-%s" id="%s" data-la="%s" data-lo="%s" data-g="%s" data-f="%s" data-m="%s" data-mo="%s">'
            '<div class="enTop"><span class="enFlag" style="--c:%s">%s %s</span><span class="enLvl">%s</span></div>'
            '<h3>%s</h3><small class="kind">%s · %s</small>%s'
            '<p>%s</p><p class="enRule">%s <b>Rules that matter:</b> %s</p>'
            '<p class="enMeta">%s <span>%s</span> · %s <span>Regulated by %s</span></p>%s%s</article>') % (
        e['flag'], e['id'], e['la'], e['lo'], E(g), e['flag'], ' '.join(e['mode']), ' '.join(map(str, e['months'])),
        f[1], ic(f[2]), E(f[0]), E({'easy': 'Easy – confident swimmers', 'moderate': 'Moderate – open water', 'advanced': 'Advanced – experienced divers'}[e['level']]),
        E(e['name']), E(g if e['wild'] else 'Captive'), E(e['place']), mbar(e['months']),
        E(e['text']), ic('shield'), E(e['rules']), ic('calendar'), E(months(e['months'])), ic('compass'), E(e['authority']),
        ('<p class="enSp">%s Species: %s</p>' % (ic('binoculars'), sp)) if sp else '',
        ('<p class="hlL"><button type="button" class="dmTrip dsrTrip" data-trip-items="%s">%s Add to my trip</button> <a href="https://www.openstreetmap.org/?mlat=%s&mlon=%s#map=9/%s/%s" target="_blank" rel="noopener">%s Map</a></p>' % (E(trip), ic('plus'), e['la'], e['lo'], e['la'], e['lo'], ic('pin'))) if trip else '')

def hub(es, sp_names, template):
    s = open(template, encoding='utf8').read()
    i = s.find('<main'); j = s.find('</main>') + 7
    head, foot = s[:i], s[j:]
    title = 'Swim with wild animals: whale sharks, mantas, dolphins, whales, seals and turtles | DipMapper'
    desc = 'Where you can swim, snorkel or dive with whale sharks, manta rays, dolphins, whales, seals, sharks, turtles and manatees worldwide – the months, the rules, and an honest flag for every encounter.'
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % E(title), head, flags=re.S)
    for pat, val in ((r'(<meta name="description" content=")[^"]*', desc), (r'(<meta property="og:title" content=")[^"]*', title), (r'(<meta property="og:description" content=")[^"]*', desc),
                     (r'(<meta name="twitter:title" content=")[^"]*', title), (r'(<meta name="twitter:description" content=")[^"]*', desc)):
        head = re.sub(pat, lambda m: m.group(1) + E(val), head, count=1)
    head = head.replace('https://dipmapper.com/night-sky"', 'https://dipmapper.com/wildlife-encounters"')
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
    head = re.sub(r'<section class="thero.*?</section>', lambda _m: '<section class="thero dmPH dmPHx" data-heroph="whale shark snorkeling|manta ray diving|snorkeling with sea turtle"><div class="wrap"><nav class="dmCrumb" aria-label="Breadcrumb"><a href="/">DipMapper</a> › <a href="/wildlife-calendar">Sea life</a> › In the water with wild animals</nav><p class="eyebrow">DipMapper</p><h1>Swim with wild animals: where, when and how to do it right</h1><p class="lede">Whale sharks, manta rays, dolphins, whales, seals, sharks, turtles and manatees – the places where you can be in the water with them, the months, the rules and an honest flag for every encounter.</p></div></section>', head, count=1, flags=re.S)
    ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'In-water wildlife encounters', 'numberOfItems': len(es),
          'itemListElement': [{'@type': 'ListItem', 'position': n + 1, 'name': e['name'], 'url': 'https://dipmapper.com/wildlife-encounters#' + e['id']} for n, e in enumerate(es)]}
    head = head.replace('</head>', '<script type="application/ld+json">%s</script></head>' % json.dumps(ld, ensure_ascii=False), 1)
    groups = []
    for g in ['Whale sharks', 'Manta rays', 'Dolphins', 'Whales', 'Seals & sea lions', 'Sharks', 'Turtles', 'Manatees & dugongs']:
        n = sum(1 for e in es if group_of(e) == g)
        if n: groups.append((g, n))
    chips = ''.join('<button type="button" data-g="%s" aria-pressed="false">%s <b>%d</b></button>' % (E(g), E(g), n) for g, n in groups)
    fchips = ''.join('<button type="button" data-f="%s" aria-pressed="false" style="--c:%s">%s %s</button>' % (k, v[1], ic(v[2]), E(v[0])) for k, v in FLAG.items())
    mchips = ''.join('<option value="%d">%s</option>' % (i + 1, MF[i]) for i in range(12))
    body = ''.join(card(e, sp_names) for e in es)
    import dmchart, datetime
    mc = [sum(1 for e in es if e['wild'] and e['flag'] not in ('restricted', 'captive') and (i + 1) in e['months']) for i in range(12)]
    gc = sorted(groups, key=lambda z: -z[1])
    charts = '<div class="dmChRow">%s%s</div>' % (
        dmchart.box('How many encounters are in season, month by month', dmchart.months(mc, 'Encounters in season per month', now=datetime.date.today().month - 1), 'Wild encounters only, without look-don\'t-swim and captive ones.'),
        dmchart.box('Encounters by animal', dmchart.ranked(gc, 'Encounters by animal', n=10, color='#1971c2')))
    n_wild = sum(1 for e in es if e['wild'])
    intro = ('<section class="enIntro"><h2>%s How to choose an encounter you will not regret</h2>'
             '<p>Swimming beside a whale shark or a manta ray is one of the great experiences on Earth, and it is also where tourism can quietly harm the animals it depends on. The difference is rarely the place – it is how the encounter works. Three questions sort most of it out.</p>'
             '<h3>Are the animals there on their own?</h3><p>Whale sharks at Ningaloo, Donsol or Isla Mujeres come for natural plankton blooms; at Oslob and under the fishing platforms of Cenderawasih they come because they are fed. Feeding makes sightings almost certain, but it changes when and where the animals feed, brings them into propeller range, and teaches wild animals to approach boats. We mark every fed encounter as <b>debated</b>, explain why, and never hide it.</p>'
             '<h3>Who limits the numbers?</h3><p>The best sites limit boats, swimmers per animal and time in the water – Ningaloo\'s licensed fleet, Hanifaru\'s rangers (diving there has been banned since 2012), the Galápagos naturalist guides. Where an authority runs a permit system we name it on the card, so you can check that your operator holds one.</p>'
             '<h3>Is swimming even allowed?</h3><p>In Hawaii it is illegal to swim within 50 yards of spinner dolphins; in Sri Lanka and the Azores swimming with whales is not permitted; Guadalupe Island closed its famous white-shark cage diving in 2023. These are marked <b>look, don\'t swim</b> – the encounter is from the boat or the shore, and operators who offer more are breaking the law.</p>'
             '<h3>Good manners in the water</h3><ul><li>Let the animal come to you; never chase, block its path or swim between a mother and calf.</li><li>Never touch – it strips the protective mucus of rays and sharks and stresses mammals.</li><li>No flash photography near eyes, and no scuba where only snorkelling is allowed.</li><li>Use reef-safe sunscreen or a long-sleeved suit; many reserves ban ordinary sunscreen.</li><li>Leave when the animal leaves.</li></ul></section>') % ic('compass')
    main = ('<main id="main" class="shell article dmWideM"><div class="dmWideW">'
            '<section class="dmTabMap" data-src="/sx/m-encounters.json" aria-label="Map of in-water wildlife encounters"><div class="tmHd"><h2>%s Where you can be in the water with them</h2><p>Every encounter on one map – tap a dot for its card.</p></div><div class="tmMap" role="region" aria-label="Map of encounters"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>'
            ''
            ''
            '<p class="enLead">%d encounters with whale sharks, manta rays, dolphins, whales, seals, sharks, turtles and manatees – %d of them with wild animals. Each card tells you the months, how you meet the animals (snorkel, dive, cage or from the boat), who regulates it, the rules that matter and an honest flag: responsible, regulated, debated, look-don\'t-swim or captive.</p>'
            '<div class="enBar" role="group" aria-label="Filter encounters"><div class="enRow">%s</div><div class="enRow">%s</div><label class="enMo">%s In <select id="enMonth"><option value="">any month</option>%s</select></label><span class="enCount" aria-live="polite"></span></div>'
            '%s<div class="enList">%s</div>%s'
            '<p class="skC">Seasons are the usual months reported by the managing authorities and long-running operators; animals are wild and never guaranteed. Rules change – check the authority named on each card before you travel. No operator pays to be listed, and none is named.</p>'
            '</div></main>') % (ic('map'), len(es), n_wild, chips, fchips, ic('calendar'), mchips, charts, body, intro)
    js = ('<script>(function(){var D=document,st={g:"",f:"",m:""};function upd(){var n=0;D.querySelectorAll(".enC").forEach(function(c){var ok=(!st.g||c.dataset.g===st.g)&&(!st.f||c.dataset.f===st.f)&&(!st.m||(" "+c.dataset.mo+" ").indexOf(" "+st.m+" ")>=0);c.hidden=!ok;if(ok)n++});'
          'var e=D.querySelector(".enCount");if(e)e.textContent=n+" shown"}D.querySelectorAll(".enBar button").forEach(function(b){b.addEventListener("click",function(){var k=b.dataset.g!==undefined?"g":"f",v=b.dataset[k];st[k]=st[k]===v?"":v;'
          'D.querySelectorAll(".enBar button[data-"+k+"]").forEach(function(x){x.setAttribute("aria-pressed",x.dataset[k]===st[k]?"true":"false")});upd()})});var s=D.getElementById("enMonth");if(s)s.addEventListener("change",function(){st.m=s.value;upd()});upd()})();</script>')
    foot = foot.replace('</body>', js + '</body>', 1)
    return head + main + foot

def put(path, block, anchor_rx):
    s = open(path, encoding='utf8').read()
    s2 = re.sub(r'<!--dm-enc-->.*?<!--/dm-enc-->', '', s, flags=re.S)
    if block:
        m = re.search(anchor_rx, s2)
        if not m: return False
        k = m.start()
        for mk in re.finditer(r'<!--(dm-[a-z]+)-->', s2[:k]):   # never inside another generator's block
            if s2.find('<!--/%s-->' % mk.group(1), mk.end()) >= k: k = mk.start(); break
        s2 = s2[:k] + block + s2[k:]
    if s2 != s: open(path, 'w', encoding='utf8').write(s2); return True
    return False

def mini(e, d=None):
    f = FLAG[e['flag']]
    return '<li class="enMini" data-la="%s" data-lo="%s"><a href="/wildlife-encounters#%s"><span class="enFlag" style="--c:%s">%s %s</span><b>%s</b><small>%s%s · %s</small></a></li>' % (
        e['la'], e['lo'], e['id'], f[1], ic(f[2]), E(f[0]), E(e['name']), E(e['place']), (' · %d km' % round(d)) if d is not None else '', E(months(e['months'])))

def run():
    es = REG.E
    sp_names = {}
    for f in os.listdir(R):
        m = re.match(r'wildlife-species-(.+)\.html$', f)
        if m:
            h = re.search(r'<h1[^>]*>(.*?)</h1>', open(P(f), encoding='utf8').read(), re.S)
            sp_names[m.group(1)] = re.sub(r'<[^>]+>', '', h.group(1)).strip() if h else m.group(1)
    os.makedirs(P('sx'), exist_ok=True)
    json.dump({'built': 'editorial register, reviewed 26 Dec 2026', 'flags': {k: v[0] for k, v in FLAG.items()}, 'items': es}, open(P('water', 'encounters.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    cats = [[k, v[0], v[1], v[2]] for k, v in FLAG.items()]
    pts = [[e['name'], e['la'], e['lo'], '#' + e['id'], e['flag'], FLAG[e['flag']][0], e['months']] for e in es if e['cc']]
    json.dump({'cats': cats, 'pts': pts}, open(P('sx', 'm-encounters.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    ch = ['water/encounters.json', 'sx/m-encounters.json']
    open(P('wildlife-encounters.html'), 'w', encoding='utf8').write(hub(es, sp_names, P('night-sky.html'))); ch.append('wildlife-encounters.html')
    for sid, nm in sp_names.items():
        mine = [e for e in es if sid in e['species']]
        blk = ('<!--dm-enc--><section class="tbox w dmEnc" id="in-the-water" data-dm-section="Where &amp; when"><h2><span class="dmI">%s</span>%s: where to meet it in the water</h2><p>Encounters where you can snorkel, dive or watch from the boat – with the months, the rules and an honest flag.</p><ul class="enMiniL">%s</ul><p><a href="/wildlife-encounters">All in-water encounters</a></p></section><!--/dm-enc-->' % (ic('mask'), E('Where to swim with it'.replace('Where to swim with it', nm.split(':')[0])), ''.join(mini(e) for e in mine))) if mine else ''
        if put(P('wildlife-species-%s.html' % sid), blk, r'<section class="tbox|</main>'): ch.append('wildlife-species-%s.html' % sid)
    towns = json.load(open(P('water', 'kg', 'towns.json'), encoding='utf8'))
    for k, t in towns.items():
        if t.get('la') is None or not os.path.exists(P(k + '.html')): continue
        near = sorted(((km(t['la'], t['lo'], e['la'], e['lo']), e) for e in es if e['cc']), key=lambda x: x[0])
        near = [x for x in near if x[0] <= 400][:6]
        blk = ('<!--dm-enc--><section class="tbox w dmEnc" id="wild-encounters" data-dm-section="Things to do"><h2><span class="dmI">%s</span>In the water with wild animals near %s</h2><p>The nearest encounters with whale sharks, mantas, dolphins, whales, seals, sharks or turtles – how far, when, and how responsible.</p><ul class="enMiniL">%s</ul><p><a href="/wildlife-encounters">All in-water encounters worldwide</a></p></section><!--/dm-enc-->' % (ic('mask'), E(t['name']), ''.join(mini(e, d) for d, e in near))) if near else ''
        if put(P(k + '.html'), blk, r'<!--dm-sky-->|<!--dm-ideas-->|<section class="tbox w dmNearby"|</main>'): ch.append(k + '.html')
    print('encounters: %d records, %d files' % (len(es), len(ch)))
    return ch

if __name__ == '__main__':
    run()
