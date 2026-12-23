"""DipMapper type scale (24.9.57, owner: "harmonize on fewer fonts"). Two families only – Fraunces for headings, Manrope for
everything else – in three weights (400 regular, 600 semibold, 800 bold) and seven sizes. Every font size written in px in the
style sheets, in the <style> blocks and in style="" attributes of the pages is moved to the nearest step of the scale; tiny
credit text (under 9.5 px) and display headings (over 40 px) keep their size. Idempotent; runs nightly after the page builders.
Usage: python3 _tools/type_scale.py [repo]"""
import glob, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
STEPS = (10, 12, 14, 16, 20, 28, 36)
def step(v):
    if v < 9.5 or v > 40: return v
    return min(STEPS, key=lambda s: (abs(s - v), -s))
def num(v): return ('%g' % v)
SZ = re.compile(r'(font-size\s*:\s*)(\d+(?:\.\d+)?)px')
SH = re.compile(r'(\bfont\s*:\s*[^;{}"]*?)(\d+(?:\.\d+)?)px(?=\s*(?:/|\s|,|!|;|\}|"|$))')
def fix_css(t):
    t = SZ.sub(lambda m: m.group(1) + num(step(float(m.group(2)))) + 'px', t)
    t = SH.sub(lambda m: m.group(1) + num(step(float(m.group(2)))) + 'px', t)
    return t
def fix_html(s):
    s = re.sub(r'(<style\b[^>]*>)(.*?)(</style>)', lambda m: m.group(1) + fix_css(m.group(2)) + m.group(3), s, flags=re.S)
    s = re.sub(r'(style=")([^"]*)(")', lambda m: m.group(1) + fix_css(m.group(2)) + m.group(3), s)
    return s
FACES = """@font-face{font-family:'Manrope';font-style:normal;font-display:swap;font-weight:100 549;src:url(/fonts/manrope-400.woff2) format('woff2')}
@font-face{font-family:'Manrope';font-style:normal;font-display:swap;font-weight:550 699;src:url(/fonts/manrope-600.woff2) format('woff2')}
@font-face{font-family:'Manrope';font-style:normal;font-display:swap;font-weight:700 1000;src:url(/fonts/manrope-800.woff2) format('woff2')}
"""
def fonts_css():
    p = os.path.join(R, 'fonts.css')
    if not os.path.exists(p): return False
    s = open(p, encoding='utf8').read(); o = s
    s = re.sub(r"@font-face\{font-family:'Manrope';[^}]*\}\n?", '', s)
    s = re.sub(r"(@font-face\{font-family:'Fraunces';[^}]*?font-weight:)600", r'\g<1>400 900', s)   # one heading weight, never a faked bold
    if '/* type scale */' not in s: s = '/* type scale */\n' + FACES + s
    else: s = s.replace('/* type scale */\n', '/* type scale */\n' + FACES, 1)
    if s != o: open(p, 'w', encoding='utf8').write(s); return True
    return False
def run(css_only=False):
    ch = []
    if fonts_css(): ch.append('fonts.css')
    for f in glob.glob(os.path.join(R, '*.css')) + glob.glob(os.path.join(R, 'css', '*.css')):
        if f.endswith('fonts.css'): continue
        s = open(f, encoding='utf8').read(); t = fix_css(s)
        if t != s: open(f, 'w', encoding='utf8').write(t); ch.append(os.path.relpath(f, R))
    for f in ([] if css_only else glob.glob(os.path.join(R, '**', '*.html'), recursive=True)):
        if '/_tools/' in f or '/.git/' in f or '/node_modules/' in f: continue
        try: s = open(f, encoding='utf8').read()
        except Exception: continue
        t = fix_html(s)
        if t != s: open(f, 'w', encoding='utf8').write(t); ch.append(os.path.relpath(f, R))
    print('type scale: %d files moved onto the scale' % len(ch))
    return ch
if __name__ == '__main__': run('--css-only' in sys.argv)
