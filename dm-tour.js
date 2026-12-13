/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
(function(W){/* 24.1 (shared with dm-photos): lookup of the photos checked in advance – one small file per 10° area */
if(!W.dmPre){var PRE={};W.dmPreKey=function(n,la,lo){n=String(n||'').trim().toLowerCase();if(!n)return null;return n+'|'+(la==null?'-':(+la).toFixed(2))+'|'+(lo==null?'-':(+lo).toFixed(2))};W.dmPre=function(k){var p=k.split('|'),la=parseFloat(p[p.length-2]),lo=parseFloat(p[p.length-1]),f=isFinite(la)&&isFinite(lo)?Math.floor(la/10)*10+'_'+Math.floor(lo/10)*10:(function(h){for(var i=0;i<k.length;i++)h=(h*31+k.charCodeAt(i))>>>0;return'nogeo-'+(h%128)})(0);if(!W.dmPreIx)W.dmPreIx=fetch('/water/index.json').then(function(r){return r.ok?r.json():{}}).then(function(j){return Array.isArray(j.photos)?j.photos:[]}).catch(function(){return[]});if(!PRE[f])PRE[f]=W.dmPreIx.then(function(ix){return ix.indexOf(f)<0?{}:fetch('/water/photos/'+f+'.json').then(function(r){return r.ok?r.json():{}})}).catch(function(){return{}});return PRE[f].then(function(d){var e=d&&d[k];if(e&&e.v===2&&Array.isArray(e.r)&&!e.r.length)return null;return e&&Array.isArray(e.r)?e.r:[]})}}
})(window);
/*! DipMapper (c) 2026 Torsten Sauter. All rights reserved. dipmapper.com/terms
 * 24.8 – the DipMapper film (24 seconds, plays in full; 23.90 was a short film): an animated film of what the site does, over large free photos from Wikimedia Commons
 * (featured and quality images, author and licence shown on screen). Pure HTML, CSS and SVG – no video file to download. */
(function (W, D) {
  'use strict';
  var IC = function (n) { return '<svg class="ic" aria-hidden="true" focusable="false"><use href="/icons.svg#i-' + n + '"/></svg>'; };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var N = W.DM_TOUR_N || {"picks": 775, "towns": 185, "waters": 195, "fish": 98, "species": 65, "guides": 15};   /* from counts.json */
  var SC = [
    { k: 'Why DipMapper', h: 'All things water.<br>One place.', p: 'One free map for swimming, boats, sea life, diving and fishing – with official water grades, real seasons and the source behind every fact.', q: 'turquoise sea beach aerial', art: 'wave', logo: 1 },
    { k: 'What we do', h: 'We know what’s around you – and what you need today', p: 'Water quality, weather, tides, sea temperature, seasons and places, read together for where you are. Built on 22,000 graded bathing waters, live sea and weather data and ' + (N.picks || 775) + ' curated experiences in more than 100 countries.', q: 'tropical island aerial lagoon', art: 'count' },
    { k: '1 · The live map', h: 'Every pin is a place<br>worth the trip', p: 'Tap a pin: photos, today’s water and weather, the swim score and directions. A green ring means in season right now.', q: 'lake swimming Switzerland', art: 'live' },
    { k: '2 · Eat & drink', h: 'Fish restaurants and<br>beach bars on the map', p: 'One tap on “Eat & drink” – opening hours, open now, parking and the way there.', q: 'seafood restaurant harbour', art: 'eat' },
    { k: '3 · Things to do', h: 'Boats, reefs, whales,<br>thermal baths', p: 'With the best months, the rules and how to choose a good operator.', q: 'snorkeling coral reef', art: 'cards' },
    { k: '4 · Under the surface', h: 'Diving, fishing, nature', p: (N.waters || 195) + ' fishing waters, ' + (N.fish || 98) + ' fish, islands, waterfalls, ferries – and rankings that explain the numbers.', q: 'scuba diver reef fish', art: 'fish' },
    { k: '5 · Plan', h: 'Compare and plan', p: (N.towns || 185) + ' towns side by side, the best month, tides and water quality – free, no account.', q: 'mediterranean harbour town', art: 'plan' }
  ];
  var SHORT = [
    { k: 'Why DipMapper', h: 'All things water.<br>One place.', p: 'One free map for swimming, boats, sea life, diving and fishing – with official water grades, real seasons and the source behind every fact.', q: 'turquoise sea beach aerial', art: 'wave', logo: 1 },
    { k: 'What we do', h: 'We know what’s around you – and what you need today', p: 'Water quality, weather, tides, sea temperature, seasons and places, read together for where you are. Built on 22,000 graded bathing waters, live sea and weather data and ' + (N.picks || 775) + ' curated experiences in more than 100 countries.', q: 'tropical island aerial lagoon', art: 'count' },
    { k: 'Easy', h: 'Type it. See it on the map. Go.', p: 'Tap a pin for photos, today’s water and the way there – with fish restaurants and beach bars nearby.', q: 'lake swimming Switzerland', art: 'live' }
  ];
  var DUR = 3400, FEAT = 'incategory:Featured_pictures_on_Wikimedia_Commons', QI = 'incategory:Quality_images';
  var ART = {
    count: '<svg viewBox="0 0 240 120" class="tA tCount"><g class="gl"><circle cx="120" cy="60" r="46"/><path d="M74 60h92M120 14c-18 16-18 76 0 92M120 14c18 16 18 76 0 92M82 36h76M82 84h76"/></g><g class="dots"><circle cx="96" cy="44" r="3.5"/><circle cx="140" cy="38" r="3.5"/><circle cx="150" cy="70" r="3.5"/><circle cx="104" cy="78" r="3.5"/><circle cx="128" cy="92" r="3.5"/><circle cx="86" cy="60" r="3.5"/><circle cx="160" cy="52" r="3.5"/><circle cx="118" cy="56" r="3.5"/></g></svg>',
    live: '<svg viewBox="0 0 240 120" class="tA tLive"><rect x="6" y="6" width="228" height="108" rx="14" class="mapbg"/><path d="M14 92 C60 60 90 104 130 72 S200 40 226 24" class="river"/><g class="ring"><circle cx="70" cy="58" r="13"/></g><g class="pin p1"><path d="M70 64c-8 0-13-6-13-13a13 13 0 0126 0c0 7-5 13-13 13z"/><circle cx="70" cy="51" r="4.5"/></g><g class="pin p2"><path d="M128 70c-7 0-12-5-12-12a12 12 0 0124 0c0 7-5 12-12 12z"/><circle cx="128" cy="58" r="4"/></g><g class="pin p3"><path d="M182 46c-7 0-12-5-12-12a12 12 0 0124 0c0 7-5 12-12 12z"/><circle cx="182" cy="34" r="4"/></g><g class="card"><rect x="138" y="70" width="88" height="38" rx="8"/><rect x="146" y="78" width="40" height="6" rx="3" class="ln"/><rect x="146" y="90" width="62" height="5" rx="2.5" class="ln2"/><text x="214" y="88" text-anchor="end" class="sc">86</text></g></svg>',
    eat: '<svg viewBox="0 0 240 120" class="tA tEat"><path d="M0 94 Q60 82 120 94 T240 94" class="sea"/><g class="pin e1"><path d="M60 70c-8 0-13-6-13-13a13 13 0 0126 0c0 7-5 13-13 13z"/><path d="M56 50v8M60 50v8M64 50v8" class="fk"/></g><g class="pin e2"><path d="M120 60c-8 0-13-6-13-13a13 13 0 0126 0c0 7-5 13-13 13z"/><circle cx="120" cy="47" r="4"/></g><g class="pin e3"><path d="M180 72c-8 0-13-6-13-13a13 13 0 0126 0c0 7-5 13-13 13z"/><path d="M176 54h8l-4 7z" class="gl2"/></g><circle cx="204" cy="26" r="12" class="sun"/></svg>',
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
    var minW = wd <= 800 ? 800 : 1600, ratio = wd <= 800 ? 1.1 : 1.2;
    var key = 'dm_tour2_' + wd + '_' + q, c = null;
    try { c = JSON.parse(localStorage.getItem(key) || 'null'); if (c && Date.now() - c.t > 30 * 864e5) c = null; } catch (e) {}
    if (c) return Promise.resolve(c.v);
    /* 24.1: a photo checked in advance by the weekly job comes first */
    if (W.dmPreKey) {
      var g0 = ll && /^-?[\d.]+\|-?[\d.]+$/.test(ll) ? ll.split('|') : null, pk = W.dmPreKey(q, g0 ? g0[0] : null, g0 ? g0[1] : null);
      if (pk) return W.dmPre(pk).then(function (list) {
        if (list === null) return null;   /* 24.6.2: checked in advance, no free photo – no slow search on every visit */
        var x = (list || [])[0];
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
        ? 'https://commons.wikimedia.org/w/api.php?action=query&format=json&origin=*&generator=geosearch&ggsnamespace=6&ggslimit=30&ggsradius=10000&ggscoord=' + encodeURIComponent(tries[i].slice(1)) + '&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=' + wd
        : 'https://commons.wikimedia.org/w/api.php?action=query&format=json&origin=*&generator=search&gsrnamespace=6&gsrlimit=12&gsrsearch=' + encodeURIComponent(tries[i] + ' filetype:bitmap') + '&prop=imageinfo&iiprop=url|size|extmetadata&iiurlwidth=' + wd;
      return fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) {
        var ps = j.query && j.query.pages ? Object.keys(j.query.pages).map(function (k) { return j.query.pages[k]; }).sort(function (a, b) { return (a.index || 0) - (b.index || 0); }) : [];
        for (var n = 0; n < ps.length; n++) {
          var ii = ps[n].imageinfo && ps[n].imageinfo[0]; if (!ii) continue;
          var md = ii.extmetadata || {}, lic = (md.LicenseShortName && md.LicenseShortName.value) || '';
          if ((W.dmBadPhoto && W.dmBadPhoto(ii.url)) || ii.width < minW || ii.width < ii.height * ratio || !/CC|Public domain|PD/i.test(lic)) continue;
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
    var SCX = opts.short ? SHORT : SC;   /* 24.9.2: the short story for first visits; the full film stays one tap away */
    if (D.getElementById('dmTour')) return;
    var reduce = W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var el = D.createElement('div'); el.id = 'dmTour'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', 'DipMapper – the film');
    el.innerHTML = '<div class="tBg"><div class="tPh"></div><div class="tPh"></div><div class="tShade"></div></div>' +
      '<div class="tTop"><div class="tProg">' + SCX.map(function () { return '<i><b></b></i>'; }).join('') + '</div><div class="tBtns"><button type="button" class="tPause" aria-label="Pause">❚❚</button><button type="button" class="tSkip">Skip</button></div></div>' +
      '<div class="tStage" aria-live="polite"></div><button type="button" class="tPrev" aria-label="Previous"></button><button type="button" class="tNext" aria-label="Next"></button><p class="tCred"></p>';
    D.body.appendChild(el); D.documentElement.classList.add('dmTourOn');
    var ph = el.querySelectorAll('.tPh'), stage = el.querySelector('.tStage'), bars = el.querySelectorAll('.tProg i'), cred = el.querySelector('.tCred');
    var i = -1, timer = 0, paused = false, front = 0, t0 = 0, left = DUR, done = false;
    var pics = SCX.map(function (s) { return photo(s.q); });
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
      if (n >= SCX.length) return end();
      if (n < 0) n = 0; i = n; var s = SCX[n];
      [].forEach.call(bars, function (b, k) { b.className = k < n ? 'done' : k === n ? 'now' : ''; });
      stage.innerHTML = '<div class="tScene s' + n + '">' + (s.logo ? '<img class="tLogo" src="/img/logo25-a5bb62b7bc.webp" alt="DipMapper – Water intelligence" width="356" height="88">' : '') + '<p class="tK">' + esc(s.k) + '</p><h2>' + s.h + '</h2><div class="tArt">' + ART[s.art] + '</div><p class="tP">' + esc(s.p) + '</p></div>';
      setPhoto(n); if (n + 1 < SCX.length) pics[n + 1].then(function (v) { if (v) { var im = new Image(); im.src = v.src; } });
      if (s.art === 'dial') { var t = stage.querySelector('.num'), k = 0; var iv = setInterval(function () { k += 4; if (k >= 86) { k = 86; clearInterval(iv); } if (t) t.textContent = k; }, 40); }
      left = s.logo ? 5600 : DUR; run();   /* the opening line is read, not skimmed */
    }
    function run() { clearTimeout(timer); if (paused || reduce) return; t0 = Date.now(); el.style.setProperty('--d', left + 'ms'); el.classList.remove('paused'); timer = setTimeout(function () { show(i + 1); }, left); }
    function pause() { if (paused) { paused = false; el.querySelector('.tPause').setAttribute('aria-label', 'Pause'); el.querySelector('.tPause').textContent = '❚❚'; run(); } else { paused = true; clearTimeout(timer); left = Math.max(300, left - (Date.now() - t0)); el.classList.add('paused'); el.querySelector('.tPause').setAttribute('aria-label', 'Play'); el.querySelector('.tPause').textContent = '▶'; } }
    function close() { done = true; clearTimeout(timer); el.remove(); D.documentElement.classList.remove('dmTourOn'); D.removeEventListener('keydown', key); try { localStorage.setItem('dm_intro_2492', '1'); localStorage.setItem('dm_tour_90', '1'); } catch (e) {} if (opts.onClose) opts.onClose(); }
    function end() {
      clearTimeout(timer); i = SCX.length; [].forEach.call(bars, function (b) { b.className = 'done'; });
      stage.innerHTML = '<div class="tScene tEnd"><img class="tLogo" src="/img/logo25-a5bb62b7bc.webp" alt="DipMapper – Water intelligence" width="280" height="69"><p class="tK">How it works</p><h2>Where to?</h2><ol class="tHow"><li><b>Search</b> a town, lake or beach – or use your location</li><li><b>Pick</b> what you want: swim, things to do, sea life, diving, fishing</li><li><b>Open</b> a place for its score, season, map and tips</li></ol><form class="tF" action="/spots" method="get"><input name="q" type="search" placeholder="Town, island, lake or beach" aria-label="Where to"><button type="submit">' + IC('search') + ' Search</button></form>' +
        '<div class="tGo"><button type="button" class="tLoc">' + IC('locate') + ' Swim spots near me</button><a href="/browse">' + IC('book') + ' Everything A–Z</a><a href="/compare">' + IC('scale') + ' Compare towns</a><a href="/water-know-how">' + IC('lifebuoy') + ' Know-how</a></div>' +
        (opts.short ? '<p class="tFull"><button type="button" class="tLong">Watch the full film (30 s)</button></p>' : '') + '<p><button type="button" class="tAgain">Watch again</button> · <button type="button" class="tClose">Start exploring</button></p></div>';
      stage.querySelector('.tLoc').onclick = function () { try { sessionStorage.setItem('dm_want_loc', '1'); } catch (e) {} close(); location.href = '/spots'; };
      stage.querySelector('.tAgain').onclick = function () { show(0); };
      var lg = stage.querySelector('.tLong'); if (lg) lg.onclick = function () { done = true; clearTimeout(timer); el.remove(); D.documentElement.classList.remove('dmTourOn'); D.removeEventListener('keydown', key); tour({}); };
      stage.querySelector('.tClose').onclick = close;
      stage.querySelector('form').addEventListener('submit', function () { try { localStorage.setItem('dm_intro_2492', '1'); } catch (e) {} });
      if (!reduce) setTimeout(function () { var f = stage.querySelector('input'); if (f && W.innerWidth > 700) f.focus(); }, 60);
    }
    function key(e) { if (e.key === 'Escape') close(); else if (e.key === 'ArrowRight') show(i + 1); else if (e.key === 'ArrowLeft') show(i - 1); else if (e.key === ' ' && e.target === D.body) { e.preventDefault(); pause(); } }
    D.addEventListener('keydown', key);
    el.querySelector('.tSkip').onclick = function () { if (i >= SCX.length) close(); else end(); };
    el.querySelector('.tPause').onclick = pause;
    el.querySelector('.tNext').onclick = function () { if (i < SCX.length) show(i + 1); };
    el.querySelector('.tPrev').onclick = function () { show(Math.min(i, SCX.length) - 1); };
    if (reduce) end(); else show(0);
    if (reduce) setPhoto(0);
  }
  W.dmTour = tour; W.dmTourPhoto = photo;
  if (W.__dmTourQ) { var q = W.__dmTourQ; W.__dmTourQ = null; tour(q); }
  if (W.__dmTourCb) { var cb = W.__dmTourCb; W.__dmTourCb = null; cb(); }
})(window, document);
