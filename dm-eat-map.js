/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. dipmapper.com/terms */
/*! DipMapper 24.8 – "Eat & drink" layer on the swim map: fish restaurants, beach and waterfront bars, cafés.
   Places checked in advance by the nightly job (water/osm) appear at once; when zoomed in, a bounded live OpenStreetMap
   search adds the rest of the view. One tap shows hours, open now, cuisine, parking, website and directions.
   Data © OpenStreetMap contributors, ODbL. A mapped place is not a booking or a verified opening time. */
(function (W, D) {
  'use strict';
  var map, layer, btn, sheet, note, on = false, sig = '', loaded = {}, items = {}, IX = null, live = {}, liveT = 0, busy = 0;
  var KIND = { fish: ['fish', 'Fish & seafood'], bars: ['sunrise', 'Beach & waterfront bar'], water: ['bowl', 'By the water'], food: ['bowl', 'Restaurant'], camp: ['leaf', 'Campsite'] };
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function ic(n) { return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + n + '"/></svg>'; }
  function S() { try { return state; } catch (e) { return null; } }           /* the swim map's own state (js/app.js) */
  function P(la, lo, z) { try { return project(la, lo, z); } catch (e) { return null; } }
  function U(x, y, z) { try { return unproject(x, y, z); } catch (e) { return null; } }
  function view() {
    var s = S(); if (!s || !map) return null;
    var r = map.getBoundingClientRect(), c = s.mapCenter || s.center; if (!c || !r.width) return null;
    var z = s.zoom, p = P(c[0], c[1], z); if (!p) return null;
    var x0 = p[0] - r.width / 2, y0 = p[1] - r.height / 2, nw = U(x0, y0, z), se = U(x0 + r.width, y0 + r.height, z);
    return nw && se ? { z: z, x0: x0, y0: y0, w: r.width, h: r.height, n: nw[0], wst: nw[1], s: se[0], e: se[1] } : null;
  }
  function add(k, x) {
    var p = x.center || x, t = x.tags || x;
    var name = t.name || x.n; if (!name || p.lat == null && x.la == null) return;
    var id = x.id && x.type ? x.type + '/' + x.id : (x.id || name + p.lat);
    if (items[id] && items[id].k === 'fish') return;
    items[id] = { id: id, k: k, n: name, la: p.lat != null ? p.lat : x.la, lo: p.lon != null ? p.lon : x.lo,
      o: t.opening_hours || x.o || '', cu: (t.cuisine || x.cu || '').replace(/_/g, ' ').replace(/;/g, ', '), wb: t.website || t['contact:website'] || x.wb || '',
      pk: t['dm:parking'] || '', wt: t['dm:water'] || '', ou: t.outdoor_seating === 'yes' || x.ou, osm: x.type ? 'https://www.openstreetmap.org/' + x.type + '/' + x.id : (x.id ? 'https://www.openstreetmap.org/' + x.id : '') };
  }
  function baked(v) {
    if (!IX) IX = fetch('/water/osm/index.json').then(function (r) { return r.ok ? r.json() : { k: [] }; }).catch(function () { return { k: [] }; });
    return IX.then(function (ix) {
      var want = (ix.k || []).filter(function (k) { var a = k.split('_').map(Number); return a[0] > v.s - 0.1 && a[0] < v.n + 0.1 && a[1] > v.wst - 0.1 && a[1] < v.e + 0.1 && !loaded[k]; }).slice(0, 8);
      return Promise.all(want.map(function (k) {
        loaded[k] = 1;
        return fetch('/water/osm/' + k + '.json').then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
          if (!d) return; (d.fish || []).forEach(function (x) { add('fish', x); }); (d.bars || []).forEach(function (x) { add('bars', x); }); (d.food || []).forEach(function (x) { add(x.tags && /seafood|fish|oyster/i.test(x.tags.cuisine || '') ? 'fish' : 'food', x); });
        }).catch(function () {});
      }));
    });
  }
  function liveSearch(v) {
    if (!W.DMNear || v.z < 13) return Promise.resolve();
    var key = [v.s, v.wst, v.n, v.e].map(function (x) { return x.toFixed(2); }).join(',');
    if (live[key]) return live[key];
    return (live[key] = Promise.all(['fish', 'bars', 'water', 'camp'].map(function (k) {
      return DMNear.bbox(k, v.s, v.wst, v.n, v.e).then(function (a) { a.forEach(function (x) { add(k, x); }); }).catch(function () {});
    })));
  }
  function needNear(cb) {
    if (W.DMNear) return cb();
    var s = D.createElement('script'); s.src = '/dm-osm-near.js?v=' + (W.DM_OSM_V || '0'); s.defer = true; s.onload = cb; s.onerror = cb; D.head.appendChild(s);
  }
  function status(t, spin) { if (!note) return; note.hidden = !t; note.innerHTML = t ? (spin ? '<i class="eaSpin"></i>' : '') + t : ''; }
  function draw() {
    var v = view(); if (!v || !layer) return;
    var h = '', n = 0, cell = {}, G = v.z >= 15 ? 0 : 26;
    Object.keys(items).sort(function (a, b) { return (items[a].k === 'fish' ? 0 : 1) - (items[b].k === 'fish' ? 0 : 1); }).forEach(function (id) {
      var x = items[id]; if (x.la < v.s || x.la > v.n || x.lo < v.wst || x.lo > v.e) return;
      var p = P(x.la, x.lo, v.z), l = p[0] - v.x0, t = p[1] - v.y0; n++;
      if (G) { var c = Math.floor(l / G) + '_' + Math.floor(t / G); if (cell[c]) return; cell[c] = 1; }   /* one pin per small square until zoomed in: no pile-ups */
      h += '<button type="button" class="eaPin k-' + x.k + '" data-id="' + E(id) + '" style="left:' + l.toFixed(1) + 'px;top:' + t.toFixed(1) + 'px" aria-label="' + E(x.n) + '">' + ic((KIND[x.k] || KIND.food)[0]) + '</button>';
    });
    layer.innerHTML = h;
    return n;
  }
  function refresh() {
    var v = view(); if (!v) return;
    if (v.z < 11) { layer.innerHTML = ''; status('Zoom in to see restaurants and bars by the water'); return; }
    var my = ++busy; status('Finding restaurants, bars and campsites by the water …', 1);
    baked(v).then(function () { if (my === busy) draw(); return new Promise(function (ok) { needNear(ok); }); }).then(function () { return liveSearch(v); }).then(function () {
      if (my !== busy) return; var n = draw();
      status(n ? n + ' places to eat, drink or camp in view – tap one' : (v.z < 13 ? 'Zoom in further to search this area live' : 'No mapped restaurants, bars or campsites by the water in this view'));
      if (n) setTimeout(function () { if (my === busy) status(''); }, 3500);
    });
  }
  function openNow(o) { try { return W.DMNear && DMNear.open ? DMNear.open(o) : null; } catch (e) { return null; } }
  function show(id) {
    var x = items[id]; if (!x) return;
    var k = KIND[x.k] || KIND.food, op = x.o ? openNow(x.o) : null;
    var dir = 'https://www.openstreetmap.org/directions?to=' + x.la.toFixed(5) + '%2C' + x.lo.toFixed(5);
    sheet.innerHTML = '<button type="button" class="eaX" aria-label="Close">×</button><p class="eaK k-' + x.k + '">' + ic(k[0]) + k[1] + (x.cu ? ' · ' + E(x.cu) : '') + '</p><h3>' + E(x.n) + '</h3>' +
      '<ul class="eaF">' + (x.o ? '<li>' + ic('calendar') + (op === true ? '<b class="eaOpen">Open now</b> · ' : op === false ? '<b class="eaShut">Closed now</b> · ' : '') + E(x.o) + '</li>' : '<li>' + ic('calendar') + 'Opening hours not mapped – check before you go</li>') +
      (x.wt ? '<li>' + ic('wave') + 'By the ' + E(x.wt) + '</li>' : '') + (x.ou ? '<li>' + ic('sunrise') + 'Outdoor seating</li>' : '') + (x.pk ? '<li><span class="eaP">P</span>Parking ' + E(x.pk) + '</li>' : '') + '</ul>' +
      '<p class="eaA"><a href="' + dir + '" target="_blank" rel="noopener">' + ic('pin') + ' Directions</a>' + (/^https?:\/\//.test(x.wb) ? '<a href="' + E(x.wb) + '" target="_blank" rel="noopener nofollow">' + ic('globe') + ' Website</a>' : '') + (x.osm ? '<a href="' + x.osm + '" target="_blank" rel="noopener">' + ic('map') + ' Map entry</a>' : '') + '</p>' +
      '<p class="eaC">© OpenStreetMap contributors · hours as mapped</p>';
    sheet.hidden = false; sheet.querySelector('.eaX').onclick = function () { sheet.hidden = true; };
  }
  function toggle(v) {
    on = v == null ? !on : v; btn.setAttribute('aria-pressed', on ? 'true' : 'false'); btn.classList.toggle('on', on);
    layer.hidden = !on; if (!on) { sheet.hidden = true; status(''); busy++; return; }
    sig = ''; refresh();
  }
  function mount() {
    map = D.getElementById('map'); if (!map || !S()) return false;
    if (!btn || !D.body.contains(btn)) {
      var bar = D.createElement('div'); bar.className = 'eaBar';
      bar.innerHTML = '<button type="button" class="eaBtn' + (on ? ' on' : '') + '" aria-pressed="' + on + '">' + ic('bowl') + '<span><b>Eat, drink &amp; camp</b><small>by the water</small></span></button><p class="eaNote" aria-live="polite" hidden></p>';
      map.appendChild(bar);
      btn = bar.querySelector('.eaBtn'); note = bar.querySelector('.eaNote'); btn.onclick = function (e) { e.preventDefault(); e.stopPropagation(); toggle(); };
    }
    return true;
  }
  function ensureLayer() {
    if (!map) return;
    mount();
    if (!layer || !map.contains(layer)) { layer = D.createElement('div'); layer.className = 'eaLayer'; layer.hidden = !on; var ov = map.querySelector('.dmOverlay'); if (ov) map.insertBefore(layer, ov); else map.appendChild(layer);
      layer.addEventListener('click', function (e) { var b = e.target.closest('.eaPin'); if (b) { e.preventDefault(); e.stopPropagation(); show(b.getAttribute('data-id')); } }, true); }
    if (!sheet || !map.contains(sheet)) { sheet = D.createElement('div'); sheet.className = 'eaSheet'; sheet.hidden = true; map.appendChild(sheet); }
  }

  /* 24.8.1: official beach programmes outside Europe (US EPA BEACH Act, NSW Beachwatch) – always shown when zoomed in */
  var OGI = null, ogT = {}, ogL = null, ogSig = '';
  var OGS = { epa: ['US EPA BEACH Act', 'Monitored for water quality by the state under the US BEACH Act. Check the local advisory before you swim.'], nsw: ['NSW Beachwatch', 'Monitored by NSW Beachwatch. Rating of the latest sample: 1 = good … 4 = poor.'] };
  function og() {
    var v = view(); if (!v || !map) return;
    if (!ogL || !map.contains(ogL)) { ogL = D.createElement('div'); ogL.className = 'eaLayer ogLayer'; var ov = map.querySelector('.dmOverlay'); if (ov) map.insertBefore(ogL, ov); else map.appendChild(ogL);
      ogL.addEventListener('click', function (e) { var b = e.target.closest('.ogPin'); if (!b) return; e.preventDefault(); e.stopPropagation(); var r = JSON.parse(b.getAttribute('data-r')), S2 = OGS[r[4]] || ['Official programme', ''];
        sheet.innerHTML = '<button type="button" class="eaX" aria-label="Close">×</button><p class="eaK">' + ic('shield') + 'Official beach · ' + E(S2[0]) + (r[5] ? ' · ' + E(r[4] === 'nsw' ? 'latest rating ' + r[5] : r[5]) : '') + '</p><h3>' + E(r[2]) + '</h3><p class="eaC" style="font-size:14px;color:#24393e">' + E(S2[1]) + '</p><p class="eaA"><a href="https://www.openstreetmap.org/directions?to=' + r[0] + '%2C' + r[1] + '" target="_blank" rel="noopener">' + ic('pin') + ' Directions</a><a href="' + E(r[6]) + '" target="_blank" rel="noopener">' + ic('globe') + ' Source</a></p>';
        sheet.hidden = false; sheet.querySelector('.eaX').onclick = function () { sheet.hidden = true; }; }, true); }
    if (v.z < 8) { ogL.innerHTML = ''; return; }
    if (!OGI) OGI = fetch('/water/og/index.json').then(function (r) { return r.ok ? r.json() : { tiles: [] }; }).catch(function () { return { tiles: [] }; });
    OGI.then(function (ix) {
      var ks = (ix.tiles || []).filter(function (k) { var a = k.split('_').map(Number); return a[0] <= v.n && a[0] + 2 >= v.s && a[1] <= v.e && a[1] + 2 >= v.wst; }).slice(0, 6);
      return Promise.all(ks.map(function (k) { return ogT[k] || (ogT[k] = fetch('/water/og/' + k + '.json').then(function (r) { return r.ok ? r.json() : { p: [] }; }).catch(function () { return { p: [] }; })); }));
    }).then(function (ts) {
      var v2 = view(); if (!v2) return; var h = '';
      ts.forEach(function (t) { (t.p || []).forEach(function (r) { if (r[0] < v2.s || r[0] > v2.n || r[1] < v2.wst || r[1] > v2.e) return; var p = P(r[0], r[1], v2.z);
        h += '<button type="button" class="ogPin" style="left:' + (p[0] - v2.x0).toFixed(1) + 'px;top:' + (p[1] - v2.y0).toFixed(1) + 'px" data-r="' + E(JSON.stringify(r)) + '" aria-label="' + E(r[2]) + ' – official beach">' + ic('shield') + '</button>'; }); });
      ogL.innerHTML = h;
    });
  }
  function loop() {
    ensureLayer();
    var s0 = S(), c0 = s0 && (s0.mapCenter || s0.center); var g0 = c0 ? c0[0].toFixed(3) + c0[1].toFixed(3) + s0.zoom : ''; if (g0 && g0 !== ogSig) { ogSig = g0; og(); }
    if (on) { var s = S(), c = s && (s.mapCenter || s.center), r = map.getBoundingClientRect(); var g = c ? c[0].toFixed(4) + c[1].toFixed(4) + s.zoom + '|' + Math.round(r.width) + 'x' + Math.round(r.height) : '';
      if (g !== sig) { sig = g; draw(); clearTimeout(liveT); liveT = setTimeout(refresh, 450); } }
    W.requestAnimationFrame(loop);
  }
  function start() {
    if (!mount()) return setTimeout(start, 300);
    ensureLayer(); loop();
    if (/[?&]eat=1\b/.test(location.search)) setTimeout(function () { toggle(true); }, 600);
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start); else start();
})(window, document);
