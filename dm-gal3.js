/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/* 24.9.46 – three pictures on every card: the place itself, its town or coast, and its water – free photos from
   Wikimedia Commons, checked in advance where we can and found live otherwise; the file name must carry the name of what it shows. */
(function (W, D) {
  'use strict';
  var SEL = 'main article:not(.gdArt):not(.rkArt):not(.dzArt):not(.khS):not(.fishPage):not(.wPage), li.card[data-la]';
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); };
  var Q = [], RUN = 0, tourP = null, USED = {};   // a photo appears on one card of a page only
  function tour() {
    if (W.dmTourPhoto) return Promise.resolve(W.dmTourPhoto);
    if (!tourP) tourP = new Promise(function (res) {
      if (!D.querySelector('script[src*="/dm-photos.js"]')) { var p = D.createElement('script'); p.src = '/dm-photos.js'; D.head.appendChild(p); }
      var s = D.getElementById('dmTourJs'); if (s) { var t0 = Date.now(), iv = setInterval(function () { if (W.dmTourPhoto || Date.now() - t0 > 8000) { clearInterval(iv); res(W.dmTourPhoto || null); } }, 150); return; } s = D.createElement('script'); s.id = 'dmTourJs'; s.src = '/dm-tour.js?v=' + (W.DM_TOUR_V || '0'); s.onload = function () { res(W.dmTourPhoto || null); }; s.onerror = function () { res(null); }; D.head.appendChild(s);
    });
    return tourP;
  }
  function q1(c, sel) { return [].filter.call(c.querySelectorAll(sel), function (e) { return !e.closest('.scL, .g3, .dsrV, .ehW'); })[0] || null; }
  function txt(el) { return el ? el.textContent.replace(/#\d+/, '').replace(/\s+/g, ' ').trim() : ''; }
  function info(c) {
    var h = c.querySelector('h2, h3, b');
    var name = txt(h).replace(/^[^\wÀ-ž]+/, '');
    var place = c.getAttribute('data-pn') || '';
    if (!place) { var w = q1(c, '.dmRpW, .kind, small'); var t = txt(w); place = t.indexOf('·') >= 0 ? t.split('·').pop().trim() : t; }
    place = place.split(',')[0].trim();
    var la = c.getAttribute('data-la'), lo = c.getAttribute('data-lo');
    var kind = (txt(q1(c, '.kind, .dmRpK, small')) + ' ' + c.className).toLowerCase();
    var flav = /dive|snorkel|reef|dSee/.test(kind) ? 'underwater' : /fish|restaurant|ehC|bar|food/.test(kind) ? 'harbour' : /lake/.test(kind) ? 'lake' : /river|raft|kayak/.test(kind) ? 'river' : 'coast';
    var sm = txt(q1(c, 'small, .kind, .dmRpW')), region = sm.indexOf('·') >= 0 ? sm.split('·')[0].trim() : '';
    if (region === place || region === name) region = '';
    var act = sm.indexOf('·') >= 0 ? sm.split('·').pop().trim() : '';
    /* 24.9.70: only photos of the place itself or its town – never a region-wide or generic picture (that put the same 'Alps' clouds on every marina) */
    var qs = [name, place && place !== name ? name + ' ' + place : '', place && place !== name ? place : ''].filter(function (x, i, a) { return x && x.length > 2 && a.indexOf(x) === i; });
    return {name: name, place: place, ll: la && lo ? (+la).toFixed(4) + '|' + (+lo).toFixed(4) : '', qs: qs, la: la, lo: lo};
  }
  function have(c) {
    var n = [].filter.call(c.querySelectorAll('img'), function (i) { return !/\/flags\/|\.svg|logo|data:image/.test(i.getAttribute('src') || '') && !i.closest('.g3'); }).length;
    n += [].filter.call(c.querySelectorAll('.isPh, .dmPh, .hlPh, .hasPh, [data-wp]'), function (e) { return !e.closest('.g3'); }).length;
    return n;
  }
  function hasMap(c) { return !!c.querySelector('.dmRealMini, .dmCvLoc, .dmMini, .tmMap, .dmRpL'); }
  var ICK = [[/dive|snorkel|reef|wreck/, 'mask', '#5b21b6'], [/fish|restaurant|seafood|food/, 'bowl', '#0e7490'], [/bar|drink/, 'glass', '#b45309'], [/whale|dolphin|seal|bird|wildlife|turtle|shark/, 'whale', '#1864ab'], [/thermal|spa|sauna|bath/, 'spa', '#be185d'], [/kayak|paddle|sup|canoe|raft/, 'kayak', '#15803d'], [/sail|boat|ferry|cruise/, 'ship', '#1d4ed8'], [/surf|kite|wind/, 'surf', '#c2410c'], [/waterfall|river|lake/, 'drop', '#0f766e'], [/ice|skat/, 'snow', '#0369a1'], [/./, 'wave', '#08746f']];
  function art(o, k, c) {
    var kind = ((c.className || '') + ' ' + txt(q1(c, '.dmRpK')) + ' ' + txt(q1(c, '.kind')) + ' ' + txt(q1(c, 'small')) + ' ' + o.name).toLowerCase().replace(/dsee/, 'dive'), m = ICK.filter(function (x) { return x[0].test(kind); })[0];
    if (k === 1 && o.la) {   // a real map of where it is: Natural Earth coastlines with the place as a dot
      var la = +o.la, lo = +o.lo, sp = 6, w = sp * 1.6;
      return {svg: '<svg viewBox="' + (lo - w / 2) + ' ' + (-la - sp / 2) + ' ' + w + ' ' + sp + '" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Where it is"><rect x="' + (lo - w / 2) + '" y="' + (-la - sp / 2) + '" width="' + w + '" height="' + sp + '" fill="#cfe6ee"/><use href="/img/land-110m.svg#l" fill="#e9efe2" stroke="#a9c2b0" stroke-width=".03"/><circle cx="' + lo + '" cy="' + (-la) + '" r=".35" fill="' + m[2] + '" opacity=".25"/><circle cx="' + lo + '" cy="' + (-la) + '" r=".14" fill="' + m[2] + '" stroke="#fff" stroke-width=".05"/></svg>', cap: o.place || o.name};
    }
    return {html: '<div class="g3Art" style="--c:' + m[2] + '"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + m[1] + '"/></svg><b>' + esc(o.name) + '</b><img src="/img/logo25s-c8f765219f.webp" alt="" width="90" height="22"></div>', cap: o.name};
  }
  /* 24.9.70: no photo of the place – show the place itself from space (Sentinel-2 cloudless 2016, CC BY 4.0), centred on it */
  function sat(o) {
    var la = +o.la, lo = +o.lo; if (!isFinite(la) || !isFinite(lo) || (!la && !lo)) return null;
    var z = 13, n = Math.pow(2, z), x = (lo + 180) / 360 * n, r = la * Math.PI / 180, y = (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n;
    var tx = Math.floor(x), ty = Math.floor(y), fx = (x - tx) * 256, fy = (y - ty) * 256, h = '';
    for (var dy = -1; dy <= 1; dy++) for (var dx = -1; dx <= 1; dx++) h += '<img src="https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/' + z + '/' + ((ty + dy + n) % n) + '/' + ((tx + dx + n) % n) + '.jpg" alt="" loading="lazy" decoding="async" style="left:' + ((dx + 1) * 256) + 'px;top:' + ((dy + 1) * 256) + 'px">';
    return {html: '<div class="g3Sat"><div class="g3SatT" style="transform:translate(calc(-' + Math.round(256 + fx) + 'px + 50%),calc(-' + Math.round(256 + fy) + 'px + 50%))">' + h + '</div><i class="g3SatP"></i><a class="g3SatC" href="https://s2maps.eu" target="_blank" rel="noopener">Satellite · Sentinel-2 cloudless by EOX (Copernicus Sentinel data 2016 &amp; 2017) · CC BY 4.0</a></div>', cap: o.name};
  }
  function draw(c, list, o) {
    var hv = have(c);
    if (!hv) {   // nothing to look at yet: the place from space, one designed tile, and a real map of where it is when the card has no map
      if (!list.length) list.push(art(o, 0, c));   /* v25.2: no satellite tile as a picture stand-in – icon and logo tile, as agreed */
      if (list.length < 3 && o.la && !hasMap(c)) list.push(art(o, 1, c));
    }
    if (!list.length) return;
    var g = D.createElement('div'); g.className = 'g3 g3n' + list.length;
    g.innerHTML = list.map(function (v, i) { if (v.svg) return '<figure class="g3M">' + v.svg + '</figure>'; if (v.html) return '<figure class="g3A">' + v.html + '</figure>'; return '<figure><img src="' + esc(v.src) + '" alt="' + esc(v.cap) + '" loading="lazy" decoding="async" referrerpolicy="no-referrer"><figcaption><span>' + esc(v.cap) + '</span><a href="' + esc(v.page) + '" target="_blank" rel="noopener">' + esc(v.by) + ' · ' + esc(v.lic) + '</a></figcaption></figure>'; }).join('');
    var fig = c.querySelector('figure:not(.g3 figure), .dmRpF');
    if (fig) fig.insertAdjacentElement('afterend', g);
    else { var h = c.querySelector('h2, h3'); if (h && c.classList.contains('cuS')) h.insertAdjacentElement('afterend', g); else c.insertBefore(g, c.firstElementChild); }
  }
  function work(c) {
    var need = 3 - have(c); if (need <= 0) return Promise.resolve();
    var o = info(c); if (!o.name) return Promise.resolve();
    if (!navigator.onLine) { draw(c, [], o); return Promise.resolve(); }
    var got = [], seen = {};
    function add(v, cap) { if (!v || !v.src || seen[v.src] || USED[v.src] || got.length >= need) return; seen[v.src] = 1; USED[v.src] = 1; got.push({src: v.src, page: v.page, by: v.by, lic: v.lic, cap: cap}); }
    var pre = (W.dmPre && W.dmPreKey && o.la) ? W.dmPre(W.dmPreKey(o.name, o.la, o.lo)).then(function (L) { (L || []).forEach(function (x) { if (x && x.s && x.a && x.l) add({src: x.s.replace(/\/1280px-/, '/640px-'), page: x.p, by: x.a, lic: x.l}, o.name); }); }).catch(function () {}) : Promise.resolve();
    return pre.then(function () { return tour(); }).then(function (P) {
      if (!P) return;
      var i = 0;
      function next() {
        if (got.length >= need || i >= o.qs.length) return Promise.resolve();
        var q = o.qs[i++];
        return P(q, 800, i === 1 ? o.ll : '').then(function (v) { add(v, q); }).catch(function () {}).then(next);
      }
      return next();
    }).then(function () { draw(c, got, o); }, function () { draw(c, got, o); });
  }
  function pump() {
    while (RUN < 3 && Q.length) { var c = Q.shift(); RUN++; work(c).then(function () { RUN--; pump(); }, function () { RUN--; pump(); }); }
  }
  function scan() {
    var cs = [].slice.call(D.querySelectorAll(SEL)).filter(function (c) { return !c.__g3 && !c.closest('#dmPv, nav, footer, .dsr, .g3, .dmIntro, .dmOnto, .dmDiveC, .cvRs, .cvHero, .cvT, .wlB, .eaSheet, aside .results, #mapPanel .results, .result, #xList, .dxList, .onD, .dmHubC') && !c.classList.contains('result') && c.querySelector('h2, h3, b') && !c.querySelector('article') && (c.offsetWidth || 0) < 900; });
    if (!cs.length) return;
    var io = 'IntersectionObserver' in W ? new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); Q.push(e.target); pump(); } }); }, {rootMargin: '400px'}) : null;
    cs.forEach(function (c) { c.__g3 = 1; if (io) io.observe(c); else Q.push(c); });
    if (!io) pump();
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', scan); else scan();
  W.addEventListener('load', function () { setTimeout(scan, 1500); });
  W.dmGal3 = scan;
})(window, document);
