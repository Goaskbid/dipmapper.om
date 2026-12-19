"""Rights gate (24.9.30): every data host the site's code calls must be in _tools/rights/register.json with status
APPROVED or APPROVED_WITH_CONDITIONS. Hosts marked PROHIBITED may appear only where they are blocked (dm-compliance.js)
or rerouted. Also renders the register as a table into sources.html between the RIGHTS markers.
Usage: python3 _tools/rights_check.py [root]  -> exit 1 on a violation."""
import json, os, re, sys, glob, html
ROOT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('-') else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
reg = json.load(open(os.path.join(ROOT, '_tools', 'rights', 'register.json')))
status = {}
for s in reg['sources']:
    for h in s['hosts']: status[h] = (s['status'], s['id'])
DATA = re.compile(r"https://([a-z0-9.-]+\.[a-z]{2,})(/[^'\"`\s)]*)?", re.I)
CALL = re.compile(r"(/api|api\.|/w/api\.php|erddap|tiles?[./]|/query|/search|/reverse|locationforecast|geteventlist|flood-monitoring|datagetter|webservice|occurrence|/sparql|\.pbf|style\.json|/temporal|/v1/|/v2/|/table/|/route/|/thumb/|/commons/|photo-\d)", re.I)
LINK_ONLY = {'docs.api.met.no', 'dipmapper.com', 'www.dipmapper.com', 'www.google.com', 'www.openstreetmap.org', 'www.fimportal.de'}  # navigation links and cited documents, not data calls
BLOCKERS = {'dm-compliance.js'}
viol, used, guarded = [], {}, {}
COMP = open(os.path.join(ROOT, 'dm-compliance.js')).read()
def blocked(host):  # the compliance shim must name the host (or its registrable domain) in a block or reroute rule
    base = '.'.join(host.split('.')[-2:])
    return host.replace('.', '\\.') in COMP or base.replace('.', '\\.') in COMP or host in COMP
files = [f for f in glob.glob(os.path.join(ROOT, '**', '*.js'), recursive=True) if '/vendor/' not in f and '/_tools/' not in f and '/.git/' not in f]
for f in files + [os.path.join(ROOT, 'spots.html'), os.path.join(ROOT, 'index.html')]:
    s = open(f, errors='ignore').read(); rel = os.path.relpath(f, ROOT)
    for m in DATA.finditer(s):
        host, path = m.group(1).lower(), m.group(2) or ''
        if host in LINK_ONLY or not CALL.search(host + path): continue
        ctx = s[max(0, m.start() - 60):m.start()]
        if re.search(r'href\s*[:=]\s*["\']?$|href=\\?"$|\[\s*["\']$', ctx) and not re.search(r'fetch|getJSON|src', ctx): continue
        st = status.get(host)
        used.setdefault(host, set()).add(rel)
        if st is None: viol.append('%s calls %s – not in the rights register' % (rel, host))
        elif st[0] in ('PENDING_REVIEW', 'UNKNOWN'): viol.append('%s calls %s – register status %s' % (rel, host, st[0]))
        elif st[0] == 'PROHIBITED' and os.path.basename(rel) not in BLOCKERS:
            if not blocked(host): viol.append('%s references %s – PROHIBITED (%s) and NOT blocked by dm-compliance.js' % (rel, host, st[1]))
            else: guarded.setdefault(rel, set()).add(host)
# every page that loads a script with a guarded (prohibited) host must load dm-compliance.js first
for f in glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, '*', '*.html')):
    h = open(f, errors='ignore').read()
    srcs = re.findall(r'<script[^>]+src="/?([^"?]+)', h)
    risky = [x for x in srcs if x in guarded]
    if risky:
        if 'dm-compliance.js' not in srcs: viol.append('%s loads %s without dm-compliance.js' % (os.path.relpath(f, ROOT), risky[0]))
        elif srcs.index('dm-compliance.js') > min(srcs.index(x) for x in risky): viol.append('%s loads %s before dm-compliance.js' % (os.path.relpath(f, ROOT), risky[0]))
    if re.search(r'open-meteo\.com', h) and 'dm-compliance.js' not in srcs: viol.append('%s mentions open-meteo inline without dm-compliance.js' % os.path.relpath(f, ROOT))
# curated records must not rest on a third-party directory, listing or ranking alone (database-right hygiene)
AGG = re.compile(r'((?<!the)local\.ch|freizeit\.ch|kitejungle\.|switzerlanding|alpen-guide\.|latitude\.to|taucher\.net|diveplannerpro\.com|tripadvisor\.|booking\.com|yelp\.|timeless-travels|afar\.com|newlyswissed\.com|fishbase\.|sealifebase\.|iucnredlist\.org)')
agg_only = []
for f in [os.path.join(ROOT, 'js', 'act-dir.js')]:
    if not os.path.exists(f): continue
    t = open(f, errors='ignore').read()
    for part in t.split('{id:"')[1:]:
        m = re.search(r'src:(\[[^\]]*\])', part[:6000])
        if not m: continue
        urls = re.findall(r'"(https?://[^"]+)"', m.group(1))
        if urls and all(AGG.search(u) for u in urls): agg_only.append(part.split('"')[0])
cap = reg.get('aggregator_only_cap', 0)
if len(agg_only) > cap: viol.append('%d curated records rely only on a directory/listing site (cap %d): %s' % (len(agg_only), cap, ', '.join(agg_only[:8])))
for f in glob.glob(os.path.join(ROOT, 'fish', '*.html')) + glob.glob(os.path.join(ROOT, 'wildlife-species-*.html')):
    if re.search(r'href="https?://(www\.)?(fishbase|sealifebase)\.', open(f, errors='ignore').read()): viol.append('%s links FishBase/SeaLifeBase (CC BY-NC) as a source' % os.path.relpath(f, ROOT)); break
print('records resting only on a listing site: %d (cap %d)' % (len(agg_only), cap))
# render the register into sources.html
src = os.path.join(ROOT, 'sources.html')
if os.path.exists(src) and '--no-render' not in sys.argv:
    S = open(src).read()
    rows = ''.join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
        html.escape(s['name']), html.escape(s['holder']),
        ('<a href="%s" rel="noopener license">%s</a>' % (html.escape(s['licence_url']), html.escape(s['licence'])) if s.get('licence_url') else html.escape(s['licence'])),
        {'APPROVED': 'Approved', 'APPROVED_WITH_CONDITIONS': 'Approved with conditions' + (' – ' + html.escape(s.get('attribution') or s.get('conditions') or '') if (s.get('attribution') or s.get('conditions')) else ''), 'PROHIBITED': 'Not used – ' + html.escape(s.get('note', '')), 'PENDING_REVIEW': 'On hold', 'UNKNOWN': 'On hold'}[s['status']])
        for s in reg['sources'])
    block = ('<!--RIGHTS-->\n<section id="rights-register"><h2>Rights register: every source, its licence and how we comply</h2>'
             '<p>Checked %s, next review %s. A release is refused automatically when the code calls a source that is not approved here. '
             'Data files that DipMapper derives from OpenStreetMap (water/pre, water/osm, water/nx, water/xs/sail.json, kite.json, wind.json, surf.json and wet.json, and water/w_*.json) are made available under the '
             '<a href="https://opendatacommons.org/licenses/odbl/1-0/" rel="noopener license">Open Database License 1.0</a>; © OpenStreetMap contributors. '
             'Found something of yours used wrongly? Write to <a href="mailto:info@dipmapper.com">info@dipmapper.com</a> – see <a href="/terms#takedown">removal requests</a>.</p>'
             '<div class="tblWrap"><table><thead><tr><th>Source</th><th>Rights holder</th><th>Licence or terms</th><th>Status and conditions</th></tr></thead><tbody>%s</tbody></table></div></section>\n<!--/RIGHTS-->') % (reg['checked'], reg['next_review'], rows)
    if '<!--RIGHTS-->' in S: S2 = re.sub(r'<!--RIGHTS-->.*?<!--/RIGHTS-->', lambda m: block, S, flags=re.S)
    else: S2 = S.replace('</main>', block + '</main>', 1)
    if S2 != S: open(src, 'w').write(S2)
print('rights register: %d sources; data hosts called by code: %d' % (len(reg['sources']), len(used)))
for h in sorted(used): print('  %-34s %-26s %s' % (h, status.get(h, ('MISSING',))[0], ', '.join(sorted(used[h]))[:90]))
if viol:
    print('RIGHTS GATE FAILED'); [print('  ' + v) for v in viol]; sys.exit(1)
print('RIGHTS GATE PASSED')
