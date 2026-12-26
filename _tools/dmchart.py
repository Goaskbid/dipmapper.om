"""DipMapper 24.9.63 – static charts in the site's one chart style (same palette, type and month row as dm-chart.js), for
generated pages: month columns and ranked horizontal bars. Pure SVG, scales with its box, labels stay readable."""
import html
E = lambda s: html.escape(str(s), quote=True)
C = {'bar': '#0a8a84', 'bar2': '#8fbfe6', 'txt': '#4a575b', 'now': '#08746f', 'nowBg': 'rgba(10,138,132,.07)', 'grid': '#e3ebec', 'val': '#06343c'}
MS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
F = 'font-family:var(--t-sans,Manrope,system-ui,sans-serif)'
def months(vals, label, unit='', now=None, color=None):
    """HTML columns: type stays at its real size on every screen."""
    mx = max([v for v in vals if v] + [1])
    cols = ''.join('<span class="dmCm%s"><b style="--h:%d%%;--c:%s">%s</b><em>%s</em></span>' % (' now' if i == now else '', round(100 * (v or 0) / mx), color or C['bar'], ('%s%s' % (v, unit)) if v else '', MS[i]) for i, v in enumerate(vals))
    return '<div class="dmChM" role="img" aria-label="%s">%s</div>' % (E(label), cols)
def ranked(rows, label, unit='', color=None, n=10):
    rows = rows[:n]; mx = max([v for _, v in rows] + [1])
    return '<div class="dmChR" role="img" aria-label="%s">%s</div>' % (E(label), ''.join(
        '<p><span>%s</span><i><b style="width:%.1f%%;background:%s"></b><em>%s%s</em></i></p>' % (E(k), max(2, 100 * v / mx), color or C['bar'], format(v, ','), unit) for k, v in rows))
def box(title, svg, note=''):
    return '<figure class="dmChBox"><figcaption>%s</figcaption>%s%s</figure>' % (E(title), svg, ('<p class="dmChNote">%s</p>' % E(note)) if note else '')
