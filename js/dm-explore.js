/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/*! DipMapper explorers 24.9.20: Sailing, Kitesurfing, Windsurfing, Surfing, Wetlands, Dark Sky.
   Every number shown names its source and its kind (forecast, long-term, mapped, official, computed). Missing inputs are shown as missing, never guessed. */
(function (W, D) {
'use strict';
var root = D.getElementById('dxMap'); if (!root) return;
var KIND = root.getAttribute('data-x');
var $ = function (s, e) { return (e || D).querySelector(s); };
function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]; }); }
function km(a, b, c, d) { var p = Math.PI / 180, x = Math.sin((c - a) * p / 2), y = Math.sin((d - b) * p / 2); return 12742 * Math.asin(Math.sqrt(x * x + Math.cos(a * p) * Math.cos(c * p) * y * y)); }
var KN = 1.943844, MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
var SRC = {
  forecast: ['Forecast', '#1864ab'], historical: ['Long-term record', '#6741d9'], osm: ['Mapped (OpenStreetMap)', '#087f5b'],
  official: ['Official designation', '#b45309'], curated: ['DipMapper spot guide', '#e8593c'], computed: ['Computed', '#0b6e7f'], unknown: ['Unknown', '#868e96'], operator: ['Operator', '#9c1a8a'], modelled: ['Model', '#1864ab']
};
function badge(k) { var s = SRC[k] || SRC.unknown; return '<span class="dxSrc" style="--sc:' + s[1] + '">' + s[0] + '</span>'; }

/* ---------- configuration per explorer ---------- */
var BOAT = {
  sail: {
    name: 'sailing', icon: 'i-boat', col: '#0b3d91',
    q: ['nwr["leisure"="marina"]', 'nwr["leisure"="slipway"]', 'nwr["club"="sailing"]', 'nwr["sport"~"sailing"]', 'nwr["rental"~"sail|boat"]', 'nwr["amenity"="boat_rental"]', 'node["seamark:type"="anchorage"]'],
    cats: [['m', 'Marinas & harbours', '#1864ab'], ['s', 'Slipways', '#0b6e7f'], ['c', 'Clubs & schools', '#6741d9'], ['r', 'Charter & rental', '#b45309'], ['a', 'Anchorages', '#087f5b'], ['p', 'Sailing waters', '#9c1a8a']],
    cat: function (g) { return g.leisure === 'marina' || g.harbour ? 'm' : g.leisure === 'slipway' ? 's' : g.club === 'sailing' || /school/.test(g.amenity || '') ? 'c' : g.rental || g.amenity === 'boat_rental' ? 'r' : g['seamark:type'] === 'anchorage' ? 'a' : 'p'; },
    levels: {beginner: [5, 12, 16], advanced: [10, 22, 30], regatta: [8, 20, 26]},
    jump: [['Lake Garda', 45.80, 10.84, 10], ['The Solent', 50.77, -1.30, 10], ['Kiel Fjord', 54.40, 10.20, 10], ['Lake Geneva', 46.45, 6.55, 10], ['Lake Balaton', 46.85, 17.75, 10], ['Split, Croatia', 43.50, 16.44, 10], ['Stockholm archipelago', 59.40, 18.70, 9], ['Palma Bay', 39.55, 2.62, 11], ['IJsselmeer', 52.75, 5.35, 9], ['Lake Constance', 47.60, 9.40, 10], ['Lake Zurich', 47.25, 8.70, 11], ['Saronic Gulf', 37.70, 23.50, 9]]
  },
  kite: {
    name: 'kitesurfing', icon: 'i-wind', col: '#ea580c',
    q: ['nwr["kitesurfing"]', 'nwr["sport"~"kite"]', 'nwr["rental"~"kite"]'],
    cats: [['p', 'Kite spots', '#c2410c'], ['c', 'Schools & clubs', '#6741d9'], ['r', 'Rental & shops', '#b45309'], ['x', 'Kiting not allowed', '#c92a2a']],
    cat: function (g) { return g.kitesurfing === 'no' ? 'x' : /school/.test(g.amenity || '') || g.club ? 'c' : g.rental || g.shop ? 'r' : 'p'; },
    levels: {beginner: [12, 18, 22], advanced: [15, 30, 38]},
    jump: [['Tarifa', 36.03, -5.62, 11], ['Leucate', 42.91, 3.03, 11], ['Fehmarn', 54.45, 11.15, 10], ['Sankt Peter-Ording', 54.31, 8.60, 11], ['Dakhla', 23.80, -15.90, 10], ['Cabarete', 19.76, -70.41, 11], ['Prasonisi, Rhodes', 35.88, 27.76, 11], ['Lake Silvaplana', 46.45, 9.79, 12], ['Hel peninsula', 54.70, 18.60, 10], ['Cumbuco', -3.63, -38.72, 11], ['Essaouira', 31.51, -9.77, 11]]
  },
  wind: {
    name: 'windsurfing', icon: 'i-wind', col: '#be185d',
    q: ['nwr["windsurfing"]', 'nwr["sport"~"windsurf"]', 'nwr["rental"~"windsurf|surf"]'],
    cats: [['p', 'Windsurf spots', '#0b6e7f'], ['c', 'Schools & clubs', '#6741d9'], ['r', 'Rental & shops', '#b45309'], ['x', 'Not allowed', '#c92a2a']],
    cat: function (g) { return g.windsurfing === 'no' ? 'x' : /school/.test(g.amenity || '') || g.club ? 'c' : g.rental || g.shop ? 'r' : 'p'; },
    levels: {beginner: [6, 12, 16], advanced: [14, 30, 38]},
    jump: [['Torbole, Lake Garda', 45.87, 10.87, 12], ['Lake Silvaplana', 46.45, 9.79, 12], ['Tarifa', 36.03, -5.62, 11], ['Sotavento, Fuerteventura', 28.13, -14.23, 11], ['Pozo Izquierdo', 27.82, -15.42, 12], ["Ho'okipa, Maui", 20.94, -156.36, 12], ['Podersdorf, Lake Neusiedl', 47.85, 16.84, 11], ['Naxos', 37.05, 25.40, 11], ['Leucate', 42.91, 3.03, 11]]
  },
  surf: {
    name: 'surfing', icon: 'i-surf', col: '#0891b2',
    q: ['nwr["surfing"]', 'nwr["sport"="surfing"]', 'nwr["shop"="surf"]', 'nwr["rental"~"surf"]'],
    cats: [['w', 'River waves & wave pools', '#0e7490'], ['p', 'Surf breaks', '#2b6cb0'], ['c', 'Surf schools', '#6741d9'], ['r', 'Shops & rental', '#b45309'], ['x', 'Not allowed', '#c92a2a']],
    cat: function (g) { return g.surfing === 'no' ? 'x' : /school/.test(g.amenity || '') || g.club ? 'c' : g.rental || g.shop ? 'r' : 'p'; },
    levels: {beginner: [0.5, 1.2, 8], advanced: [1.2, 3.5, 10]},
    jump: [['Bremgarten river wave', 47.357, 8.330, 13], ['Eisbach, Munich', 48.1434, 11.5877, 14], ['Hossegor', 43.66, -1.44, 11], ['Nazaré', 39.60, -9.07, 12], ['Peniche', 39.36, -9.38, 12], ['Ericeira', 38.97, -9.42, 12], ['Mundaka', 43.41, -2.70, 12], ['Taghazout', 30.54, -9.71, 12], ['Bundoran', 54.48, -8.28, 12], ['Newquay', 50.42, -5.08, 12], ['Uluwatu, Bali', -8.82, 115.09, 12], ['Jeffreys Bay', -34.05, 24.93, 12], ['North Shore, Oahu', 21.66, -158.06, 11], ['Byron Bay', -28.64, 153.62, 12]]
  },
  wet: {
    name: 'wetlands', icon: 'i-bird', col: '#087f5b',
    cats: [['w', 'Wetlands', '#087f5b'], ['l', 'Lagoons', '#0b6e7f'], ['R', 'Ramsar sites', '#b45309'], ['t', 'Marsh, bog, fen & more', '#6741d9']],
    jump: [['Camargue', 43.55, 4.55, 9], ['Danube Delta', 45.15, 29.20, 8], ['Doñana', 37.00, -6.45, 9], ['Wadden Sea', 53.55, 7.50, 8], ['Okavango Delta', -19.30, 22.90, 7], ['Pantanal', -17.50, -57.00, 6], ['Everglades', 25.60, -80.90, 8], ['Sundarbans', 21.90, 89.20, 8], ['Kakadu', -12.60, 132.60, 8], ['Lake Neusiedl', 47.75, 16.80, 10], ['Biebrza marshes', 53.50, 22.60, 9]]
  },
  dark: {
    name: 'dark sky', icon: 'i-star', col: '#4338ca',
    cats: [['P', 'Parks', '#3b5bdb'], ['R', 'Reserves', '#6741d9'], ['S', 'Sanctuaries', '#0b6e7f'], ['C', 'Communities & urban places', '#b45309']],
    jump: [['Exmoor', 51.10, -3.65, 9], ['Galloway Forest', 55.08, -4.45, 9], ['Kerry, Ireland', 51.90, -10.20, 9], ['Pic du Midi', 42.94, 0.14, 9], ['Westhavelland', 52.70, 12.30, 9], ['Mont-Mégantic', 45.45, -71.15, 9], ['Natural Bridges, Utah', 37.60, -110.00, 9], ['Big Bend, Texas', 29.25, -103.25, 8], ['Aoraki Mackenzie', -43.95, 170.45, 8], ['NamibRand', -25.00, 16.00, 8], ['Atacama', -24.60, -70.40, 7]]
  }
};
var C = BOAT[KIND]; if (!C) return;
if (/^(sail|kite|wind|surf)$/.test(KIND)) C.cats.unshift(['g', 'Spot guide', '#e8593c']);
var CATCOL = {}; C.cats.forEach(function (c) { CATCOL[c[0]] = c[2]; });
var ON = {}; C.cats.forEach(function (c) { ON[c[0]] = true; });
var PTS = {}, map = null, sel = null, status = $('#dxStatus'), panel = $('#dxPanel'), list = $('#dxList');
function say(t, busy) { if (status) { status.innerHTML = (busy ? '<span class="dxSpin" aria-hidden="true"></span>' : '') + t; } }
function add(id, p) { if (!PTS[id]) PTS[id] = p; else Object.keys(p).forEach(function (k) { if (PTS[id][k] == null || PTS[id][k] === '') PTS[id][k] = p[k]; }); }

/* ---------- data loading ---------- */
function getJSON(u, ms) {
  var ctl = W.AbortController ? new AbortController() : null, t = ctl && setTimeout(function () { ctl.abort(); }, ms || 20000);
  return fetch(u, ctl ? {signal: ctl.signal} : {}).then(function (r) { if (t) clearTimeout(t); if (!r.ok) throw Error(r.status); return r.json(); });
}
var MIRRORS = ['https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://overpass-api.de/api/interpreter'];
function overpass(q) {
  return new Promise(function (res, rej) {
    var done = false, fails = 0;
    MIRRORS.forEach(function (m, i) {
      setTimeout(function () {
        if (done) return;
        fetch(m, {method: 'POST', body: 'data=' + encodeURIComponent(q), headers: {'Content-Type': 'application/x-www-form-urlencoded'}})
          .then(function (r) { if (!r.ok) throw Error(r.status); return r.json(); })
          .then(function (j) { if (!j || !Array.isArray(j.elements) || j.remark || j.error) throw Error('remark'); if (!done) { done = true; res(j); } })
          .catch(function () { if (++fails === MIRRORS.length && !done) rej(Error('busy')); });
      }, i * 2500);
    });
  });
}
function fromTags(type, id, la, lo, g, from) {
  var c = C.cat(g);
  add(type[0] + id, {la: la, lo: lo, c: c, n: g.name || g['name:en'] || '', g: g, from: from});
}
var preIx = null, preT = {};
function preload(b) {
  if (!preIx) preIx = getJSON('/water/pre/index.json', 8000).catch(function () { return null; });
  return preIx.then(function (ix) {
    if (!ix || !ix.tiles) return 0;
    var have = {}, keys = []; ix.tiles.forEach(function (k) { have[k] = 1; });
    for (var a = Math.floor(b.s / 5) * 5; a <= b.n; a += 5) for (var o = Math.floor(b.w / 5) * 5; o <= b.e; o += 5) if (have[a + '_' + o]) keys.push(a + '_' + o);
    keys = keys.slice(0, 8);
    return Promise.all(keys.map(function (k) { return preT[k] || (preT[k] = getJSON('/water/pre/' + k.split('_')[0] + '/' + k + '.json', 15000).catch(function () { return null; })); })).then(function (ts) {
      var n = 0;
      ts.forEach(function (t) { (t && t.e || []).forEach(function (e) { if (e[2] < b.s || e[2] > b.n || e[3] < b.w || e[3] > b.e) return; if (match(e[4])) { fromTags(e[0], e[1], e[2], e[3], e[4], 'pre'); n++; } }); });
      return n;
    });
  });
}
function match(g) {
  if (KIND === 'sail') return g.leisure === 'marina' || g.leisure === 'slipway' || g.club === 'sailing' || /sailing/.test(g.sport || '') || /sail|boat/.test(g.rental || '') || g.amenity === 'boat_rental' || g['seamark:type'] === 'anchorage';
  if (KIND === 'kite') return g.kitesurfing != null || /kite/.test(g.sport || '') || /kite/.test(g.rental || '');
  if (KIND === 'wind') return g.windsurfing != null || /windsurf/.test(g.sport || '') || /windsurf/.test(g.rental || '');
  if (KIND === 'surf') return g.surfing != null || g.sport === 'surfing' || g.shop === 'surf' || /surf/.test(g.rental || '');
  return false;
}
var liveKey = '', retries = 0;
function loadView() {
  if (!map) return;
  var z = map.getZoom(), bb = map.getBounds(), b = {s: bb.getSouth(), w: bb.getWest(), n: bb.getNorth(), e: bb.getEast()};
  if (KIND === 'wet') return loadNx(b, z);
  if (KIND === 'dark') return;
  if (z < 6) { say(count() ? count().toLocaleString('en') + ' ' + C.name + ' places worldwide. Tap a big dot to fly to a well-known area, or zoom in.' : 'Tap a big dot to fly to a well-known ' + C.name + ' area – the live map fills in as you zoom.'); return; }
  say('Loading ' + C.name + ' places in this area…', true);
  preload(b).then(function (n) { if (n) draw(); }).catch(function () {});
  if (z < 8) { draw(); say('Showing ' + count() + ' places. Zoom in further for the live map data.'); return; }
  var key = [b.s, b.w, b.n, b.e].map(function (x) { return x.toFixed(2); }).join(',');
  if (key === liveKey) return; liveKey = key;
  var q = '[out:json][timeout:25];(' + C.q.map(function (s) { return s + '(' + key + ');'; }).join('') + ');out center tags 600;';
  overpass(q).then(function (j) {
    (j.elements || []).forEach(function (e) { var la = e.lat != null ? e.lat : e.center && e.center.lat, lo = e.lon != null ? e.lon : e.center && e.center.lon; if (la != null) fromTags(e.type, e.id, la, lo, e.tags || {}, 'live'); });
    retries = 0; draw(); say(count() + ' ' + C.name + ' places on the map. Tap one for its conditions and score.');
  }).catch(function () {
    draw(); liveKey = '';
    if (retries < 2) { retries++; say('The live map server is busy – trying again in a few seconds…', true); setTimeout(loadView, 6000); return; }
    retries = 0; say('The live map server is busy right now – showing the ' + count() + ' places DipMapper keeps in its own copy. <button type="button" class="dxRetry">Try again</button>');
  });
}
function count() { return Object.keys(PTS).length; }
var nxIx = null, nxT = {}, ramsar = null, wetT = null, wetW = null;
function loadNx(b, z) {
  if (!ramsar) ramsar = getJSON('/water/ramsar.json', 15000).catch(function () { return null; });
  if (!wetT) wetT = getJSON('/water/wetlands.json', 20000).catch(function () { return null; });
  say('Loading wetlands…', true);
  Promise.all([ramsar, wetT]).then(function (r) {
    (r[0] && r[0].p || []).forEach(function (p) { add('q' + p[0], {la: p[2], lo: p[3], c: 'R', n: p[1], qid: p[0], img: p[6], wp: p[8], site: p[7], area: p[9], des: 'Ramsar site', cc: p[4]}); });
    (r[1] && r[1].p || []).forEach(function (p) { if (!PTS['q' + p[0]]) add('q' + p[0], {la: p[2], lo: p[3], c: 't', n: p[1], qid: p[0], img: p[6], wp: p[8], site: p[7], area: p[9], des: p[5], cc: p[4]}); else PTS['q' + p[0]].des2 = p[5]; });
    if (z < 5) {
      if (!wetW) wetW = getJSON('/water/xs/wet.json', 20000).then(function (x) { (x.p || []).forEach(function (r) { if (!PTS['q' + r[0]]) add('q' + r[0], {la: r[1], lo: r[2], c: r[3], n: r[4], qid: r[0], img: r[5], area: r[6]}); }); }).catch(function () {});
      return wetW.then(function () { draw(); say(count().toLocaleString('en') + ' wetlands, lagoons and Ramsar sites worldwide. Tap one for its birds, status and access – or zoom in.'); });
    }
    if (!nxIx) nxIx = getJSON('/water/nx/index.json', 10000).catch(function () { return null; });
    return nxIx.then(function (ix) {
      if (!ix) { draw(); return; }
      var have = {}; (ix.tiles || []).forEach(function (k) { have[k] = 1; });
      var keys = [];
      for (var a = Math.floor(b.s / 5) * 5; a <= b.n; a += 5) for (var o = Math.floor(b.w / 5) * 5; o <= b.e; o += 5) if (have[a + '_' + o]) keys.push(a + '_' + o);
      return Promise.all(keys.slice(0, 16).map(function (k) { return nxT[k] || (nxT[k] = getJSON('/water/nx/' + (ix.sub ? k.split('_')[0] + '/' : '') + k + '.json', 15000).catch(function () { return []; })); })).then(function (ts) {
        ts.forEach(function (t) { (t || []).forEach(function (r) { if (r[1] !== 'Q170321' && r[1] !== 'Q187223') return; if (!PTS['q' + r[0]]) add('q' + r[0], {la: r[2], lo: r[3], c: r[1] === 'Q170321' ? 'w' : 'l', n: r[4], qid: r[0], img: r[5], area: r[6] === '' ? null : r[6]}); }); });
        draw(); say(count() + ' wetlands, lagoons and Ramsar sites loaded. Tap one for its birds, status and access.');
      });
    });
  });
}
var darkL = null;
function loadDark() {
  if (darkL) return darkL;
  return darkL = getJSON('/water/darksky.json', 15000).then(function (j) {
    (j.p || []).forEach(function (p) {
      var d = p[5] || '', c = /reserve/i.test(d) ? 'R' : /sanctuary/i.test(d) ? 'S' : /communit|urban|city/i.test(d) ? 'C' : 'P';
      add('q' + p[0], {la: p[2], lo: p[3], c: c, n: p[1], qid: p[0], img: p[6], wp: p[8], site: p[7], des: d, cc: p[4]});
    });
    draw(); say(count() + ' certified dark-sky places. Tap one – or anywhere on the map – for tonight\'s darkness, moon and clouds.');
  }).catch(function () { say('The list of certified dark-sky places is being prepared. Tap anywhere on the map for tonight\'s darkness, moon and clouds.'); });
}
var GUIDE = [];
function loadGuide() {
  if (!/^(sail|kite|wind|surf)$/.test(KIND)) return;
  getJSON('/water/xs/guide-' + KIND + '.json', 15000).then(function (j) {
    GUIDE = (j.p || []).map(function (r, i) { var g = {n: r[0], cc: r[1], la: r[2], lo: r[3], water: r[4], m: r[5], lv: r[6], wind: r[7], haz: r[8], about: r[9], links: r[10] || {}, page: r[11] || '', i: i}; add('g' + i, {la: g.la, lo: g.lo, c: 'g', n: g.n, guide: g, from: 'guide'}); return g; });
    return getJSON('/water/xs/guide-enrich.json', 15000).then(function (e) { GUIDE.forEach(function (g) { g.en = (e.s || {})[KIND + ':' + g.la.toFixed(3) + ',' + g.lo.toFixed(3)] || null; }); }).catch(function () {});
  }).then(function () {
    draw(); renderGuide(); guideMarkers();
    var q = new URLSearchParams(location.search), qa = parseFloat(q.get('lat')), qo = parseFloat(q.get('lon'));
    if (isFinite(qa)) GUIDE.some(function (g) { if (km(qa, qo, g.la, g.lo) < 1) { setTimeout(function () { pick('g' + g.i); }, 400); return true; } });
  }).catch(function () {});
}
var GF = {now: false, lv: ''};
function mstrip(ms) { var cur = new Date().getMonth() + 1; return '<span class="gxM" aria-label="Best months">' + MON.map(function (m, i) { return '<i class="' + (ms.indexOf(i + 1) >= 0 ? 'on' : '') + (i + 1 === cur ? ' cur' : '') + '">' + m[0] + '</i>'; }).join('') + '</span>'; }
function renderGuide() {
  var box = D.getElementById('dxGuide');
  if (!box) { box = D.createElement('section'); box.id = 'dxGuide'; box.className = 'gxBox'; list.parentNode.insertBefore(box, list.nextSibling); }
  var cur = new Date().getMonth() + 1, a = GUIDE.filter(function (g) { return (!GF.now || g.m.indexOf(cur) >= 0) && (!GF.lv || g.lv === GF.lv); });
  if (HOME) a.sort(function (x, y) { return km(HOME.la, HOME.lo, x.la, x.lo) - km(HOME.la, HOME.lo, y.la, y.lo); }); else a.sort(function (x, y) { return (y.m.indexOf(cur) >= 0) - (x.m.indexOf(cur) >= 0); });
  var lvs = GUIDE.map(function (g) { return g.lv; }).filter(function (v, i, s) { return s.indexOf(v) === i; });
  box.innerHTML = '<h2 class="dxH">Spot guide <small>' + GUIDE.length + ' great ' + C.name + ' spots worldwide · ' + (HOME ? 'nearest to ' + esc(HOME.src) + ' first' : 'in season first') + '</small></h2>' +
    '<div class="dmFindC gxF" role="group" aria-label="Filter"><button type="button" data-gf="now" aria-pressed="' + GF.now + '" style="--gc:#087a74"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-calendar"/></svg> Good in ' + MON[cur - 1] + '</button>' + lvs.map(function (l) { return '<button type="button" data-gl="' + esc(l) + '" aria-pressed="' + (GF.lv === l) + '" style="--gc:' + C.col + '"><svg class="ic" aria-hidden="true"><use href="/icons.svg#' + C.icon + '"/></svg> ' + esc(l) + '</button>'; }).join('') + '</div>' +
    '<div class="wSpG gxG">' + a.map(function (g) {
      var inS = g.m.indexOf(cur) >= 0;
      return '<a class="wSp wgC gxC" href="' + (g.page ? '/spot/' + g.page : '#dxMap') + '" data-id="g' + g.i + '" data-la="' + g.la + '" data-lo="' + g.lo + '" style="--gc:' + C.col + '"><span class="gxImg"></span><span class="wgI"><svg class="ic" aria-hidden="true"><use href="/icons.svg#' + C.icon + '"/></svg></span><b>' + esc(g.n) + '</b><small><img class="fl" src="/flags/' + g.cc + '.png" width="16" height="12" alt="" loading="lazy"> ' + esc(g.lv) + ' · ' + (g.water === 'lake' ? 'lake' : 'sea') + (HOME ? ' · ' + Math.round(km(HOME.la, HOME.lo, g.la, g.lo)).toLocaleString('en') + ' km' : '') + '</small>' +
        '<span class="fsB"><span title="' + (KIND === 'surf' ? 'Swell' : 'Wind') + '"><svg class="ic" aria-hidden="true"><use href="/icons.svg#' + (KIND === 'surf' ? 'i-wave' : 'i-wind') + '"/></svg> ' + esc(g.wind) + '</span></span>' +
        '<span class="dmMs wgM" aria-label="Best months">' + MON.map(function (m, k) { return '<i class="' + (g.m.indexOf(k + 1) >= 0 ? 'y' : '') + (k + 1 === cur ? ' now' : '') + '" title="' + m + '">' + m[0] + '</i>'; }).join('') + '</span>' +
        '<span class="wgCue"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-eye"/></svg> ' + esc(g.about) + '</span>' + (inS ? '' : '') + '</a>';
    }).join('') + '</div>' + (a.length ? '' : '<p class="dxNote">No spot matches these filters.</p>');
  if ('IntersectionObserver' in W) { var io2 = new IntersectionObserver(function (es) { es.forEach(function (e) { if (!e.isIntersecting) return; io2.unobserve(e.target); var c = e.target; var gg = GUIDE[+c.getAttribute('data-id').slice(1)]; (gg && gg.en && gg.en.wiki ? Promise.resolve(gg.en.wiki) : wikiNear(+c.getAttribute('data-la'), +c.getAttribute('data-lo'), 10000)).then(function (w) { var im = c.querySelector('.gxImg'); if (w && w.img && w.lic && im) im.innerHTML = '<img src="' + esc(w.img) + '" alt="' + esc(w.t) + '" loading="lazy"><small>' + photoCredit(w) + '</small>'; else if (im) im.remove(); }); }); }, {rootMargin: '200px'}); box.querySelectorAll('.gxC').forEach(function (c) { io2.observe(c); }); }
}
D.addEventListener('click', function (e) {
  var f = e.target.closest('.gxF button'); if (f) { e.preventDefault(); if (f.getAttribute('data-gf')) GF.now = !GF.now; else GF.lv = GF.lv === f.getAttribute('data-gl') ? '' : f.getAttribute('data-gl'); renderGuide(); return; }
  var c = e.target.closest('.gxC'); if (c && !/^\/spot\//.test(c.getAttribute('href') || '')) { e.preventDefault(); pick(c.getAttribute('data-id')); D.getElementById('dxMap').scrollIntoView({behavior: 'smooth', block: 'start'}); }
});

/* photo and context from the nearest Wikipedia article with a free photo (text CC BY-SA, photos free licences via Wikimedia Commons) */
function wikiNear(la, lo, r) {
  return once('wk' + la.toFixed(3) + lo.toFixed(3) + (r || 10000), function () {
    return getJSON('https://en.wikipedia.org/w/api.php?action=query&generator=geosearch&ggscoord=' + la.toFixed(4) + '%7C' + lo.toFixed(4) + '&ggsradius=' + (r || 10000) + '&ggslimit=8&prop=pageimages%7Cextracts%7Ccoordinates&exintro=1&explaintext=1&exsentences=3&exlimit=8&piprop=thumbnail%7Cname&pithumbsize=640&pilicense=free&format=json&origin=*', 12000).then(function (j) {
      var ps = j && j.query && j.query.pages ? Object.keys(j.query.pages).map(function (k) { return j.query.pages[k]; }) : [];
      ps = ps.filter(function (x) { return x.extract && x.extract.length > 60; }).sort(function (a, b) { return (a.index || 0) - (b.index || 0); });
      if (!ps[0]) return null;
      var p = ps.filter(function (x) { return x.thumbnail && x.pageimage; })[0], w = {t: ps[0].title, x: ps[0].extract, v: 2};
      if (!p) return w;
      /* 24.9.29: a photo is shown only with its author and licence from Wikimedia Commons (and never under NC/ND) */
      return getJSON('https://commons.wikimedia.org/w/api.php?action=query&prop=imageinfo&iiprop=extmetadata&format=json&origin=*&titles=File:' + encodeURIComponent(p.pageimage), 9000).then(function (c) {
        var pg = c && c.query && c.query.pages ? c.query.pages[Object.keys(c.query.pages)[0]] : null, md = pg && pg.imageinfo && pg.imageinfo[0] && pg.imageinfo[0].extmetadata || {};
        var v = function (k) { var d = D.createElement('div'); d.innerHTML = md[k] && md[k].value || ''; return (d.textContent || '').replace(/\s+/g, ' ').trim(); };
        var lic = v('LicenseShortName'), by = v('Artist').slice(0, 90);
        if (!lic || /\b(NC|ND)\b|non-?commercial|no ?deriv/i.test(lic) || (!by && !/public domain|PD|CC0/i.test(lic))) return w;
        return {t: p.title, x: p.extract || w.x, v: 2, img: p.thumbnail.source, by: by || 'public domain', lic: lic, lu: v('LicenseUrl'), file: 'https://commons.wikimedia.org/wiki/File:' + encodeURIComponent(p.pageimage.replace(/ /g, '_'))};
      }).catch(function () { return w; });
    });
  }).catch(function () { return null; });
}
function photoCredit(w) {
  return w && w.img && w.lic ? 'Photo: ' + esc(w.by) + ' · ' + (w.lu ? '<a href="' + esc(w.lu) + '" rel="noopener license">' + esc(w.lic) + '</a>' : esc(w.lic)) + ' · <a href="' + esc(w.file) + '" rel="noopener">Wikimedia Commons</a>' : '';
}
function wikiBlock(w) {
  if (!w) return '';
  var img = w.img && w.lic ? '<img src="' + esc(w.img) + '" alt="' + esc(w.t) + '" loading="lazy">' : '';
  return '<section class="wkB">' + img + '<div><h3>' + esc(w.t) + '</h3><p>' + esc(w.x) + '</p><small>Text: <a href="https://en.wikipedia.org/wiki/' + encodeURIComponent(w.t.replace(/ /g, '_')) + '" rel="noopener">Wikipedia</a> (<a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="noopener license">CC BY-SA 4.0</a>)' + (img ? ' · ' + photoCredit(w) : '') + '</small></div></section>';
}
function linksBlock(g) {
  var L = g.links || {}, c = [];
  (L.towns || []).forEach(function (t) { c.push(['/' + t[0], 'i-city', t[1], 'Beach-town guide · ' + t[2] + ' km', '#c2410c']); });
  (L.exp || []).forEach(function (x) { c.push([x[4] ? '/' + x[4] + '#' + x[0] : '/explore#' + x[0], 'i-star', x[1], (x[2] ? x[2] + ' · ' : '') + x[3] + ' km', '#b45309']); });
  (L.wild || []).forEach(function (w) { c.push([w[2] || '/wildlife-guide', 'i-binoculars', w[0], w[1] + ' · ' + w[3] + ' km · best ' + (w[4] || []).map(function (m) { return MON[m - 1]; }).slice(0, 4).join(' '), '#6741d9']); });
  if (L.bw) c.push([L.bw[2] ? '/bathing-waters/' + L.bw[2] : '/official-bathing-waters', 'i-drop', L.bw[0] + ' official bathing waters within 25 km', Math.round(100 * L.bw[1] / L.bw[0]) + '% rated excellent (EEA)', '#1864ab']);
  if (L.fish) c.push(['/fishing-' + L.fish, 'i-fish', 'Fishing rules in this country', 'Licences, seasons and species', '#087f5b']);
  c.push(['/spots?lat=' + g.la + '&lon=' + g.lo + '&name=' + encodeURIComponent(g.n), 'i-swim', 'Swim, paddle and eat here', 'The live swim map at this spot', '#0b6e7f']);
  return '<section class="onB"><h3>Connected on DipMapper</h3><div class="onG">' + c.map(function (x) { return '<a href="' + esc(x[0]) + '" style="--gc:' + x[4] + '"><span class="dxCi"><svg class="ic" aria-hidden="true"><use href="/icons.svg#' + x[1] + '"/></svg></span><b>' + esc(x[2]) + '</b><small>' + esc(x[3]) + '</small></a>'; }).join('') + '</div></section>';
}
function climBlock(g) {
  var c = g.en && g.en.clim; if (!c || !c.wind_kn) return '';
  var mx = Math.max.apply(null, c.wind_kn.filter(function (v) { return v != null; })) || 1, cur = new Date().getMonth();
  return '<section class="dxClim"><h3>The year here <span class="dxSrc" style="--sc:#6741d9">NASA POWER · long-term averages</span></h3><div class="clG">' + MON.map(function (m, i) {
    var w = c.wind_kn[i], t = c.air_c ? c.air_c[i] : null, cl = c.cloud_pct ? c.cloud_pct[i] : null;
    return '<span class="' + (i === cur ? 'cur' : '') + (g.m.indexOf(i + 1) >= 0 ? ' best' : '') + '"><i style="height:' + (w == null ? 0 : Math.max(6, 100 * w / mx)) + '%"></i><em>' + (w == null ? '–' : Math.round(w)) + '</em><small>' + (t == null ? '' : Math.round(t) + '°') + '</small><small>' + (cl == null ? '' : Math.round(cl) + '%☁') + '</small><b>' + m[0] + '</b></span>';
  }).join('') + '</div><p class="dxNote">Average wind (knots), air temperature and cloud per month; green bars are the spot\'s best months.</p></section>';
}
var GMK = [];
function guideMarkers() {
  if (!map || !W.maplibregl) return; GMK.forEach(function (m) { m.remove(); }); GMK = [];
  var cur = new Date().getMonth() + 1;
  GUIDE.forEach(function (g) {
    var el = D.createElement('button'); el.type = 'button'; el.className = 'dMk gxMk' + (g.m.indexOf(cur) >= 0 ? ' in' : ''); el.style.background = C.col; el.setAttribute('aria-label', g.n);
    var pop = new maplibregl.Popup({offset: 12}).setHTML('<b>' + esc(g.n) + '</b><br><small>' + esc(g.lv) + ' · best ' + g.m.map(function (m) { return MON[m - 1]; }).join(' ') + '</small><br><small>' + esc(g.wind) + '</small><br><a href="#" data-gid="g' + g.i + '">Conditions &amp; score</a> · <a href="https://www.google.com/maps/dir/?api=1&amp;destination=' + g.la + ',' + g.lo + '" target="_blank" rel="noopener">Route</a>');
    GMK.push(new maplibregl.Marker({element: el}).setLngLat([g.lo, g.la]).setPopup(pop).addTo(map));
  });
}
D.addEventListener('click', function (e) { var a = e.target.closest('a[data-gid]'); if (a) { e.preventDefault(); pick(a.getAttribute('data-gid')); } });
function facBlock(f) {
  /* 24.9.30: what OpenStreetMap shows around the spot – launch, rental, schools, parking, toilets, showers, lifeguards */
  if (!f || !f.c) return '';
  var L = [['slipway', 'boat', 'slipway', 'slipways'], ['marina', 'ship', 'marina', 'marinas'], ['school', 'flag', 'school or club', 'schools and clubs'], ['rental', 'kayak', 'rental or shop', 'rentals and shops'], ['parking', 'pin', 'car park', 'car parks'], ['toilets', 'drop', 'toilet', 'toilets'], ['shower', 'swim', 'shower', 'showers'], ['lifeguard', 'lifebuoy', 'lifeguard post', 'lifeguard posts']];
  var it = L.filter(function (x) { return f.c[x[0]]; }).map(function (x) { var n = f.c[x[0]]; return '<span><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + x[1] + '"/></svg><b>' + n + '</b> ' + (n === 1 ? x[2] : x[3]) + '</span>'; });
  var miss = L.filter(function (x) { return !f.c[x[0]]; }).map(function (x) { return x[3]; });
  /* 24.9.31 ontology: "place is accessible through transport" – the decision line a traveller needs, from mapped stops */
  var car = f.v === 2 ? (f.pt ? '<p class="gxCar"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + (f.pt[1] === 'ferry' ? 'ship' : 'compass') + '"/></svg><b>Without a car:</b> ' + esc({train: 'Train', tram: 'Tram', ferry: 'Ferry', bus: 'Bus'}[f.pt[1]] || 'Stop') + (f.pt[0] ? ' ' + esc(f.pt[0]) : ' stop') + ' · ' + (f.pt[2] < 1 ? Math.round(f.pt[2] * 1000) + ' m' : f.pt[2].toFixed(1) + ' km') + ' walk (straight line)' + (f.c.parking ? ' · ' + f.c.parking + ' car park' + (f.c.parking > 1 ? 's' : '') + ' too' : '') + '</p>' : '<p class="gxCar no"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-alert"/></svg><b>Plan on a car or bike:</b> no bus, train, tram or ferry stop is mapped within 1.2 km.</p>') : '';
  return '<section class="gxFac"><h3>Mapped around the spot</h3>' + car + (it.length ? '<div class="gxFacL">' + it.join('') + '</div>' : '<p>Nothing mapped yet within 3 km.</p>') +
    (f.n && f.n.length ? '<p class="gxFacN">' + f.n.map(function (z) { return esc(z[0]) + ' <small>(' + z[2] + ' km)</small>'; }).join(' · ') + '</p>' : '') +
    '<small>Launch, rental and schools within 3 km, services within 2 km, from OpenStreetMap (ODbL), checked ' + esc(f.at) + '. ' + (miss.length ? 'Not mapped: ' + miss.join(', ') + ' – that does not prove they are missing.' : '') + '</small></section>';
}
function guideBlock(g) {
  return linksBlock(g) + climBlock(g) + facBlock(g.en && g.en.fac) + '<section class="gxP"><p class="gxA">' + esc(g.about) + '</p><div class="gxPL"><span><b>Best months</b>' + mstrip(g.m) + '</span><span><b>Level</b>' + esc(g.lv) + '</span><span><b>' + (KIND === 'surf' ? 'Swell' : 'Wind') + '</b>' + esc(g.wind) + '</span><span><b>Water</b>' + (g.water === 'lake' ? 'Lake' : 'Sea') + '</span></div><p class="gxH"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-alert"/></svg> ' + esc(g.haz) + '</p><p class="dxNote">From the DipMapper spot guide (curated). The live numbers below come from the forecast and the long-term record for this exact point.</p></section>';
}
function loadWorld() {
  if (KIND === 'wet' || KIND === 'dark') return Promise.resolve();
  return getJSON('/water/xs/' + KIND + '.json', 20000).then(function (j) {
    (j.p || []).forEach(function (p) { add(p[4] || (p[0] + ',' + p[1]), {la: p[0], lo: p[1], c: p[2], n: p[3], g: p[5] ? {description: p[5]} : null, from: 'world'}); });
    draw();
  }).catch(function () {});
}

/* ---------- map ---------- */
function geo() {
  var f = [];
  Object.keys(PTS).forEach(function (id) { var p = PTS[id]; if (!ON[p.c] || p.c === 'g') return; f.push({type: 'Feature', id: f.length, geometry: {type: 'Point', coordinates: [p.lo, p.la]}, properties: {id: id, c: CATCOL[p.c] || C.col, s: sel === id ? 1 : 0, g: p.c === 'g' ? 1 : 0}}); });
  return {type: 'FeatureCollection', features: f};
}
function draw() {
  if (map && map.getSource('dx')) map.getSource('dx').setData(geo());
  renderList(); renderCounts(); frameFirst();
}
/* 24.9.45 – the first view always shows at least the nearest place: if nothing is inside the map, widen it to the closest one */
var FRAMED = false, MOVED = false;
function frameFirst() {
  if (FRAMED || MOVED || !map || !map.loaded || !map.loaded()) return;
  var b = map.getBounds(), c = HOME ? [HOME.lo, HOME.la] : map.getCenter().toArray(), best = null, bd = 1e9, any = false;
  Object.keys(PTS).forEach(function (id) { var p = PTS[id]; if (!p || !isFinite(p.la) || !isFinite(p.lo) || (p.c !== 'g' && !ON[p.c])) return;
    if (b.contains([p.lo, p.la])) any = true; var d = km(c[1], c[0], p.la, p.lo); if (d < bd) { bd = d; best = p; } });
  if (any) { FRAMED = true; return; }
  if (!best) return;
  FRAMED = true;
  var bb = new maplibregl.LngLatBounds(c, c); bb.extend([best.lo, best.la]);
  map.fitBounds(bb, {padding: 70, maxZoom: 12, duration: 1400});
}
function renderCounts() {
  var n = {}; Object.keys(PTS).forEach(function (id) { var c = PTS[id].c; n[c] = (n[c] || 0) + 1; });
  C.cats.forEach(function (c) { var b = $('.dxChip[data-c="' + c[0] + '"] b'); if (b) b.textContent = n[c[0]] ? n[c[0]].toLocaleString('en') : '0'; });
}
function inView(p) { if (!map) return true; var b = map.getBounds(); return p.la >= b.getSouth() && p.la <= b.getNorth() && p.lo >= b.getWest() && p.lo <= b.getEast(); }
function evidence(p) { var g = p.g || {}; return (p.c === 'w' ? 6 : 0) + (p.n ? 3 : 0) + (p.img ? 2 : 0) + (p.c === 'R' ? 3 : 0) + (g.website || g['contact:website'] ? 1 : 0) + Object.keys(g).length / 10; }
function facts(p) {
  var g = p.g || {}, f = [];
  if (g.description) f.push(['i-sparkle', g.description.length > 90 ? g.description.slice(0, 88).replace(/\s\S*$/, '') + ' …' : g.description]);
  if (g.opening_hours) f.push(['i-calendar', g.opening_hours.length > 28 ? 'Opening hours listed' : g.opening_hours]);
  var r = (g.rental || '') + (g.sport ? ';' + g.sport : ''); r = r.split(';').map(function (x) { return x.trim().replace(/_/g, ' '); }).filter(function (x, i, a) { return x && a.indexOf(x) === i; }).slice(0, 3);
  if (r.length) f.push(['i-tag', r.join(' · ')]);
  if (g.website || g['contact:website']) f.push(['i-globe', 'Website']);
  if (g.phone || g['contact:phone']) f.push(['i-phone', 'Phone']);
  if (g.access) f.push(['i-shield', 'Access: ' + g.access]);
  if (g.kitesurfing === 'designated' || g.windsurfing === 'designated' || g.surfing === 'designated') f.push(['i-check', 'Designated zone']);
  if (g.capacity || g['seamark:harbour:berths'] || g.berths) f.push(['i-boat', (g.capacity || g.berths || g['seamark:harbour:berths']) + ' berths']);
  return f;
}
function renderList() {
  if (!list) return;
  var a = Object.keys(PTS).filter(function (id) { return ON[PTS[id].c] && PTS[id].c !== 'g' && inView(PTS[id]); });
  if (!a.length || KIND === 'wet' || KIND === 'dark') { list.innerHTML = KIND === 'wet' || KIND === 'dark' ? oldList(a) : ''; return; }
  var c0 = map ? map.getCenter() : null, ref = HOME && inView(HOME) ? HOME : c0 ? {la: c0.lat, lo: c0.lng} : null;
  a.sort(function (x, y) { return (evidence(PTS[y]) + facts(PTS[y]).length * 2) - (evidence(PTS[x]) + facts(PTS[x]).length * 2); });
  var cat = {}, n = {}; C.cats.forEach(function (c) { cat[c[0]] = c[1]; });
  a.forEach(function (id) { n[PTS[id].c] = (n[PTS[id].c] || 0) + 1; });
  var top = a.slice(0, 6);
  list.innerHTML = '<h2 class="dxH">Best equipped here <small>' + a.length.toLocaleString('en') + (a.length === 1 ? ' place' : ' places') + ' in this map view · ' + C.cats.filter(function (c) { return n[c[0]]; }).map(function (c) { return n[c[0]] + ' ' + c[1].toLowerCase(); }).join(' · ') + '</small></h2><div class="axG">' + top.map(function (id) {
    var p = PTS[id], f = facts(p), d = ref ? km(ref.la, ref.lo, p.la, p.lo) : null;
    return '<button type="button" class="axC" data-id="' + esc(id) + '" style="--gc:' + (CATCOL[p.c] || C.col) + '"><span class="axT"><span class="dxCi"><svg class="ic" aria-hidden="true"><use href="/icons.svg#' + C.icon + '"/></svg></span><span><b>' + esc(p.n || 'Unnamed ' + (cat[p.c] || 'place').toLowerCase().replace(/s$/, '')) + '</b><small>' + esc(cat[p.c] || '') + (d != null ? ' · ' + (d < 10 ? d.toFixed(1) : Math.round(d)) + ' km' + (ref === HOME ? ' from you' : ' from the map centre') : '') + '</small></span></span>' +
      (f.length ? '<span class="axF">' + f.map(function (x) { return '<span><svg class="ic" aria-hidden="true"><use href="/icons.svg#' + x[0] + '"/></svg>' + esc(x[1]) + '</span>'; }).join('') + '</span>' : '<span class="axF"><span>Tap for wind, score and the way there</span></span>') + '<span class="axGo">Conditions &amp; score →</span></button>';
  }).join('') + '</div>' + (a.length > 6 ? '<p class="dxNote">' + (a.length - 6) + ' more on the map – tap any dot.</p>' : '');
}
function oldList(a) {
  if (!a.length) return '';
  var cat = {}; C.cats.forEach(function (c) { cat[c[0]] = c[1]; });
  if (HOME) a.sort(function (x, y) { return km(HOME.la, HOME.lo, PTS[x].la, PTS[x].lo) - km(HOME.la, HOME.lo, PTS[y].la, PTS[y].lo); }); else a.sort(function (x, y) { return evidence(PTS[y]) - evidence(PTS[x]); });
  return '<h2 class="dxH">In this map view <small>' + a.length.toLocaleString('en') + ' places' + (HOME ? ' · nearest first' : '') + '</small></h2><div class="axG">' + a.slice(0, 9).map(function (id) {
    var p = PTS[id];
    return '<button type="button" class="axC" data-id="' + esc(id) + '" style="--gc:' + (CATCOL[p.c] || C.col) + '">' + (p.img ? '<img class="axI" src="https://commons.wikimedia.org/wiki/Special:FilePath/' + encodeURIComponent(p.img) + '?width=480" alt="" loading="lazy" width="480" height="200">' : '') + '<span class="axT"><span class="dxCi"><svg class="ic" aria-hidden="true"><use href="/icons.svg#' + C.icon + '"/></svg></span><span><b>' + esc(p.n || 'Unnamed') + '</b><small>' + esc(cat[p.c] || '') + (p.area ? ' · ' + Number(p.area).toLocaleString('en') + ' km²' : '') + (HOME ? ' · ' + Math.round(km(HOME.la, HOME.lo, p.la, p.lo)) + ' km' : '') + '</small></span></span><span class="axGo">' + (KIND === 'wet' ? 'Birds, status &amp; access →' : 'Tonight\'s sky →') + '</span></button>';
  }).join('') + '</div>' + (a.length > 9 ? '<p class="dxNote">' + (a.length - 9) + ' more on the map – tap any dot.</p>' : '');
}
/* live area dashboard: the conditions at the map centre, before anyone taps anything */
var areaT = null, areaKey = '';
function areaDash() {
  if (!map || !/^(sail|kite|wind|surf)$/.test(KIND)) return;
  var box = D.getElementById('dxArea');
  if (!box) { box = D.createElement('section'); box.id = 'dxArea'; box.className = 'adBox'; list.parentNode.insertBefore(box, list); }
  if (map.getZoom() < 6.5) { box.innerHTML = ''; areaKey = ''; return; }
  var c = map.getCenter(), la = Math.round(c.lat * 4) / 4, lo = Math.round(c.lng * 4) / 4, k = la + ',' + lo + ',' + LV;
  if (k === areaKey) return; areaKey = k;
  box.innerHTML = '<p class="dxWait"><span class="dxSpin" aria-hidden="true"></span> Reading wind and season for this area…</p>';
  Promise.all([met(la, lo).catch(function () { return null; }), power(la, lo).catch(function () { return null; }), KIND === 'surf' ? ww3(la, lo).catch(function () { return null; }) : null]).then(function (r) {
    if (k !== areaKey) return;
    var H = r[0] ? forecastHours(r[0], la, lo) : null, days = r[1] ? climate(r[1]) : null, cur = new Date().getMonth();
    var lv = Object.keys(C.levels), now = H && H[0];
    var html = '<h2 class="dxH">Conditions in this area <small>map centre ' + la.toFixed(2) + ', ' + lo.toFixed(2) + ' · moves with the map</small></h2><div class="adG">';
    if (now) html += '<div class="adNow"><i style="transform:rotate(' + ((now.dir || 0) + 180) + 'deg)">↑</i><b>' + Math.round(now.kn) + ' kn</b><span>' + Math.round(now.kn * 1.852) + ' km/h' + (now.gu != null ? ' · gusts ' + Math.round(now.gu) + ' kn' : '') + '</span><span>' + (now.temp != null ? Math.round(now.temp) + ' °C air · ' : '') + 'MET Norway, now</span></div>';
    if (KIND === 'surf' && r[2] && r[2].table) { var t = r[2].table, cn = t.columnNames, w = t.rows[0]; html += '<div class="adNow"><i>≈</i><b>' + (w[cn.indexOf('Thgt')] != null ? w[cn.indexOf('Thgt')].toFixed(1) + ' m' : '–') + '</b><span>' + (w[cn.indexOf('Tper')] != null ? Math.round(w[cn.indexOf('Tper')]) + ' s period' : '') + '</span><span>Wave model, nearest cell</span></div>'; }
    if (H && KIND !== 'surf') html += lv.map(function (l) { var f = fcScore(H, C.levels[l]), v = f.v == null ? null : Math.round(f.v); return '<div class="adLv"><b>' + l[0].toUpperCase() + l.slice(1) + '</b><span class="adV" style="--v:' + (v || 0) + '">' + (v == null ? '–' : v + '%') + '</span><small>of daylight hours in the next 48 h are ' + C.levels[l][0] + '–' + C.levels[l][1] + ' kn</small></div>'; }).join('');
    html += '</div>';
    if (H) html += '<div class="adStrip">' + H.slice(0, 48).filter(function (x, i) { return i % 2 === 0; }).map(function (h) { var b = C.levels[lv[0]]; var ok = KIND !== 'surf' && h.kn >= b[0] && h.kn <= C.levels[lv[lv.length - 1]][1]; return '<span class="' + (h.day ? '' : 'nt') + (ok ? ' ok' : '') + '" title="' + h.t.getHours() + ':00 · ' + Math.round(h.kn) + ' kn"><i style="height:' + Math.min(100, h.kn * 3) + '%"></i></span>'; }).join('') + '</div><p class="dxNote">Next 48 hours, every two hours: bar height = wind, green = sailable for at least one level, darker = night.</p>';
    if (days && KIND !== 'surf') html += '<h3 class="adH">Best months here <span class="dxSrc" style="--sc:#6741d9">10 years · NASA POWER</span></h3>' + monthBars(season(days, C.levels[lv[0]]), 'Usable wind days per month');
    box.innerHTML = html + gearBlock(now, r[2]);
    wireGear();
  });
}
/* sport-specific tool: each explorer answers the question its riders ask first */
var BF = [[0,1,'Calm'],[1,4,'Light air'],[4,7,'Light breeze'],[7,11,'Gentle breeze'],[11,17,'Moderate breeze'],[17,22,'Fresh breeze'],[22,28,'Strong breeze'],[28,34,'Near gale'],[34,41,'Gale'],[41,48,'Strong gale'],[48,56,'Storm'],[56,64,'Violent storm'],[64,999,'Hurricane']];
var GEAR = {kn: null, sw: null};
function gearBlock(now, ww) {
  GEAR.kn = now ? now.kn : null; GEAR.sw = ww;
  var kg = +(localStorage.getItem('dm_kg') || 75);
  var slider = '<label class="geW">Your weight <input type="range" min="40" max="120" step="1" value="' + kg + '" data-kg> <b data-kgv>' + kg + ' kg</b></label>';
  if (KIND === 'sail') {
    var k = GEAR.kn, bf = k == null ? null : BF.reduce(function (a, b, i) { return k >= b[0] ? i : a; }, 0);
    return '<section class="geB"><h3>Beaufort now – and what it means on the water</h3><div class="bfG">' + BF.slice(0, 10).map(function (b, i) { return '<span class="' + (i === bf ? 'cur' : '') + '" style="--h:' + (120 - i * 13) + '"><b>' + i + '</b><small>' + b[2] + '</small><em>' + b[0] + '–' + b[1] + ' kn</em></span>'; }).join('') + '</div><p class="dxNote">' + (bf == null ? 'No forecast right now.' : bf <= 2 ? 'Drifting weather – fine for a first sail, slow for everyone else.' : bf <= 4 ? 'Ideal sailing: full sail for most boats, comfortable for crews of all levels.' : bf === 5 ? 'Fresh: dinghies reef or stay in; keelboats sail fast with a reef ready.' : 'Strong wind: reefed sails, experienced crews only – small boats stay ashore.') + ' Beaufort ' + (bf == null ? '' : bf) + ' at the map centre, MET Norway forecast.</p></section>';
  }
  if (KIND === 'kite' || KIND === 'wind') return '<section class="geB"><h3>' + (KIND === 'kite' ? 'Which kite size today?' : 'Which sail size today?') + '</h3>' + slider + '<div class="geR" data-gear></div><p class="dxNote">Rule of thumb used by schools: ' + (KIND === 'kite' ? 'kite size (m²) ≈ weight (kg) × 2.2 ÷ wind (knots)' : 'sail size (m²) ≈ weight (kg) × 1.34 ÷ wind (knots)') + '. Board, skill and gusts change it – ask the local school.</p></section>';
  if (KIND === 'surf') return '<section class="geB"><h3>Which board volume?</h3>' + slider + '<div class="geR" data-gear></div><p class="dxNote">Volume in litres = weight × a factor by level (beginners about 0.8–1.0, improvers about 0.55, advanced about 0.4). Bigger, softer boards catch more waves while you learn.</p></section>';
  return '';
}
function gearOut() {
  var el = D.querySelector('[data-gear]'); if (!el) return;
  var kg = +(localStorage.getItem('dm_kg') || 75), k = GEAR.kn;
  if (KIND === 'kite' || KIND === 'wind') {
    var f = KIND === 'kite' ? 2.2 : 1.34, sizes = [12, 15, 18, 22, 26];
    el.innerHTML = sizes.map(function (w) { var v = kg * f / w; return '<span class="' + (k != null && Math.abs(k - w) === Math.min.apply(null, sizes.map(function (x) { return Math.abs(k - x); })) ? 'cur' : '') + '"><em>' + w + ' kn</em><b>' + v.toFixed(1) + ' m²</b></span>'; }).join('') + (k != null ? '<p class="geNow">Right now: ' + Math.round(k) + ' kn → about <b>' + (k >= 8 ? (kg * f / k).toFixed(1) + ' m²' : 'too light to ride') + '</b></p>' : '');
  } else {
    el.innerHTML = [['Beginner', 0.9], ['Improver', 0.55], ['Advanced', 0.4]].map(function (x) { return '<span><em>' + x[0] + '</em><b>' + Math.round(kg * x[1]) + ' L</b></span>'; }).join('');
  }
}
function wireGear() {
  var r = D.querySelector('[data-kg]'); if (!r) return;
  r.addEventListener('input', function () { localStorage.setItem('dm_kg', r.value); var v = D.querySelector('[data-kgv]'); if (v) v.textContent = r.value + ' kg'; gearOut(); });
  gearOut();
}
/* one location for the whole site: the same place the swim map, fishing and sea life use */
var HOME = (function () {
  try { var g = JSON.parse(localStorage.getItem('dm_loc') || 'null'); if (g && isFinite(g.la) && isFinite(g.lo) && Math.abs(g.la) <= 90) return {la: +g.la, lo: +g.lo, src: 'your location'}; } catch (e) {}
  try { var o = JSON.parse(localStorage.getItem('dm_last_origin') || 'null'); if (o && isFinite(o.lat) && isFinite(o.lon) && Math.abs(o.lat) <= 90) return {la: +o.lat, lo: +o.lon, src: o.label || 'your last place'}; } catch (e) {}
  return null;
})();
function nearMe(btn) {
  if (!navigator.geolocation) return;
  var orig = btn ? btn.innerHTML : '';
  if (btn) { btn.disabled = true; btn.innerHTML = '<span><span class="dxSpin" aria-hidden="true"></span> Finding you…</span>'; }
  navigator.geolocation.getCurrentPosition(function (p) {
    HOME = {la: p.coords.latitude, lo: p.coords.longitude, src: 'your location'};
    try { localStorage.setItem('dm_loc', JSON.stringify({la: HOME.la, lo: HOME.lo, t: Date.now(), acc: Math.round(p.coords.accuracy || 0)})); } catch (e) {}
    if (btn) { btn.disabled = false; btn.innerHTML = orig; }
    if (GUIDE.length) renderGuide();
    if (map) { say('Looking around ' + HOME.src + '…', true); map.flyTo({center: [HOME.lo, HOME.la], zoom: KIND === 'wet' ? 8 : KIND === 'dark' ? 6 : 9, duration: 1000}); }
  }, function () { if (btn) { btn.disabled = false; btn.innerHTML = orig; } say('Location not available – pick a known area or zoom the map.'); }, {timeout: 12000, maximumAge: 600000});
}
function startMap() {
  var start = (C.jump[0] || ['', 46, 8, 4]);
  var view = KIND === 'wet' || KIND === 'dark' ? {center: [10, 30], zoom: 1.3} : {center: [start[2], start[1]], zoom: start[3]};
  var u = new URLSearchParams(location.search), la = parseFloat(u.get('lat')), lo = parseFloat(u.get('lon'));
  var zNear = KIND === 'wet' ? 8 : KIND === 'dark' ? 6 : 9;
  if (isFinite(la) && isFinite(lo)) view = {center: [lo, la], zoom: 10};
  else if (HOME) { view = {center: [HOME.lo, HOME.la], zoom: zNear}; }
  map = new maplibregl.Map({container: root, style: 'https://tiles.openfreemap.org/styles/liberty', center: view.center, zoom: view.zoom, attributionControl: {compact: true}, cooperativeGestures: true});
  map.addControl(new maplibregl.NavigationControl({showCompass: false}), 'top-right');
  map.on('dragstart', function () { MOVED = true; }); map.on('idle', function () { if (!FRAMED) frameFirst(); });
  map.on('load', function () {
    var w = root.querySelector('.wgWait'); if (w) w.remove();
    if (KIND === 'dark') {
      map.addSource('bm', {type: 'raster', tiles: ['https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/VIIRS_Black_Marble/default/2016-01-01/GoogleMapsCompatible_Level8/{z}/{y}/{x}.png'], tileSize: 256, maxzoom: 8, attribution: 'Night lights: NASA Black Marble (VIIRS)'});
      map.addLayer({id: 'bm', type: 'raster', source: 'bm', paint: {'raster-opacity': .85}});
    }
    map.addSource('dx', {type: 'geojson', data: geo()});
    map.addLayer({id: 'dx', type: 'circle', source: 'dx', paint: {'circle-radius': ['case', ['==', ['get', 'g'], 1], ['interpolate', ['linear'], ['zoom'], 1, 6, 8, 9], ['interpolate', ['linear'], ['zoom'], 1, 2.6, 6, 4.5, 11, 8]], 'circle-color': ['get', 'c'], 'circle-stroke-color': '#fff', 'circle-stroke-width': ['case', ['==', ['get', 's'], 1], 3, 1], 'circle-opacity': .9}});
    map.addSource('dxj', {type: 'geojson', data: {type: 'FeatureCollection', features: C.jump.map(function (j, i) { return {type: 'Feature', geometry: {type: 'Point', coordinates: [j[2], j[1]]}, properties: {i: i}}; })}});
    if (!/^(sail|kite|wind|surf)$/.test(KIND)) map.addLayer({id: 'dxj', type: 'circle', source: 'dxj', maxzoom: 7.5, paint: {'circle-radius': 9, 'circle-color': C.col, 'circle-opacity': .85, 'circle-stroke-color': '#fff', 'circle-stroke-width': 3}});
    if (map.getLayer('dxj')) map.on('click', 'dxj', function (e) { var f = e.features && e.features[0]; if (!f) return; e.originalEvent.dxHit = 1; var j = C.jump[f.properties.i]; say('Flying to ' + esc(j[0]) + '…', true); map.flyTo({center: [j[2], j[1]], zoom: j[3], duration: 1200}); });
    if (map.getLayer('dxj')) map.on('mouseenter', 'dxj', function () { map.getCanvas().style.cursor = 'pointer'; }); if (map.getLayer('dxj')) map.on('mouseleave', 'dxj', function () { map.getCanvas().style.cursor = ''; });
    map.on('click', 'dx', function (e) { var f = e.features && e.features[0]; if (f) { e.originalEvent.dxHit = 1; pick(f.properties.id); } });
    map.on('click', function (e) { if (e.originalEvent.dxHit) return; if (KIND === 'dark') pickPoint(e.lngLat.lat, e.lngLat.lng, 'This point on the map'); });
    map.on('mouseenter', 'dx', function () { map.getCanvas().style.cursor = 'pointer'; });
    map.on('mouseleave', 'dx', function () { map.getCanvas().style.cursor = ''; });
    map.on('moveend', function () { loadView(); renderList(); clearTimeout(areaT); areaT = setTimeout(areaDash, 700); });
    loadWorld(); loadGuide(); if (KIND === 'dark') loadDark(); loadView(); setTimeout(areaDash, 300);
    if (HOME) { map.addSource('me', {type: 'geojson', data: {type: 'Feature', geometry: {type: 'Point', coordinates: [HOME.lo, HOME.la]}}}); map.addLayer({id: 'me', type: 'circle', source: 'me', paint: {'circle-radius': 7, 'circle-color': '#e8593c', 'circle-stroke-color': '#fff', 'circle-stroke-width': 3}}); }
    else if (navigator.permissions && navigator.permissions.query) navigator.permissions.query({name: 'geolocation'}).then(function (r) { if (r.state === 'granted') nearMe(); }).catch(function () {});
    var q = u.get('q'); if (q) intent(q);
  });
}
function intent(q) {
  var R = {europe: [[-25, 34], [45, 71]], alps: [[5, 43.5], [17, 48.5]], mediterranean: [[-6, 30], [36, 46]], 'north sea': [[-4, 50], [10, 61]], baltic: [[9, 53], [31, 66]], caribbean: [[-88, 9], [-59, 27]], asia: [[60, -11], [150, 55]], africa: [[-20, -36], [52, 38]], america: [[-170, -56], [-34, 72]], australia: [[112, -44], [155, -10]]};
  var k = Object.keys(R).filter(function (r) { return q.toLowerCase().indexOf(r) >= 0; })[0];
  if (k) map.fitBounds(R[k], {padding: 20, duration: 0});
}
function load() {
  if (W.maplibregl) return startMap();
  var l = D.createElement('link'); l.rel = 'stylesheet'; l.href = '/vendor/maplibre-gl@4.7.1/maplibre-gl.css'; D.head.appendChild(l);
  var s = D.createElement('script'); s.src = '/vendor/maplibre-gl@4.7.1/maplibre-gl.js'; s.onload = startMap; s.onerror = function () { root.innerHTML = '<p class="wgWait">The map could not load right now. The places to start with are listed below.</p>'; }; D.head.appendChild(s);
}

/* ---------- detail panel ---------- */
function pick(id) {
  var p = PTS[id]; if (!p) return; if (W.DM_EXPLORE_TAB) W.DM_EXPLORE_TAB('Live map & scores'); sel = id; draw();
  if (map) map.easeTo({center: [p.lo, p.la], zoom: Math.max(map.getZoom(), KIND === 'wet' || KIND === 'dark' ? 9 : 12), duration: 600});
  if (KIND === 'wet') return wetPanel(p);
  if (KIND === 'dark') return pickPoint(p.la, p.lo, p.n, p);
  sportPanel(p);
}
function head(p, sub) {
  var img = p.img ? '<img class="dxImg" src="https://commons.wikimedia.org/wiki/Special:FilePath/' + encodeURIComponent(p.img) + '?width=640" alt="" loading="lazy" width="640" height="400">' : '';
  return '<div class="dxHead">' + img + '<h2>' + esc(p.n || 'Unnamed place') + '</h2><p class="dxSub">' + sub + '</p></div>';
}
function links(p) {
  var a = ['<a href="/spots?lat=' + p.la.toFixed(4) + '&amp;lon=' + p.lo.toFixed(4) + '&amp;name=' + encodeURIComponent(p.n || '') + '"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-map"/></svg> Swim, paddle &amp; eat nearby</a>'];
  if (p.qid) a.push('<a href="https://www.wikidata.org/wiki/' + esc(p.qid) + '" rel="noopener"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-book"/></svg> Wikidata record</a>');
  if (p.wp) a.push('<a href="https://en.wikipedia.org/wiki/' + encodeURIComponent(p.wp) + '" rel="noopener"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-book"/></svg> Wikipedia</a>');
  var g = p.g || {}, web = p.site || g.website || g['contact:website'];
  if (web && /^https?:\/\//.test(web)) a.push('<a href="' + esc(web) + '" rel="noopener nofollow"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-globe"/></svg> Official website</a>');
  return '<div class="dxLinks">' + a.join('') + '</div>';
}
var cache = {};
function once(k, f) { return cache[k] || (cache[k] = f().catch(function (e) { delete cache[k]; throw e; })); }
function met(la, lo) { return once('met' + la.toFixed(2) + lo.toFixed(2), function () { return getJSON('https://api.met.no/weatherapi/locationforecast/2.0/complete?lat=' + la.toFixed(3) + '&lon=' + lo.toFixed(3), 15000); }); }
function power(la, lo) {
  var y = new Date().getUTCFullYear() - 1;
  return once('pw' + la.toFixed(1) + lo.toFixed(1), function () { return getJSON('https://power.larc.nasa.gov/api/temporal/daily/point?parameters=WS10M,WS10M_MAX,WD10M&community=RE&longitude=' + lo.toFixed(3) + '&latitude=' + la.toFixed(3) + '&start=' + (y - 9) + '0101&end=' + y + '1231&format=JSON', 30000); });
}
function ww3(la, lo) {
  var x = ((lo % 360) + 360) % 360, t = new Date(); t.setUTCMinutes(0, 0, 0);
  var box = '[(' + Math.max(-77.5, la - .5).toFixed(2) + '):(' + Math.min(77.5, la + .5).toFixed(2) + ')][(' + Math.max(0, x - .5).toFixed(2) + '):(' + Math.min(359.5, x + .5).toFixed(2) + ')]', tt = '[(' + t.toISOString().slice(0, 19) + 'Z)][(0.0)]';
  return once('ww' + la.toFixed(1) + x.toFixed(1), function () {
    return getJSON('https://pae-paha.pacioos.hawaii.edu/erddap/griddap/ww3_global.json?' + ['Thgt', 'Tper', 'Tdir'].map(function (v) { return v + tt + box; }).join(','), 20000).then(function (j) {
      var c = j.table.columnNames, H = c.indexOf('Thgt'), best = null, bd = 1e9;
      j.table.rows.forEach(function (r) { if (r[H] == null || isNaN(r[H])) return; var d = km(la, lo, r[c.indexOf('latitude')], ((r[c.indexOf('longitude')] + 180) % 360) - 180); if (d < bd) { bd = d; best = r; } });
      return best ? {table: {columnNames: c, rows: [best]}, km: Math.round(bd)} : null;
    });
  });
}
/* coastline angle: OSM coastlines run with the land on the left, so the sea lies to the right of the drawing direction */
function shore(la, lo) {
  return once('sh' + la.toFixed(3) + lo.toFixed(3), function () {
    var q = '[out:json][timeout:15];way["natural"="coastline"](around:1500,' + la.toFixed(5) + ',' + lo.toFixed(5) + ');out geom;';
    var pre = W.__dmShoreTest ? Promise.resolve(W.__dmShoreTest) : overpass(q);
    return pre.then(function (j) {
      var best = null, bd = 1e9;
      (j.elements || []).forEach(function (w) { var g = w.geometry || []; for (var i = 1; i < g.length; i++) { var mla = (g[i - 1].lat + g[i].lat) / 2, mlo = (g[i - 1].lon + g[i].lon) / 2, d = km(la, lo, mla, mlo); if (d < bd) { bd = d; best = [g[i - 1], g[i]]; } } });
      if (!best) return null;
      var p = Math.PI / 180, y = Math.sin((best[1].lon - best[0].lon) * p) * Math.cos(best[1].lat * p), x = Math.cos(best[0].lat * p) * Math.sin(best[1].lat * p) - Math.sin(best[0].lat * p) * Math.cos(best[1].lat * p) * Math.cos((best[1].lon - best[0].lon) * p);
      var b = (Math.atan2(y, x) / p + 360) % 360;
      return {sea: (b + 90) % 360, km: bd};
    });
  }).catch(function () { return null; });
}
function windToShore(dir, sea) { var d = Math.abs(((dir - sea) % 360 + 540) % 360 - 180); return d <= 45 ? ['onshore', d] : d <= 80 ? ['cross-onshore', d] : d <= 100 ? ['cross-shore', d] : d <= 135 ? ['cross-offshore', d] : ['offshore', d]; }
function alertsNear(la, lo) {
  return once('al', function () { return getJSON('/water/alerts.json', 10000); }).then(function (j) {
    return (j.alerts || j.a || j.features || []).filter(function (a) { var y = a.lat != null ? a.lat : a.geometry && a.geometry.coordinates[1], x = a.lon != null ? a.lon : a.geometry && a.geometry.coordinates[0]; return y != null && km(la, lo, y, x) < 600; });
  }).catch(function () { return null; });
}
function scoreBox(title, comps, note) {
  var all = 0, got = 0, sum = 0, cap = null;
  comps.forEach(function (c) { all += c.w; if (c.v != null) { got += c.w; sum += c.w * c.v; } if (c.cap != null) cap = cap == null ? c.cap : Math.min(cap, c.cap); });
  var cov = all ? got / all : 0, val = got ? Math.round(sum / got) : null;
  if (val != null && cap != null && val > cap) val = cap;
  var key = comps.filter(function (c) { return c.key; }), keyMissing = key.some(function (c) { return c.v == null; }), critMissing = comps.some(function (c) { return c.crit && c.v == null; });
  var verdict = keyMissing ? '<span class="dxNo">Unavailable</span>' : val == null ? '<span class="dxNo">Unavailable</span>' : '<span class="dxVal" style="--v:' + val + '">' + val + '</span>' + (cov < .6 || critMissing ? '<span class="dxLim">limited data</span>' : '');
  return '<section class="dxScore"><h3>' + title + ' ' + verdict + '</h3><ul>' + comps.map(function (c) {
    return '<li><span class="dxCn">' + esc(c.label) + '</span><span class="dxBar"><i style="width:' + (c.v == null ? 0 : c.v) + '%"></i></span><span class="dxCv">' + (c.v == null ? '–' : Math.round(c.v)) + '</span>' + badge(c.src) + (c.note ? '<small>' + esc(c.note) + '</small>' : '') + '</li>';
  }).join('') + '</ul><p class="dxCov">' + Math.round(cov * 100) + '% of the inputs available' + (cap != null ? ' · capped at ' + cap + ' (see warning)' : '') + (note ? ' · ' + note : '') + '</p></section>';
}
function band(kn, lv) { return kn >= lv[0] && kn <= lv[1]; }
function forecastHours(j, la, lo) {
  var ts = (j && j.properties && j.properties.timeseries || []).slice(0, 48);
  return ts.map(function (t) { var d = t.data.instant.details; return {t: new Date(t.time), kn: d.wind_speed * KN, gu: d.wind_speed_of_gust != null ? d.wind_speed_of_gust * KN : null, dir: d.wind_from_direction, temp: d.air_temperature, cloud: d.cloud_area_fraction, fog: d.fog_area_fraction, rain: t.data.next_1_hours && t.data.next_1_hours.details.precipitation_amount, day: sunAlt(new Date(t.time), la, lo) > 0}; });
}
function fcScore(H, lv) {
  var d = H.filter(function (h) { return h.day; }); if (!d.length) return {v: null};
  var ok = d.filter(function (h) { return band(h.kn, lv) && (h.gu == null || h.gu <= lv[2]); }).length;
  var gr = d.filter(function (h) { return h.gu != null && h.kn > 3; }).map(function (h) { return h.gu / h.kn; });
  return {v: 100 * ok / d.length, n: ok, of: d.length, gust: gr.length ? gr.reduce(function (a, b) { return a + b; }, 0) / gr.length : null};
}
function climate(j) {
  var p = j && j.properties && j.properties.parameter; if (!p || !p.WS10M) return null;
  var out = []; Object.keys(p.WS10M).forEach(function (d) { var a = p.WS10M[d], m = p.WS10M_MAX[d], w = p.WD10M[d]; if (a == null || a < 0 || m < 0) return; out.push({m: +d.slice(4, 6) - 1, avg: a * KN, max: m * KN, dir: w}); });
  return out.length > 300 ? out : null;
}
function season(days, lv) {
  var m = [], n = [];
  for (var i = 0; i < 12; i++) { m.push(0); n.push(0); }
  days.forEach(function (d) { n[d.m]++; if (d.max >= lv[0] && d.avg <= lv[1]) m[d.m]++; });
  return m.map(function (x, i) { return n[i] ? 100 * x / n[i] : null; });
}
function monthBars(vals, label) {
  var cur = new Date().getMonth();
  return '<div class="dxMonths" aria-label="' + esc(label) + '">' + vals.map(function (v, i) { return '<span' + (i === cur ? ' class="cur"' : '') + '><i style="height:' + (v == null ? 0 : Math.max(3, v)) + '%"></i><em>' + (v == null ? '–' : Math.round(v)) + '</em><b>' + MON[i][0] + '</b></span>'; }).join('') + '</div>';
}
function rose(days, lv) {
  var s = []; for (var i = 0; i < 16; i++) s.push(0);
  days.forEach(function (d) { if (d.max >= lv[0] && d.dir != null) s[Math.round(d.dir / 22.5) % 16]++; });
  var mx = Math.max.apply(null, s) || 1, P = [];
  s.forEach(function (v, i) { var a = (i * 22.5 - 90) * Math.PI / 180, a1 = a - .17, a2 = a + .17, r = 8 + 52 * v / mx; P.push('<path d="M70 70L' + (70 + r * Math.cos(a1)).toFixed(1) + ' ' + (70 + r * Math.sin(a1)).toFixed(1) + 'L' + (70 + r * Math.cos(a2)).toFixed(1) + ' ' + (70 + r * Math.sin(a2)).toFixed(1) + 'Z" fill="' + C.col + '" opacity="' + (.35 + .65 * v / mx).toFixed(2) + '"/>'); });
  return '<svg class="dxRose" viewBox="0 0 140 140" role="img" aria-label="Wind rose: directions of the usable wind days"><circle cx="70" cy="70" r="60" fill="none" stroke="#d8e7e4"/><circle cx="70" cy="70" r="30" fill="none" stroke="#e9f1ef"/>' + P.join('') + '<text x="70" y="9" text-anchor="middle">N</text><text x="134" y="74" text-anchor="middle">E</text><text x="70" y="138" text-anchor="middle">S</text><text x="6" y="74" text-anchor="middle">W</text></svg>';
}
var LV = 'beginner';
function infra(p) {
  var n = {m: 0, s: 0, c: 0, r: 0};
  Object.keys(PTS).forEach(function (id) { var q = PTS[id]; if (n[q.c] != null && km(p.la, p.lo, q.la, q.lo) <= 5) n[q.c]++; });
  return n;
}
function sportPanel(p) {
  var lvs = Object.keys(C.levels), g = p.g || {};
  var cat = {}; C.cats.forEach(function (c) { cat[c[0]] = c[1]; });
  panel.innerHTML = head(p, '<svg class="ic" aria-hidden="true"><use href="/icons.svg#' + C.icon + '"/></svg> ' + esc(cat[p.c] || '') + ' · ' + p.la.toFixed(4) + ', ' + p.lo.toFixed(4)) +
    '<div class="dxLv" role="group" aria-label="Your level">' + lvs.map(function (l) { return '<button type="button" data-lv="' + l + '" aria-pressed="' + (l === LV) + '">' + l[0].toUpperCase() + l.slice(1) + '</button>'; }).join('') + '</div>' +
    (p.guide ? guideBlock(p.guide) : '') + '<div id="dxWiki"></div><div id="dxBody"><p class="dxWait"><span class="dxSpin" aria-hidden="true"></span> Reading the forecast, the ten-year wind record and the map around this spot…</p></div>' + links(p);
  panel.hidden = false; panel.scrollIntoView({behavior: 'smooth', block: 'nearest'});
  if (!g || !Object.keys(g).length) { g = {}; }
  (p.guide && p.guide.en && p.guide.en.wiki ? Promise.resolve(p.guide.en.wiki) : wikiNear(p.la, p.lo, p.guide ? 10000 : 5000)).then(function (w) { var el = D.getElementById('dxWiki'); if (el && w && sel === keyOf(p)) el.innerHTML = wikiBlock(w); });
  var surf = KIND === 'surf';
  Promise.all([met(p.la, p.lo).catch(function () { return null; }), power(p.la, p.lo).catch(function () { return null; }), surf ? ww3(p.la, p.lo).catch(function () { return null; }) : null, alertsNear(p.la, p.lo), surf || KIND === 'kite' ? shore(p.la, p.lo) : null]).then(function (r) {
    if (sel !== keyOf(p)) return;
    var H = r[0] ? forecastHours(r[0], p.la, p.lo) : null, days = r[1] ? climate(r[1]) : null, lv = C.levels[LV], inf = infra(p), al = r[3];
    var comps = [], html = '', warn = [], sh = r[4], rel = null;
    if (sh && H) { var dh = H.filter(function (h) { return h.day; }).slice(0, 6); if (dh.length) { var sx = 0, sy = 0; dh.forEach(function (h) { sx += Math.sin(h.dir * Math.PI / 180); sy += Math.cos(h.dir * Math.PI / 180); }); rel = windToShore((Math.atan2(sx, sy) * 180 / Math.PI + 360) % 360, sh.sea); } }
    if (!surf) {
      var f = H ? fcScore(H, lv) : {v: null};
      comps.push({label: 'Wind in the next 48 h (daylight)', v: f.v, w: 3, src: 'forecast', key: 1, note: f.v == null ? 'forecast not available' : f.n + ' of ' + f.of + ' daylight hours between ' + lv[0] + ' and ' + lv[1] + ' kn with gusts under ' + lv[2] + ' kn'});
      comps.push({label: 'Gustiness', v: f.gust == null ? null : Math.max(0, Math.min(100, 100 - (f.gust - 1.15) * 200)), w: 1, src: 'forecast', note: f.gust == null ? 'no gust data' : 'gusts average ' + f.gust.toFixed(2) + '× the mean wind'});
      var se = days ? season(days, lv) : null, m = new Date().getMonth();
      comps.push({label: 'Usable wind this month, long-term', v: se ? se[m] : null, w: 2, src: 'historical', note: se ? 'share of ' + MON[m] + ' days, ' + (new Date().getUTCFullYear() - 10) + '–' + (new Date().getUTCFullYear() - 1) : 'record not available'});
      comps.push({label: 'Year-round reliability', v: se ? se.filter(function (x) { return x != null; }).reduce(function (a, b) { return a + b; }, 0) / 12 : null, w: 1, src: 'historical'});
      var infv = KIND === 'sail' ? Math.min(100, inf.m * 25 + inf.s * 15 + inf.c * 25 + inf.r * 15) : Math.min(100, inf.c * 35 + inf.r * 25 + (g[C.name.replace(/ing$/, 'ing')] ? 30 : 0));
      comps.push({label: 'Infrastructure within 5 km', v: count() ? infv : null, w: 1, src: 'osm', note: inf.m + ' marinas · ' + inf.s + ' slipways · ' + inf.c + ' clubs/schools · ' + inf.r + ' rentals mapped'});
      var acc = g.access, tagK = KIND === 'kite' ? g.kitesurfing : KIND === 'wind' ? g.windsurfing : null;
      var accV = acc === 'no' || acc === 'private' || tagK === 'no' ? 0 : tagK === 'designated' ? 100 : acc === 'yes' || tagK === 'yes' ? 80 : null;
      var curated = accV == null && p.guide; if (curated) accV = 75;
      comps.push({label: KIND === 'kite' ? 'Launch & access' : 'Access', v: accV, w: KIND === 'kite' ? 2 : 1, src: curated ? 'curated' : accV == null ? 'unknown' : 'osm', note: curated ? 'a well-known spot from the DipMapper spot guide – local zones still apply' : accV == null ? 'not recorded – check locally' : tagK === 'designated' ? 'designated zone' : acc ? 'access=' + acc : 'mapped as allowed'});
      if (KIND === 'kite') {
        if (accV === 0) { comps[comps.length - 1].cap = 20; warn.push('Kiting is mapped as not allowed or private here. The score is capped.'); }
        else if (accV == null) { comps[comps.length - 1].cap = 60; warn.push('No mapped launch information. Score capped at 60 until a launch area is confirmed.'); }
        if (rel) {
          var kv = {onshore: 55, 'cross-onshore': 100, 'cross-shore': 90, 'cross-offshore': 25, offshore: 0}[rel[0]];
          comps.push({label: 'Wind angle to the shore (next daylight hours)', v: kv, w: 2, src: 'computed', note: rel[0] + ' – from the forecast and the mapped coastline', cap: rel[0] === 'offshore' ? 20 : rel[0] === 'cross-offshore' ? 45 : null});
          if (rel[0] === 'offshore' || rel[0] === 'cross-offshore') warn.push('The wind blows ' + rel[0] + ' here in the coming hours – it carries riders out to sea. Do not kite.');
        } else warn.push('No sea coastline mapped within 1.5 km (a lake, or the map server is busy), so the wind angle to the shore is not computed. Never kite in offshore wind.');
      }
      if (accV === 0 && KIND !== 'kite') comps[comps.length - 1].cap = 30;
      comps.push({label: 'Rules & protected areas', v: null, w: 1, src: 'unknown', note: 'not yet checked automatically – read local signs and regulations'});
      html += scoreBox((C.name[0].toUpperCase() + C.name.slice(1)) + ' score · ' + LV, comps, 'no safety guarantee');
      if (H) html += windStrip(H);
      if (days) {
        var sv = season(days, lv);
        html += '<section class="dxClim"><h3>Long-term wind <span class="dxSrc" style="--sc:#6741d9">NASA POWER · 10 years · ~50 km grid</span></h3><p>Share of days per month with gusts reaching ' + lv[0] + ' kn and a daily mean under ' + lv[1] + ' kn. Local thermals and sea breezes are finer than this grid and are not captured.</p>' + monthBars(sv, 'Usable wind days per month') + rose(days, lv) + '</section>';
      } else html += '<p class="dxNote">The long-term wind record could not be read right now.</p>';
    } else {
      var w = r[2] && r[2].table && r[2].table.rows || null, cols = r[2] && r[2].table && r[2].table.columnNames || [];
      var hi = cols.indexOf('Thgt'), pi = cols.indexOf('Tper'), di = cols.indexOf('Tdir'), last = w && w.length ? w[w.length - 1] : null;
      var h = last && last[hi], per = last && last[pi], dir = last && last[di];
      var hv = h == null ? null : (h >= lv[0] && h <= lv[1] ? 100 : h < lv[0] ? 100 * h / lv[0] : Math.max(0, 100 - (h - lv[1]) * 60));
      var pv = per == null ? null : Math.max(0, Math.min(100, (per - (lv[2] - 4)) * 20));
      var f2 = H ? H.slice(0, 12).filter(function (x) { return x.day; }) : [];
      var wv = f2.length ? Math.max(0, 100 - f2.reduce(function (a, b) { return a + b.kn; }, 0) / f2.length * 5) : null;
      comps.push({label: 'Wave height', v: hv, w: 3, src: 'modelled', key: 1, note: h == null ? 'wave model not available here' : h.toFixed(1) + ' m significant height'});
      comps.push({label: 'Wave period', v: pv, w: 2, src: 'modelled', note: per == null ? '' : per.toFixed(0) + ' s peak period' + (dir != null ? ', from ' + Math.round(dir) + '°' : '')});
      comps.push({label: 'Light wind (next hours)', v: wv, w: 1, src: 'forecast', note: 'calmer wind keeps the waves cleaner'});
      var calm = f2.length && f2.reduce(function (a, b) { return a + b.kn; }, 0) / f2.length < 5;
      var ov = rel ? (calm ? 90 : {offshore: 100, 'cross-offshore': 80, 'cross-shore': 55, 'cross-onshore': 35, onshore: 15}[rel[0]]) : null;
      comps.push({label: 'Offshore or onshore', v: ov, w: 2, crit: 1, src: rel ? 'computed' : 'unknown', note: rel ? (calm ? 'almost no wind – glassy' : rel[0] + ' wind – from the forecast and the mapped coastline') : 'no sea coastline mapped within 1.5 km, or the map server is busy'});
      html += scoreBox('Surf score · ' + LV, comps, 'open-ocean model, ~50 km grid; the break itself shapes the waves');
      if (H) html += windStrip(H);
      html += '<section class="dxFc"><h3>Tide <span class="dxSrc" style="--sc:#0b6e7f">EOT20 tide model</span></h3><div class="dmTideLive" data-la="' + p.la.toFixed(4) + '" data-lo="' + p.lo.toFixed(4) + '"></div></section>';
      if (r[2] && r[2].km != null) html += '<p class="dxNote">Waves from the nearest open-ocean model cell, ' + r[2].km + ' km away.</p>';
    }
    if (al && al.length) warn.unshift('Active disaster alert within 600 km – see the risk calendar.');
    if (warn.length) html = '<ul class="dxWarn">' + warn.map(function (x) { return '<li><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-alert"/></svg> ' + esc(x) + '</li>'; }).join('') + '</ul>' + html;
    html += evidenceList(p, !!H, !!days, surf ? !!(r[2]) : null);
    $('#dxBody').innerHTML = html;
  });
}
function keyOf(p) { var k = null; Object.keys(PTS).some(function (id) { if (PTS[id] === p) { k = id; return true; } }); return k; }
function windStrip(H) {
  var d = H.slice(0, 48);
  return '<section class="dxFc"><h3>Next 48 hours <span class="dxSrc" style="--sc:#1864ab">MET Norway forecast</span></h3><div class="dxHours">' + d.filter(function (x, i) { return i % 3 === 0; }).map(function (h) {
    return '<span class="' + (h.day ? '' : 'nt') + '"><b>' + h.t.getHours() + ':00</b><i style="transform:rotate(' + ((h.dir || 0) + 180) + 'deg)">↑</i><em>' + Math.round(h.kn) + ' kn</em><small>' + Math.round(h.kn * 1.852) + ' km/h' + (h.gu != null ? '<br>gust ' + Math.round(h.gu) : '') + '</small>' + (h.temp != null ? '<small>' + Math.round(h.temp) + '°C</small>' : '') + '</span>';
  }).join('') + '</div><p class="dxNote">Arrows point where the wind blows to. Hours in your own time zone. Fog and rain: ' + (d.some(function (h) { return h.fog > 30; }) ? 'fog likely at times' : 'no fog in the forecast') + ', ' + Math.round(d.reduce(function (a, b) { return a + (b.rain || 0); }, 0)) + ' mm of rain.</p></section>';
}
function evidenceList(p, fc, cl, ww) {
  var rows = [['Place', p.from === 'live' || p.from === 'pre' || p.from === 'world' ? 'OpenStreetMap (ODbL)' : 'Wikidata (CC0)', 'community', p.from === 'pre' || p.from === 'world' ? 'DipMapper copy, refreshed every 28 days' : 'live']];
  if (fc != null) rows.push(['Forecast', 'MET Norway Locationforecast (CC BY 4.0)', fc ? 'modelled' : 'unavailable', 'live']);
  if (cl != null) rows.push(['Long-term wind', 'NASA POWER daily, MERRA-2 (public domain)', cl ? 'historical model' : 'unavailable', '10 years']);
  if (ww != null) rows.push(['Waves', 'WaveWatch III, PacIOOS ERDDAP (free use and redistribution)', ww ? 'modelled' : 'unavailable', 'live'], ['Tide', 'EOT20, DGFI-TUM (CC BY 4.0)', 'modelled', 'computed'], ['Coastline angle', 'OpenStreetMap coastline (ODbL)', 'computed', 'live']);
  return '<details class="dxEv"><summary>Evidence for this page</summary><table><tr><th>Input</th><th>Source</th><th>Kind</th><th>Age</th></tr>' + rows.map(function (r) { return '<tr><td>' + r.map(esc).join('</td><td>') + '</td></tr>'; }).join('') + '</table><p><a href="/evidence-lab">How DipMapper scores and checks its sources</a></p></details>';
}

/* ---------- wetlands ---------- */
function gbif(p) {
  var d = .05, q = 'https://api.gbif.org/v1/occurrence/search?taxonKey=212&license=CC0_1_0&license=CC_BY_4_0&hasCoordinate=true&year=2015,' + new Date().getFullYear() + '&decimalLatitude=' + (p.la - d).toFixed(3) + ',' + (p.la + d).toFixed(3) + '&decimalLongitude=' + (p.lo - d * 1.5).toFixed(3) + ',' + (p.lo + d * 1.5).toFixed(3) + '&limit=0&facet=speciesKey&facet=month&facetLimit=12';
  return once('gb' + p.la.toFixed(2) + p.lo.toFixed(2), function () {
    return getJSON(q, 20000).then(function (j) {
      var F = {}; (j.facets || []).forEach(function (f) { F[f.field] = f.counts || []; });
      var sp = (F.SPECIES_KEY || []).slice(0, 10);
      return Promise.all(sp.map(function (s) { return getJSON('https://api.gbif.org/v1/species/' + s.name, 10000).then(function (x) { return {n: x.vernacularName || x.canonicalName || x.scientificName, sci: x.canonicalName, c: s.count, k: s.name}; }).catch(function () { return {n: 'Species ' + s.name, c: s.count, k: s.name}; }); })).then(function (S) { return {total: j.count, sp: S, mon: F.MONTH || []}; });
    });
  });
}
function wetPanel(p) {
  var t = {w: 'Wetland', l: 'Lagoon', R: 'Ramsar site – wetland of international importance', t: p.des ? p.des[0].toUpperCase() + p.des.slice(1) : 'Wetland'}[p.c];
  panel.innerHTML = head(p, '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-bird"/></svg> ' + esc(t) + (p.des2 ? ' · ' + esc(p.des2) : '') + (p.area ? ' · ' + Number(p.area).toLocaleString('en') + ' km²' : '')) +
    '<div id="dxWiki"></div>' + '<div id="dxBody"><p class="dxWait"><span class="dxSpin" aria-hidden="true"></span> Counting bird records around this place…</p></div>' + links(p) +
    '<div class="dxLinks"><a href="/wildlife-guide"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-binoculars"/></svg> Wildlife guide</a><a href="/fish/"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-fish"/></svg> Fishing – only where local rules allow it</a></div>';
  panel.hidden = false; panel.scrollIntoView({behavior: 'smooth', block: 'nearest'});
  wikiNear(p.la, p.lo, 5000).then(function (w) { var el = D.getElementById('dxWiki'); if (el && w && sel === keyOf(p)) el.innerHTML = wikiBlock(w); });
  var status = p.c === 'R' ? ['Protection', 100, 'official', 'Ramsar site'] : null;
  gbif(p).then(function (g) {
    if (sel !== keyOf(p)) return;
    var mx = g.sp.length ? g.sp[0].c : 1, mon = []; for (var i = 0; i < 12; i++) mon.push(0);
    g.mon.forEach(function (m) { mon[+m.name - 1] = m.count; });
    var mm = Math.max.apply(null, mon) || 1;
    var comps = [
      {label: 'International status', v: status ? 100 : null, w: 2, src: status ? 'official' : 'unknown', note: status ? 'listed under the Ramsar Convention' : 'no Ramsar listing found'},
      {label: 'Bird records nearby', v: g.total ? Math.min(100, Math.log10(g.total + 1) * 25) : 0, w: 2, src: 'historical', key: 1, note: g.total.toLocaleString('en') + ' records since 2015 within ~5 km'},
      {label: 'Bird species variety', v: g.sp.length ? Math.min(100, g.sp.length * 10) : 0, w: 1, src: 'historical', note: 'top 10 species shown below'},
      {label: 'Access & trails', v: null, w: 1, src: 'unknown', note: 'check the map and local rules – many wetlands close in the breeding season'}
    ];
    $('#dxBody').innerHTML = scoreBox('Birdwatching value', comps, 'GBIF records reflect where people look as much as where birds are') +
      (g.sp.length ? '<section class="dxBirds"><h3>Most recorded birds <span class="dxSrc" style="--sc:#6741d9">GBIF records</span></h3><ol>' + g.sp.map(function (s) { return '<li><span>' + esc(s.n) + (s.sci && s.sci !== s.n ? ' <i>' + esc(s.sci) + '</i>' : '') + '</span><span class="dxBar"><i style="width:' + (100 * s.c / mx).toFixed(0) + '%"></i></span><b>' + s.c.toLocaleString('en') + '</b></li>'; }).join('') + '</ol></section>' +
        '<section class="dxClim"><h3>When birders report here</h3>' + monthBars(mon.map(function (v) { return 100 * v / mm; }), 'Bird records by month') + '<p class="dxNote">Bars show the share of records per month, compared with the busiest month – migration peaks show up as tall bars.</p></section>' : '<p class="dxNote">No bird records in GBIF within about 5 km since 2015.</p>') +
      '<details class="dxEv"><summary>Evidence for this page</summary><table><tr><th>Input</th><th>Source</th><th>Kind</th></tr><tr><td>Place, type, area</td><td>Wikidata (CC0)</td><td>community</td></tr><tr><td>Ramsar status</td><td>Wikidata heritage designation</td><td>official listing as recorded</td></tr><tr><td>Birds</td><td>GBIF occurrence records, CC0 and CC BY only (credit GBIF.org)</td><td>observations</td></tr></table><p><a href="/evidence-lab">How DipMapper scores and checks its sources</a></p></details>';
  }).catch(function () { if (sel === keyOf(p)) $('#dxBody').innerHTML = '<p class="dxNote">The bird records could not be read right now. Try again in a minute.</p>'; });
}

/* ---------- dark sky: sun, moon and Milky Way, computed here ---------- */
var rad = Math.PI / 180, e0 = rad * 23.4397;
function toDays(d) { return d.valueOf() / 864e5 - 0.5 + 2440588 - 2451545; }
function raOf(l, b) { return Math.atan2(Math.sin(l) * Math.cos(e0) - Math.tan(b) * Math.sin(e0), Math.cos(l)); }
function decOf(l, b) { return Math.asin(Math.sin(b) * Math.cos(e0) + Math.cos(b) * Math.sin(e0) * Math.sin(l)); }
function altOf(H, phi, dec) { return Math.asin(Math.sin(phi) * Math.sin(dec) + Math.cos(phi) * Math.cos(dec) * Math.cos(H)); }
function sid(d, lw) { return rad * (280.16 + 360.9856235 * d) - lw; }
function sunC(d) { var M = rad * (357.5291 + 0.98560028 * d), L = M + rad * (1.9148 * Math.sin(M) + 0.02 * Math.sin(2 * M) + 0.0003 * Math.sin(3 * M)) + rad * 102.9372 + Math.PI; return {dec: decOf(L, 0), ra: raOf(L, 0)}; }
function moonC(d) { var L = rad * (218.316 + 13.176396 * d), M = rad * (134.963 + 13.064993 * d), F = rad * (93.272 + 13.229350 * d), l = L + rad * 6.289 * Math.sin(M), b = rad * 5.128 * Math.sin(F); return {ra: raOf(l, b), dec: decOf(l, b), dist: 385001 - 20905 * Math.cos(M)}; }
function sunAlt(t, la, lo) { var d = toDays(t), c = sunC(d); return altOf(sid(d, rad * -lo) - c.ra, rad * la, c.dec) / rad; }
function moonAlt(t, la, lo) { var d = toDays(t), c = moonC(d); return altOf(sid(d, rad * -lo) - c.ra, rad * la, c.dec) / rad; }
function gcAlt(t, la, lo) { var d = toDays(t); return altOf(sid(d, rad * -lo) - rad * 266.405, rad * la, rad * -28.936) / rad; }
function moonIll(t) { var d = toDays(t), s = sunC(d), m = moonC(d), phi = Math.acos(Math.sin(s.dec) * Math.sin(m.dec) + Math.cos(s.dec) * Math.cos(m.dec) * Math.cos(s.ra - m.ra)), inc = Math.atan2(149598000 * Math.sin(phi), m.dist - 149598000 * Math.cos(phi)), ang = Math.atan2(Math.cos(s.dec) * Math.sin(s.ra - m.ra), Math.sin(s.dec) * Math.cos(m.dec) - Math.cos(s.dec) * Math.sin(m.dec) * Math.cos(s.ra - m.ra)); return {f: (1 + Math.cos(inc)) / 2, waxing: ang < 0}; }
function night(la, lo) {
  var t0 = new Date(), step = 5 * 6e4, S = [];
  for (var i = 0; i <= 288; i++) { var t = new Date(t0.valueOf() + i * step); S.push({t: t, s: sunAlt(t, la, lo), m: moonAlt(t, la, lo), g: gcAlt(t, la, lo)}); }
  var dark = S.filter(function (x) { return x.s < -18; }), moonless = dark.filter(function (x) { return x.m < 0; }), core = dark.filter(function (x) { return x.g > 10 && x.m < 0; });
  function first(f) { for (var i = 1; i < S.length; i++) if (f(S[i - 1], S[i])) return S[i].t; return null; }
  return {
    darkMin: dark.length * 5, moonlessMin: moonless.length * 5, coreMin: core.length * 5,
    darkStart: first(function (a, b) { return a.s >= -18 && b.s < -18; }), darkEnd: first(function (a, b) { return a.s < -18 && b.s >= -18; }),
    sunset: first(function (a, b) { return a.s >= -0.833 && b.s < -0.833; }), moonrise: first(function (a, b) { return a.m < 0.133 && b.m >= 0.133; }), moonset: first(function (a, b) { return a.m >= 0.133 && b.m < 0.133; }),
    ill: moonIll(new Date(t0.valueOf() + 12 * 36e5)), never: !dark.length, samples: S
  };
}
function hm(t) { return t ? t.toLocaleTimeString([], {hour: '2-digit', minute: '2-digit'}) + (Math.abs(t - new Date()) > 20 * 36e5 ? ' (+1 day)' : '') : '—'; }
function pickPoint(la, lo, name, p) {
  if (!p) { sel = null; draw(); }
  var N = night(la, lo), ill = Math.round(N.ill.f * 100);
  var ph = ill < 3 ? 'New moon' : ill > 97 ? 'Full moon' : (N.ill.waxing ? 'Waxing ' : 'Waning ') + (ill < 50 ? 'crescent' : 'gibbous');
  panel.innerHTML = head(p || {n: name}, '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-star"/></svg> ' + (p && p.des ? esc(p.des) + ' · ' : '') + la.toFixed(3) + ', ' + lo.toFixed(3)) +
    '<div class="dxNight"><span><b>' + (N.never ? 'None' : Math.floor(N.darkMin / 60) + ' h ' + N.darkMin % 60 + ' min') + '</b><small>full darkness (sun 18° below horizon)</small></span><span><b>' + ph + '</b><small>' + ill + '% lit</small></span><span><b>' + Math.floor(N.moonlessMin / 60) + ' h ' + N.moonlessMin % 60 + ' min</b><small>dark and moonless</small></span><span><b>' + (N.coreMin ? Math.floor(N.coreMin / 60) + ' h ' + N.coreMin % 60 + ' min' : 'Not tonight') + '</b><small>Milky Way core 10°+ up in a dark, moonless sky</small></span></div>' +
    '<p class="dxNote">Sunset ' + hm(N.sunset) + ' · darkness ' + hm(N.darkStart) + ' – ' + hm(N.darkEnd) + ' · moonrise ' + hm(N.moonrise) + ' · moonset ' + hm(N.moonset) + '. Times in your own time zone, computed on this device from the positions of sun and moon (accurate to a few minutes).</p>' +
    '<div id="dxWiki"></div>' + '<div id="dxBody"><p class="dxWait"><span class="dxSpin" aria-hidden="true"></span> Reading tonight\'s cloud forecast…</p></div>' + (p ? links(p) : '');
  panel.hidden = false; panel.scrollIntoView({behavior: 'smooth', block: 'nearest'});
  if (p) wikiNear(la, lo, 10000).then(function (w) { var el = D.getElementById('dxWiki'); if (el && w) el.innerHTML = wikiBlock(w); });
  met(la, lo).then(function (j) {
    var H = forecastHours(j, la, lo), dk = H.filter(function (h) { return sunAlt(h.t, la, lo) < -18; }).slice(0, 10);
    return dk.length ? dk.reduce(function (a, b) { return a + (b.cloud || 0); }, 0) / dk.length : null;
  }).catch(function () { return null; }).then(function (cloud) {
    var darkV = N.never ? 0 : Math.min(100, N.moonlessMin / 3), cert = p && p.des ? 100 : null;
    var tonight = scoreBox('Tonight', [
      {label: 'Dark, moonless time', v: darkV, w: 2, src: 'computed', key: 1, note: Math.round(N.moonlessMin / 60 * 10) / 10 + ' h'},
      {label: 'Clear sky in the dark hours', v: cloud == null ? null : 100 - cloud, w: 3, src: 'forecast', key: 1, note: cloud == null ? 'cloud forecast not available' : Math.round(cloud) + '% average cloud cover (MET Norway)'},
      {label: 'Moonlight', v: 100 - ill, w: 1, src: 'computed', note: ill + '% of the moon lit'}
    ], 'changes every night');
    var lasting = scoreBox('Long-term darkness', [
      {label: 'Certified dark-sky place', v: cert, w: 3, src: cert ? 'official' : 'unknown', note: cert ? p.des : 'not a certified place – see the night-lights layer'},
      {label: 'Artificial light around', v: null, w: 3, src: 'unknown', note: 'shown on the map layer (NASA Black Marble); not turned into a number, because the picture is not a calibrated measurement'}
    ], 'kept apart from tonight on purpose');
    var b = $('#dxBody'); if (b) b.innerHTML = tonight + lasting + '<details class="dxEv"><summary>Evidence for this page</summary><table><tr><th>Input</th><th>Source</th><th>Kind</th></tr><tr><td>Sun, moon, Milky Way</td><td>Astronomical formulas run on this device</td><td>computed</td></tr><tr><td>Clouds</td><td>MET Norway Locationforecast (CC BY 4.0)</td><td>forecast</td></tr><tr><td>Certification</td><td>Wikidata, as recorded from DarkSky International (CC0)</td><td>official designation</td></tr><tr><td>Night lights</td><td>NASA Black Marble 2016 via GIBS</td><td>satellite image</td></tr></table><p><a href="/evidence-lab">How DipMapper scores and checks its sources</a></p></details>';
  });
}

/* ---------- controls ---------- */
var bar = $('#dxChips');
if (bar) {
  bar.innerHTML = (navigator.geolocation ? '<button type="button" class="dmIcs dxChip dxNear"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-locate"/></svg><span>Near me</span></button>' : '') + C.cats.map(function (c) { return '<button type="button" class="dmIcs dxChip" data-c="' + c[0] + '" aria-pressed="true"><i class="dDot" style="background:' + c[2] + '"></i><span>' + esc(c[1]) + '</span><b>0</b></button>'; }).join('') + (KIND === 'dark' ? '<button type="button" class="dmIcs dxChip" data-l="bm" aria-pressed="true"><i class="dDot" style="background:#3b2f7a"></i><span>Night lights</span><b>NASA</b></button>' : '');
  bar.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.classList.contains('dxNear')) return nearMe(b);
    var on = b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', on);
    if (b.getAttribute('data-l')) { if (map && map.getLayer('bm')) map.setLayoutProperty('bm', 'visibility', on ? 'visible' : 'none'); return; }
    ON[b.getAttribute('data-c')] = on; draw(); if (b.getAttribute('data-c') === 'g') GMK.forEach(function (m) { m.getElement().style.display = on ? '' : 'none'; });
  });
}
var jumps = $('#dxJump'); if (jumps) { var jl = $('.dxJumpL'); if (jl) jl.remove(); jumps.remove(); jumps = null; }
if (jumps) {
  jumps.innerHTML = (navigator.geolocation ? '<button type="button" class="dxNear"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-locate"/></svg>Near me</button>' : '') + C.jump.map(function (j, i) { return '<button type="button" data-i="' + i + '"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-pin"/></svg>' + esc(j[0]) + '</button>'; }).join('');
  jumps.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b || !map) return; if (b.classList.contains('dxNear')) return nearMe(b); var j = C.jump[+b.getAttribute('data-i')]; say('Flying to ' + esc(j[0]) + '…', true); map.flyTo({center: [j[2], j[1]], zoom: j[3], duration: 1200}); root.scrollIntoView({behavior: 'smooth', block: 'nearest'}); });
}
D.addEventListener('click', function (e) {
  var c = e.target.closest('.dxCard,.axC'); if (c) { pick(c.getAttribute('data-id')); D.getElementById('dxMap').scrollIntoView({behavior: 'smooth', block: 'start'}); return; }
  var l = e.target.closest('.dxLv button'); if (l) { LV = l.getAttribute('data-lv'); var p = PTS[sel]; if (p) sportPanel(p); return; }
  if (e.target.closest('.dxRetry')) { liveKey = ''; loadView(); }
});

/* section tabs – the same tab row, panels and "Show all sections" switch as the fishing and diving pages */
(function tabs() {
  var main = D.getElementById('main'), box = main && main.querySelector('article.gdArt');
  if (!box || main.dataset.dmTabsReady) return;
  var ORDER = ['Live map & scores', 'When & where', 'How it works', 'Sources'], TIC = {'Live map & scores': 'map', 'When & where': 'calendar', 'How it works': 'compass', 'Sources': 'book'};
  var lead = [], groups = {}, cur = ORDER[0];
  Array.from(box.children).forEach(function (el) {
    if (el.matches('.dmTabMap')) { lead.push(el); return; }
    var g = el.getAttribute('data-dm-section') || cur; cur = g; (groups[g] = groups[g] || []).push(el);
  });
  var order = ORDER.filter(function (g) { return groups[g]; }); if (order.length < 2) return;
  main.dataset.dmTabsReady = '1';
  var row = D.createElement('div'); row.className = 'dmTabRow';
  var bar = D.createElement('div'); bar.className = 'dmTabs'; bar.setAttribute('role', 'tablist'); bar.setAttribute('aria-label', 'Page sections');
  var ctl = D.createElement('div'); ctl.className = 'dmSectionControls'; var all = D.createElement('button'); all.type = 'button'; all.className = 'dmShowAll'; all.textContent = 'Show all sections'; all.setAttribute('aria-pressed', 'false'); ctl.appendChild(all);
  var P = {}, B = {}, sel = order[0], ex = false;
  order.forEach(function (g) {
    var id = 'tab-' + g.toLowerCase().replace(/[^a-z]+/g, '-').replace(/-$/, '');
    var p = D.createElement('section'); p.id = id; p.className = 'dmTabP'; p.setAttribute('role', 'tabpanel'); p.tabIndex = 0;
    var b = D.createElement('button'); b.type = 'button'; b.id = id + '-b'; b.setAttribute('role', 'tab'); b.setAttribute('aria-controls', id); p.setAttribute('aria-labelledby', b.id);
    b.innerHTML = '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + TIC[g] + '"/></svg><span>' + g.replace(/&/g, '&amp;') + '</span>';
    groups[g].forEach(function (el) { p.appendChild(el); }); P[g] = p; B[g] = b; bar.appendChild(b);
  });
  row.appendChild(bar); row.appendChild(ctl);
  box.insertBefore(row, lead.length ? lead[lead.length - 1].nextSibling : box.firstChild);
  order.forEach(function (g) { box.appendChild(P[g]); });
  function show(g, mv) { sel = g; order.forEach(function (x) { P[x].hidden = !ex && x !== g; B[x].setAttribute('aria-selected', String(x === g)); B[x].tabIndex = x === g ? 0 : -1; }); all.setAttribute('aria-pressed', String(ex)); all.textContent = ex ? 'Show one section' : 'Show all sections'; W.dispatchEvent(new Event('resize')); if (map) setTimeout(function () { map.resize(); }, 30); if (mv && bar.getBoundingClientRect().top < 0) bar.scrollIntoView({block: 'start'}); }
  order.forEach(function (g) { B[g].addEventListener('click', function () { ex = false; show(g, true); try { history.replaceState(null, '', '#' + P[g].id); } catch (e) {} }); });
  all.addEventListener('click', function () { ex = !ex; show(sel, false); });
  var h = location.hash.slice(1), start = order.filter(function (g) { return P[g].id === h || (h && P[g].querySelector('#' + CSS.escape(h))); })[0];
  show(start || sel, false);
  W.DM_EXPLORE_TAB = function (g) { if (P[g]) { ex = false; show(g, true); } };
})();
W.DM_EXPLORE = {kind: KIND, points: function () { return PTS; }, night: night, score: scoreBox, season: season, pick: pick};
if ('IntersectionObserver' in W) { var io = new IntersectionObserver(function (x) { if (x[0].isIntersecting) { io.disconnect(); load(); } }); io.observe(root); } else load();
})(window, document);
