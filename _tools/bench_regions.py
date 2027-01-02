"""25.2.1: region by region, like for like. For every peer that covers one region, DipMapper's count in exactly that region,
counted in the same unit (named beaches, bathing places and swim spots), and hand-written entries against hand-picked lists.
Owner, 2 Jan 2027: "in benchmarking also compare per region and curated vs all – apples with apples"."""
import glob, html, json, os, re
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
E = lambda s: html.escape(str(s), quote=True)
def fmt(n): return format(int(n), ',')
GB = set('great-britain scotland wales greater-london greater-manchester hampshire herefordshire hertfordshire isle-of-wight lancashire leicestershire lincolnshire merseyside north-yorkshire northamptonshire northumberland nottinghamshire oxfordshire rutland shropshire somerset south-yorkshire staffordshire suffolk surrey tyne-and-wear warwickshire west-midlands west-sussex west-yorkshire wiltshire worcestershire'.split())
EU = GB | set('''albania alps alsace andalucia andorra aquitaine aragon arnsberg-regbez asturias austria auvergne basse-normandie belarus belgium bosnia-herzegovina bourgogne brandenburg
bretagne bulgaria cantabria castilla-la-mancha castilla-y-leon cataluna centre champagne-ardenne corse croatia cyprus denmark detmold-regbez dolnoslaskie drenthe duesseldorf-regbez estonia
extremadura faroe-islands finland flevoland franche-comte freiburg-regbez friesland galicia gelderland greece groningen guernsey-jersey hamburg haute-normandie hessen hungary iceland
ile-de-france ireland-and-northern-ireland islas-baleares isle-of-man isole centro nord-est nord-ovest sud jihocesky jihomoravsky kaliningrad karlovarsky karlsruhe-regbez koeln-regbez kosovo
kralovehradecky kujawsko-pomorskie la-rioja languedoc-roussillon latvia liechtenstein limburg limousin lithuania lodzkie lorraine lubelskie lubuskie luxembourg macedonia madrid malopolskie
malta mazowieckie mecklenburg-vorpommern midi-pyrenees mittelfranken moldova montenegro moravskoslezky muenster-regbez murcia navarra niederbayern niedersachsen noord-brabant noord-holland
nord-norge nord-pas-de-calais oberbayern oberfranken oberpfalz olomoucky opolskie ostlandet overijssel pais-vasco pardubicky pays-de-la-loire picardie plzensky podkarpackie podlaskie
poitou-charentes pomorskie portugal provence-alpes-cote-d-azur rheinland-pfalz rhone-alpes romania saarland sachsen sachsen-anhalt schleswig-holstein schwaben serbia slaskie slovakia slovenia
sorlandet stredocesky stuttgart-regbez svalbard-janmayen sweden swietokrzyskie switzerland trondelag tuebingen-regbez ukraine unterfranken ustecky utrecht valencia vestlandet vysocina
warminsko-mazurskie wielkopolskie zachodniopomorskie zeeland zlinsky zuid-holland central-fed-district volga-fed-district south-fed-district north-caucasus-fed-district'''.split())
SG = set('''alberta manitoba new-brunswick newfoundland-and-labrador nova-scotia ontario prince-edward-island quebec saskatchewan northwest-territories kitikmeot kivalliq qikiqtaaluk
north-admreg interior-admreg island-admreg kootenay-admreg okanagan-admreg southcoast-admreg us-midwest norcal socal mexico bahamas new-south-wales new-zealand'''.split())
EU_CC = set('AL AD AT BY BE BA BG HR CY CZ DK EE FO FI FR DE GI GR GG HU IS IE IM IT JE XK LV LI LT LU MT MD MC ME NL MK NO PL PT RO RU SM RS SK SI ES SE CH UA GB AX'.split())
EU_SL = set('''albania andorra austria belarus belgium bosnia-and-herzegovina bulgaria croatia cyprus czechia denmark estonia faroe-islands finland france germany gibraltar greece guernsey
hungary iceland ireland isle-of-man italy jersey latvia liechtenstein lithuania luxembourg malta moldova monaco montenegro netherlands north-macedonia norway poland portugal romania russia
serbia slovakia slovenia spain sweden switzerland ukraine united-kingdom land-islands'''.split())
SG_CC, SG_SL = set('CA US MX BS AU NZ'.split()), set('canada united-states mexico bahamas australia new-zealand'.split())
def J(p, d=None):
    try: return json.load(open(os.path.join(R, p), encoding='utf8'))
    except Exception: return d
def is_swim(t): return t.get('natural') == 'beach' or t.get('leisure') in ('bathing_place', 'swimming_area', 'beach_resort')
def measure():
    allc = {'gb': 0, 'uk': 0, 'eu': 0, 'sg': 0, 'world': 0}; gaps = set()
    for f in glob.glob(os.path.join(R, 'water', 'pre', '*', '*.json')):
        for e in (J(os.path.relpath(f, R), {}) or {}).get('e', []):
            t = e[4]
            if not is_swim(t) or not t.get('name'): continue
            g = e[5] if len(e) > 5 else ''; allc['world'] += 1
            ni = g == 'ireland-and-northern-ireland' and 54.0 <= e[2] <= 55.4 and -8.2 <= e[3] <= -5.4
            if g in GB: allc['gb'] += 1
            if g in GB or ni: allc['uk'] += 1
            if g in EU: allc['eu'] += 1
            if g in SG: allc['sg'] += 1
    cur = {'gb': 0, 'eu': 0, 'sg': 0, 'world': 0}
    P = J('plan-index.json', {}) or {}
    for x in (P.get('picks') or []) + (P.get('towns') or []):
        cc = x.get('cc', ''); cur['world'] += 1
        if cc == 'GB': cur['gb'] += 1
        if cc in EU_CC: cur['eu'] += 1
        if cc in SG_CC: cur['sg'] += 1
    for f in glob.glob(os.path.join(R, 'curated', '*', '*.html')):
        sl = re.sub(r'-\d+$', '', os.path.basename(f)[:-5])
        n = open(f, encoding='utf8', errors='ignore').read().count('cuHasS')
        if not n: continue
        cur['world'] += n
        if sl == 'united-kingdom': cur['gb'] += n
        if sl in EU_SL: cur['eu'] += n
        if sl in SG_SL: cur['sg'] += n
    return allc, cur
def section():
    a, c = measure()
    # each row: region, what the peer counts, peer, peer figure, peer url, our figure, what we count, note
    ROWS = [
        ('Britain', 'Hand-picked', 'Wild Swimming Britain', 400, 'https://apps.apple.com/gb/app/id493557073', c['gb'], 'written guides, ranked experiences and researched stories in the United Kingdom', 'Both are chosen and written by hand.'),
        ('United Kingdom', 'Every listed place', 'Safer Seas & Rivers', 850, 'https://datahq.sas.org.uk/sewage-data-hq/is-it-safe-to-swim/', a['uk'], 'named beaches, bathing places and swim spots in the UK', 'Safer Seas & Rivers adds live sewage alerts for the UK, which DipMapper does not have; DipMapper’s official ratings cover the EU bathing waters, not the UK’s.'),
        ('UK, Ireland and Europe', 'Every listed place', 'Wild Open Water', 23000, 'https://wildopenwater.com/', a['eu'], 'named beaches, bathing places and swim spots in Europe', 'Same unit: named swimming places. Wild Open Water adds 40,000+ visitor reports, which DipMapper does not have.'),
        ('Europe', 'Hand-picked', 'Wild Open Water', None, '', c['eu'], 'written guides, ranked experiences and researched stories in Europe', 'Wild Open Water publishes no count of hand-written entries, so there is no figure to set against ours.'),
        ('Canada, US, Mexico, Bahamas, Australia, New Zealand', 'Every listed place', 'Swim Guide', 10000, 'https://www.swimdrinkfish.ca/swim-guide', a['sg'], 'named beaches, bathing places and swim spots in the same six countries', 'Swim Guide shows the latest water test for its beaches; DipMapper has official test results in Europe only. Our nightly pass has not yet read every US and Australian state, so this figure still grows.'),
        ('Worldwide', 'Hand-picked', 'Dip (app)', 1200, 'https://apps.apple.com/app/id6777038768', c['world'], 'written guides, ranked experiences and researched stories worldwide', 'Both are chosen by hand; Dip scores each day for swimming, DipMapper marks the best beach day of the week on its town and city pages.'),
        ('Worldwide', 'Every listed place', 'Wild Open Water', 23000, 'https://wildopenwater.com/', a['world'], 'named beaches, bathing places and swim spots worldwide', 'Named places only – unnamed stretches of shore are not counted here.')]
    out = ''
    for reg, unit, peer, fig, url, ours, lab, note in ROWS:
        if fig:
            pct = ours / fig * 100; v = ('Ahead' if pct > 105 else 'Level' if pct >= 95 else 'Behind') + ' · %s%%' % fmt(round(pct))
            mx = max(ours, fig); bars = ('<div class="cvB"><i style="width:%.1f%%"></i><span>DipMapper · %s</span></div><div class="cvB cvL"><i style="width:%.1f%%"></i><span>%s · %s</span></div>'
                                         % (ours / mx * 100, fmt(ours), fig / mx * 100, E(peer), fmt(fig)))
            src = '<p class="cvS">%s: %s (as published) – <a href="%s" target="_blank" rel="noopener nofollow">source</a>.</p>' % (E(peer), fmt(fig), E(url))
        else:
            v = 'No figure'; bars = '<div class="cvB"><i style="width:100%%"></i><span>DipMapper · %s</span></div>' % fmt(ours); src = ''
        cls = 'dn' if v.startswith('Behind') else 'up'
        out += ('<article class="cvR"><header><h3>%s · %s</h3><em class="cvV %s">%s</em></header><p class="cvO"><b>%s</b> %s</p>%s<p>%s</p>%s</article>'
                % (E(reg), E(unit.lower()), cls, v, fmt(ours), E(lab), bars, E(note), src))
    return ('<h2 id="regions">Region by region, like for like</h2><p class="bmK">Each peer against DipMapper in exactly the region it covers, counted in the same unit: every listed place against every listed place, hand-picked against hand-written. Counted every night.</p><div class="cvRs">%s</div>' % out), a, c
if __name__ == '__main__':
    s, a, c = section(); print(a, c)
