"""25.0.3: large instance lists are kept in parts under 12 MB each (GitHub file rule: every file well under 25 MB).
save(path, obj, key) writes obj with obj[key] split over path and path-2.json, path-3.json …; load(path) joins them again."""
import json, os, glob
LIM = 12_000_000
def _parts(path): b = path[:-5]; return sorted(glob.glob(b + '-[0-9]*.json'), key=lambda f: int(f[len(b) + 1:-5]) if f[len(b) + 1:-5].isdigit() else 0)
def save(path, obj, key='p'):
    rows = obj.get(key) or []; chunks = [[]]; size = 0
    for r in rows:
        n = len(json.dumps(r, ensure_ascii=False, separators=(',', ':'))) + 1
        if size + n > LIM and chunks[-1]: chunks.append([]); size = 0
        chunks[-1].append(r); size += n
    b = path[:-5]; names = ['%s-%d.json' % (os.path.basename(b), i + 2) for i in range(len(chunks) - 1)]
    head = dict(obj); head[key] = chunks[0]
    if names: head['more'] = names
    else: head.pop('more', None)
    json.dump(head, open(path, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    keep = set()
    for nm, ch in zip(names, chunks[1:]):
        f = os.path.join(os.path.dirname(path), nm); keep.add(os.path.abspath(f))
        json.dump(ch, open(f, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    for f in _parts(path):
        if os.path.abspath(f) not in keep: os.remove(f)
    return [path] + [os.path.join(os.path.dirname(path), n) for n in names]
def load(path, d=None, key='p'):
    try: j = json.load(open(path, encoding='utf8'))
    except Exception: return d
    for nm in j.pop('more', []) or []:
        try: j[key].extend(json.load(open(os.path.join(os.path.dirname(path), nm), encoding='utf8')))
        except Exception: pass
    return j
