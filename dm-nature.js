/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/*! DipMapper 24.6.2 – Nature explorer (map first, places checked in advance answer at once): islands, waterfalls, lakes, wetlands, hot springs, reserves, beaches, lighthouses (Wikidata, CC0) and ferry ports and lines (OpenStreetMap, ODbL) around any place. */
(function (W, D) {
  'use strict';
  var K = W.DMKG, root = D.getElementById('nxApp'); if (!K || !root) return;
  var CATS = [['islands', 'Islands', 'palm', ['Q23442'], '#087a74'], ['waterfalls', 'Waterfalls', 'drop', ['Q34038'], '#1d4ed8'], ['lakes', 'Lakes', 'wave', ['Q23397', 'Q131681'], '#0284c7'], ['wetlands', 'Wetlands and lagoons', 'bird', ['Q170321', 'Q187223'], '#65a30d'], ['springs', 'Hot springs', 'spa', ['Q177380'], '#e03131'], ['reserves', 'Nature reserves and parks', 'leaf', ['Q179049', 'Q46169'], '#15803d'], ['beaches', 'Beaches', 'beach', ['Q40080'], '#f08c00'], ['lighthouses', 'Lighthouses', 'flag', ['Q39715'], '#7c3aed'], ['ferries', 'Ferry ports and lines', 'ship', null, '#334155']];
  var st = { la: 47.3769, lo: 8.5417, name: 'Zurich', cat: 'islands', r: 50 };
  try { var lo = JSON.parse(localStorage.getItem('dm_last_origin') || 'null'); if (lo && isFinite(lo.lat)) { st.la = lo.lat; st.lo = lo.lon; st.name = lo.label || 'your last search'; } } catch (e) {}
  var q = new URLSearchParams(location.search); if (isFinite(parseFloat(q.get('lat'))) && isFinite(parseFloat(q.get('lon')))) { st.la = +q.get('lat'); st.lo = +q.get('lon'); st.name = q.get('name') || 'this place'; }
  if (q.get('cat') && CATS.some(function (c) { return c[0] === q.get('cat'); })) st.cat = q.get('cat');
  root.innerHTML = '<div class="nxTop"><div id="nxMap" class="nxMap" role="img" aria-label="Map of the results"><p class="nxMapL">Loading the map …</p></div><div class="nxCtl"><div class="nxBar"><form class="nxF"><span class="dmClrW"><input id="nxQ" type="search" placeholder="Town, island or region" aria-label="Place to explore around"></span><button type="submit">Search</button><button type="button" class="nxLoc">' + K.ic('locate') + ' My location</button></form><div class="nxR" role="group" aria-label="Radius">' + [25, 50, 100].map(function (r) { return '<button type="button" data-r="' + r + '">' + r + ' km</button>'; }).join('') + '</div></div><div class="nxC" role="group" aria-label="What to find">' + CATS.map(function (c) { return '<button type="button" data-c="' + c[0] + '">' + K.ic(c[2]) + c[1] + '</button>'; }).join('') + '</div></div></div><p class="nxS" aria-live="polite"></p><ul class="nxL nxL2"></ul><div class="nxLines"></div><p class="kgNote">Places and facts: Wikidata (CC0), edited by volunteers. Photos: Wikimedia Commons – author and licence on each file page. Ferry ports and lines: © OpenStreetMap contributors (ODbL). A place on this list says nothing about access, swimming permission or safety.</p>';
  var map = null, mks = [];
  var mapQ = null;
  function ensureMap(cb) {
    if (map) return cb();
    if (mapQ) return mapQ.push(cb);
    mapQ = [cb]; cb = function () { var q = mapQ || []; mapQ = null; q.forEach(function (f) { f(); }); };
    var go = function () { try { map = new maplibregl.Map({ container: 'nxMap', style: 'https://tiles.openfreemap.org/styles/liberty', center: [st.lo, st.la], zoom: 8, cooperativeGestures: true, attributionControl: { compact: true } }); map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right'); } catch (e) { D.getElementById('nxMap').hidden = true; } cb(); };
    if (W.maplibregl) return go();
    var l = D.createElement('link'); l.rel = 'stylesheet'; l.href = '/vendor/maplibre-gl@4.7.1/maplibre-gl.css'; D.head.appendChild(l);
    var s = D.createElement('script'); s.src = '/vendor/maplibre-gl@4.7.1/maplibre-gl.js'; s.onload = go; s.onerror = function () { D.getElementById('nxMap').hidden = true; cb(); }; D.head.appendChild(s);
  }
  function sync() {
    [].forEach.call(root.querySelectorAll('.nxR button'), function (b) { b.classList.toggle('on', +b.dataset.r === st.r); });
    [].forEach.call(root.querySelectorAll('.nxC button'), function (b) { b.classList.toggle('on', b.dataset.c === st.cat); });
  }
  function load() {
    sync();
    var cat = CATS.filter(function (c) { return c[0] === st.cat; })[0], s = root.querySelector('.nxS'), ul = root.querySelector('.nxL');
    s.textContent = 'Looking for ' + cat[1].toLowerCase() + ' within ' + st.r + ' km of ' + st.name + ' …';
    if (!c && !NX[pkey()]) ul.innerHTML = '<li class="nxSk"></li><li class="nxSk"></li><li class="nxSk"></li>';
    var key = 'dm_nx_' + st.la.toFixed(2) + ',' + st.lo.toFixed(2) + ',' + st.cat + ',' + st.r, c = K.lsGet(key, 7 * 864e5);
    var lines = root.querySelector('.nxLines'); if (lines) lines.innerHTML = '';
    if (map) try { map.jumpTo({ center: [st.lo, st.la], zoom: st.r > 50 ? 7 : 8 }); } catch (e) {}
    var my = ++RUN, t0 = Date.now(), shown = false;
    var tick = setInterval(function () { if (my !== RUN || shown) return clearInterval(tick); var sec = Math.round((Date.now() - t0) / 1000); if (sec >= 2) s.textContent = 'Looking for ' + cat[1].toLowerCase() + ' within ' + st.r + ' km of ' + st.name + ' … ' + sec + ' s' + (sec >= 6 ? ' – Wikidata is busy, the answer is on its way' : ''); }, 1000);
    function pick(all) { return all.filter(function (r) { return cat[3].indexOf(r.c) >= 0 && r.d <= st.r; }).slice(0, 80); }
    if (cat[0] !== 'ferries') {
      /* 24.9.2: our own curated places answer at once – the map is never empty while the big databases are asked */
      curated(cat[0]).then(function (cur) {
        if (my !== RUN) return; var base = cur.slice();
        if (base.length && !shown) { shown = true; clearInterval(tick); draw(base, true); }
        fromIndex().then(function (ix) {
          if (my !== RUN || !ix) return; var rs0 = merge(base, pick(ix));
          if (rs0.length) { shown = true; draw(rs0, true); }
          allNature().then(function (all) { if (my !== RUN) return; shown = true; clearInterval(tick); draw(merge(rs0, pick(all)).slice(0, 80)); }, function () { if (my !== RUN) return; clearInterval(tick); if (rs0.length) draw(rs0); else fail(); });
        });
      });
      return;
    }
    function fail() { s.innerHTML = 'Wikidata did not answer right now. <button type="button" class="nxRe">Try again</button>'; ul.innerHTML = ''; var b = s.querySelector('.nxRe'); if (b) b.onclick = load; }
    (c ? Promise.resolve(c) : ferryRows().then(function (r) { K.lsSet(key, r); return r; })).then(function (rs) { shown = true; clearInterval(tick); draw(rs); }).catch(function () { clearInterval(tick); s.textContent = 'OpenStreetMap did not answer right now – try again in a minute.'; ul.innerHTML = ''; });
    return;
    function draw(rs, more) {
      if (cat[0] === 'ferries') { var ln = rs.filter(function (r) { return r.line; }); rs = rs.filter(function (r) { return !r.line; }); if (lines) lines.innerHTML = ln.length ? '<h3>' + K.ic('ship') + ' Ferry lines in the area</h3><ul>' + ln.slice(0, 30).map(function (r) { return '<li><b>' + K.esc(r.n) + '</b>' + (r.op ? '<small>' + K.esc(r.op) + '</small>' : '') + '</li>'; }).join('') + '</ul><p class="kgNote">Line names from OpenStreetMap – check the operator for timetables and fares.</p>' : ''; }
      var far = rs.length && rs.every(function (r) { return r.cur; }) && rs[0].d > st.r;
      s.textContent = far ? 'The nearest ' + cat[1].toLowerCase() + ' in the DipMapper guide, from ' + Math.round(rs[0].d) + ' km.' + (more ? ' Searching the full nature database around ' + st.name + ' …' : '') : rs.length ? rs.length + ' ' + cat[1].toLowerCase() + ' within ' + st.r + ' km of ' + st.name + ', nearest first.' + (more ? ' Checking Wikidata for more …' : '') : 'No ' + cat[1].toLowerCase() + ' recorded within ' + st.r + ' km of ' + st.name + ' – try a larger radius or another place.';
      ul.innerHTML = rs.map(function (r) {
        return '<li>' + (r.img ? '<a class="nxI" href="' + K.esc(K.page(r.img)) + '" target="_blank" rel="noopener" title="Photo, author and licence"><img src="' + K.esc(K.thumb(r.img, 240)) + '" alt="" loading="lazy"></a>' : '<span class="nxI nxI0" data-q="' + K.esc(r.n) + '" data-ll="' + (r.la != null ? r.la.toFixed(4) + '|' + r.lo.toFixed(4) : '') + '">' + K.ic(cat[2]) + '</span>') + '<div><b>' + K.esc(r.n) + (r.cur ? ' <span class="nxCur">DipMapper pick</span>' : '') + '</b><small>' + (r.d < 10 ? r.d.toFixed(1) : Math.round(r.d)) + ' km away' + (r.kind ? ' · ' + K.esc(r.kind) : '') + (r.area ? ' · ' + K.fmtN(r.area, 'km²') : '') + (r.pop ? ' · ' + Math.round(r.pop).toLocaleString('en') + ' people' : '') + '</small><span class="nxA">' + (r.la != null ? '<a href="/spots?lat=' + r.la.toFixed(5) + '&amp;lon=' + r.lo.toFixed(5) + '&amp;name=' + encodeURIComponent(r.n) + '">' + K.ic('swim') + ' Swim spots here</a><a href="https://www.google.com/maps/dir/?api=1&amp;destination=' + r.la.toFixed(5) + ',' + r.lo.toFixed(5) + '" target="_blank" rel="noopener">' + K.ic('compass') + ' Directions</a>' : '') + (r.cur ? '<a href="' + K.esc(r.u) + '">' + K.ic('book') + ' DipMapper guide</a>' : r.osm ? '<a href="https://www.openstreetmap.org/' + r.osm + '" target="_blank" rel="noopener">' + K.ic('map') + ' OpenStreetMap</a>' : '<a href="https://www.wikidata.org/wiki/' + r.id + '" target="_blank" rel="noopener">' + K.ic('book') + ' Facts</a>') + (cat[0] === 'islands' && r.la != null ? '<button type="button" class="nxFer" data-la="' + r.la + '" data-lo="' + r.lo + '" data-n="' + K.esc(r.n) + '">' + K.ic('ship') + ' Ferries</button>' : '') + '</span></div></li>';
      }).join('');
      pics(ul);
      ensureMap(function () {
        if (!map) return; mks.forEach(function (m) { m.remove(); }); mks = [];
        var b = new maplibregl.LngLatBounds(); b.extend([st.lo, st.la]);
        var me = D.createElement('div'); me.className = 'dmMiniPin'; mks.push(new maplibregl.Marker({ element: me, anchor: 'bottom' }).setLngLat([st.lo, st.la]).addTo(map));
        rs.forEach(function (r, ix) { if (r.la == null) return; var e = D.createElement('button'); e.type = 'button'; e.className = 'nxPin'; e.style.setProperty('--c', cat[4]); e.innerHTML = '<span>' + K.ic(cat[2]) + '</span>' + (ix < 8 ? '<small>' + K.esc(r.n.length > 22 ? r.n.slice(0, 21) + '…' : r.n) + '</small>' : ''); e.title = r.n; e.setAttribute('aria-label', r.n); e.onclick = function () { new maplibregl.Popup({ offset: 10 }).setLngLat([r.lo, r.la]).setHTML('<b>' + K.esc(r.n) + '</b><br><small>' + r.d.toFixed(1) + ' km</small>').addTo(map); }; mks.push(new maplibregl.Marker({ element: e }).setLngLat([r.lo, r.la]).addTo(map)); b.extend([r.lo, r.la]); });
        try { map.fitBounds(b, { padding: 40, maxZoom: 11, duration: 0 }); } catch (e) {}
      });
    }
  }
  /* 24.9.2: a photo for every place – places without one in Wikidata get a free Commons photo (checked in advance where possible) */
  function photoLib(f) {
    if (W.dmTourPhoto) return f();
    var q = W.__dmNxQ || (W.__dmNxQ = []); q.push(f);
    if (q.length > 1) return;
    var prev = W.__dmTourCb; W.__dmTourCb = function () { var l = W.__dmNxQ || []; W.__dmNxQ = []; l.forEach(function (g) { try { g(); } catch (e) {} }); if (prev) try { prev(); } catch (e) {} };
    if (!D.getElementById('dmTourJs')) { var sc = D.createElement('script'); sc.id = 'dmTourJs'; sc.src = '/dm-tour.js?v=' + (W.DM_TOUR_V || '0'); D.head.appendChild(sc); }
  }
  var PH = {};
  function pics(ul) {
    var els = [].slice.call(ul.querySelectorAll('.nxI0[data-q]'), 0, 24); if (!els.length) return;
    photoLib(function () {
      els.forEach(function (el, i) {
        var k = el.getAttribute('data-q') + el.getAttribute('data-ll');
        var p = PH[k] || (PH[k] = W.dmTourPhoto(el.getAttribute('data-q'), 800, el.getAttribute('data-ll') || null).catch(function () { return null; }));
        p.then(function (v) {
          if (!v || !el.isConnected) return;
          var src = String(v.src).replace(/\/(\d+)px-/, '/330px-');
          var im = new Image(); im.alt = ''; im.loading = 'lazy'; im.onload = function () { el.innerHTML = ''; el.appendChild(im); el.classList.remove('nxI0'); el.title = 'Photo: ' + (v.by || 'Wikimedia Commons') + ' · ' + (v.lic || ''); };
          im.src = src;
        });
      });
    });
  }
  /* curated places (near/ tiles, the same data as the site's guides) by kind of nature */
  var CK = { islands: ['Island', 'Island boat trip'], waterfalls: ['Waterfall swim', 'Waterfall'], lakes: ['Lake and river swimming', 'Kayaking', 'Sauna & swim'], wetlands: ['Seabirds', 'Wildlife', 'Shore wildlife', 'Lagoon'], springs: ['Thermal bath', 'Sauna & swim', 'Hot spring'], reserves: ['Wildlife', 'Marine wildlife', 'Seabirds', 'Shore wildlife'], beaches: ['Beach', 'Ocean or tidal pool'], lighthouses: [] };
  var NT = {};
  function curated(k) {
    var kinds = CK[k] || []; if (!kinds.length) return Promise.resolve([]);
    var keys = []; for (var a = -1; a <= 1; a++) for (var b = -1; b <= 1; b++) { var A = Math.floor((st.la + a * 5) / 10) * 10, B = Math.floor((((st.lo + b * 5) + 540) % 360 - 180) / 10) * 10, kk = A + '_' + B; if (keys.indexOf(kk) < 0) keys.push(kk); }
    return Promise.all(keys.map(function (kk) { return NT[kk] || (NT[kk] = fetch('/near/' + kk + '.json').then(function (r) { return r.ok ? r.json() : { p: [] }; }).catch(function () { return { p: [] }; })); })).then(function (ls) {
      var all = [], seen = {}; ls.forEach(function (l) { (Array.isArray(l) ? l : (l && l.p) || []).forEach(function (x) { if (kinds.indexOf(x[4]) < 0 || seen[x[3]]) return; seen[x[3]] = 1; all.push({ id: 'cur:' + x[3], cur: 1, u: x[3], n: String(x[0]).replace(/&amp;/g, '&'), la: x[1], lo: x[2], kind: x[4], d: hav(st.la, st.lo, x[1], x[2]) }); }); });
      all.sort(function (p, q) { return p.d - q.d; });
      var inR = all.filter(function (x) { return x.d <= st.r; });
      return inR.length ? inR.slice(0, 40) : all.filter(function (x) { return x.d <= 600; }).slice(0, 8);
    });
  }
  function merge(a, b) { var m = {}, out = []; a.forEach(function (r) { m[(r.n || '').toLowerCase()] = 1; out.push(r); }); b.forEach(function (r) { if (!m[(r.n || '').toLowerCase()]) out.push(r); }); return out.sort(function (x, y) { return (x.d > st.r) - (y.d > st.r) || x.d - y.d; }); }
  /* 24.6.2: places checked in advance by the nightly job (water/nx) answer at once; the live Wikidata question only adds to them */
  var RUN = 0, IXP = null, TLS = {};
  function fromIndex() {
    if (!IXP) IXP = fetch('/water/nx/index.json').then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
    return IXP.then(function (ix) {
      if (!ix || !ix.tiles || !ix.tiles.length) return [];
      var R = tier(), dla = R / 111, dlo = R / (111 * Math.max(0.1, Math.cos(st.la * Math.PI / 180))), ts = [];
      for (var a = Math.floor((st.la - dla) / 5) * 5; a <= st.la + dla; a += 5) for (var o = Math.floor((st.lo - dlo) / 5) * 5; o <= st.lo + dlo; o += 5) { var k = a + '_' + o; if (ix.tiles.indexOf(k) >= 0) ts.push(k); }
      return Promise.all(ts.map(function (t) { return TLS[t] || (TLS[t] = fetch('/water/nx/' + (ix.sub ? t.split('_')[0] + '/' : '') + t + '.json').then(function (r) { return r.ok ? r.json() : []; }).catch(function () { return []; })); })).then(function (ls) {
        var out = []; ls.forEach(function (l) { l.forEach(function (r) { var d = hav(st.la, st.lo, r[2], r[3]); if (d <= R) out.push({ id: r[0], c: r[1], la: r[2], lo: r[3], n: r[4], img: r[5] || '', area: r[6] === '' ? null : r[6], d: d }); }); });
        return out.sort(function (x, y) { return x.d - y.d; });
      });
    });
  }

  // 23.95: one Wikidata question per place for all eight kinds of nature – switching kind or radius is then instant
  var NX = {}, ALLC = []; CATS.forEach(function (c) { if (c[3]) ALLC = ALLC.concat(c[3]); });
  function tier() { return st.r > 50 ? 100 : 50; }
  function pkey() { return st.la.toFixed(2) + ',' + st.lo.toFixed(2) + ',' + tier(); }
  function allNature() {
    var k = pkey(); if (NX[k]) return NX[k];
    var big = K.lsGet('dm_nx2_' + k, 7 * 864e5) || (tier() === 50 ? K.lsGet('dm_nx2_' + st.la.toFixed(2) + ',' + st.lo.toFixed(2) + ',100', 7 * 864e5) : null);
    if (big) return (NX[k] = Promise.resolve(big));
    var q = 'SELECT ?item ?itemLabel ?cls ?dist ?img ?loc ?area WHERE { { SELECT ?item ?cls ?dist ?loc WHERE { SERVICE wikibase:around { ?item wdt:P625 ?loc . bd:serviceParam wikibase:center "Point(' + st.lo + ' ' + st.la + ')"^^geo:wktLiteral . bd:serviceParam wikibase:radius "' + tier() + '" . bd:serviceParam wikibase:distance ?dist . } VALUES ?cls { ' + ALLC.map(function (x) { return 'wd:' + x; }).join(' ') + ' } ?item wdt:P31 ?cls . } ORDER BY ?dist LIMIT 700 } OPTIONAL { ?item wdt:P18 ?img } OPTIONAL { ?item wdt:P2046 ?area } SERVICE wikibase:label { bd:serviceParam wikibase:language "en,mul,de,fr,it,es,pt,nl" . } }';
    NX[k] = K.sparql(q).catch(function () { return new Promise(function (ok) { setTimeout(ok, 1500); }).then(function () { return K.sparql(q); }); }).then(function (j) { var r = K.rows(j); K.lsSet('dm_nx2_' + k, r); return r; }, function (e) { delete NX[k]; throw e; });
    return NX[k];
  }
  function hav(a, b, c, d) { var R = Math.PI / 180, x = Math.sin((c - a) * R / 2), y = Math.sin((d - b) * R / 2); return 12742 * Math.asin(Math.sqrt(x * x + Math.cos(a * R) * Math.cos(c * R) * y * y)); }
  function ferryRows() {
    var m = Math.round(st.r * 1000), q = '[out:json][timeout:25];(nwr["amenity"="ferry_terminal"](around:' + m + ',' + st.la + ',' + st.lo + '););out center 80;rel["route"="ferry"](around:' + Math.min(m, 50000) + ',' + st.la + ',' + st.lo + ');out tags 60;';
    return fetch('https://overpass-api.de/api/interpreter', { method: 'POST', body: 'data=' + encodeURIComponent(q), headers: { 'Content-Type': 'application/x-www-form-urlencoded' } }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) {
      var out = [], seen = {};
      (j.elements || []).forEach(function (e) {
        var t = e.tags || {};
        if (t.route === 'ferry') { var n = t.name || (t.from && t.to ? t.from + ' – ' + t.to : ''); if (n && !seen['l' + n]) { seen['l' + n] = 1; out.push({ line: 1, n: n, op: t.operator || '' }); } return; }
        var la = e.lat != null ? e.lat : e.center && e.center.lat, lo = e.lon != null ? e.lon : e.center && e.center.lon; if (la == null) return;
        var n2 = t.name || t['name:en'] || 'Ferry terminal', k = n2 + la.toFixed(3);
        if (seen[k]) return; seen[k] = 1;
        out.push({ n: n2, la: la, lo: lo, d: hav(st.la, st.lo, la, lo), osm: e.type + '/' + e.id, id: '' });
      });
      return out.sort(function (a, b) { return (a.line ? 1e9 : a.d) - (b.line ? 1e9 : b.d); });
    });
  }
  root.querySelector('.nxL').addEventListener('click', function (e) { var b = e.target.closest('.nxFer'); if (!b) return; st.la = +b.dataset.la; st.lo = +b.dataset.lo; st.name = b.dataset.n; st.cat = 'ferries'; st.r = 25; load(); root.scrollIntoView({ behavior: 'smooth', block: 'start' }); });
  root.querySelector('.nxR').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; st.r = +b.dataset.r; load(); });
  root.querySelector('.nxC').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; st.cat = b.dataset.c; load(); });
  root.querySelector('.nxLoc').addEventListener('click', function () {
    if (!navigator.geolocation) return;
    navigator.geolocation.getCurrentPosition(function (p) { st.la = p.coords.latitude; st.lo = p.coords.longitude; st.name = 'your location'; load(); }, function () { root.querySelector('.nxS').textContent = 'Your browser did not share the location – search a place instead.'; }, { timeout: 10000, maximumAge: 600000 });
  });
  root.querySelector('.nxF').addEventListener('submit', function (e) {
    e.preventDefault(); var v = D.getElementById('nxQ').value.trim(); if (!v) return;
    root.querySelector('.nxS').textContent = 'Finding ' + v + ' …';
    K.getJSON('https://www.wikidata.org/w/api.php?action=wbsearchentities&format=json&origin=*&language=en&type=item&limit=8&search=' + encodeURIComponent(v)).then(function (j) {
      var ids = (j.search || []).map(function (x) { return x.id; }); if (!ids.length) throw 0;
      return K.getJSON('https://www.wikidata.org/w/api.php?action=wbgetentities&format=json&origin=*&props=claims|labels&languages=en&ids=' + ids.join('|')).then(function (g) {
        for (var i = 0; i < ids.length; i++) { var e = g.entities[ids[i]], c = e && e.claims && e.claims.P625 && e.claims.P625[0].mainsnak.datavalue; if (c) { st.la = c.value.latitude; st.lo = c.value.longitude; st.name = (e.labels.en && e.labels.en.value) || v; return load(); } }
        throw 0;
      });
    }).catch(function () { root.querySelector('.nxS').textContent = 'No place with map coordinates found for "' + v + '".'; });
  });
  ensureMap(function () { var l = root.querySelector('.nxMapL'); if (l) l.remove(); });
  /* 24.9.2: open on the kind of nature this place is richest in (Zurich: lakes, not islands) – a strong first answer */
  if (q.get('cat')) load();
  else Promise.all(Object.keys(CK).map(function (k) { return curated(k).then(function (r) { return [k, r.filter(function (x) { return x.d <= st.r; }).length]; }); })).then(function (a) {
    a.sort(function (x, y) { return y[1] - x[1]; }); if (a[0] && a[0][1] > 1) st.cat = a[0][0]; load();
  }, load);
})(window, document);
