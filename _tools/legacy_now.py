"""25.1.2: the archived wildlife calendar showed "Right now: November" in December (built once, never refreshed).
Rebuilds its "Right now" list, the "in season now" count and the month markers for the current month at every build,
and adds a small script so a cached copy moves to the visitor's month too. Idempotent."""
import re, os, sys, datetime
R = sys.argv[1] if len(sys.argv) > 1 else '.'
MF = 'January February March April May June July August September October November December'.split()
def run(month=None):
    f = os.path.join(R, 'wildlife-calendar-legacy.html')
    if not os.path.exists(f): return 0
    h = open(f, encoding='utf8').read(); m = (month or datetime.date.today().month) - 1
    li = re.findall(r'<li class="mini"[^>]*>.*?</span></span></li>', h, re.S)
    seen, now = set(), []
    for x in li:
        u = re.search(r'<a href="([^"]+)"', x); st = re.findall(r'<i class="(y?) ?(?:now)?">', x)
        if not u or len(st) != 12 or u.group(1) in seen: continue
        seen.add(u.group(1))
        if st[m] == 'y': now.append(x)
    def mark(x): # month marker on every strip
        k = [0]
        def one(g):
            i = k[0]; k[0] += 1; c = g.group(1)
            return '<i class="%s">' % ((c + ' now').strip() if i % 12 == m else c)
        return re.sub(r'<i class="(y?) ?(?:now)?">', one, x)
    h = re.sub(r'<span class="mstrip">.*?</span>', lambda g: mark(g.group(0)), h, flags=re.S)
    sec = re.search(r'(<section class="mcard now" id="now"><h2>)Right now: \w+(<span>now</span></h2><ol>)(.*?)(</ol>)', h, re.S)
    if sec:
        body = ''.join(mark(x) for x in now[:12])
        h = h[:sec.start()] + sec.group(1) + 'Right now: ' + MF[m] + sec.group(2) + body + sec.group(4) + h[sec.end():]
    h = re.sub(r'<li><b>\d+</b> in season now</li>', '<li><b>%d</b> in season now</li>' % len(now), h)
    if 'dmNowFix' not in h:
        js = ('<script id="dmNowFix">(function(){var M="%s".split(" "),m=new Date().getMonth(),h=document.querySelector("#now h2");'
              'if(!h||h.firstChild.nodeValue==="Right now: "+M[m])return;h.firstChild.nodeValue="Right now: "+M[m];'
              'var ol=h.parentNode.querySelector("ol"),s={},a=[];document.querySelectorAll("li.mini").forEach(function(l){var u=(l.querySelector("a")||{}).getAttribute;'
              'u=u&&l.querySelector("a").getAttribute("href");var i=l.querySelectorAll(".mstrip i");if(!u||s[u]||i.length!==12)return;s[u]=1;'
              'i.forEach(function(e,k){e.classList.toggle("now",k===m)});if(i[m].classList.contains("y")&&!ol.contains(l))a.push(l.cloneNode(true))});'
              'if(a.length){ol.innerHTML="";a.slice(0,12).forEach(function(l){ol.appendChild(l)})}})()</script>') % ' '.join(MF)
        h = h.replace('</body>', js + '</body>', 1)
    open(f, 'w', encoding='utf8').write(h)
    print('legacy calendar: right now = %s, %d in season' % (MF[m], len(now)))
    return len(now)
if __name__ == '__main__': run()
