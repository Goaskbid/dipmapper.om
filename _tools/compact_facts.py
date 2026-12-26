"""24.9.70: thin pages take less room. Runs of short "<h2>Heading</h2><p>one line</p>" blocks (When to go, Getting there,
Local conditions …) become one compact fact grid; the generic line "Check conditions, access and opening with the operator
before you go." – the same on hundreds of pages – is dropped. Idempotent; run after the page builders."""
import glob, os, re, sys, html
R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GENERIC = {'Check conditions, access and opening with the operator before you go.'}
PAIR = re.compile(r'<h2>([^<]{2,40})</h2><p>((?:(?!</p>).){1,170}?)</p>', re.S)
def txt(s): return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()
def fix(s):
    out, i, n = [], 0, 0
    for run in re.finditer(r'(?:<h2>[^<]{2,40}</h2><p>(?:(?!</p>).){1,170}?</p>){2,}', s, re.S):
        items = [(m.group(1), m.group(2)) for m in PAIR.finditer(run.group(0)) if txt(m.group(2)) not in GENERIC]
        if not items: blk = ''
        else: blk = '<dl class="dmFactsG">' + ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (h, p) for h, p in items) + '</dl>'
        out.append(s[i:run.start()]); out.append(blk); i = run.end(); n += 1
    out.append(s[i:])
    return ''.join(out), n
def run():
    pages = 0
    for f in glob.glob(os.path.join(R, 'p', '*.html')) + glob.glob(os.path.join(R, 'pick-*.html')):
        s = open(f, encoding='utf8').read()
        a, b = s.find('<main'), s.find('</main>')
        if a < 0 or b < 0: continue
        m2, n = fix(s[a:b])
        if n: open(f, 'w', encoding='utf8').write(s[:a] + m2 + s[b:]); pages += 1
    print('compact facts: %d pages' % pages); return pages
if __name__ == '__main__': run()
