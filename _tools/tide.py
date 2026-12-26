"""24.9.70: puts the Tide design (_tools/tide.css) at the end of dm-rel.css, between markers, so it is the last word on every page."""
import os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def run():
    p = os.path.join(R, 'dm-rel.css'); s = open(p, encoding='utf8').read()
    t = open(os.path.join(R, '_tools', 'tide.css'), encoding='utf8').read()
    s = re.sub(r'\n?/\*tide:start\*/.*?/\*tide:end\*/\n?', '\n', s, flags=re.S).rstrip() + '\n/*tide:start*/\n' + t.strip() + '\n/*tide:end*/\n'
    open(p, 'w', encoding='utf8').write(s); print('tide: design layer in dm-rel.css (%d bytes)' % len(t))
if __name__ == '__main__': run()
