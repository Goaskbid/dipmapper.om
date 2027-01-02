"""F04 (2027-01-02): dated events never sit in an undated day plan.
The static "A day in …" plans put recurring, date-bound events (e.g. the Full Moon Party) into the Morning/Midday/Afternoon slot.
Without a travel date and a confirmed organiser date they are taken out of the slot; a clearly conditional line is added instead.
Event names come from the town index (plan-index.json, field f). Idempotent."""
import json, re, os, sys, html
R = sys.argv[1] if len(sys.argv) > 1 else '.'
I = json.load(open(os.path.join(R, 'plan-index.json')))
SLOT = re.compile(r'<li><b>(Morning|Midday|Afternoon)</b><span>(.*?)</span></li>')
def run():
    n = []
    for t in I['towns']:
        ev = [e[0] for e in (t.get('f') or []) if e and e[0]]
        if not ev: continue
        f = os.path.join(R, t['id'] + '.html')
        if not os.path.exists(f): continue
        h = open(f).read(); o = h; hits = []
        def fix(m):
            txt = m.group(2); plain = html.unescape(txt)
            for e in ev:
                if plain.lower().startswith(e.lower()):
                    rest = re.sub(r'^[^,]*?,\s*(then\s+)?', '', plain, count=1) if ',' in plain else ''
                    hits.append((e, dict((x[0], x[1]) for x in t['f']).get(e, '')))
                    if not rest: return ''
                    return '<li><b>%s</b><span>%s</span></li>' % (m.group(1), html.escape(rest[:1].upper() + rest[1:], quote=False))
            return m.group(0)
        h = SLOT.sub(fix, h)
        if hits and 'dmEvCond' not in h:
            e, when = hits[0]
            line = '<li class="dmEvCond"><b>If your dates match</b><span>%s takes place %s. Plan it only once the organiser has confirmed the date and time for your stay – the moon phase alone is not a confirmation.</span></li>' % (html.escape(e), html.escape(when or 'on set dates'))
            h = re.sub(r'(<li><b>Evening</b><span>.*?</span></li>)', r'\1' + line.replace('\\', '\\\\'), h, count=1)
        if h != o: open(f, 'w').write(h); n.append(t['id'])
    print('day plans: dated events taken out of', len(n), 'plans', n[:12])
    return n
if __name__ == '__main__': run()
