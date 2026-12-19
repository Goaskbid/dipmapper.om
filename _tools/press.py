"""Press monitor (24.9.29) – one engine, one configuration per product, strictly separate archives.

Each product has its own configuration (_tools/press/<product>.json): search terms and spellings, words that rule a
hit out (other things with the same name), publication tiers, specialist feeds. Every run:
  1. discovers candidate articles (GDELT news index, Wikipedia external-link index, the product's specialist RSS feeds);
  2. verifies each one: the page exists, robots.txt allows us, the product is really named in the text, publisher,
     date, language, whether it links to our domain (a real backlink is tracked separately from a mention);
  3. classifies it (reference type, tier, sentiment) and deduplicates it by canonical URL;
  4. publishes positive, neutral and mixed items to water/press/<product>.json (no sentiment, no notes in that file);
  5. keeps every item, including negative and excluded ones, in _tools/press/<product>-register.json with its history;
  6. opens ONE consolidated GitHub issue when coverage is significant AND negative – GitHub notifies the repository
     owner by e-mail. No address is stored anywhere in the code.
Copyright: no article text, no article images and no publisher logos are copied. The page shows our own English
summary, the headline, the date, the country, a monogram tile we draw ourselves and the link to the original.
Polite: identifying User-Agent, robots.txt respected, one request at a time, hard time budget."""
import json, os, re, sys, time, hashlib, html, urllib.request, urllib.parse, urllib.robotparser
LANG = {'en': 'English', 'de': 'German', 'fr': 'French', 'it': 'Italian', 'es': 'Spanish', 'pt': 'Portuguese', 'nl': 'Dutch', 'pl': 'Polish', 'sv': 'Swedish', 'da': 'Danish', 'no': 'Norwegian', 'fi': 'Finnish', 'cs': 'Czech', 'hr': 'Croatian', 'el': 'Greek', 'tr': 'Turkish', 'ja': 'Japanese', 'zh': 'Chinese', 'ko': 'Korean', 'th': 'Thai'}
UA = 'DipMapperPressMonitor/1.0 (+https://dipmapper.com/press)'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def category(cfg, host, h):
    """Editorial category from the tier list and the page itself (no guessing beyond that)."""
    t = tier(cfg, host)
    if t == 1: return 'Major media'
    if re.search(r'(?i)(wordpress|blogger|substack|ghost\.io|medium\.com|/blog/|"@type"\s*:\s*"BlogPosting")', h + host): return 'Specialist blog'
    if t == 2: return 'National and specialist media'
    return cfg.get('category_default', 'Specialist media')

def get(u, t=30, accept='*/*'):
    r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA, 'Accept': accept}), timeout=t)
    return r.geturl(), r.read(2_000_000).decode('utf-8', 'replace')
_robots = {}
def allowed(u):
    p = urllib.parse.urlsplit(u); base = '%s://%s' % (p.scheme, p.netloc)
    if base not in _robots:
        rp = urllib.robotparser.RobotFileParser(base + '/robots.txt')
        try: rp.read()
        except Exception: rp = None
        _robots[base] = rp
    rp = _robots[base]
    return True if rp is None else rp.can_fetch(UA, u)
def canon(u):
    p = urllib.parse.urlsplit(u.strip())
    q = [(k, v) for k, v in urllib.parse.parse_qsl(p.query) if not k.lower().startswith(('utm_', 'fbclid', 'gclid', 'ref'))]
    return urllib.parse.urlunsplit((p.scheme.lower(), p.netloc.lower().removeprefix('www.'), p.path.rstrip('/') or '/', urllib.parse.urlencode(q), ''))
def meta(h, *names):
    for n in names:
        m = re.search(r'<meta[^>]+(?:property|name|itemprop)=["\']%s["\'][^>]*content=["\']([^"\']+)' % re.escape(n), h, re.I) or \
            re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name|itemprop)=["\']%s["\']' % re.escape(n), h, re.I)
        if m: return html.unescape(m.group(1)).strip()
    return ''
def text_of(h):
    h = re.sub(r'(?is)<(script|style|noscript|nav|footer|header|aside)[^>]*>.*?</\1>', ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h)))
POS = r'\b(useful|excellent|great|helpful|recommend\w*|handy|impressive|best|praised|innovative|reliable|accurate|clever|easy to use)\b'
NEG = r'\b(inaccurate|wrong|misleading|error|errors|unreliable|flawed|privacy (?:risk|concern)|security (?:flaw|risk)|scam|outdated|dangerous|criticis\w+|complain\w*|fails?|failed|problem\w*|lawsuit|breach)\b'
def classify(cfg, txt, title):
    low = txt.lower(); t = title.lower(); names = [n.lower() for n in cfg['terms']]
    near = ' '.join(low[max(0, m.start() - 400): m.end() + 400] for n in names for m in re.finditer(re.escape(n), low))
    kind = 'mention'
    if re.search(r'\b(review|tested|we tried|hands-on)\b', t) and any(n in t for n in names): kind = 'review'
    elif re.search(r'\b(according to|data (?:from|by)|figures from|ranking by|analysis by|source:)\b', near): kind = 'data citation'
    elif re.search(r'\b(methodolog|index|score)\w*', near) and re.search(r'\b(method|weight|calculat)\w*', near): kind = 'methodology reference'
    elif re.search(r'\b(compared? (?:with|to)|alternatives?|versus|vs\.?)\b', near): kind = 'comparison'
    elif re.search(r'\b(recommend\w*|worth (?:a )?(?:look|visit)|try)\b', near): kind = 'recommendation'
    p, n = len(re.findall(POS, near)), len(re.findall(NEG, near))
    sentiment = 'negative' if n >= 3 and n > 2 * p else 'mixed' if n and p else 'positive' if p >= 2 else 'neutral'
    return kind, sentiment
def tier(cfg, host):
    host = host.removeprefix('www.')
    for t in ('1', '2', '3'):
        if any(host == d or host.endswith('.' + d) for d in cfg['tiers'].get(t, [])): return int(t)
    return 3
def synopsis(cfg, a):
    """Our own English summary, written only from facts we verified – never copied text."""
    what = {'mention': 'mentions %s', 'review': 'reviews %s', 'data citation': 'cites data from %s',
            'methodology reference': 'refers to the method behind %s', 'comparison': 'compares %s with other services',
            'recommendation': 'recommends %s to its readers'}[a['type']] % cfg['name']
    s = '%s %s in an article headlined "%s", published %s. ' % (a['publication'], what, a['headline_en'], a['date'] or 'on an undated page')
    s += 'The article links directly to %s. ' % cfg['domain'] if a['backlink'] else 'The article names %s but does not link to it. ' % cfg['name']
    if a['access'] != 'open': s += 'Parts of the article are behind a paywall. '
    s += 'It is written in %s and %s. ' % (LANG.get(a['language'], 'another language'), 'names %s %d times' % (cfg['name'], a['hits']) if a.get('hits', 0) > 1 else 'names %s once' % cfg['name'])
    s += 'Read the full piece at the publisher for the context and the exact wording.'
    return s
def discover(cfg, deadline):
    found = {}
    q = ' OR '.join('"%s"' % t for t in cfg['terms'])
    try:  # GDELT DOC 2.0 – worldwide news index, 65 languages, free for any use with credit
        _, b = get('https://api.gdeltproject.org/api/v2/doc/doc?' + urllib.parse.urlencode({'query': '(%s)' % q, 'mode': 'ArtList', 'format': 'json', 'maxrecords': 250, 'timespan': cfg.get('gdelt_span', '3months')}), 60)
        for a in (json.loads(b or '{}').get('articles') or []): found.setdefault(canon(a['url']), {'url': a['url'], 'via': 'gdelt', 'lang': a.get('language', ''), 'country': a.get('sourcecountry', '')})
    except Exception as e: print('gdelt', e)
    try:  # pages on Wikipedia that link to the domain
        _, b = get('https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode({'action': 'query', 'list': 'exturlusage', 'euquery': cfg['domain'], 'eulimit': 100, 'format': 'json'}), 30)
        for a in json.loads(b)['query']['exturlusage']:
            u = 'https://en.wikipedia.org/wiki/' + urllib.parse.quote(a['title'].replace(' ', '_'))
            found.setdefault(canon(u), {'url': u, 'via': 'wikipedia-links'})
    except Exception as e: print('wikipedia', e)
    for f in cfg.get('feeds', []):  # the product's own specialist publications
        if time.time() > deadline: break
        try:
            _, b = get(f, 30, 'application/rss+xml,application/xml')
            for blk in re.findall(r'(?is)<(?:item|entry)\b(.*?)</(?:item|entry)>', b):
                if any(t.lower() in blk.lower() for t in cfg['terms']):
                    m = re.search(r'(?is)<link[^>]*>(.*?)</link>', blk) or re.search(r'<link[^>]+href="([^"]+)"', blk)
                    if m: u = html.unescape(m.group(1)).strip(); found.setdefault(canon(u), {'url': u, 'via': 'feed'})
        except Exception as e: print('feed', f, e)
    return found
def verify(cfg, cand):
    u = cand['url']
    if not allowed(u): return None, 'robots.txt disallows'
    final, h = get(u, 40, 'text/html')
    txt = text_of(h); low = txt.lower()
    if not any(t.lower() in low for t in cfg['terms']): return None, 'product not named on the page'
    if any(x.lower() in low for x in cfg.get('exclude', [])) and not cfg['domain'] in h: return None, 'other meaning of the name'
    host = urllib.parse.urlsplit(final).netloc.lower()
    if any(host.removeprefix('www.').endswith(d) for d in cfg.get('blocked_hosts', [])): return None, 'own site, social network or listing site'
    title = meta(h, 'og:title', 'twitter:title') or (re.search(r'(?is)<title[^>]*>(.*?)</title>', h) or [None, ''])[1].strip()
    date = (meta(h, 'article:published_time', 'datePublished', 'pubdate', 'date', 'dc.date') or '')[:10]
    lang = (re.search(r'<html[^>]+lang=["\']([a-zA-Z-]+)', h) or [None, cand.get('lang', '')])[1][:2].lower()
    kind, sent = classify(cfg, txt, title)
    backlink = bool(re.search(r'href=["\']https?://(?:www\.)?%s' % re.escape(cfg['domain']), h, re.I))
    a = {'id': hashlib.sha1(canon(final).encode()).hexdigest()[:12], 'product': cfg['id'], 'url': final, 'publication': meta(h, 'og:site_name') or host.removeprefix('www.'),
         'headline': html.unescape(title)[:220], 'headline_en': html.unescape(title)[:220] if lang in ('en', '') else '', 'language': lang or 'und',
         'date': date, 'discovered': time.strftime('%Y-%m-%d'), 'country': cand.get('country', ''), 'tier': tier(cfg, host),
         'category': category(cfg, host, h), 'subjects': [x for x in cfg.get('subjects', []) if x.split()[0].lower().rstrip('s') in low][:4], 'type': kind, 'sentiment': sent, 'backlink': backlink,
         'access': 'paywall' if re.search(r'(?i)(isAccessibleForFree["\']?\s*:\s*["\']?false|paywall)', h) else 'open',
         'thumb': 'monogram', 'thumb_status': 'own monogram – no third-party image used', 'verified': 'verified', 'checked': time.strftime('%Y-%m-%d')}
    a['hits'] = sum(low.count(t.lower()) for t in cfg['terms'][:1])
    a['status'] = 'published' if sent != 'negative' and a['headline_en'] else 'held'
    if not a['headline_en']: a['note'] = 'headline needs an English translation before publication'
    a['synopsis'] = synopsis(cfg, a) if a['headline_en'] else ''
    return a, ''
def run(product, budget=240):
    global UA
    deadline = time.time() + budget
    cfg = json.load(open(os.path.join(ROOT, '_tools', 'press', product + '.json')))
    UA = '%sPressMonitor/1.0 (+https://%s/press)' % (cfg['name'], cfg['domain'])
    regp = os.path.join(ROOT, '_tools', 'press', product + '-register.json')
    reg = json.load(open(regp)) if os.path.exists(regp) else {'product': product, 'items': {}, 'rejected': {}, 'log': []}
    cands = discover(cfg, deadline); new = 0
    for k, c in cands.items():
        if time.time() > deadline: break
        if k in reg['items'] or k in reg['rejected']: continue
        try:
            a, why = verify(cfg, c)
            if a: reg['items'][k] = a; new += 1
            else: reg['rejected'][k] = {'url': c['url'], 'why': why, 'on': time.strftime('%Y-%m-%d')}
        except Exception as e: reg['rejected'][k] = {'url': c['url'], 'why': 'not reachable: %s' % str(e)[:80], 'on': time.strftime('%Y-%m-%d'), 'retry': True}
        time.sleep(1)
    for k in [k for k, v in reg['rejected'].items() if v.get('retry') and v['on'] < time.strftime('%Y-%m-%d', time.gmtime(time.time() - 7 * 86400))]: reg['rejected'].pop(k)
    for k, a in list(reg['items'].items()):  # monthly link check; dead links are kept in the register, hidden on the page
        if time.time() > deadline: break
        if a.get('checked', '') < time.strftime('%Y-%m-%d', time.gmtime(time.time() - 30 * 86400)):
            try: get(a['url'], 30); a['checked'] = time.strftime('%Y-%m-%d'); a.pop('dead', None)
            except Exception: a['dead'] = True
    alerts = [a for a in reg['items'].values() if a['sentiment'] == 'negative' and a['tier'] <= cfg.get('alert_tier', 2) and not a.get('alerted')]
    if alerts and os.environ.get('GITHUB_TOKEN') and os.environ.get('GITHUB_REPOSITORY'):
        body = '\n\n'.join('**%s** – %s (%s, %s)\n%s\nType: %s · Tier %d · Sentiment: negative\nWhy it matters: tier %d publication; criticism near the product name.' % (a['publication'], a['headline'], a['date'], a['country'] or 'country unknown', a['url'], a['type'], a['tier'], a['tier']) for a in alerts)
        hdr = {'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN'], 'Accept': 'application/vnd.github+json', 'User-Agent': UA}
        title = '[press alert] %s: %d significant critical article(s)' % (cfg['name'], len(alerts))
        def post(url, payload): urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(payload).encode(), headers=hdr), timeout=30)
        try:  # an issue e-mails the repository owner; needs 'issues: write' in the workflow
            post('https://api.github.com/repos/%s/issues' % os.environ['GITHUB_REPOSITORY'], {'title': title, 'body': body}); how = 'issue'
        except Exception as e:
            try:  # fallback that works with 'contents: write' only: a comment on the current commit notifies the repository's watchers (the owner by default)
                post('https://api.github.com/repos/%s/commits/%s/comments' % (os.environ['GITHUB_REPOSITORY'], os.environ.get('GITHUB_SHA', '')), {'body': '## ' + title + '\n\n' + body}); how = 'commit comment'
            except Exception as e2: how = None; print('press alert not delivered', e, e2)
        if how:
            for a in alerts: a['alerted'] = time.strftime('%Y-%m-%d') + ' via ' + how
    pub = [{k: v for k, v in a.items() if k not in ('sentiment', 'note', 'alerted', 'status', 'hits')} for a in reg['items'].values() if a['status'] == 'published' and not a.get('dead')]
    pub.sort(key=lambda a: a['date'] or '', reverse=True); pub.sort(key=lambda a: a['tier'])  # tier 1 first, newest first inside each tier
    items = list(reg['items'].values())
    m = {'verified': len(items), 'published': len(pub), 'publications': len({a['publication'] for a in pub}), 'countries': len({a['country'] for a in pub if a['country']}),
         'tier1': sum(a['tier'] == 1 for a in pub), 'tier2': sum(a['tier'] == 2 for a in pub), 'tier3': sum(a['tier'] == 3 for a in pub),
         'reviews': sum(a['type'] == 'review' for a in pub), 'data_citations': sum(a['type'] == 'data citation' for a in pub),
         'methodology': sum(a['type'] == 'methodology reference' for a in pub), 'backlinks': sum(bool(a['backlink']) for a in items),
         'negative_on_record': sum(a['sentiment'] == 'negative' for a in items), 'referral_traffic': 'not measured (no analytics on the site)'}
    reg['log'].append({'at': time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()), 'candidates': len(cands), 'new': new, 'metrics': m}); reg['log'] = reg['log'][-120:]
    json.dump(reg, open(regp, 'w'), indent=1, ensure_ascii=False)
    out = os.path.join(ROOT, 'water', 'press', product + '.json')
    json.dump({'product': cfg['name'], 'updated': time.strftime('%Y-%m-%d'), 'metrics': {k: m[k] for k in ('published', 'publications', 'countries', 'tier1', 'tier2', 'tier3', 'reviews', 'data_citations', 'methodology')},
               'sources_monitored': ['GDELT global news index (65 languages)', 'Wikipedia external-link index', '%d specialist feeds' % len(cfg.get('feeds', []))], 'articles': pub},
              open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
    page = os.path.join(ROOT, cfg.get('page', 'press-coverage.html'))
    if os.path.exists(page):  # the page is indexable only once there is something real to show
        s = open(page).read(); want = 'index,follow' if pub else 'noindex,follow'
        s2 = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="%s">' % want, s, count=1)
        if s2 != s: open(page, 'w').write(s2)
    print('press', product, 'candidates', len(cands), 'new', new, m)
    return m
if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else 'dipmapper', int(sys.argv[2]) if len(sys.argv) > 2 else 240)
