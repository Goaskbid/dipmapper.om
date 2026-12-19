"""Conservation status from an open source (24.9.31). The IUCN Red List's own terms restrict commercial reuse of its data,
so DipMapper takes each species' Red List category from Wikidata (property P141, CC0) instead. One SPARQL query for all
species on the fish and wildlife pages; where Wikidata has a category the page value is set to it and the note says
'as recorded in Wikidata (CC0)'. Species without a Wikidata category keep the label 'not assessed in open data' instead
of an IUCN value. Result log: _tools/rights/conservation-status.json."""
import json, os, re, glob, time, urllib.parse, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = 'DipMapper/1.0 (+https://dipmapper.com/sources#rights-register)'
CLS = {'Least Concern': 'lc', 'Near Threatened': 'nt', 'Vulnerable': 'vu', 'Endangered': 'en', 'Critically Endangered': 'cr', 'Data Deficient': 'dd', 'Extinct in the Wild': 'ew', 'Extinct': 'ex', 'Not Evaluated': 'ne'}
QID = {'Q211005': 'Least Concern', 'Q719675': 'Near Threatened', 'Q278113': 'Vulnerable', 'Q11394': 'Endangered', 'Q219127': 'Critically Endangered', 'Q3245245': 'Data Deficient', 'Q239509': 'Extinct in the Wild', 'Q237350': 'Extinct'}
def pages():
    out = {}
    for f in glob.glob(os.path.join(ROOT, 'fish', '*.html')) + glob.glob(os.path.join(ROOT, 'wildlife-species-*.html')):
        s = open(f, errors='ignore').read()
        if 'dmIucn' not in s: continue
        m = re.search(r'Scientific name</dt><dd>\s*<i>([A-Z][a-z]+ [a-z]+)</i>', s) or re.search(r'Scientific name <i>([A-Z][a-z]+ [a-z]+)</i>', s)
        if m: out[f] = m.group(1)
    return out
def _post(q):
    # 24.9.33: Wikidata answers 429 to busy shared runners – POST, small batches, honour Retry-After, back off up to 3 times
    body = urllib.parse.urlencode({'query': q, 'format': 'json'}).encode()
    for k in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request('https://query.wikidata.org/sparql', data=body, headers={'User-Agent': UA, 'Accept': 'application/sparql-results+json', 'Content-Type': 'application/x-www-form-urlencoded'}), timeout=90))
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or k == 3: raise
            try: w = min(120, int(e.headers.get('Retry-After') or 0))
            except Exception: w = 0
            time.sleep(max(w, 20 * (k + 1)))
def query(names):
    names = sorted(set(names)); res = {}
    for i in range(0, len(names), 40):
        res.update(_query(names[i:i + 40])); time.sleep(2)
    return res
def _query(names):
    vals = ' '.join('"%s"' % n for n in sorted(set(names)))
    q = 'SELECT ?n ?s ?sl WHERE { VALUES ?n { %s } ?t wdt:P225 ?n . OPTIONAL { ?t wdt:P141 ?s . ?s rdfs:label ?sl . FILTER(lang(?sl) = "en") } }' % vals
    j = _post(q)
    res = {}
    for b in j['results']['bindings']:
        st = QID.get(b.get('s', {}).get('value', '').rsplit('/', 1)[-1]) or next((k for k in CLS if k.lower() == b.get('sl', {}).get('value', '').lower()), None)
        if st: res[b['n']['value']] = st
        else: res.setdefault(b['n']['value'], None)
    return res
def apply(f, status, today):
    s = open(f).read(); o = s
    if status:
        s = re.sub(r'<dd class="dmIucn dmIucn-[a-z]+">[^<]*</dd>', '<dd class="dmIucn dmIucn-%s">%s</dd>' % (CLS[status], status), s, count=1)
        s = s.replace('IUCN category as last assessed globally.', 'IUCN Red List category as recorded in Wikidata (CC0), checked %s.' % today)
        s = re.sub(r'IUCN Red List category as recorded in Wikidata \(CC0\), checked [0-9-]+\.', 'IUCN Red List category as recorded in Wikidata (CC0), checked %s.' % today, s)
    else:
        s = re.sub(r'<dd class="dmIucn dmIucn-[a-z]+">[^<]*</dd>', '<dd class="dmIucn dmIucn-ne">Not recorded in open data</dd>', s, count=1)
        s = s.replace('IUCN category as last assessed globally.', 'Conservation category: not recorded in open data (Wikidata), checked %s.' % today)
    if s != o: open(f, 'w').write(s); return True
    return False
def run(force=False):
    P = pages(); today = time.strftime('%Y-%m-%d'); lp = os.path.join(ROOT, '_tools', 'rights', 'conservation-status.json')
    try: last = json.load(open(lp))
    except Exception: last = {}
    age = (time.time() - time.mktime(time.strptime(last['checked'], '%Y-%m-%d'))) / 86400 if last.get('checked') else 999
    if not force and age < 7:  # categories change rarely: weekly is enough and keeps Wikidata load low
        return dict(last, pages_changed=[], skipped='checked %s' % last['checked'])
    try: res = query(P.values())
    except Exception as e:
        if age <= 30: return dict(last, pages_changed=[], skipped='Wikidata busy (%s) – keeping the %s check' % (str(e)[:40], last.get('checked')))
        raise
    changed = [os.path.relpath(f, ROOT) for f, n in P.items() if apply(f, res.get(n), today)]
    log = {'checked': today, 'species': len(P), 'with_status': sum(1 for n in P.values() if res.get(n)), 'pages_changed': changed}
    json.dump(log, open(os.path.join(ROOT, '_tools', 'rights', 'conservation-status.json'), 'w'), indent=1)
    print('conservation status: %d species, %d with a Wikidata category, %d pages updated' % (log['species'], log['with_status'], len(changed)))
    return log
if __name__ == '__main__': run()
