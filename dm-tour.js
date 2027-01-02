/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
(function(W){/* 24.1 (shared with dm-photos): lookup of the photos checked in advance – one small file per 10° area */
if(!W.dmPre){var PRE={};W.dmPreKey=function(n,la,lo){n=String(n||'').trim().toLowerCase();if(!n)return null;return n+'|'+(la==null?'-':(+la).toFixed(2))+'|'+(lo==null?'-':(+lo).toFixed(2))};W.dmPre=function(k){var p=k.split('|'),la=parseFloat(p[p.length-2]),lo=parseFloat(p[p.length-1]),f=isFinite(la)&&isFinite(lo)?Math.floor(la/10)*10+'_'+Math.floor(lo/10)*10:(function(h){for(var i=0;i<k.length;i++)h=(h*31+k.charCodeAt(i))>>>0;return'nogeo-'+(h%128)})(0);if(!W.dmPreIx)W.dmPreIx=fetch('/water/index.json').then(function(r){return r.ok?r.json():{}}).then(function(j){return Array.isArray(j.photos)?j.photos:[]}).catch(function(){return[]});if(!PRE[f])PRE[f]=W.dmPreIx.then(function(ix){return ix.indexOf(f)<0?{}:fetch('/water/photos/'+f+'.json').then(function(r){return r.ok?r.json():{}})}).catch(function(){return{}});return PRE[f].then(function(d){var e=d&&d[k];if(e&&e.v===2&&Array.isArray(e.r)&&!e.r.length)return null;return e&&Array.isArray(e.r)?e.r:[]})}}
})(window);
/*! DipMapper (c) 2026 Torsten Sauter. All rights reserved. dipmapper.com/terms
 * 23.90 – the DipMapper tour: a 10-second animated film of what the site does, over large free photos from Wikimedia Commons
 * (featured and quality images, author and licence shown on screen). Pure HTML, CSS and SVG – no video file to download. */
(function (W, D) {
  'use strict';
  var IC = function (n) { return '<svg class="ic" aria-hidden="true" focusable="false"><use href="/icons.svg#i-' + n + '"/></svg>'; };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var N = W.DM_TOUR_N || {"picks": 1000, "countries": 123, "towns": 185, "waters": 195, "fish": 98, "species": 65, "guides": 15};   /* from counts.json */
  var fmt = function (n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); };
  var SC = [
    { k: 'DipMapper', logo: 1, h: 'Water intelligence.<br>Not a catalogue.', p: 'We know what you need on the water – and what is around you right now.', q: 'turquoise sea beach aerial', art: 'wave' },
    { k: '1 · The map', h: 'Everything around you', p: 'Swim spots, beaches, baths and boats on one map – with today\'s swim score.', q: 'lake swimming Switzerland', art: 'pins' },
    { k: '2 · Today for you', h: 'Your top 3 for today', p: 'Picked for your weather, the date and where you are – explained like a friend would.', q: 'snorkeling coral reef', art: 'dial' },
    { k: '3 · Curated', h: fmt(N.picks || 1000) + ' places worth the trip', p: 'Waterfalls, hot springs, fjords, reefs and whales in ' + (N.countries || 123) + ' countries – each with its own guide.', q: 'Iguazu Falls', art: 'cards' },
    { k: '4 · Live', h: 'What is open near you', p: 'Boat hire, dive centres, pools and saunas – live from the map, wherever you are.', q: 'humpback whale breaching', art: 'whale' }
  ];
  var DUR = 2000, FEAT = 'incategory:Featured_pictures_on_Wikimedia_Commons', QI = 'incategory:Quality_images';
  var ART = {
    wave: '<svg viewBox="0 0 240 120" class="tA tWave"><path d="M0 70 Q30 50 60 70 T120 70 T180 70 T240 70" /><path d="M0 88 Q30 68 60 88 T120 88 T180 88 T240 88" /><path d="M0 106 Q30 86 60 106 T120 106 T180 106 T240 106" /><circle cx="196" cy="30" r="16" class="sun"/></svg>',
    pins: '<svg viewBox="0 0 240 120" class="tA tPins"><rect x="8" y="10" width="224" height="104" rx="14" class="mapbg"/><path d="M20 80 C60 40 100 100 140 60 S210 50 228 30" class="river"/><g class="pin p1"><path d="M60 62c-9 0-15-7-15-15a15 15 0 0130 0c0 8-6 15-15 15z"/><circle cx="60" cy="47" r="5"/></g><g class="pin p2"><path d="M120 82c-9 0-15-7-15-15a15 15 0 0130 0c0 8-6 15-15 15z"/><circle cx="120" cy="67" r="5"/></g><g class="pin p3"><path d="M180 52c-9 0-15-7-15-15a15 15 0 0130 0c0 8-6 15-15 15z"/><circle cx="180" cy="37" r="5"/></g><circle cx="120" cy="64" r="44" class="ring"/></svg>',
    dial: '<svg viewBox="0 0 240 120" class="tA tDial"><path d="M40 104 A80 80 0 0 1 200 104" class="trk"/><path d="M40 104 A80 80 0 0 1 200 104" class="val"/><text x="120" y="96" text-anchor="middle" class="num">86</text><g class="bars"><rect x="18" y="20" width="10" height="30"/><rect x="32" y="12" width="10" height="38"/><rect x="198" y="18" width="10" height="32"/><rect x="212" y="26" width="10" height="24"/></g></svg>',
    cards: '<svg viewBox="0 0 240 120" class="tA tCards"><g class="c c1"><rect x="14" y="20" width="64" height="84" rx="10"/><circle cx="46" cy="50" r="14"/></g><g class="c c2"><rect x="88" y="12" width="64" height="92" rx="10"/><path d="M104 60 l16-18 16 18z"/></g><g class="c c3"><rect x="162" y="20" width="64" height="84" rx="10"/><path d="M176 64 q18 -24 36 0"/></g></svg>',
    whale: '<svg viewBox="0 0 240 120" class="tA tWhale"><path d="M0 92 Q60 80 120 92 T240 92" class="sea"/><path d="M120 92 C112 70 96 58 82 52 C98 56 110 60 120 70 C130 60 142 56 158 52 C144 58 128 70 120 92Z" class="tail"/><g class="drops"><circle cx="100" cy="40" r="3"/><circle cx="140" cy="34" r="3"/><circle cx="120" cy="26" r="2.5"/></g></svg>',
    fish: '<svg viewBox="0 0 240 120" class="tA tFish"><g class="f f1"><path d="M30 60 q24-20 48 0 q-24 20-48 0z"/><path d="M30 60 l-12-10 v20z"/></g><g class="f f2"><path d="M110 40 q20-16 40 0 q-20 16-40 0z"/><path d="M110 40 l-10-8 v16z"/></g><g class="f f3"><path d="M150 84 q22-18 44 0 q-22 18-44 0z"/><path d="M150 84 l-11-9 v18z"/></g><g class="bub"><circle cx="210" cy="40" r="4"/><circle cx="200" cy="24" r="3"/><circle cx="214" cy="12" r="2"/></g></svg>',
    isle: '<svg viewBox="0 0 240 120" class="tA tIsle"><path d="M0 90 Q60 80 120 90 T240 90" class="sea"/><path d="M60 90 Q90 54 120 90Z" class="land"/><path d="M150 90 Q170 70 190 90Z" class="land"/><path d="M90 90 V62 M90 62 q-10-6-18 0 M90 62 q10-6 18 0" class="palm"/><path d="M118 96 C140 100 150 100 170 96" class="ferry"/><rect x="150" y="96" width="18" height="6" rx="2" class="boat"/></svg>',
    plan: '<svg viewBox="0 0 240 120" class="tA tPlan"><g class="cal"><rect x="16" y="18" width="96" height="88" rx="10"/><path d="M16 38 H112"/><g class="d"><rect x="26" y="46" width="14" height="12" rx="3"/><rect x="46" y="46" width="14" height="12" rx="3" class="on"/><rect x="66" y="46" width="14" height="12" rx="3" class="on"/><rect x="86" y="46" width="14" height="12" rx="3"/><rect x="26" y="66" width="14" height="12" rx="3"/><rect x="46" y="66" width="14" height="12" rx="3" class="on"/></g></g><g class="cmp"><rect x="128" y="18" width="44" height="88" rx="10"/><rect x="180" y="18" width="44" height="88" rx="10"/><path d="M138 44 H162 M138 60 H158 M138 76 H164 M190 44 H214 M190 60 H210 M190 76 H216"/></g></svg>'
  };
  function photo(q, wd, ll) {
    wd = wd || 1920;
    /* 24.9.43: only clearly free licences (no NC/ND), and the file name must carry a distinctive word of what we asked for */
    var GENW = /^(the|and|with|from|aerial|view|photo|beach|beaches|lake|lakes|river|sea|water|bay|coast|island|park|tour|trip|boat|summer|winter|swimming|swim|town|harbour|harbor|turquoise|blue|green|white|small|great|little|north|south|east|west)$/;
    var fold = function (t) { return String(t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' '); };
    var qt = fold(q).split(' ').filter(function (w) { return w.length >= 4 && !GENW.test(w); });
    var relT = function (title) { if (!qt.length) { var all = fold(q).split(' ').filter(function (w) { return w.length >= 4 && !/^(aerial|view|photo)$/.test(w); }); var tt = fold(title); return !all.length || all.filter(function (w) { return tt.indexOf(w) >= 0; }).length >= Math.min(2, all.length); } var t = fold(title), hit = function (w) { return t.indexOf(w) >= 0 || (w.length > 6 && t.indexOf(w.slice(0, 6)) >= 0); }; /* 25.1.2: when we ask for an animal or an activity, a place-name match alone is not enough (a petrol station in Puerto Piramides is no whale tour) */ var sub = qt.filter(function (w) { return SUBJ.test(w); }); if (sub.length && !sub.some(hit) && !SYN.test(t)) return false; return qt.some(hit); };
    var SUBJ = /^(whales?|dolphins?|sharks?|mantas?|rays?|turtles?|seals?|orcas?|puffins?|manatees?|dugongs?|corals?|reefs?|diving|dive|snorkel\w*|kayak\w*|surf\w*|sardines?|penguins?|otters?|lions?|crocodiles?|fish\w*|wreck\w*|spawning|bioluminescen\w*|cichlids?|humpback|wildlife|birds?|salmon|trout)$/;
    var SYN = /(eubalaena|megaptera|balaen|cetace|delphin|tursiops|rhincodon|mobula|chelonia|caretta|trichechus|underwater|marine)/;
    var SCAN = /(\bfuel\b|petrol|gas station|\bypf\b|\bshell station|\bgarage\b|\bpage\b|\bbook\b|pilot|norie|\bchart\b|\btable\b|\bindex\b|\btext\b|\bscan|\bmap\b|locator|\bISS\s?\d|ISS0\d\d|landsat|modis|sentinel|satellite|astronaut|\bplate\b|engraving|drawing|lithograph|illustration|manuscript|newspaper|poster|stamp|\bcoin\b|logo|diagram|\bpdf\b|\bdjvu\b|\b1[0-8]\d\d\b|supermarket|grocery|\bstore\b|\bshop\b|shopping|\bmall\b|interior|\bbus\b|\btruck\b|parking|portrait|selfie|tourists|crowd|people|wedding|\bgirls?\b|\bboys?\b)/i;
    var LICOK = function (l) { return /^(CC0|CC BY(-SA)? \d|Public domain|PDM)/i.test(String(l || '').trim()) && !/NC|ND/.test(l); };
    var minW = wd <= 800 ? 800 : 1600, ratio = wd <= 800 ? 1.1 : 1.2;
    var key = 'dm_tour4_' + wd + '_' + q, c = null;
    try { c = JSON.parse(localStorage.getItem(key) || 'null'); if (c && Date.now() - c.t > 30 * 864e5) c = null; } catch (e) {}
    if (c) return Promise.resolve(c.v);
    /* 24.1: a photo checked in advance by the weekly job comes first */
    if (W.dmPreKey) {
      var g0 = ll && /^-?[\d.]+\|-?[\d.]+$/.test(ll) ? ll.split('|') : null, pk = W.dmPreKey(q, g0 ? g0[0] : null, g0 ? g0[1] : null);
      if (pk) return W.dmPre(pk).then(function (list) {
        /* 24.9.46: an empty advance check never means no photo – search live (cached for 30 days) */
        var x = (list || []).filter(function (y) { return (!y.t || relT(y.t)) && !SCAN.test(y.t || ''); })[0];
        if (x && x.s) { var src = wd <= 800 ? x.s.replace(/\/1280px-/, '/800px-') : x.s; return { src: src, page: x.p, by: x.a || 'Wikimedia Commons', lic: x.l }; }
        return net();
      });
    }
    return net();
    function net() {
    var geo = ll && /^-?[\d.]+\|-?[\d.]+$/.test(ll);
    /* 24.0: card pictures try the plain name first (best hit rate), then photos taken at the place; big hero pictures prefer featured and quality images */
    var tries = wd <= 800 ? [q, q + ' ' + QI].concat(geo ? ['@' + ll] : []) : [q + ' ' + FEAT, q + ' ' + QI, q].concat(geo ? ['@' + ll] : []);   /* 23.98 last try: free photos taken within 10 km of the place */
    function one(i) {
      if (i >= tries.length) return Promise.resolve(null);
      var u = tries[i].charAt(0) === '@'
        ? 'https://commons.wikimedia.org/w/api.php?action=query&format=json&origin=*&generator=geosearch&ggsnamespace=6&ggslimit=30&ggsradius=3000&ggscoord=' + encodeURIComponent(tries[i].slice(1)) + '&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=' + wd
        : 'https://commons.wikimedia.org/w/api.php?action=query&format=json&origin=*&generator=search&gsrnamespace=6&gsrlimit=12&gsrsearch=' + encodeURIComponent(tries[i] + ' filetype:bitmap') + '&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=' + wd;
      return fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) {
        var ps = j.query && j.query.pages ? Object.keys(j.query.pages).map(function (k) { return j.query.pages[k]; }).sort(function (a, b) { return (a.index || 0) - (b.index || 0); }) : [];
        for (var n = 0; n < ps.length; n++) {
          var ii = ps[n].imageinfo && ps[n].imageinfo[0]; if (!ii) continue;
          var md = ii.extmetadata || {}, lic = (md.LicenseShortName && md.LicenseShortName.value) || '';
          if ((W.dmBadPhoto && W.dmBadPhoto(ii.url)) || ii.width < minW || ii.width < ii.height * ratio || !LICOK(lic) || !relT(ps[n].title) || SCAN.test(ps[n].title)) continue;
          var tmp = D.createElement('div'); tmp.innerHTML = (md.Artist && md.Artist.value) || ''; var by = (tmp.textContent || '').trim().slice(0, 60) || 'Wikimedia Commons';
          var v = { src: ii.thumburl || ii.url, page: ii.descriptionurl, by: by, lic: lic };
          try { localStorage.setItem(key, JSON.stringify({ t: Date.now(), v: v })); } catch (e) {}
          return v;
        }
        return one(i + 1);
      }).catch(function () { return one(i + 1); });
    }
    return one(0);
    }
  }
  function tour(opts) {
    opts = opts || {};
    if (D.getElementById('dmTour')) return;
    var reduce = W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var el = D.createElement('div'); el.id = 'dmTour'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', 'DipMapper in 10 seconds');
    el.innerHTML = '<div class="tBg"><div class="tPh"></div><div class="tPh"></div><div class="tShade"></div></div>' +
      '<div class="tTop"><div class="tProg">' + SC.map(function () { return '<i><b></b></i>'; }).join('') + '</div><div class="tBtns"><button type="button" class="tPause" aria-label="Pause">❚❚</button><button type="button" class="tSkip">Skip</button></div></div>' +
      '<div class="tStage" aria-live="polite"></div><button type="button" class="tPrev" aria-label="Previous"></button><button type="button" class="tNext" aria-label="Next"></button><p class="tCred"></p>';
    D.body.appendChild(el); D.documentElement.classList.add('dmTourOn');
    var ph = el.querySelectorAll('.tPh'), stage = el.querySelector('.tStage'), bars = el.querySelectorAll('.tProg i'), cred = el.querySelector('.tCred');
    var i = -1, timer = 0, paused = false, front = 0, t0 = 0, left = DUR, done = false;
    var pics = SC.map(function (s) { return photo(s.q); });
    function setPhoto(n) {
      pics[n].then(function (v) {
        if (done || n !== i) return;
        var nx = ph[1 - front];
        if (!v) { nx.style.backgroundImage = ''; nx.className = 'tPh art a' + (n % 4); }
        else { var im = new Image(); im.onload = function () { if (n !== i) return; nx.style.backgroundImage = 'url("' + v.src + '")'; nx.className = 'tPh'; swap(); cred.innerHTML = 'Photo: <a href="' + esc(v.page) + '" target="_blank" rel="noopener">' + esc(v.by) + '</a> · ' + esc(v.lic) + ' · Wikimedia Commons'; }; im.src = v.src; return; }
        swap(); cred.textContent = '';
      });
    }
    function swap() { var nx = ph[1 - front], cur = ph[front]; nx.classList.add('on', 'kb'); cur.classList.remove('on'); front = 1 - front; }
    function show(n) {
      if (n >= SC.length) return end();
      if (n < 0) n = 0; i = n; var s = SC[n];
      [].forEach.call(bars, function (b, k) { b.className = k < n ? 'done' : k === n ? 'now' : ''; });
      stage.innerHTML = '<div class="tScene s' + n + '">' + (s.logo ? '<img class="tLogo" src="/img/logo25-a5bb62b7bc.webp" alt="DipMapper – Water intelligence" width="356" height="88">' : '') + '<p class="tK">' + esc(s.k) + '</p><h2>' + s.h + '</h2><div class="tArt">' + ART[s.art] + '</div><p class="tP">' + esc(s.p) + '</p></div>';
      setPhoto(n); if (n + 1 < SC.length) pics[n + 1].then(function (v) { if (v) { var im = new Image(); im.src = v.src; } });
      if (s.art === 'dial') { var t = stage.querySelector('.num'), k = 0; var iv = setInterval(function () { k += 4; if (k >= 86) { k = 86; clearInterval(iv); } if (t) t.textContent = k; }, 40); }
      left = DUR; run();
    }
    function run() { clearTimeout(timer); if (paused || reduce) return; t0 = Date.now(); el.style.setProperty('--d', left + 'ms'); el.classList.remove('paused'); timer = setTimeout(function () { show(i + 1); }, left); }
    function pause() { if (paused) { paused = false; el.querySelector('.tPause').setAttribute('aria-label', 'Pause'); el.querySelector('.tPause').textContent = '❚❚'; run(); } else { paused = true; clearTimeout(timer); left = Math.max(300, left - (Date.now() - t0)); el.classList.add('paused'); el.querySelector('.tPause').setAttribute('aria-label', 'Play'); el.querySelector('.tPause').textContent = '▶'; } }
    function close() { done = true; clearTimeout(timer); el.remove(); D.documentElement.classList.remove('dmTourOn'); D.removeEventListener('keydown', key); try { localStorage.setItem('dm_intro_2497', '1'); localStorage.setItem('dm_tour_90', '1'); } catch (e) {} if (opts.onClose) opts.onClose(); }
    function end() {
      clearTimeout(timer); i = SC.length; [].forEach.call(bars, function (b) { b.className = 'done'; });
      stage.innerHTML = '<div class="tScene tEnd"><img class="tLogo" src="/img/logo25-a5bb62b7bc.webp" alt="DipMapper – Water intelligence" width="280" height="69"><p class="tK">How it works</p><h2>Where to?</h2><ol class="tHow"><li><b>Search</b> a place – or use your location</li><li><b>See</b> your top 3 for today and everything around you on the map</li><li><b>Open</b> a place for its score, season, guide and directions</li></ol><form class="tF" action="/spots" method="get"><input name="q" type="search" placeholder="Town, island, lake or beach" aria-label="Where to"><button type="submit">' + IC('search') + ' Search</button></form>' +
        '<div class="tGo"><button type="button" class="tLoc">' + IC('locate') + ' Swim spots near me</button><a href="/browse">' + IC('book') + ' Everything A–Z</a><a href="/compare">' + IC('scale') + ' Compare towns</a><a href="/water-know-how">' + IC('lifebuoy') + ' Know-how</a></div>' +
        '<p><button type="button" class="tAgain">Watch again</button> · <button type="button" class="tClose">Start exploring</button></p></div>';
      stage.querySelector('.tLoc').onclick = function () { try { sessionStorage.setItem('dm_want_loc', '1'); } catch (e) {} close(); location.href = '/spots'; };
      stage.querySelector('.tAgain').onclick = function () { show(0); };
      stage.querySelector('.tClose').onclick = close;
      stage.querySelector('form').addEventListener('submit', function () { try { localStorage.setItem('dm_intro_2497', '1'); } catch (e) {} });
      if (!reduce) setTimeout(function () { var f = stage.querySelector('input'); if (f && W.innerWidth > 700) f.focus(); }, 60);
    }
    function key(e) { if (e.key === 'Escape') close(); else if (e.key === 'ArrowRight') show(i + 1); else if (e.key === 'ArrowLeft') show(i - 1); else if (e.key === ' ' && e.target === D.body) { e.preventDefault(); pause(); } }
    D.addEventListener('keydown', key);
    el.querySelector('.tSkip').onclick = function () { if (i >= SC.length) close(); else end(); };
    el.querySelector('.tPause').onclick = pause;
    el.querySelector('.tNext').onclick = function () { if (i < SC.length) show(i + 1); };
    el.querySelector('.tPrev').onclick = function () { show(Math.min(i, SC.length) - 1); };
    if (reduce) end(); else show(0);
    if (reduce) setPhoto(0);
  }
  W.dmTour = tour; W.dmTourPhoto = photo;
  if (W.__dmTourQ) { var q = W.__dmTourQ; W.__dmTourQ = null; tour(q); }
  if (W.__dmTourCb) { var cb = W.__dmTourCb; W.__dmTourCb = null; cb(); }
})(window, document);
