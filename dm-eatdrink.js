/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/* 24.9.9 – Bars and restaurants by the water: phone, website and opening hours looked up live in OpenStreetMap for each curated place,
   "near me" order, region filter, and a live list of waterfront bars and restaurants anywhere (coast, lakes and rivers). */
(function (W, D) {
  'use strict';
  var MIR = ['https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://overpass.kumi.systems/api/interpreter'];
  var $ = function (s, r) { return (r || D).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || D).querySelectorAll(s)); };
  var E = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var IC = function (n) { return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + n + '"/></svg>'; };
  function km(a, b, c, d) { var p = Math.PI / 180, x = Math.sin((c - a) * p / 2), y = Math.sin((d - b) * p / 2); return 12742 * Math.asin(Math.sqrt(x * x + Math.cos(a * p) * Math.cos(c * p) * y * y)); }
  function one(u, q, ms) {
    var c = W.AbortController ? new AbortController() : null, t = setTimeout(function () { if (c) c.abort(); }, ms);
    return fetch(u, { method: 'POST', body: 'data=' + encodeURIComponent(q), headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, signal: c ? c.signal : undefined })
      .then(function (r) { if (!r.ok) throw Error('HTTP ' + r.status); return r.json(); })
      .then(function (j) { if (!j || !Array.isArray(j.elements)) throw Error('bad'); return j; })
      .finally(function () { clearTimeout(t); });
  }
  /* hedged request: start the first mirror, add the next ones if it is slow – take whichever answers first */
  function osm(q) {
    return new Promise(function (res, rej) {
      var done = false, started = 0, failed = 0;
      function go(i) {
        if (done || i >= MIR.length || i < started) return; started = i + 1;
        one(MIR[i], q, 25000).then(function (j) { if (!done) { done = true; res(j); } }, function (e) { failed++; if (failed >= MIR.length && !done) rej(e); else go(started); });
      }
      go(0); setTimeout(function () { go(1); }, 3500); setTimeout(function () { go(2); }, 8000);
    });
  }
  function cacheGet(k) { try { var v = JSON.parse(localStorage.getItem(k) || 'null'); if (v && Date.now() - v.t < 7 * 864e5) return v.d; } catch (e) {} return null; }
  function cacheSet(k, d) { try { localStorage.setItem(k, JSON.stringify({ t: Date.now(), d: d })); } catch (e) {} }
  function contactHtml(t) {
    var a = [];
    var ph = t.phone || t['contact:phone'], wb = t.website || t['contact:website'] || t.url, rs = t.reservation, oh = t.opening_hours, em = t.email || t['contact:email'];
    if (ph) a.push('<a class="edL" href="tel:' + E(String(ph).split(';')[0].replace(/[^\d+]/g, '')) + '">' + IC('phone') + ' ' + E(String(ph).split(';')[0]) + '</a>');
    if (wb && /^https?:\/\//.test(wb)) a.push('<a class="edL" href="' + E(wb) + '" target="_blank" rel="noopener">' + IC('globe') + ' ' + E(wb.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '').slice(0, 40)) + '</a>');
    if (em) a.push('<a class="edL" href="mailto:' + E(String(em).split(';')[0]) + '">' + IC('mail') + ' Email</a>');
    var s = '';
    if (rs) s += '<span>Reservations: ' + E({ required: 'required', recommended: 'recommended', yes: 'taken', no: 'not taken' }[rs] || rs) + '</span>';
    if (oh) s += '<span>Hours: ' + E(String(oh).slice(0, 120)) + '</span>';
    return a.length || s ? '<p class="edLs">' + a.join('') + '</p>' + (s ? '<p class="edNt">' + s + '</p>' : '') + '<p class="edSrc">From OpenStreetMap – confirm times and bookings directly.</p>' : '';
  }
  function lookup(card, btn) {
    var out = $('.edCtR', card), name = card.getAttribute('data-osm') || $('h3', card).textContent, la = +card.getAttribute('data-la'), lo = +card.getAttribute('data-lo'), key = 'dm_ed_' + card.id;
    var hit = cacheGet(key); if (hit !== null) { show(hit); return; }
    btn.disabled = true; btn.classList.add('busy'); out.innerHTML = '<p class="edWait"><i></i> Looking up phone, website and hours …</p>';
    var rx = name.replace(/[.*+?^${}()|[\]\\"]/g, '.').replace(/[’']/g, '.').slice(0, 40);
    osm('[out:json][timeout:20];nwr["name"~"' + rx + '",i](around:4000,' + la + ',' + lo + ');out tags center 8;').then(function (j) {
      var best = null, bd = 1e9;
      j.elements.forEach(function (e) { var p = e.center || e, d = km(la, lo, p.lat, p.lon); if (e.tags && d < bd) { bd = d; best = e; } });
      var d = best ? { t: best.tags, la: (best.center || best).lat, lo: (best.center || best).lon } : {};
      cacheSet(key, d); show(d);
    }).catch(function () { out.innerHTML = '<p class="edNt">The map service is busy – try again in a minute, or use “On Google Maps”.</p>'; btn.disabled = false; btn.classList.remove('busy'); });
    function show(d) {
      btn.classList.remove('busy'); btn.hidden = true;
      var h = d && d.t ? contactHtml(d.t) : '';
      out.innerHTML = h || '<p class="edNt">No phone or website listed in OpenStreetMap yet – “On Google Maps” shows current contact details and reservations.</p>';
    }
  }
  function nearMe(btn) {
    btn.classList.add('busy'); btn.disabled = true;
    if (!navigator.geolocation) { btn.textContent = 'Location not available'; return; }
    navigator.geolocation.getCurrentPosition(function (g) {
      var la = g.coords.latitude, lo = g.coords.longitude;
      try { localStorage.setItem('dm_loc', JSON.stringify({ la: la, lo: lo, t: Date.now() })); } catch (e) {}
      sortBy(la, lo); live(la, lo);
      btn.classList.remove('busy'); btn.disabled = false; btn.innerHTML = IC('locate') + ' Sorted by distance from you';
    }, function () { btn.classList.remove('busy'); btn.disabled = false; btn.innerHTML = IC('locate') + ' Location blocked – allow it and try again'; }, { timeout: 12000, maximumAge: 6e5 });
  }
  function sortBy(la, lo) {
    var list = $('#edList'); if (!list) return;
    var cards = $$('.edC', list).map(function (c) { var d = km(la, lo, +c.getAttribute('data-la'), +c.getAttribute('data-lo')); var s = $('.edDist', c); if (s) s.textContent = d < 10 ? d.toFixed(1) + ' km' : Math.round(d).toLocaleString('en') + ' km'; return [d, c]; });
    cards.sort(function (a, b) { return a[0] - b[0]; }).forEach(function (x) { list.appendChild(x[1]); });
    $$('.edReg', list).forEach(function (h) { h.hidden = true; });
  }
  function filt(reg, ty) {
    $$('.edC').forEach(function (c) { c.hidden = !((reg === 'all' || c.getAttribute('data-r') === reg) && (ty === 'all' || c.getAttribute('data-t') === ty)); });
    $$('.edReg').forEach(function (h) { var r = h.getAttribute('data-r'); h.hidden = !(reg === 'all' || r === reg) || !$$('.edC[data-r="' + r + '"]').some(function (c) { return !c.hidden; }); });
    var n = $$('.edC').filter(function (c) { return !c.hidden; }).length, s = $('#edCount'); if (s) s.textContent = n + ' places';
  }
  /* live waterfront list: bars, pubs, restaurants and cafés within a few metres of the sea, a lake or a river */
  function live(la, lo, where) {
    var box = $('#edLive'); if (!box) return;
    box.hidden = false; var body = $('.edLiveB', box), hd = $('.edLiveH', box); if (hd) hd.textContent = where ? 'On the water around ' + where : 'On the water around you';
    body.innerHTML = '<p class="edWait"><i></i> Searching OpenStreetMap for bars and restaurants on the water around you …</p>';
    var A = la + ',' + lo, q = '[out:json][timeout:25];(way["natural"="coastline"](around:5000,' + A + ');)->.c;(way["natural"="water"](around:5000,' + A + ');relation["natural"="water"](around:5000,' + A + ');way["waterway"="river"](around:5000,' + A + ');)->.w;' +
      '(nwr(around.c:180)["amenity"~"^(bar|pub|restaurant|cafe|biergarten)$"]["name"];nwr(around.w:90)["amenity"~"^(bar|pub|restaurant|biergarten)$"]["name"];nwr(around:5000,' + A + ')["amenity"~"^(bar|restaurant)$"]["beach_bar"="yes"];);out center tags 120;';
    var key = 'dm_edlive_' + la.toFixed(2) + '_' + lo.toFixed(2), hit = cacheGet(key);
    (hit ? Promise.resolve(hit) : osm(q).then(function (j) { var d = j.elements.map(function (e) { var p = e.center || e; return { t: e.tags, la: p.lat, lo: p.lon }; }); cacheSet(key, d); return d; })).then(function (d) {
      var seen = {}, rows = d.filter(function (x) { var k = (x.t.name || '').toLowerCase(); if (!k || seen[k]) return false; seen[k] = 1; return true; }).map(function (x) {
        var t = x.t, dist = km(la, lo, x.la, x.lo), sc = (t.website || t['contact:website'] ? 2 : 0) + (t.phone || t['contact:phone'] ? 2 : 0) + (t.outdoor_seating === 'yes' ? 1 : 0) + (/seafood|fish/i.test(t.cuisine || '') ? 1 : 0) + (t.beach_bar === 'yes' ? 1 : 0) + (t.opening_hours ? 1 : 0);
        return { x: x, d: dist, s: sc - dist / 2 };
      }).sort(function (a, b) { return b.s - a.s; }).slice(0, 30);
      if (!rows.length) { body.innerHTML = '<p class="edNt">No waterfront bars or restaurants are mapped within 5 km of you yet.</p>'; return; }
      body.innerHTML = '<ul class="edLv">' + rows.map(function (r) {
        var t = r.x.t, ty = t.beach_bar === 'yes' ? 'Beach bar' : /seafood|fish/i.test(t.cuisine || '') ? 'Seafood' : { bar: 'Bar', pub: 'Pub', restaurant: 'Restaurant', cafe: 'Café', biergarten: 'Beer garden' }[t.amenity] || 'Bar';
        return '<li><b>' + E(t.name) + '</b><small>' + ty + (t.cuisine ? ' · ' + E(String(t.cuisine).replace(/_/g, ' ').replace(/;/g, ', ')) : '') + ' · ' + (r.d < 10 ? r.d.toFixed(1) : Math.round(r.d)) + ' km</small>' + contactHtml(t).replace('<p class="edSrc">From OpenStreetMap – confirm times and bookings directly.</p>', '') +
          '<a class="edL" href="https://www.google.com/maps/dir/?api=1&amp;destination=' + r.x.la + ',' + r.x.lo + '" target="_blank" rel="noopener">' + IC('pin') + ' Directions</a></li>';
      }).join('') + '</ul><p class="edSrc">Live from OpenStreetMap: places within about 180 m of the sea or 90 m of a lake or river. Not checked by us – confirm times and bookings directly.</p>';
    }).catch(function () { body.innerHTML = '<p class="edNt">The map service is busy right now – please try again in a minute.</p>'; });
  }

  /* fish and seafood near a point – shown right on the page, nearest first, with phone, website and hours where mapped */
  W.dmFishNear = function (out, la, lo, where) {
    out.hidden = false;
    out.innerHTML = '<div id="edApp" class="edFish"><p class="edWait"><i></i> Finding fish and seafood restaurants ' + (where && where !== 'Near you' ? 'in ' + E(where) : 'around you') + ' …</p></div>';
    var A = la + ',' + lo, R = '["amenity"~"^(restaurant|fast_food)$"]';
    var q = '[out:json][timeout:25];(nwr(around:8000,' + A + ')' + R + '["cuisine"~"seafood|fish|oyster",i]["name"];nwr(around:8000,' + A + ')["amenity"="restaurant"]["name"~"fisch|fish|poisson|pesce|pescado|peixe|seafood|oyster|crab|lobster|marisc|ψαρ",i];)->.a;' +
      '(nwr(around:30000,' + A + ')' + R + '["cuisine"~"seafood|fish|oyster",i]["name"];)->.b;.a out center tags 60;.b out center tags 40;';
    var key = 'dm_fish_' + (+la).toFixed(2) + '_' + (+lo).toFixed(2), hit = cacheGet(key);
    (hit ? Promise.resolve(hit) : osm(q).then(function (j) { var d = j.elements.map(function (e) { var p = e.center || e; return { t: e.tags, la: p.lat, lo: p.lon }; }); cacheSet(key, d); return d; })).then(function (d) {
      var seen = {}, rows = d.filter(function (x) { var k = (x.t.name || '').toLowerCase() + Math.round(x.la * 100); if (!x.t.name || seen[k]) return false; seen[k] = 1; return true; })
        .map(function (x) { return { x: x, d: km(+la, +lo, x.la, x.lo) }; }).sort(function (a, b) { return a.d - b.d; }).slice(0, 30);
      var box = out.querySelector('.edFish');
      if (!rows.length) { box.innerHTML = '<p class="edNt">No fish or seafood restaurants are mapped within 30 km yet. <a href="/spots?eat=1&amp;lat=' + la + '&amp;lon=' + lo + '">Open the map with all restaurants and bars</a>.</p>'; return; }
      box.innerHTML = '<h3>' + rows.length + ' fish and seafood places ' + (where && where !== 'Near you' ? 'around ' + E(where) : 'near you') + ', nearest first</h3><ul class="edLv">' + rows.map(function (r) {
        var t = r.x.t, cu = String(t.cuisine || '').replace(/_/g, ' ').replace(/;/g, ', ');
        return '<li><b>' + E(t.name) + '</b><small>' + (cu ? E(cu) + ' · ' : '') + (r.d < 10 ? r.d.toFixed(1) : Math.round(r.d)) + ' km' + (t.outdoor_seating === 'yes' ? ' · terrace' : '') + '</small>' + contactHtml(t).replace('<p class="edSrc">From OpenStreetMap – confirm times and bookings directly.</p>', '') +
          '<a class="edL" href="https://www.google.com/maps/dir/?api=1&amp;destination=' + r.x.la + ',' + r.x.lo + '" target="_blank" rel="noopener">' + IC('pin') + ' Directions</a></li>';
      }).join('') + '</ul><p class="edSrc">Live from OpenStreetMap, not checked by us – confirm times and bookings directly. <a href="/spots?eat=1&amp;lat=' + la + '&amp;lon=' + lo + '">See them on the map</a> · <a href="/waterfront-bars-restaurants">The best bars and restaurants by the water</a></p>';
    }).catch(function () { out.querySelector('.edFish').innerHTML = '<p class="edNt">The map service is busy – <a href="/spots?eat=1&amp;lat=' + la + '&amp;lon=' + lo + '">open the map instead</a> or try again in a minute.</p>'; });
  };
  function init() {
    var root = $('#edApp'); if (!root) return;
    D.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('.edCt'); if (b) { e.preventDefault(); lookup(b.closest('.edC'), b); return; }
      var mo = e.target.closest && e.target.closest('.edMore'); if (mo) { e.preventDefault(); var c = mo.closest('.edC'); live(+c.getAttribute('data-la'), +c.getAttribute('data-lo'), $('h3', c).textContent); var bx = $('#edLive'); if (bx) bx.scrollIntoView({ behavior: 'smooth', block: 'start' }); return; }
      var t = e.target.closest && e.target.closest('[data-edf]');
      if (t) { var g = t.getAttribute('data-edg'); $$('[data-edg="' + g + '"]').forEach(function (x) { x.setAttribute('aria-pressed', x === t ? 'true' : 'false'); });
        filt(($('[data-edg="r"][aria-pressed="true"]') || {}).getAttribute ? $('[data-edg="r"][aria-pressed="true"]').getAttribute('data-edf') : 'all', ($('[data-edg="t"][aria-pressed="true"]') || {}).getAttribute ? $('[data-edg="t"][aria-pressed="true"]').getAttribute('data-edf') : 'all'); }
    });
    var nb = $('#edNear'); if (nb) nb.addEventListener('click', function () { nearMe(nb); });
    var lb = $('#edLiveGo'); if (lb) lb.addEventListener('click', function () { nearMe(nb || lb); });
    try { var l = JSON.parse(localStorage.getItem('dm_loc') || 'null'); if (l && l.la && Date.now() - l.t < 864e5) { sortBy(l.la, l.lo); if (nb) nb.innerHTML = IC('locate') + ' Sorted by distance from you'; } } catch (e) {}
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', init); else init();
})(window, document);
