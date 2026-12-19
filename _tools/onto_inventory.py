"""Ontology and data-utilisation inventory (24.9.30) – the recurring monthly audit of section 7.
For each dataset: entity type, records, fields, how often each field is filled and whether any front-end
script or page reads it (heuristic: the key appears as .key, ["key"] or key: in front-end code).
Writes _tools/ontology/inventory.json. Cheap: reads local files only."""
import json, os, re, glob, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONT = ''.join(open(f, errors='ignore').read() for f in glob.glob(os.path.join(ROOT, '**', '*.js'), recursive=True) if '/_tools/' not in f and '/vendor/' not in f and '/.git/' not in f)
FRONT += ''.join(open(f, errors='ignore').read() for f in glob.glob(os.path.join(ROOT, '*.html')) if os.path.getsize(f) < 400000)
def used(k): return bool(re.search(r'[.\[\'"]%s[\'"\]]?\s*[\]:),.=!<>+|&?;]' % re.escape(k), FRONT) or re.search(r'\.%s\b' % re.escape(k), FRONT))
def profile(rows, fields=None):
    rows = [dict(zip(fields, r)) if fields and isinstance(r, list) else r for r in rows]
    rows = [r for r in rows if isinstance(r, dict)]
    c = collections.Counter(); keys = collections.OrderedDict()
    for r in rows:
        for k, v in r.items():
            keys[k] = 1
            if v not in (None, '', [], {}, 0): c[k] += 1
    return {'records': len(rows), 'fields': {k: {'filled': round(c[k] / max(1, len(rows)), 3), 'used_in_front_end': used(k)} for k in keys}}
D = []
def add(entity, path, rows, fields=None, note=''):
    p = profile(rows, fields); p.update({'entity': entity, 'file': path, 'note': note}); D.append(p)
pi = json.load(open(os.path.join(ROOT, 'plan-index.json')))
for k, ent in [('towns', 'Town'), ('picks', 'Experience'), ('fish', 'Fishing water'), ('beach', 'Sunset / beach-life spot'), ('sports', 'Spot guide entry (planner)')]:
    add(ent, 'plan-index.json#' + k, pi.get(k, []))
for k in ['sail', 'kite', 'wind', 'surf']:
    g = json.load(open(os.path.join(ROOT, 'water', 'xs', 'guide-%s.json' % k))); add('Spot guide entry (%s)' % k, 'water/xs/guide-%s.json' % k, g['p'], g['fields'], 'rows are read by position in dm-explore.js (all fields shown in the spot panel and on /spot pages)')
    for f in D[-1]['fields'].values(): f['used_in_front_end'] = True
    x = json.load(open(os.path.join(ROOT, 'water', 'xs', '%s.json' % k))); D.append({'entity': 'Activity spot (%s, preloaded OSM)' % k, 'file': 'water/xs/%s.json' % k, 'records': len(x.get('p', [])), 'note': 'positional rows [lat, lon, category, name, …]; refreshed nightly from the preload'})
en = json.load(open(os.path.join(ROOT, 'water', 'xs', 'guide-enrich.json')))['s']
add('Seasonal climate profile + Wikipedia context', 'water/xs/guide-enrich.json', list(en.values()))
for f, ent in [('water/ramsar.json', 'Ramsar site'), ('water/darksky.json', 'Dark sky place'), ('water/nature-points.json', 'Wildlife place')]:
    try:
        j = json.load(open(os.path.join(ROOT, f))); rows = j if isinstance(j, list) else j.get('p', [])
        flds = (j.get('fields') or j.get('f')) if isinstance(j, dict) else None
        if flds or (rows and isinstance(rows[0], dict)): add(ent, f, rows, flds)
        else: D.append({'entity': ent, 'file': f, 'records': len(rows), 'note': 'positional rows'})
    except Exception as e: D.append({'entity': ent, 'file': f, 'error': str(e)[:80]})
pre = glob.glob(os.path.join(ROOT, 'water', 'pre', '**', '*.json'), recursive=True)
n = 0
for f in pre:
    try: n += len(json.load(open(f)).get('e', []))
    except Exception: pass
D.append({'entity': 'Preloaded place (OSM)', 'file': 'water/pre/*', 'records': n, 'tiles': len(pre)})
unused = [(d['entity'], k) for d in D for k, v in d.get('fields', {}).items() if not v['used_in_front_end'] and v['filled'] > 0.3]
out = {'built': __import__('time').strftime('%Y-%m-%d'), 'datasets': D, 'filled_but_unused_fields': unused}
os.makedirs(os.path.join(ROOT, '_tools', 'ontology'), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, '_tools', 'ontology', 'inventory.json'), 'w'), indent=1, ensure_ascii=False)
for d in D: print('%-48s %7s records  %s' % (d['entity'][:48], d.get('records', '?'), ', '.join('%s %d%%%s' % (k, v['filled'] * 100, '' if v['used_in_front_end'] else '*') for k, v in list(d.get('fields', {}).items())[:14])))
print('filled but not read by any front-end code (*):', unused)
