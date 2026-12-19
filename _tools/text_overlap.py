"""Copied-wording check (24.9.30). Town guides use Wikivoyage/Wikipedia only as fact references. Each night this compares
up to N town pages with the articles they cite and records shared 8-word sequences. A page with more than 3 shared
sequences is flagged in _tools/rights/overlap.json for rewriting (never published as copied text). Bounded: N pages,
one request per article, 1 s pause, hard time budget."""
import json, os, re, glob, time, html, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = 'DipMapperRightsCheck/1.0 (+https://dipmapper.com/sources#rights-register)'
def words(t): return re.findall(r"[a-z0-9']+", t.lower())
def shingles(w, n=8): return {' '.join(w[i:i + n]) for i in range(len(w) - n + 1)}
def main_text(h):
    h = re.sub(r'(?is)<(script|style|nav|footer|header)[^>]*>.*?</\1>', ' ', h)
    return html.unescape(re.sub(r'<[^>]+>', ' ', h))
def extract(url):
    p = urllib.parse.urlsplit(url); title = urllib.parse.unquote(p.path.split('/wiki/')[-1])
    api = '%s://%s/w/api.php?%s' % (p.scheme, p.netloc, urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'titles': title, 'format': 'json', 'redirects': 1}))
    j = json.load(urllib.request.urlopen(urllib.request.Request(api, headers={'User-Agent': UA}), timeout=30))
    return ' '.join(v.get('extract', '') for v in j.get('query', {}).get('pages', {}).values())
def run(n=25, budget=150):
    T0 = time.time(); outp = os.path.join(ROOT, '_tools', 'rights', 'overlap.json')
    st = json.load(open(outp)) if os.path.exists(outp) else {'pages': {}}
    pages = sorted(glob.glob(os.path.join(ROOT, 'town-*.html')), key=lambda f: st['pages'].get(os.path.basename(f), {}).get('at', ''))[:n]
    for f in pages:
        if time.time() - T0 > budget: break
        h = open(f, errors='ignore').read(); ours = shingles(words(main_text(h)))
        refs = sorted(set(re.findall(r'href="(https://en\.(?:wikivoyage|wikipedia)\.org/wiki/[^"#]+)"', h)))[:3]
        rec = {'at': time.strftime('%Y-%m-%d'), 'refs': refs, 'shared': 0, 'examples': []}
        for u in refs:
            try:
                theirs = shingles(words(extract(u))); common = ours & theirs
                rec['shared'] += len(common); rec['examples'] += sorted(common)[:3]
            except Exception as e: rec.setdefault('errors', []).append(str(e)[:80])
            time.sleep(1)
        rec['flag'] = rec['shared'] > 3
        st['pages'][os.path.basename(f)] = rec
    st['checked_pages'] = len(st['pages']); st['flagged'] = sorted(k for k, v in st['pages'].items() if v.get('flag'))
    json.dump(st, open(outp, 'w'), indent=1, ensure_ascii=False)
    print('overlap check: %d pages on record, %d flagged' % (st['checked_pages'], len(st['flagged'])))
    return st
if __name__ == '__main__': run()
