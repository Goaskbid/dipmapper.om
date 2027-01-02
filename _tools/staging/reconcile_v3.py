"""25.1.2: one indexed reconciliation pass of the V3 seed package (398 staging records) against the live DipMapper registry
(water/kg/entities.json + curated directory cards). Nothing is published: every record is REVIEW_REQUIRED for rights and
345 have no coordinates. Output: reconcile-v3.json (per record: state, matches, reason). Never merges automatically."""
import json, re, sys, os, unicodedata, math, collections, glob, html
PKG, R = sys.argv[1], sys.argv[2]
def norm(s): s = unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode().lower(); return re.sub(r'[^a-z0-9]+', ' ', s).strip()
STOP = set('the of de la le el and dive site reef wreck beach point bay island islands diving surf break'.split())
def toks(s): return {t for t in norm(s).split() if t not in STOP and len(t) > 2}
def km(a, b, c, d): r = math.pi / 180; x = math.sin((c - a) * r / 2) ** 2 + math.cos(a * r) * math.cos(c * r) * math.sin((d - b) * r / 2) ** 2; return 12742 * math.asin(math.sqrt(x))
reg = []
for e in json.load(open(os.path.join(R, 'water/kg/entities.json')))['entities']:
    cc = next((x[1].split(':')[1] for x in e.get('rel', []) if x[0] == 'locatedIn' and x[1].startswith('country:')), '')
    reg.append({'id': e['id'], 'n': e.get('name', ''), 'cc': cc.upper(), 'la': e.get('la'), 'lo': e.get('lo'), 'page': e.get('page'), 'type': e.get('type')})
# curated directory cards (id="o-…") carry names too
for f in glob.glob(os.path.join(R, 'curated', '*', '*.html')):
    cc = os.path.basename(f)[:-5]
    h = open(f, encoding='utf8').read()
    for m in re.finditer(r'id="o-([^"]+)"', h):
        tag = h[m.start():h.find('>', m.start())]; seg = h[m.start():m.start() + 3000]
        nm = re.search(r'<h3[^>]*>(.*?)</h3>', seg, re.S)
        if not nm: continue
        la = re.search(r'data-la="([-\d.]+)"', tag); lo = re.search(r'data-lo="([-\d.]+)"', tag)
        reg.append({'id': 'card:' + m.group(1), 'n': html.unescape(re.sub(r'<[^>]+>', '', nm.group(1))), 'cc': '', 'cname': cc, 'la': float(la.group(1)) if la else None, 'lo': float(lo.group(1)) if lo else None, 'page': '/' + os.path.relpath(f, R)[:-5], 'type': 'Card'})
IDX = collections.defaultdict(list)
for i, r in enumerate(reg):
    for t in toks(r['n']): IDX[t].append(i)
CN = json.load(open(os.path.join(R, '_tools/cc_names.json'))) if os.path.exists(os.path.join(R, '_tools/cc_names.json')) else {}
out = collections.Counter(); rows = []
for l in open(os.path.join(PKG, '04_PLACES.jsonl')):
    p = json.loads(l); pt = toks(p['name']) | (toks(p.get('locality')) if len(toks(p['name'])) < 2 else set())
    cand = collections.Counter()
    for t in toks(p['name']):
        if len(IDX[t]) < 400:
            for i in IDX[t]: cand[i] += 1
    best = []
    cname = norm(CN.get(p['country_code'], '') if isinstance(CN, dict) else '')
    for i, n in cand.most_common(40):
        r = reg[i]; rt = toks(r['n'])
        if not rt: continue
        j = len(toks(p['name']) & rt) / len(toks(p['name']) | rt)
        same_cc = (r['cc'] == p['country_code']) or (cname and norm(r.get('cname', '')).replace('-', ' ') == cname)
        if r['cc'] and r['cc'] != p['country_code']: continue
        if not r['cc']:
            pg = (r.get('page') or '').split('#')[0].replace('-', ' ')
            if not cname or cname not in norm(pg) and cname not in norm(r.get('cname', '')): continue
            same_cc = True
        if j < 0.99 and not (toks(p['name']) <= rt or rt <= toks(p['name'])): continue
        d = km(p['latitude'], p['longitude'], r['la'], r['lo']) if p.get('latitude') is not None and r.get('la') is not None else None
        if d is not None and d > 15: continue
        if j >= 0.99 or (j >= 0.6 and (same_cc or (d is not None and d <= 5))): best.append((j, i, d))
    best.sort(key=lambda x: -x[0])
    if not best: st = 'NEW_CANDIDATE_STAGED'
    elif len(best) > 1 and best[0][0] - best[1][0] < 0.05 and reg[best[0][1]]['page'] != reg[best[1][1]]['page']: st = 'UNRESOLVED_AMBIGUOUS'
    else: st = 'EXISTING'
    enrich = []
    if st == 'EXISTING':
        if p.get('assertions'): enrich.append('assertions:' + ','.join(sorted(p['assertions'])))
        if p.get('official_website'): enrich.append('official_website')
        if p['activities']: enrich.append('activities:' + ','.join(p['activities']))
        if enrich: st = 'EXISTING_ENRICHABLE'
    if p['geometry_audit_status'] == 'CONFLICT_REVIEW': st += '+COORDINATE_QUARANTINE'
    out[st] += 1
    rows.append({'record_id': p['record_id'], 'name': p['name'], 'cc': p['country_code'], 'type': p['entity_type'], 'state': st,
                 'matches': [{'id': reg[i]['id'], 'name': reg[i]['n'], 'page': reg[i]['page'], 'score': round(j, 2), 'km': None if d is None else round(d, 1)} for j, i, d in best[:3]],
                 'enrich': enrich, 'publication': 'HELD – rights REVIEW_REQUIRED' + ('' if p.get('latitude') is not None else '; no coordinates')})
json.dump({'built': '2027-01-02', 'registry_records_indexed': len(reg), 'input_records': len(rows), 'states': out, 'rows': rows}, open(os.path.join(R, '_tools/staging/reconcile-v3.json'), 'w'), ensure_ascii=False, indent=0)
print(len(reg), dict(out))
