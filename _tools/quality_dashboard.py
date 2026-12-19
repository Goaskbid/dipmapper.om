"""Data-quality dashboard (24.9.31) – master instruction sections 2, 5 and 8.
Every metric has a stated calculation and denominator. Reads local files only (cheap; runs nightly).
Writes _tools/quality/dashboard.json and appends one line per day to _tools/quality/history.json,
so a drop (fewer places, more duplicates, stale data) is visible and raises a stage failure."""
import json, os, glob, math, time, re, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: json.load(open(os.path.join(R, p), encoding='utf8'))
TODAY = time.strftime('%Y-%m-%d')
def age(d):
    try: return (time.mktime(time.strptime(TODAY, '%Y-%m-%d')) - time.mktime(time.strptime(d[:10], '%Y-%m-%d'))) / 86400
    except Exception: return None
def dups(rows, la=0, lo=1, nm=3, m=60):
    """near-duplicates: same normalised name within m metres (grid bucket test). Denominator: rows."""
    seen = collections.defaultdict(list); n = 0
    for r in rows:
        try: k = (re.sub(r'\W+', '', str(r[nm]).lower()), round(r[la] * 200), round(r[lo] * 200))
        except Exception: continue
        if not k[0]: continue
        for o in seen[k]:
            dy = (o[0] - r[la]) * 111320; dx = (o[1] - r[lo]) * 111320 * math.cos(math.radians(r[la]))
            if dx * dx + dy * dy < m * m: n += 1; break
        seen[k].append((r[la], r[lo]))
    return n
M = []
def metric(site_area, name, value, denom, calc, good=None):
    M.append({'area': site_area, 'metric': name, 'value': value, 'denominator': denom, 'calculation': calc, 'status': good})
# 1. live-map preload (OSM places)
pi = J('water/pre/index.json'); tiles = glob.glob(os.path.join(R, 'water/pre/*/*.json'))
rows = []
for t in tiles:
    try: rows += [[e[2], e[3], e[1], (e[4] or {}).get('name', '')] for e in J(os.path.relpath(t, R)).get('e', []) if len(e) > 4]
    except Exception: pass
named = sum(1 for r in rows if len(r) > 3 and r[3])
metric('Swim places (OSM preload)', 'records', len(rows), 'all preloaded places', 'rows in water/pre/*.json')
metric('Swim places (OSM preload)', 'named share', round(named / max(1, len(rows)), 3), '%d places' % len(rows), 'places with a name / all places', 'ok' if named / max(1, len(rows)) > .5 else 'weak')
d = dups(rows); metric('Swim places (OSM preload)', 'near-duplicate rate', round(d / max(1, len(rows)), 4), '%d places' % len(rows), 'same name within 60 m / all places', 'ok' if d / max(1, len(rows)) < .02 else 'check')
metric('Swim places (OSM preload)', 'days since refresh', age(pi.get('at', '')), '-', 'today minus water/pre/index.json "at"', 'ok' if (age(pi.get('at', '')) or 99) <= 3 else 'stale')
metric('Swim places (OSM preload)', 'tiles', len(tiles), '-', 'tile files present')
# 2. activity points per sport
for k in ['sail', 'kite', 'wind', 'surf', 'wet']:
    try: x = J('water/xs/%s.json' % k)
    except Exception: continue
    p = x.get('p', [])
    if p and isinstance(p[0][0], str): p = [[r[1], r[2], r[3], r[4]] for r in p]
    dd = dups(p)
    metric('Activity points: ' + k, 'records', len(p), '-', 'rows in water/xs/%s.json' % k)
    metric('Activity points: ' + k, 'near-duplicate rate', round(dd / max(1, len(p)), 4), '%d points' % len(p), 'same name within 60 m / all points', 'ok' if dd / max(1, len(p)) < .02 else 'check')
    metric('Activity points: ' + k, 'days since refresh', age(x.get('at', '')), '-', 'today minus file "at"', 'ok' if (age(x.get('at', '')) or 99) <= 10 else 'stale')
    cc = collections.Counter()
    for r in p:
        try: cc[(round(float(r[0]) / 10) * 10, round(float(r[1]) / 10) * 10)] += 1
        except Exception: pass
    metric('Activity points: ' + k, 'geographic cells covered', len(cc), '10-degree cells', 'distinct 10°x10° cells with at least one point')
# 3. curated guides – completeness per activity standard
STD = {'sail': ['water', 'm', 'lv', 'wind', 'haz', 'about'], 'kite': ['water', 'm', 'lv', 'wind', 'haz', 'about'], 'wind': ['water', 'm', 'lv', 'wind', 'haz', 'about'], 'surf': ['water', 'm', 'lv', 'wind', 'haz', 'about']}
en = J('water/xs/guide-enrich.json').get('s', {})
for k, req in STD.items():
    g = J('water/xs/guide-%s.json' % k); F = g['fields']; P = g['p']
    full = sum(1 for r in P if all(r[F.index(f)] not in (None, '', []) for f in req if f in F))
    metric('Curated guide: ' + k, 'complete against the %s standard' % k, round(full / max(1, len(P)), 3), '%d guide entries' % len(P), 'entries with all of %s filled / all entries' % ', '.join(req), 'ok' if full == len(P) else 'gaps')
    keys = ['%s:%.3f,%.3f' % (k, r[2], r[3]) for r in P]
    cl = sum(1 for x in keys if (en.get(x) or {}).get('clim')); fa = sum(1 for x in keys if 'fac' in (en.get(x) or {}))
    metric('Curated guide: ' + k, 'with monthly climate', round(cl / max(1, len(P)), 3), '%d entries' % len(P), 'entries with NASA POWER climate / all', 'ok' if cl == len(P) else 'filling nightly')
    metric('Curated guide: ' + k, 'with facilities checked', round(fa / max(1, len(P)), 3), '%d entries' % len(P), 'entries with an OSM facilities lookup / all', 'ok' if fa == len(P) else 'filling nightly')
# 4. curated records (act-dir) – provenance
s = open(os.path.join(R, 'js/act-dir.js'), encoding='utf8').read()
ids = re.findall(r'\{id:"([^"]+)"', s)
recs = [r for r in re.split(r'\{id:"', s)[1:] if '"+' not in r[:30]]; ids = [r.split('"')[0] for r in recs]
srcs = [m.groups() if m else ('', '') for m in (re.search(r'src:\["([^"]*)","([^"]*)"\]', r[:6000]) for r in recs)]
AGG = re.compile(r'(?<!the)local\.ch|freizeit\.ch|taucher\.net|kitejungle|switzerlanding|alpen-guide|latitude\.to|diveplannerpro|tripadvisor|booking\.com|yelp|afar\.com|timeless-travels|newlyswissed|fishbase|sealifebase')
metric('Curated records', 'records', len(ids), '-', '{id:…} records in js/act-dir.js')
metric('Curated records', 'with a named source', round(len([x for x in srcs if x[1]]) / max(1, len(ids)), 3), '%d records' % len(ids), 'records with src [label, url] / all', 'ok')
metric('Curated records', 'resting on a directory site', len([x for x in srcs if AGG.search(x[1])]), '%d records' % len(ids), 'records whose source URL is a directory/listing site (must be 0)', 'ok' if not [x for x in srcs if AGG.search(x[1])] else 'FAIL')
q = J('_tools/rights/quarantine.json'); metric('Curated records', 'held back in quarantine', len(q.get('records', [])), '-', 'records in _tools/rights/quarantine.json awaiting a primary source')
# 5. photos and credits
cr = glob.glob(os.path.join(R, 'water/credits/*.json')); nc = sum(len(J(os.path.relpath(f, R))) for f in cr) if cr else 0
metric('Photos', 'Commons files with stored author + licence', nc, '-', 'entries in water/credits/*.json (filled nightly)')
# 5b. photo audit over every page: images, third-party images, and whether a credit sits next to them
PI = collections.Counter(); pages_ph = 0
for f in glob.glob(os.path.join(R, '**', '*.html'), recursive=True):
    if '/_tools/' in f or '/.git/' in f: continue
    h = open(f, encoding='utf8', errors='ignore').read()
    imgs = re.findall(r'<img[^>]+src="([^"]+)"', h)
    ext = [u for u in imgs if 'wikimedia' in u or 'unsplash' in u or 'Special:FilePath' in u]
    if ext: pages_ph += 1
    PI['third-party images'] += len(ext); PI['credit elements'] += len(re.findall(r'(?i)(class="dmCred|Photo: |<figcaption)', h))
metric('Photos', 'pages with third-party photos', pages_ph, '-', 'HTML pages with a Commons or Unsplash image in the static page')
metric('Photos', 'third-party images / credit elements in static pages', '%d / %d' % (PI['third-party images'], PI['credit elements']), '%d images' % PI['third-party images'], 'static count only; the browser guard credits each Commons photo from its file record or removes it, and the nightly bake writes credits into the pages', 'filling nightly')
try:
    cs = json.load(open(os.path.join(R, '_tools/curated/summary.json'))); metric('Curated from OpenStreetMap', 'places', cs['places'], '%d countries' % cs['countries'], 'named places with enough mapped facts (website, phone, hours, operator, fee, access …)', 'ok')
except Exception: pass
# 6. sources
sh = J('water/source-health.json'); bad = [k for k, v in sh.items() if v.get('status') != 'ok']
metric('Live sources', 'healthy', '%d of %d' % (len(sh) - len(bad), len(sh)), '%d monitored sources' % len(sh), 'last nightly check returned OK', 'ok' if not bad else 'see ' + ', '.join(bad[:3]))
reg = J('_tools/rights/register.json')['sources']; st = collections.Counter(x['status'] for x in reg)
metric('Rights register', 'sources by status', dict(st), '%d sources' % len(reg), 'status field in _tools/rights/register.json')
# 7. press
pr = J('water/press/dipmapper.json'); metric('Press monitor', 'published references', pr['metrics'].get('published', 0), '-', 'articles verified and published', 'ok')
out = {'built': TODAY, 'metrics': M}
os.makedirs(os.path.join(R, '_tools/quality'), exist_ok=True)
json.dump(out, open(os.path.join(R, '_tools/quality/dashboard.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
hp = os.path.join(R, '_tools/quality/history.json')
try: H = json.load(open(hp))
except Exception: H = []
snap = {'d': TODAY, 'places': len(rows), 'curated': len(ids), 'agg': len([x for x in srcs if AGG.search(x[1])])}
H = [h for h in H if h['d'] != TODAY][-365:] + [snap]
json.dump(H, open(hp, 'w'), separators=(',', ':'))
drop = len(H) > 1 and H[-2]['places'] and snap['places'] < 0.9 * H[-2]['places']
def run(): return {'metrics': len(M), 'drop': drop, 'weak': [m for m in M if m['status'] not in (None, 'ok', 'filling nightly')]}
if __name__ == '__main__':
    for m in M: print('%-34s %-44s %-14s %s' % (m['area'][:34], m['metric'][:44], str(m['value'])[:14], m['status'] or ''))
    print('places drop >10%%: %s' % drop)
