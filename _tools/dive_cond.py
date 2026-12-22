"""DipMapper 24.9.49 – Dive conditions on every dive, snorkel and wreck page (guide pages, highlight pages and map records).
One structured view, linked to the activity, the place and its season:
  static (crawlable): activity, level / depth / current where our dive notes have them, best months, typical sightings from
  our dive notes (DM_DIVE, with the date it was written), what no public source can tell (visibility) and the sources;
  live (dm-divecond.js, through dm-compliance.js): 7 days of waves (NOAA WAVEWATCH III), wind and rain (MET Norway) and the latest
  water temperature (NOAA Coral Reef Watch) with a rule-of-thumb snorkel / dive verdict per day, wetsuit advice from the water temperature, and the modelled
  tide (EOT20) through dm-tide.js. Nothing is invented: when a model has no sea data here (lakes, rivers, fissures),
  the view says so. Idempotent between <!--dmDiveC--> markers.   Usage: python3 _tools/dive_cond.py [repo]"""
import glob, hashlib, html, json, math, os, re, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
E = lambda s: html.escape(str(s), quote=True)
ACT = {'Diving': 'dive', 'Wreck dive': 'dive', 'Snorkelling': 'snorkel', 'Snorkelling trip': 'snorkel', 'Snorkel trail': 'snorkel'}
MON = 'January February March April May June July August September October November December'.split()
RX = re.compile(r'<!--dmDiveC-->.*?<!--/dmDiveC-->', re.S)
STOP = {'diving', 'dive', 'snorkelling', 'snorkel', 'reef', 'reefs', 'island', 'islands', 'the', 'and', 'with', 'national', 'park', 'trip', 'bay', 'lagoon', 'sharks', 'shark'}
def toks(s): return {w for w in re.findall(r'[a-z]{4,}', s.lower()) if w not in STOP}
def km(a, b, c, d):
    p = math.pi / 180; x = math.sin((c - a) * p / 2); y = math.sin((d - b) * p / 2)
    return 12742 * math.asin(math.sqrt(x * x + math.cos(a * p) * math.cos(c * p) * y * y))
def ver(f):
    try: return hashlib.md5(open(os.path.join(R, f), 'rb').read()).hexdigest()[:12]
    except Exception: return '0'
def months(ms):
    m = sorted({int(x) for x in ms.split(',') if x.strip().isdigit() and 1 <= int(x) <= 12})
    if not m: return ''
    if len(m) == 12: return 'all year'
    runs, start, prev = [], m[0], m[0]
    for x in m[1:] + [None]:
        if x == prev + 1: prev = x; continue
        runs.append((start, prev)); start = prev = x
    if len(runs) > 1 and runs[0][0] == 1 and runs[-1][1] == 12: runs = [(runs[-1][0], runs[0][1])] + runs[1:-1]
    return ', '.join(MON[a - 1] if a == b else '%s to %s' % (MON[a - 1], MON[b - 1]) for a, b in runs)

def load_spots():
    for f in glob.glob(os.path.join(R, 'sx', 'd-*.js')):
        s = open(f, encoding='utf8').read()
        if 'DM_DIVE' not in s: continue
        try: return json.loads(s[s.find('{', s.find('DM_DIVE')):s.rstrip().rstrip(';').rfind('}') + 1])['spots']
        except Exception: pass
    return []

def run():
    spots = load_spots(); byid = {x['id']: x for x in spots}
    tide_v, js_v = ver('dm-tide.js'), ver('dm-divecond.js')
    files = glob.glob(os.path.join(R, '*.html')) + glob.glob(os.path.join(R, 'pick', '*.html')) + glob.glob(os.path.join(R, 'hl', '*.html')) + glob.glob(os.path.join(R, 'p', '*.html'))
    done, ch = 0, []
    for f in sorted(files):
        s = open(f, encoding='utf8').read(); s0 = s
        if 'Activity</dt><dd>' not in s and '<!--dmDiveC-->' not in s: continue
        s = RX.sub('', s); s = re.sub(r'<script src="/dm-divecond\.js\?v=[0-9a-f]+" defer></script>', '', s)
        m = re.search(r'<dl[^>]*data-ms="([^"]*)"[^>]*data-la="([^"]+)" data-lo="([^"]+)"><dt>Activity</dt><dd>([^<]+)</dd>.*?</dl>', s, re.S)
        if not m or m.group(4) not in ACT:
            if s != s0: open(f, 'w', encoding='utf8').write(s); ch.append(os.path.relpath(f, R))
            continue
        la, lo, kind = float(m.group(2)), float(m.group(3)), ACT[m.group(4)]
        name = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S); name = html.unescape(re.sub(r'<[^>]+>', '', name.group(1))).strip() if name else ''
        pid = os.path.basename(f)[5:-5] if os.path.basename(f).startswith('pick-') else os.path.basename(f)[:-5]
        sp = byid.get(pid)
        if not sp:
            c = [(km(la, lo, x['la'], x['lo']), x) for x in spots if toks(x['n']) & toks(name + ' ' + pid.replace('-', ' '))]
            c = [x for x in c if x[0] < 60]
            sp = min(c, key=lambda x: x[0])[1] if c else None
        cb = re.search(r'<section class="dCondBox">.*?</section>', s, re.S)
        lv = {}
        if cb:
            for k, v in re.findall(r'<dt>([^<]+)</dt><dd>(.*?)</dd>', cb.group(0)): lv[k] = html.unescape(re.sub(r'<[^>]+>', '', v)).strip()
        rows = [('Activity', '%s – <a href="/%s">%s guide</a>' % (E(m.group(4)), 'diving' if kind == 'dive' else 'snorkel', 'Diving' if kind == 'dive' else 'Snorkelling'))]
        for k in ('Level', 'Depth', 'Current'):
            if lv.get(k): rows.append((k if k != 'Level' else 'Experience level', E(lv[k])))
        note = re.search(r'</dl><p>(.*?)</p>', cb.group(0), re.S) if cb else None
        if note and rows[-1][0] in ('Experience level', 'Depth', 'Current'): rows[-1] = (rows[-1][0], rows[-1][1] + '<small>%s</small>' % E(html.unescape(re.sub(r'<[^>]+>', '', note.group(1))).strip()))
        if not any(r[0] == 'Experience level' for r in rows): rows.append(('Experience level', 'Not graded by us for this site – your dive centre places you by certification and logged dives.'))
        bm = months(m.group(1))
        if bm: rows.append(('Season', 'Best: %s. <a href="/wildlife-calendar">Sea-life calendar</a>' % E(bm)))
        if sp and sp.get('see'): rows.append(('Typical sightings', '%s <small>What divers usually meet here in season, from our dive notes for %s.</small>' % (E(sp['see']), E(sp['n']))))
        rows.append(('Visibility', 'Not shown: no public model forecasts underwater visibility. Plankton, run-off after rain and swell change it day to day – the dive centre reports it each morning.'))
        dl = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (k, v) for k, v in rows)
        inland = bool(re.search(r'fissure|river|rio |lake|spring|cenote|float|cichlid|quarry|silfra|sinkhole|freshwater', (name + ' ' + pid + ' ' + (sp or {}).get('n', '') + ' ' + (sp or {}).get('see', '')).lower()))
        cfg = json.dumps({'la': la, 'lo': lo, 'k': kind, 'tv': tide_v, 'sea': 0 if inland else 1}, separators=(',', ':'))
        blk = ('<!--dmDiveC--><section class="dmDiveC" data-dm-section="Overview" data-dc=\'%s\' aria-labelledby="dcH"><span class="dcK">Conditions</span>'
               '<h2 id="dcH">%s conditions this week</h2><p class="dcP">Waves and wind for the next seven days from forecast models, the latest water temperature, the tide, the season and what lives here. Use it to pick the day – the dive centre decides on the boat.</p>'
               '<div class="dcLive" aria-live="polite"><p class="dcWait"><span class="dcSpin" aria-hidden="true"></span>Loading the 7-day sea forecast …</p></div>'
               '%s'
               '<dl class="dcFacts">%s</dl>'
               '<p class="dcSrc">Sources: waves – NOAA WAVEWATCH III global model via PacIOOS (public domain, grid about 50 km, so a sheltered reef can be calmer and a channel rougher than shown); water temperature – NOAA Coral Reef Watch satellite analysis (public domain); wind and rain – MET Norway forecast (CC BY 4.0). Tides: EOT20 model, DGFI-TUM (CC BY 4.0). Season and sightings: DipMapper dive notes.</p>'
               '</section><!--/dmDiveC-->') % (E(cfg), E(name or 'Dive'), '' if inland else '<div class="dcTide"><h3>Tide</h3><div class="dmTideLive" data-la="%.5f" data-lo="%.5f"></div></div>' % (la, lo), dl)
        at = m.end()
        s = s[:at] + blk + s[at:]
        s = s.replace('</body>', '<script src="/dm-divecond.js?v=%s" defer></script></body>' % js_v, 1)
        done += 1
        if s != s0: open(f, 'w', encoding='utf8').write(s); ch.append(os.path.relpath(f, R))
    print('dive_cond: %d dive, snorkel and wreck pages with a conditions view (%d changed)' % (done, len(ch))); return ch
if __name__ == '__main__': run()
