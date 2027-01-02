"""25.2.1: ranked experiences written by the chapter runs (_tools/chapters/experiences/<id>.json, rules in STANDARD.md)
are checked and merged into picks.json, so Things to do, the rankings and the map show them the same night.
Only complete, plausible entries are taken; anything doubtful stays out and is listed in the log. Idempotent."""
import glob, json, math, os, re
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def km(a, b, c, d):
    r = math.pi / 180; x = math.sin((c - a) * r / 2) ** 2 + math.cos(a * r) * math.cos(c * r) * math.sin((d - b) * r / 2) ** 2
    return 12742 * math.asin(math.sqrt(max(0, x)))
def run():
    pp = os.path.join(R, 'picks.json'); P = json.load(open(pp, encoding='utf8'))
    ids = {x['id'] for x in P}; acts = {x['a'] for x in P}; add = []; skip = []
    for f in sorted(glob.glob(os.path.join(R, '_tools', 'chapters', 'experiences', '*.json'))):
        try: e = json.load(open(f, encoding='utf8'))
        except Exception: skip.append((os.path.basename(f), 'not valid JSON')); continue
        why = []
        if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)+', str(e.get('id', ''))): why.append('id')
        if e.get('id') in ids: continue   # already merged
        for k in ('n', 'a', 'c', 'cc', 'ar', 'w', 'se', 'u'):
            if not str(e.get(k) or '').strip(): why.append(k)
        try: la, lo = float(e['la']), float(e['lo']); ok = -90 <= la <= 90 and -180 <= lo <= 180 and (la, lo) != (0, 0)
        except Exception: ok = False
        if not ok: why.append('coordinates')
        if e.get('a') not in acts: why.append('activity not in the list')
        if not str(e.get('u', '')).startswith('https://'): why.append('u not https')
        if len(str(e.get('w', ''))) < 500: why.append('w shorter than about 100 words')
        if re.search(r'hidden gem|nestled|breathtaking|paradise|\bAI\b', str(e.get('w', '')), re.I): why.append('cliché or AI wording')
        if ok and any(km(la, lo, x['la'], x['lo']) < 2 and x['a'] == e.get('a') for x in P if isinstance(x.get('la'), (int, float))): why.append('same activity within 2 km already listed')
        if why: skip.append((os.path.basename(f), ', '.join(why))); continue
        s = e.get('s'); s = max(40, min(95, int(s))) if isinstance(s, (int, float)) else 50
        x = {'id': e['id'], 'n': e['n'].strip(), 'a': e['a'], 'c': e['c'], 'cc': e['cc'].upper()[:2], 'la': round(la, 4), 'lo': round(lo, 4), 'ar': e['ar'],
             's': s, 'q': None, 'w': e['w'].strip(), 'se': e['se'], 'u': e['u'], 'g': '%s, %s' % (e['ar'], e['c']), 'gl': 'Starts from', 'gn': '', 'h': 0, 'pp': 1}
        if isinstance(e.get('m'), list) and all(isinstance(v, int) and 1 <= v <= 12 for v in e['m']): x['m'] = sorted(set(e['m']))
        P.append(x); ids.add(x['id']); add.append(x['id'])
    if add: json.dump(P, open(pp, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    for f, w in skip: print('experiences: kept out %s – %s' % (f, w))
    print('experiences: %d new, %d kept out, %d in total' % (len(add), len(skip), len(P))); return add
if __name__ == '__main__': run()
