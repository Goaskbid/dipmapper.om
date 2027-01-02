/*! DipMapper 23.87 – place minimaps, month marks, one filter row for every activity, fish and hotel list pictures. dipmapper.com/terms */
/* 24.9.70: a second layer (data-src2) joins the same map, switched off until the visitor turns it on – one map, not two */
window.dmTabData = window.dmTabData || function (box) {
  if (box._jp) return box._jp;
  box._jp = fetch(box.dataset.src).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) {
    if (!box.dataset.src2) return j;
    return fetch(box.dataset.src2).then(function (r) { return r.json(); }).then(function (k) { (k.cats || []).forEach(function (c) { c = c.slice(); c[4] = c[4] === 'on' ? 'on' : 'off'; (j.cats = j.cats || []).push(c); box._on = box._on || {}; if (c[4] === 'off') box._on[c[0]] = false; }); j.pts = (j.pts || []).concat(k.pts || []); return j; }).catch(function () { return j; });
  });
  return box._jp;
};
(function (W, D) {
  'use strict';
  var MN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var M = new Date().getMonth();
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function each(sel, f, root) { [].forEach.call((root || D).querySelectorAll(sel), f); }
  function seen(el, k) { if (el['__dm' + k]) return true; el['__dm' + k] = 1; return false; }
  function lazy(el, f, margin) {
    if (!('IntersectionObserver' in W)) return f();
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { io.disconnect(); f(); } }); }, { rootMargin: margin || '400px' });
    io.observe(el);
  }

  /* 1 – this month marked on every season strip */
  function months() {
    each('.t63s', function (s) {
      if (seen(s, 'm')) return; var is = s.querySelectorAll('i'); if (is.length !== 12) return;
      is[M].classList.add('now');
      var c = is[M].className, st = /m2/.test(c) ? 'best time' : /m1/.test(c) ? 'good' : 'off season', cl = /m2/.test(c) ? 'b' : /m1/.test(c) ? 'g' : 'o';
      var cap = s.nextElementSibling; if (cap && cap.classList.contains('t63c')) cap.insertAdjacentHTML('beforeend', ' <span class="t63n ' + cl + '">' + MN[M].slice(0, 3) + ' (now): ' + st + '</span>');
    });
    each('.fMs', function (s) { if (seen(s, 'm')) return; var is = s.querySelectorAll('i'); if (is.length === 12) is[M].classList.add('now'); });
    each('.t63Mo', function (s) { var d = s.querySelector('[data-m="' + M + '"]'); if (d) d.classList.add('now'); });
    each('a.wSp[data-s]', function (a) {
      if (seen(a, 's')) return; var v = a.dataset.s.charAt(M), b = D.createElement('span');
      b.className = 'wSpS s' + v; b.textContent = v === '2' ? 'Best months now' : v === '1' ? 'In season now' : 'Not its season now';
      var sm = a.querySelector('small'); (sm || a).appendChild(b);
    });
  }

  /* 2 – minimap on every place page (maplibre loaded only when the map comes into view) */
  var ML = '/vendor/maplibre-gl@4.7.1/maplibre-gl', mlq = null;
  function loadML(cb) {
    if (W.maplibregl) return cb();
    if (mlq) { mlq.push(cb); return; } mlq = [cb];
    if (!D.querySelector('link[href^="' + ML + '.css"]')) { var l = D.createElement('link'); l.rel = 'stylesheet'; l.href = ML + '.css'; D.head.appendChild(l); }
    var s = D.querySelector('script[src^="' + ML + '.js"]'), fresh = !s;
    if (fresh) { s = D.createElement('script'); s.src = ML + '.js'; s.async = true; }
    s.addEventListener('load', function () { var q = mlq; mlq = null; if (q) q.forEach(function (f) { f(); }); });
    s.addEventListener('error', function () { var q = mlq; mlq = null; if (q) q.forEach(function (f) { f(1); }); });
    if (fresh) D.head.appendChild(s);
  }
  function mini(box) {
    var la = +box.dataset.la, lo = +box.dataset.lo, el = box.querySelector('.dmMiniMap');
    if (!el || box.dataset.la === '' || box.dataset.lo === '' || !isFinite(la) || !isFinite(lo) || Math.abs(la) > 90 || Math.abs(lo) > 180 || (la === 0 && lo === 0)) { box.hidden = true; return; }
    loadML(function (err) {
      if (err || !W.maplibregl) { box.classList.add('nomap'); return; }
      try {
        var map = new maplibregl.Map({ container: el, style: 'https://tiles.openfreemap.org/styles/liberty', center: [lo, la], zoom: +box.dataset.z || 11, attributionControl: { compact: true }, cooperativeGestures: true });
        map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right');
        var pin = D.createElement('div'); pin.className = 'dmMiniPin'; pin.title = box.dataset.name || '';
        new maplibregl.Marker({ element: pin, anchor: 'bottom' }).setLngLat([lo, la]).addTo(map);
        var got = {};
        each('.dmCard[data-la][data-lo]', function (c) {
          var a = +c.dataset.la, b = +c.dataset.lo; if (!isFinite(a) || !isFinite(b) || (Math.abs(a - la) < 0.002 && Math.abs(b - lo) < 0.002)) return;
          var k = a.toFixed(3) + ',' + b.toFixed(3); if (got[k]) return; got[k] = 1;
          var ln = c.querySelector('a[href]'), n = ((c.querySelector('b') || {}).textContent || '').trim(), d = D.createElement('a');
          d.className = 'dmMiniDot'; if (ln) d.href = ln.getAttribute('href'); d.title = n; d.setAttribute('aria-label', n);
          new maplibregl.Marker({ element: d }).setLngLat([b, a]).addTo(map);
        });
        map.on('error', function () {});
      } catch (e) { box.classList.add('nomap'); }
    });
  }

  /* 23.95 – every main tab opens with a map of what it covers (one MapLibre map, points from a small JSON file) */

  /* 23.95 – map icons: a white symbol from our icon set in a coloured disc, drawn once per map */
  var ICT = null;
  function mapIcons(map, want) {
    ICT = ICT || fetch('/icons.svg').then(function (r) { return r.text(); });
    return ICT.then(function (t) {
      return Promise.all(want.map(function (w) {
        if (map.hasImage(w[0])) return;
        var m = new RegExp('<symbol id="i-' + w[2] + '"([^>]*)>([\\s\\S]*?)</symbol>').exec(t); if (!m) throw 0;
        var vb = (/viewBox="([^"]+)"/.exec(m[1]) || [0, '0 0 24 24'])[1], at = m[1].replace(/id="[^"]*"|viewBox="[^"]*"/g, '').replace(/currentColor/g, '#fff');
        var svg = '<svg xmlns="http://www.w3.org/2000/svg" width="56" height="56" viewBox="0 0 56 56"><circle cx="28" cy="28" r="25" fill="' + w[1] + '" stroke="#fff" stroke-width="4"/><svg x="14" y="14" width="28" height="28" viewBox="' + vb + '" ' + at + '>' + m[2].replace(/currentColor/g, '#fff') + '</svg></svg>';
        return new Promise(function (ok, no) { var im = new Image(56, 56); im.onload = function () { try { if (!map.hasImage(w[0])) map.addImage(w[0], im, { pixelRatio: 2 }); ok(); } catch (e) { no(e); } }; im.onerror = no; im.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg); });
      }));
    }).then(function () { return true; }, function () { return false; });
  }
  function tmSvg(box, j) {
    // drawn at once and kept if the map tiles cannot load. 24.9.31: fitted to the points (not the whole world), with labels for short lists
    var bw = (box.querySelector('.tmMap') || box).clientWidth || 700, bh = (box.querySelector('.tmMap') || box).clientHeight || 350, W0 = 1000, H0 = Math.max(400, Math.min(2000, Math.round(1000 * bh / bw))), U = W0 / bw, pts = j.pts, mm = [180, -180, 90, -90];
    pts.forEach(function (p) { mm[0] = Math.min(mm[0], p[2]); mm[1] = Math.max(mm[1], p[2]); mm[2] = Math.min(mm[2], p[1]); mm[3] = Math.max(mm[3], p[1]); });
    var world = !pts.length || mm[1] - mm[0] > 120, cla = (mm[2] + mm[3]) / 2, k = Math.cos(cla * Math.PI / 180) || 1;
    var sx = Math.max((mm[1] - mm[0]) * k, 0.01), sy = Math.max(mm[3] - mm[2], 0.01), sc = Math.min(W0 * 0.62 / sx, H0 * 0.78 / sy), cx = (mm[0] + mm[1]) / 2;
    if (!world && sc > 1e6) sc = 1e6;
    function P(lo, la) { return world ? [(lo + 180) / 360 * W0, (90 - la) / 180 * H0] : [W0 / 2 + (lo - cx) * k * sc, H0 / 2 - (la - cla) * sc]; }
    var col = {}; (j.cats || []).forEach(function (c) { col[c[0]] = c[2]; }); col[''] = j.col || '#087a74';
    var MO1 = new Date().getMonth() + 1, lab = pts.length <= 12;
    var placed = [], fs = 13 * U, rr = (world ? 4 : 7) * U;
    function free(b) { return placed.every(function (o) { return b[0] > o[2] || b[2] < o[0] || b[1] > o[3] || b[3] < o[1]; }); }
    // 25.2.1: one dot per few pixels – a world list of 34,000 places drew 68,000 SVG elements (14 MB) and froze the page
    if (pts.length > 1500) { var cell = {}, keep = [], cs = Math.max(2.5 * U, rr * 0.9); pts.forEach(function (p) { var q = P(p[2], p[1]), key = Math.round(q[0] / cs) + ':' + Math.round(q[1] / cs); if (!cell[key]) { cell[key] = 1; keep.push(p); } }); if (keep.length > 4000) keep = keep.filter(function (_, i) { return i % Math.ceil(keep.length / 4000) === 0; }); pts = keep; }
    var XY = pts.map(function (p) { var q = P(p[2], p[1]); placed.push([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr]); return q; });
    var dots = pts.map(function (p, i) { var x = XY[i][0], y = XY[i][1], t = '';
      if (lab && !world) { var nm = String(p[0]).replace(/</g, '&lt;').slice(0, 24), w = nm.length * fs * 0.56, opts = [[x + rr + 4 * U, y + fs * 0.35, 'start'], [x - rr - 4 * U, y + fs * 0.35, 'end'], [x, y - rr - 4 * U, 'middle'], [x, y + rr + fs, 'middle']];
        for (var o = 0; o < opts.length; o++) { var q = opts[o], x0 = q[2] === 'start' ? q[0] : q[2] === 'end' ? q[0] - w : q[0] - w / 2, b = [x0, q[1] - fs, x0 + w, q[1] + 2 * U]; if (x0 >= 0 && x0 + w <= W0 && b[1] >= 0 && b[3] <= H0 && free(b)) { placed.push(b); t = '<text x="' + q[0].toFixed(1) + '" y="' + q[1].toFixed(1) + '" text-anchor="' + q[2] + '" font-size="' + fs.toFixed(1) + '" font-weight="700" fill="#06343c" stroke="#fff" stroke-width="' + (3 * U).toFixed(1) + '" paint-order="stroke" font-family="Manrope,system-ui,sans-serif">' + nm + '</text>'; break; } } }
      return (Array.isArray(p[6]) && p[6].indexOf(MO1) >= 0 ? '<circle data-u="' + p[3] + '" cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="' + (rr * 1.7).toFixed(1) + '" fill="rgba(22,163,74,.12)" stroke="#16a34a" stroke-width="2" pointer-events="none"/>' : '') + '<circle data-u="' + p[3] + '" cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="' + rr.toFixed(1) + '" fill="' + (col[p[4]] || '#087a74') + '" stroke="#fff" stroke-width="' + (2 * U).toFixed(1) + '" style="cursor:pointer"><title>' + String(p[0]).replace(/</g, '&lt;') + '</title></circle>' + t; }).join('');
    var grid = '';
    if (world) { for (var g = -150; g <= 150; g += 30) grid += '<line x1="' + ((g + 180) / 360 * W0) + '" y1="0" x2="' + ((g + 180) / 360 * W0) + '" y2="' + H0 + '"/>'; for (var h = -60; h <= 60; h += 30) grid += '<line x1="0" y1="' + ((90 - h) / 180 * H0) + '" x2="' + W0 + '" y2="' + ((90 - h) / 180 * H0) + '"/>'; }
    else { for (var gx = 0; gx <= W0; gx += 100) grid += '<line x1="' + gx + '" y1="0" x2="' + gx + '" y2="' + H0 + '"/>'; for (var gy = 0; gy <= H0; gy += 100) grid += '<line x1="0" y1="' + gy + '" x2="' + W0 + '" y2="' + gy + '"/>'; }
    var km = world ? 0 : 200 / sc * 111.32, kmR = km >= 1 ? Math.round(km) + ' km' : Math.round(km * 1000) + ' m';
    return '<svg class="tmSvg" viewBox="0 0 ' + W0 + ' ' + H0 + '" preserveAspectRatio="xMidYMid ' + (world ? 'slice' : 'meet') + '" role="img" aria-label="' + j.pts.length + ' places"><rect width="' + W0 + '" height="' + H0 + '" fill="#dceeed"/><g stroke="#c4dedc" stroke-width="1">' + grid + '</g>' + dots + (world ? '' : '<g font-size="' + (12 * U).toFixed(1) + '" fill="#3d5d63" font-family="Manrope,system-ui,sans-serif"><path d="M' + 12 * U + ' ' + (H0 - 12 * U) + 'h200" stroke="#3d5d63" stroke-width="' + 2 * U + '"/><text x="' + 12 * U + '" y="' + (H0 - 18 * U) + '">' + kmR + '</text><path d="M' + (W0 - 16 * U) + ' ' + 10 * U + 'l-' + 6 * U + ' ' + 14 * U + 'h' + 12 * U + 'z" fill="#3d5d63"/></g>') + '</svg>';
  }
  function tabMap(box) {
    var el = box.querySelector('.tmMap'), bar = box.querySelector('.tmBar'); if (!el) return;
    (box._j ? Promise.resolve(box._j) : window.dmTabData(box)).then(function (j) {
      var MO = new Date().getMonth() + 1, MNS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
      function inS(p) { return Array.isArray(p[6]) && p[6].indexOf(MO) >= 0; }   /* 23.99 ring = in season this month */
      var pts = j.pts || [], on = {}, cats = (j.cats || []).filter(function (c) { return pts.some(function (p) { return p[4] === c[0]; }); });
      cats.forEach(function (c) { on[c[0]] = c[4] !== 'off'; });
      el.innerHTML = tmSvg(box, j);
      el.addEventListener('click', function (e) { var c = e.target.closest && e.target.closest('.tmSvg circle'); if (!c) return; var pt = pts.filter(function (p) { return p[3] === c.getAttribute('data-u'); })[0]; if (W.dmPreviewOpen && pt) W.dmPreviewOpen({ n: pt[0], u: pt[3], a: pt[5], la: pt[1], lo: pt[2], m: pt[6] }); else location.href = c.getAttribute('data-u'); });
      if (bar) {
        bar.innerHTML = (cats.length > 1 ? cats.map(function (c) { var n = pts.filter(function (p) { return p[4] === c[0]; }).length; return '<button type="button" class="' + (on[c[0]] ? 'on' : '') + '" aria-pressed="' + (on[c[0]] ? 'true' : 'false') + '" data-c="' + c[0] + '"><i style="background:' + c[2] + '"><svg class="ic" aria-hidden="true" focusable="false"><use href="/icons.svg#i-' + (c[3] || j.ic || 'pin') + '"/></svg></i>' + c[1] + ' <small>' + n + '</small></button>'; }).join('') : '') +
          (pts.some(inS) ? '<span class="tmInsK"><i aria-hidden="true"></i> In season now (' + MNS[MO - 1] + ') <small>' + pts.filter(inS).length + '</small></span>' : '') +
          '<button type="button" class="tmNear"><svg class="ic" aria-hidden="true" focusable="false"><use href="/icons.svg#i-locate"/></svg> Near me</button>';
        /* 24.9.44: long filter rows fold after five kinds, so the map and the guide below stay in view */
        var kb = bar.querySelectorAll('button[data-c]');
        if (kb.length > 6) { [].slice.call(kb).sort(function (a, b) { return (+b.querySelector('small').textContent) - (+a.querySelector('small').textContent); }).slice(5).forEach(function (x) { x.classList.add('tmX'); });
          var mb = D.createElement('button'); mb.type = 'button'; mb.className = 'tmMore'; mb.textContent = '+ ' + (kb.length - 5) + ' more kinds'; mb.onclick = function () { bar.classList.add('tmAll'); mb.remove(); }; bar.insertBefore(mb, bar.querySelector('.tmNear')); }
      }
      var map = null, src = null;
      function gj() { return { type: 'FeatureCollection', features: pts.filter(function (p) { return !p[4] || on[p[4]] !== false; }).map(function (p) { return { type: 'Feature', geometry: { type: 'Point', coordinates: [p[2], p[1]] }, properties: { n: p[0], u: p[3], c: p[4] || '', s: p[5] || '', ins: inS(p) ? 1 : 0 } }; }) }; }
      if (bar) bar.addEventListener('click', function (e) {
        var b = e.target.closest('button'); if (!b) return;
        if (b.classList.contains('tmNear')) {
          if (!navigator.geolocation) return; b.disabled = true;
          navigator.geolocation.getCurrentPosition(function (p) {
            b.disabled = false; var ula = p.coords.latitude, ulo = p.coords.longitude, R = Math.PI / 180, best = null;
            // 24.5: "Near me" always brings the closest place into view together with you, and names it
            pts.forEach(function (x) { if (x[4] && on[x[4]] === false) return; var dx = (x[2] - ulo) * R * Math.cos((x[1] + ula) / 2 * R), dy = (x[1] - ula) * R, d = 6371 * Math.sqrt(dx * dx + dy * dy); if (!best || d < best.d) best = { p: x, d: d }; });
            if (map) {
              try { if (el._me) el._me.remove(); var mk = D.createElement('div'); mk.className = 'tmMe'; el._me = new maplibregl.Marker({ element: mk }).setLngLat([ulo, ula]).addTo(map); } catch (e2) {}
              if (best) map.fitBounds([[Math.min(ulo, best.p[2]), Math.min(ula, best.p[1])], [Math.max(ulo, best.p[2]), Math.max(ula, best.p[1])]], { padding: 70, maxZoom: 12, duration: 900 });
              else map.flyTo({ center: [ulo, ula], zoom: 8 });
            }
            var nb = bar.querySelector('.tmClosest'); if (!nb) { nb = D.createElement('p'); nb.className = 'tmClosest'; bar.appendChild(nb); }
            if (best) { var dk = best.d < 1 ? Math.round(best.d * 1000) + ' m' : best.d < 10 ? best.d.toFixed(1) + ' km' : Math.round(best.d) + ' km', nm = String(best.p[0]).replace(/[&<>"]/g, ''), u = String(best.p[3] || '');
              nb.innerHTML = 'Closest to you: ' + (u ? '<a href="' + u.replace(/"/g, '') + '">' + nm + '</a>' : '<b>' + nm + '</b>') + ' · ' + dk; }
            else nb.textContent = 'Nothing from this list is shown right now – switch a category back on.';
          }, function () { b.disabled = false; var nb = bar.querySelector('.tmClosest'); if (!nb) { nb = D.createElement('p'); nb.className = 'tmClosest'; bar.appendChild(nb); } nb.textContent = 'Your location is not available – allow it in the browser to see the closest place.'; }, { timeout: 9000, maximumAge: 6e5 });
          return;
        }
        var c = b.dataset.c; on[c] = !on[c]; b.classList.toggle('on', on[c]); b.setAttribute('aria-pressed', String(on[c]));
        if (src) src.setData(gj());
        each('.tmSvg circle', function (ci) { var p = pts.filter(function (x) { return x[3] === ci.getAttribute('data-u'); })[0]; ci.style.display = p && p[4] && !on[p[4]] ? 'none' : ''; }, el);
      });
      var reuse = box._reuse; box._reuse = null;
      loadML(function (err) {
        if (err || !W.maplibregl) return;
        try {
          var host;
          /* 25.0: switching Places views keeps the same live map – only the points change, no new map, no reload */
          function H(ev, ly, fn) { map.on(ev, ly, fn); (map._dmH = map._dmH || []).push([ev, ly, fn]); }
          if (reuse) {
            map = reuse; host = map.getContainer(); el.appendChild(host);
            (map._dmH || []).forEach(function (h) { try { map.off(h[0], h[1], h[2]); } catch (e5) {} }); map._dmH = [];
            ['tm', 'tmIns'].forEach(function (l) { if (map.getLayer(l)) map.removeLayer(l); }); if (map.getSource('tm')) map.removeSource('tm');
            map.resize();
          } else {
            host = D.createElement('div'); host.className = 'tmGl'; el.appendChild(host);
            map = new maplibregl.Map({ container: host, style: 'https://tiles.openfreemap.org/styles/liberty', center: [10, 25], zoom: 1, attributionControl: { compact: true }, cooperativeGestures: true, renderWorldCopies: false });
            map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right');
            map.on('error', function () {});
          }
          (function (go) { if (reuse) go(); else map.on('load', go); })(function () {
            var expr = ['match', ['get', 'c']]; cats.forEach(function (c) { expr.push(c[0], c[2]); }); expr.push('#087a74');
            map.addSource('tm', { type: 'geojson', data: gj() }); src = map.getSource('tm');
            var defc = j.col || '#087a74', want = cats.length ? cats.map(function (c) { return ['tm-' + c[0], c[2], c[3] || j.ic || 'pin']; }) : [['tm-', defc, j.ic || 'pin']];
            map.addLayer({ id: 'tmIns', type: 'circle', source: 'tm', filter: ['==', ['get', 'ins'], 1], paint: { 'circle-radius': ['interpolate', ['linear'], ['zoom'], 1, 9, 6, 14, 10, 18], 'circle-color': 'rgba(22,163,74,.12)', 'circle-stroke-color': '#16a34a', 'circle-stroke-width': 2.4 } });
            mapIcons(map, want).then(function (ok) {
              if (ok) {
                var img = cats.length ? ['concat', 'tm-', ['get', 'c']] : 'tm-';
                map.addLayer({ id: 'tm', type: 'symbol', source: 'tm', layout: { 'icon-image': img, 'icon-size': ['interpolate', ['linear'], ['zoom'], 1, .42, 6, .62, 10, .8], 'icon-allow-overlap': true,
                  'text-field': ['step', ['zoom'], '', 4.5, ['get', 'n']], 'text-font': ['Noto Sans Regular'], 'text-size': 11, 'text-offset': [0, 1.25], 'text-anchor': 'top', 'text-max-width': 9, 'text-optional': true },
                  paint: { 'text-color': '#06343c', 'text-halo-color': 'rgba(255,255,255,.95)', 'text-halo-width': 1.5 } });
              } else map.addLayer({ id: 'tm', type: 'circle', source: 'tm', paint: { 'circle-radius': ['interpolate', ['linear'], ['zoom'], 1, 4.5, 6, 8], 'circle-color': cats.length ? expr : defc, 'circle-stroke-color': '#fff', 'circle-stroke-width': 1.5 } });
            });
            var b = new maplibregl.LngLatBounds(); pts.forEach(function (p) { b.extend([p[2], p[1]]); });
            if (pts.length) map.fitBounds(b, { padding: 36, maxZoom: 6, duration: reuse ? 700 : 0 });
            box._map = map; box._pts = pts; box._on = on; try { box.dispatchEvent(new CustomEvent('dm:tm-ready', { bubbles: true })); } catch (e4) {}   /* 24.9.48: the discovery shell links list and map */
            H('mouseenter', 'tm', function () { map.getCanvas().style.cursor = 'pointer'; });
            H('mouseleave', 'tm', function () { map.getCanvas().style.cursor = ''; });
            H('click', 'tm', function (e) {
              var f = e.features && e.features[0]; if (!f) return; var q = f.properties;
              if (W.dmPreviewOpen) { W.dmPreviewOpen({ n: q.n, u: q.u, a: q.s, la: f.geometry.coordinates[1], lo: f.geometry.coordinates[0] }); return; }
              new maplibregl.Popup({ offset: 10, maxWidth: '260px' }).setLngLat(f.geometry.coordinates).setHTML('<b class="tmPn">' + String(q.n).replace(/</g, '&lt;') + '</b>' + (q.s ? '<small class="tmPs">' + String(q.s).replace(/</g, '&lt;') + '</small>' : '') + (q.ins == 1 ? '<small class="tmPin">In season now</small>' : '') + '<a class="tmPa" href="' + q.u + '">Open the guide →</a>').addTo(map);
            });
            el.classList.add('gl');
          });
        } catch (e) {}
      });
    }).catch(function () { box.classList.add('nomap'); });
  }
  W.dmTabMapNow = function (b) { tabMap(b); };
  function tabMaps() { each('.dmTabMap', function (b) { if (seen(b, 'tm')) return; lazy(b, function () { tabMap(b); }, '300px'); }); }
  function minis() { each('.dmMini', function (b) { if (seen(b, 'mm')) return; lazy(b, function () { mini(b); }, '500px'); }); }

  /* 3 – map page: one filter row in the panel for every activity, from Swim to Ice */
  function selRow() {
    var bar = D.getElementById('dmActBar'), f = D.getElementById('filters');
    if (!bar || !f || !f.parentNode) return;
    var box = D.getElementById('dmSel');
    if (!box) { box = D.createElement('div'); box.id = 'dmSel'; box.className = 'dmSel'; box.setAttribute('role', 'group'); box.setAttribute('aria-label', 'What to show on the map'); }
    /* 23.89: the map app keeps the swim options where they always were – in full, right under the map. We never move them
       (moving them made the app redraw the map, which looked like blinking). The options of the other activities sit in the same place. */
    if (box.previousElementSibling !== f) f.parentNode.insertBefore(box, f.nextSibling);
    box.classList.add('under');
    f.classList.remove('dmCollapsed');
    /* same left edge as the swim options (they start beside the list panel on wide screens) */
    if (f.offsetParent && f.parentNode) { var pl = f.getBoundingClientRect().left - f.parentNode.getBoundingClientRect().left + (parseFloat(getComputedStyle(f).paddingLeft) || 0); box.__pl = pl; }
    if (box.__pl != null) box.style.paddingLeft = Math.max(12, Math.round(box.__pl)) + 'px';
    ['dmActChips', 'dmActChipsMore'].forEach(function (id) { var e = D.getElementById(id); if (!e) return; if (e.parentNode !== box) box.appendChild(e); e.classList.remove('dmCollapsed'); });
  }
  /* location box: one tap selects the old place, so typing replaces it; a × clears it */
  function destBox() {
    each('#dest, #gateDest', function (inp) {
      if (inp.__dm) return; inp.__dm = 1;
      var sel = function () { setTimeout(function () { try { inp.select(); inp.setSelectionRange(0, inp.value.length); } catch (e) {} }, 0); };
      inp.addEventListener('focus', sel); inp.addEventListener('mouseup', function (e) { if (inp.__fresh) e.preventDefault(); inp.__fresh = false; });
      inp.addEventListener('pointerdown', function () { if (D.activeElement !== inp) inp.__fresh = true; });
      var x = D.createElement('button'); x.type = 'button'; x.className = 'dmClr'; x.setAttribute('aria-label', 'Clear the place'); x.textContent = '×';
      var wrap = D.createElement('span'); wrap.className = 'dmClrW'; inp.parentNode.insertBefore(wrap, inp); wrap.appendChild(inp); wrap.appendChild(x);
      var sync = function () { x.hidden = !inp.value; }; sync(); inp.addEventListener('input', sync); setInterval(sync, 800);
      x.addEventListener('click', function () { inp.value = ''; sync(); inp.focus(); inp.dispatchEvent(new Event('input', { bubbles: true })); });
    });
  }

  /* 4 – house-reef hotel list: picture, official star category and map position from OpenStreetMap */
  var OP = ['https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://overpass.kumi.systems/api/interpreter'];
  function overpass(q, i) {
    i = i || 0;
    return fetch(OP[i], { method: 'POST', body: 'data=' + encodeURIComponent(q) }).then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (j) { if (!j || !Array.isArray(j.elements) || j.remark) throw 0; return j; })
      .catch(function (e) { if (i + 1 < OP.length) return overpass(q, i + 1); throw e; });
  }
  var BOX = { mv: [[-1.0, 72.4, 7.3, 73.9]], eg: [[21.8, 32.2, 29.7, 35.3]], id: [[-11.5, 94.5, 6.5, 141.5]], ph: [[0.5, 98.5, 20.5, 127.5]], pac: [[-45, 140, 0, 180], [-25, -180, -10, -170]], car: [[7, -92, 28, -58]], eu: [[34, -11, 71.5, 33]] };
  var GEN = /^(the|resort|resorts|hotel|hotels|and|&|spa|island|islands|maldives|private|villas|beach|by|at|dive|lodge|of|a|de|la|le|el)$/i;
  function key(n) {
    var w = n.replace(/[^\p{L}\p{N} ]+/gu, ' ').split(/\s+/).filter(Boolean), k = w.filter(function (x) { return !GEN.test(x); });
    return (k.length ? k.slice(0, 2) : w.slice(0, 2)).join(' ');
  }
  function rx(s) { return s.replace(/[.*+?^${}()|[\]\\"]/g, '\\$&'); }
  function fold(s) { return String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }
  function stars(n) { n = parseFloat(n); if (!(n >= 1 && n <= 7)) return ''; var f = Math.floor(n), lv = n >= 5 ? ['$$$$', 'luxury'] : n >= 4 ? ['$$$', 'upscale'] : n >= 3 ? ['$$', 'mid-range'] : ['$', 'budget']; return '<span class="hrSt" title="Official category ' + n + ' stars, as mapped in OpenStreetMap">' + '★★★★★★★'.slice(0, f) + (n > f ? '½' : '') + ' <small>category</small></span><span class="hrPr" title="Price level estimated from the official star category – not a quoted room price">' + lv[0] + ' <small>' + lv[1] + ' (est. from stars)</small></span>'; }
  function imgOf(t) {
    var c = t.wikimedia_commons || '';
    if (/^File:/i.test(c)) return 'https://commons.wikimedia.org/wiki/Special:FilePath/' + encodeURIComponent(c.replace(/^File:/i, '')) + '?width=160';
    var im = t.image || '';
    if (/^https:\/\/commons\.wikimedia\.org\/wiki\/File:/i.test(im)) return 'https://commons.wikimedia.org/wiki/Special:FilePath/' + im.split('File:')[1] + '?width=160';
    if (/^https:\/\/upload\.wikimedia\.org\//i.test(im)) return im;
    return '';
  }
  function commonsNear(la, lo) {
    var k = 'dm_hrc_' + la.toFixed(3) + ',' + lo.toFixed(3), c = null;
    try { c = JSON.parse(sessionStorage.getItem(k) || 'null'); } catch (e) {}
    if (c) return Promise.resolve(c);
    var u = 'https://commons.wikimedia.org/w/api.php?action=query&format=json&origin=*&prop=imageinfo&iiprop=url|extmetadata|mime|size&iiurlwidth=160&iiextmetadatafilter=Artist|LicenseShortName&generator=geosearch&ggsnamespace=6&ggslimit=20&ggsradius=1500&ggscoord=' + la + '|' + lo;
    return fetch(u).then(function (r) { return r.json(); }).then(function (j) {
      var ps = j.query && j.query.pages ? Object.keys(j.query.pages).map(function (k) { return j.query.pages[k]; }) : [], best = null;
      ps.forEach(function (p) { var ii = p.imageinfo && p.imageinfo[0]; if (!ii || ii.mime !== 'image/jpeg' || ii.width < 600 || /map|logo|plan|chart|diagram|sign/i.test(p.title)) return; if (!best || ii.width > best.w) best = { src: ii.thumburl, w: ii.width, page: ii.descriptionurl, by: ((ii.extmetadata || {}).Artist || {}).value || '', lic: ((ii.extmetadata || {}).LicenseShortName || {}).value || '' }; });
      if (best) { var d = D.createElement('div'); d.innerHTML = best.by; best.by = (d.textContent || '').trim().slice(0, 80); }
      try { sessionStorage.setItem(k, JSON.stringify(best)); } catch (e) {}
      return best;
    });
  }
  /* 24.9.67: resort photos from the audited photo search (title must match, free licence, no maps or logos) */
  function tourPh(q, la, lo) {
    return new Promise(function (res) {
      var go = function () { if (!W.dmTourPhoto) return res(null); W.dmTourPhoto(q, 800, la != null ? (+la).toFixed(4) + '|' + (+lo).toFixed(4) : '').then(res, function () { res(null); }); };
      if (W.dmTourPhoto) return go(); var sc = D.getElementById('dmTourJs'); if (!sc) { sc = D.createElement('script'); sc.id = 'dmTourJs'; sc.src = '/dm-tour.js?v=' + (W.DM_TOUR_V || '0'); D.head.appendChild(sc); } sc.addEventListener('load', go); setTimeout(function () { if (!W.dmTourPhoto) res(null); }, 8000);
    });
  }
  function hotels() {
    var secs = D.querySelectorAll('section.hrR[data-r]'); if (!secs.length) return;
    each('ul.hrL > li', function (li) {
      if (seen(li, 'h')) return;
      var p = D.createElement('span'); p.className = 'hrPic'; p.innerHTML = '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-palm"/></svg>'; li.insertBefore(p, li.firstChild);
      var x = D.createElement('span'); x.className = 'hrX'; li.appendChild(x);
    });
    [].forEach.call(secs, function (sec) {
      lazy(sec, function () {
        var r = sec.dataset.r, bx = BOX[r]; if (!bx) return;
        var lis = [].slice.call(sec.querySelectorAll('ul.hrL > li')); if (!lis.length) return;
        var names = lis.map(function (li) { return (li.querySelector('b') || {}).textContent || ''; });
        var keys = names.map(key), ck = 'dm_hr_' + r + '_' + keys.length, cache = null;
        try { cache = JSON.parse(localStorage.getItem(ck) || 'null'); if (cache && Date.now() - cache.t > 7 * 864e5) cache = null; } catch (e) {}
        var re = keys.map(rx).join('|');
        var q = '[out:json][timeout:25];(' + bx.map(function (b) { return 'nwr["tourism"]["name"~"' + re + '",i](' + b.join(',') + ');'; }).join('') + ');out center tags 400;';
        (cache ? Promise.resolve(cache.e) : overpass(q).then(function (j) {
          var e = j.elements.map(function (e) { var t = e.tags || {}; return { n: t.name || '', t: t.tourism || '', s: t.stars || '', i: imgOf(t), w: t.website || t['contact:website'] || '', la: e.lat != null ? e.lat : e.center && e.center.lat, lo: e.lon != null ? e.lon : e.center && e.center.lon, id: e.type + '/' + e.id }; });
          try { localStorage.setItem(ck, JSON.stringify({ t: Date.now(), e: e })); } catch (er) {}
          return e;
        })).then(function (els) {
          var nf = 0;
          lis.forEach(function (li, i) {
            var k = fold(keys[i]); if (!k) return;
            var full = fold(names[i]).replace(/[^a-z0-9 ]+/g, ' ').replace(/\s+/g, ' ').trim(), nn = function (x) { return fold(x).replace(/[^a-z0-9 ]+/g, ' ').replace(/\s+/g, ' ').trim(); };
            /* exact property only: the OSM name must equal the listed name or one must start with the other – no partial-word guesses */
            var cand = els.filter(function (e) { var n = nn(e.n); return n && (n === full || (n.indexOf(full) === 0 && full.length > 8) || (full.indexOf(n) === 0 && n.length > 10)) && /hotel|resort|guest_house|apartment/.test(e.t) && isFinite(e.la) && isFinite(e.lo); });
            cand.sort(function (a, b) { var sa = (/hotel|resort/.test(a.t) ? 2 : 0) + (a.s ? 2 : 0) + (a.i ? 1 : 0), sb = (/hotel|resort/.test(b.t) ? 2 : 0) + (b.s ? 2 : 0) + (b.i ? 1 : 0); return sb - sa; });
            var e = cand[0], x = li.querySelector('.hrX'), p = li.querySelector('.hrPic');
            if (!e && p && !p.classList.contains('on')) lazy(li, function () { tourPh(names[i]).then(function (v) { if (v && v.src) { var im = new Image(); im.alt = ''; im.onload = function () { p.innerHTML = ''; p.appendChild(im); p.classList.add('on'); p.title = 'Photo: ' + (v.by || '') + ' · Wikimedia Commons'; }; im.src = v.src; } }).catch(function () {}); }, '200px');
            if (!e || !x) return; nf++;
            x.innerHTML = (e.s ? stars(e.s) : '') + '<a class="hrMap" href="/spots?lat=' + (+e.la).toFixed(5) + '&lon=' + (+e.lo).toFixed(5) + '&name=' + encodeURIComponent(names[i]) + '">Map</a>' + '<a class="hrMap" href="https://www.openstreetmap.org/' + e.id + '" target="_blank" rel="noopener" title="Position and details from OpenStreetMap">OSM</a>';
            li.dataset.la = e.la; li.dataset.lo = e.lo;
            var put = function (src, cap) { if (!src || !p) return; var keep = p.innerHTML, im = new Image(); im.alt = ''; im.decoding = 'async'; im.onload = function () { p.innerHTML = ''; p.appendChild(im); p.title = cap || ''; p.classList.add('on'); }; im.onerror = function () { p.innerHTML = keep; }; im.src = src; };
            if (e.i) put(e.i, 'Photo: Wikimedia Commons (linked in OpenStreetMap)');
            else lazy(li, function () { tourPh(names[i], e.la, e.lo).then(function (v) { if (v && v.src) return put(v.src, 'Photo: ' + (v.by || '') + (v.lic ? ' · ' + v.lic : '') + ' · Wikimedia Commons'); return commonsNear(+e.la, +e.lo).then(function (b) { if (b) put(b.src, 'Photo taken near the resort: ' + b.by + ' · ' + b.lic + ' · Wikimedia Commons'); }); }).catch(function () {}); }, '200px');
          });
          var st = sec.querySelector('.hrStat'); if (!st) { st = D.createElement('p'); st.className = 'hrStat'; var ul = sec.querySelector('ul.hrL'); ul.parentNode.insertBefore(st, ul); }
          st.textContent = nf + ' of ' + lis.length + ' found on OpenStreetMap: position, and the official star category where it is mapped.';
        }).catch(function () {});
      }, '600px');
    });
  }


  /* 5 – map list: Directions and Share do their own job (they used to open the place card like "Open") */
  function spotOf(card) {
    var id = card && card.getAttribute('data-card-id'), r = null;
    try { var st = typeof state !== 'undefined' ? state : W.state; (st && st.results || []).some(function (x) { if (x && x.id === id) { r = x; return true; } }); } catch (e) {}
    var nm = card ? ((card.querySelector('.resultName') || {}).textContent || '').replace(/\s*·.*$/, '').trim() : '';
    return { name: (r && r.name) || nm, la: r ? +r.lat : NaN, lo: r ? +r.lon : NaN };
  }
  function act(btn) {
    var card = btn.closest('.result'), s = spotOf(card), ok = isFinite(s.la) && isFinite(s.lo) && Math.abs(s.la) <= 90 && Math.abs(s.lo) <= 180 && !(s.la === 0 && s.lo === 0);
    if (btn.classList.contains('dm-dir-btn')) {
      W.open('https://www.google.com/maps/dir/?api=1&destination=' + (ok ? s.la.toFixed(5) + ',' + s.lo.toFixed(5) : encodeURIComponent(s.name)), '_blank', 'noopener');
    } else {
      var url = location.origin + '/spots' + (ok ? '?lat=' + s.la.toFixed(5) + '&lon=' + s.lo.toFixed(5) + '&name=' + encodeURIComponent(s.name) : '');
      var text = s.name + ' – found on DipMapper';
      if (navigator.share) navigator.share({ title: s.name, text: text, url: url }).catch(function () {});
      else if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text + ' ' + url).then(function () { btn.querySelector('.lab') && (btn.querySelector('.lab').textContent = 'Link copied'); setTimeout(function () { var l = btn.querySelector('.lab'); if (l) l.textContent = 'Share'; }, 1800); }).catch(function () {});
    }
  }
  ['pointerdown', 'pointerup', 'mousedown', 'mouseup', 'touchstart', 'touchend', 'click'].forEach(function (ev) {
    W.addEventListener(ev, function (e) {
      var b = e.target && e.target.closest && e.target.closest('.result .dm-dir-btn, .result .dm-share-btn'); if (!b) return;
      e.stopPropagation(); if (e.stopImmediatePropagation) e.stopImmediatePropagation();
      if (ev === 'click') { e.preventDefault(); act(b); }
    }, { capture: true, passive: ev.indexOf('touch') === 0 });
  });


  /* 6 – fishing weather: three days of forecast and what it means for the fish on this water (rules of thumb) */
  var GN = { trout: 'Trout, char, grayling', salmon: 'Salmon and sea trout', pred: 'Pike, perch, zander, bass', carp: 'Carp and other cyprinids', night: 'Catfish, eel, burbot', pelagic: 'Offshore predators', coastal: 'Bass and inshore fish', bottom: 'Cod, snapper, flatfish', flats: 'Bonefish, permit, tarpon' };
  function dir(d) { return ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'][Math.round(((d % 360) + 360) % 360 / 45) % 8]; }
  function advise(g, c) {
    var t = c.t, w = c.w, cl = c.cl, dp = c.dp, rn = c.rn, out = [], sc = 0;
    if (w > 45) { out.push('Strong wind – unsafe on open water; fish sheltered banks or wait.'); sc -= 2; }
    if (g === 'trout') {
      if (cl > 60 && w < 30) { out.push('Grey sky with a ripple – fish rise more freely; try dry flies or a small spinner higher in the water.'); sc++; }
      if (cl < 25 && w < 10) { out.push('Bright and calm – fish shade and depth with fine leaders and small natural patterns.'); sc--; }
      if (rn > 4) { out.push('Rain on the way – a small rise colours the water; bigger, darker nymphs or a worm where allowed.'); }
      if (t > 24) { out.push('Warm – fish early and late, and release fish quickly.'); sc--; }
      if (t < 4) { out.push('Cold – slow nymphs near the bottom in the warmest hours.'); }
    } else if (g === 'salmon') {
      if (rn > 6) { out.push('Rain could lift the river – fish run on the rise; fish the falling, clearing water after it.'); sc++; }
      if (rn < 1 && cl < 30) { out.push('Dry and bright – low water makes fish lie still; dawn and dusk with small flies.'); sc--; }
      if (cl > 60) { out.push('Dull light helps – fish more boldly through the day.'); sc++; }
    } else if (g === 'pred') {
      if (dp < -3) { out.push('Pressure falling – predators often feed hard before the front; cover water fast.'); sc += 2; }
      if (dp > 4 && cl < 30) { out.push('Rising pressure and a clear sky after a front – slow down, fish cover and bottom with finesse baits.'); sc -= 2; }
      if (w >= 10 && w <= 35) { out.push('Wind blowing onto a shore pushes baitfish there – fish the windward bank and points.'); sc++; }
      if (cl > 70) { out.push('Overcast – good for zander and walleye in daylight too.'); sc++; }
      if (t < 5) { out.push('Cold – slow jigging, long pauses, deep water.'); }
    } else if (g === 'carp') {
      if (t >= 15 && t <= 28 && Math.abs(dp) < 4) { out.push('Warm and stable – carp and tench feed well; bait a spot little and often.'); sc += 2; }
      if (dp > 4) { out.push('After a front – less bait and small bright hook baits.'); sc--; }
      if (t < 8) { out.push('Cold – they feed little; short sessions on the mildest afternoon.'); sc -= 2; }
      if (w > 12) { out.push('Follow the wind – fish the bank it blows onto.'); sc++; }
    } else if (g === 'night') {
      if (t > 18 && cl > 50) { out.push('Warm, cloudy nights are prime time for catfish and eel.'); sc += 2; }
      if (t < 6) { out.push('Cold dark nights suit burbot where the season allows; catfish and eel are slow.'); }
      if (rn > 5) { out.push('A rising, coloured river after rain often brings a feeding spree – stay safe on the bank.'); sc++; }
    } else if (g === 'coastal') {
      if (w >= 15 && w <= 35) { out.push('A moderate onshore wind stirs the surf – fish close in with heavier lures or bait.'); sc++; }
      if (w < 8 && cl < 30) { out.push('Calm and clear – dawn, dusk and night with slim lures.'); }
      if (rn > 10) { out.push('Heavy rain colours river mouths – fish the edge of the plume.'); }
    } else if (g === 'bottom') {
      if (w > 30) { out.push('Rough sea – boats may stay in; from the shore a stirred-up sea brings fish close.'); }
      else { out.push('Workable sea – match your weight to the tide so you stay on the bottom.'); sc++; }
    } else if (g === 'pelagic') {
      if (w > 30) { out.push('Too much wind for most offshore trips – the skipper decides.'); sc -= 2; }
      else if (w > 8) { out.push('A light chop – good trolling and popping conditions.'); sc++; }
      else { out.push('Glassy sea – lighter leaders and smaller lures for wary fish.'); }
    } else if (g === 'flats') {
      if (cl > 60) { out.push('Clouds make sight fishing hard – fish edges and channels.'); sc--; }
      if (cl < 40 && w < 20) { out.push('Sun and a light breeze – good spotting conditions.'); sc++; }
    }
    if (!out.length) out.push('Nothing unusual in the forecast – fish the usual times and places for this species.');
    return { sc: sc, out: out };
  }
  function pT(t, off) { t = String(t || ''); return /Z$|[+-]\d\d:\d\d$/.test(t) ? Date.parse(t) : Date.parse(t + 'Z') - off; }
  function fishWx(box) {
    var la = +box.dataset.la, lo = +box.dataset.lo, gs = (box.dataset.g || '').split(',').filter(function (x) { return GN[x]; }), body = box.querySelector('.fwxB');
    if (!body || !isFinite(la) || !isFinite(lo) || Math.abs(la) > 90 || Math.abs(lo) > 180 || (la === 0 && lo === 0)) { box.hidden = true; return; }
    var u = 'https://api.open-meteo.com/v1/forecast?latitude=' + la.toFixed(3) + '&longitude=' + lo.toFixed(3) + '&hourly=temperature_2m,pressure_msl,wind_speed_10m,wind_gusts_10m,wind_direction_10m,cloud_cover,precipitation&timezone=auto&forecast_days=3';
    fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) {
      var h = j.hourly; if (!h || !h.time || !h.time.length) throw 0;
      var now = Date.now(), i0 = 0, off = (j.utc_offset_seconds || 0) * 1000; for (var i = 0; i < h.time.length; i++) { if (pT(h.time[i], off) <= now) i0 = i; }
      var c = { t: h.temperature_2m[i0], w: h.wind_speed_10m[i0], gu: h.wind_gusts_10m[i0], wd: h.wind_direction_10m[i0], cl: h.cloud_cover[i0], p: h.pressure_msl[i0], dp: h.pressure_msl[Math.min(i0 + 24, h.time.length - 1)] - h.pressure_msl[i0], rn: 0 };
      for (var k = i0; k < Math.min(i0 + 24, h.time.length); k++) c.rn += h.precipitation[k] || 0;
      var days = [], dIdx = {}, dOrd = []; h.time.forEach(function (t, i) { var k = new Date(pT(t, off) + off).toISOString().slice(0, 10); if (!dIdx[k]) { dIdx[k] = []; dOrd.push(k); } dIdx[k].push(i); });
      var today = new Date(now + off).toISOString().slice(0, 10); dOrd = dOrd.filter(function (k) { return k >= today && dIdx[k].length >= 4; }).slice(0, 3);
      for (var d = 0; d < dOrd.length; d++) { var ix = dIdx[dOrd[d]], a = ix[0]; var sl = function (arr) { return ix.map(function (q) { return arr[q]; }).filter(function (x) { return x != null; }); };
        var tt = sl(h.temperature_2m), ww = sl(h.wind_speed_10m), pp = sl(h.precipitation), cc = sl(h.cloud_cover), pr = sl(h.pressure_msl);
        days.push({ d: new Date(dOrd[d] + 'T12:00Z').toLocaleDateString([], { weekday: 'short', day: 'numeric', timeZone: 'UTC' }), lo: Math.min.apply(0, tt), hi: Math.max.apply(0, tt), w: Math.max.apply(0, ww), r: pp.reduce(function (x, y) { return x + y; }, 0), c: cc.reduce(function (x, y) { return x + y; }, 0) / cc.length, pt: pr[pr.length - 1] - pr[0] }); }
      var trend = c.dp < -3 ? 'falling' : c.dp > 3 ? 'rising' : 'steady';
      var html = '<div class="fwxNow"><div><b>' + Math.round(c.t) + ' °C</b><small>air now</small></div><div><b>' + Math.round(c.w) + ' km/h ' + dir(c.wd) + '</b><small>wind, gusts ' + Math.round(c.gu) + '</small></div><div><b>' + Math.round(c.p) + ' hPa</b><small>pressure, ' + trend + ' (' + (c.dp > 0 ? '+' : '') + c.dp.toFixed(1) + ' in 24 h)</small></div><div><b>' + Math.round(c.cl) + ' %</b><small>cloud</small></div><div><b>' + c.rn.toFixed(1) + ' mm</b><small>rain next 24 h</small></div></div>';
      html += '<div class="fwxDays">' + days.map(function (x) { return '<div><b>' + esc(x.d) + '</b><span>' + Math.round(x.lo) + '–' + Math.round(x.hi) + ' °C</span><span>wind to ' + Math.round(x.w) + ' km/h</span><span>' + x.r.toFixed(1) + ' mm rain</span><span>' + Math.round(x.c) + ' % cloud</span><span>pressure ' + (x.pt < -2 ? 'falling' : x.pt > 2 ? 'rising' : 'steady') + '</span></div>'; }).join('') + '</div>';
      if (gs.length) html += '<div class="fwxAdv">' + gs.map(function (g) { var a = advise(g, c), lv = a.sc >= 2 ? ['good', 'Good chances'] : a.sc <= -2 ? ['hard', 'Hard going'] : ['fair', 'Fair chances']; return '<div class="fwxA ' + lv[0] + '"><h3>' + esc(GN[g]) + ' <span>' + lv[1] + '</span></h3><ul>' + a.out.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul></div>'; }).join('') + '</div>';
      html += '<p class="fwxNote">Forecast: MET Norway (CC BY 4.0), for the map point of this water. The chances are rules of thumb from angling practice, not a catch forecast – rules, permits and your own safety come first.</p>';
      body.innerHTML = html;
    }).catch(function () { body.innerHTML = '<p class="fwxNote">The weather service did not answer right now – try again later. No values are guessed.</p>'; });
  }
  function fishWxAll() { each('.dmFishWx', function (b) { if (seen(b, 'fw')) return; lazy(b, function () { fishWx(b); }, '300px'); }); }
  D.addEventListener('dm:water', function () {
    var b = D.getElementById('fWxSel'), sel = D.getElementById('fWater'), w = sel && W.DM_FISH && DM_FISH.waters[+sel.value];
    if (!b || !w || sel.value === '') return;
    var txt = ((w.rows || []).map(function (r) { return r[0]; }).join(' ') + ' ' + w.name).toLowerCase(), gs = [];
    [['trout', /trout|char|grayling|whitefish|äsche|forelle|felchen/], ['salmon', /salmon|sea trout|steelhead/], ['pred', /pike|perch|zander|walleye|bass|hecht|barsch/], ['carp', /carp|tench|bream|roach|chub|barbel/], ['night', /catfish|eel|burbot|wels|aal|quappe/], ['coastal', /sea bass|bass|mullet|garfish|mackerel/], ['bottom', /cod|pollack|saithe|plaice|flounder|ling|halibut|snapper|bream/]].forEach(function (x) { if (x[1].test(txt)) gs.push(x[0]); });
    if (!gs.length) gs = ['trout', 'pred'];
    b.dataset.la = w.la; b.dataset.lo = w.lo; b.dataset.g = gs.join(','); b.hidden = false; var h = b.querySelector('h2 span'); if (h) h.textContent = ' – ' + w.name;
    b.querySelector('.fwxB').innerHTML = '<p class="fwxNote">Loading the forecast…</p>'; fishWx(b);
  });


  /* 24.9.31 – no page may read like a link list: every card list gets a map, and every card without a photo gets its own
     picture strip (locator, activity icon and a mini chart from the card's own facts). Built from what the page already
     says – nothing is invented, nothing is fetched from third parties. */
  var MRX = [['jan', 0], ['feb', 1], ['mar', 2], ['apr', 3], ['may', 4], ['jun', 5], ['jul', 6], ['aug', 7], ['sep', 8], ['oct', 9], ['nov', 10], ['dec', 11]];
  function monIdx(w) { w = w.toLowerCase().slice(0, 3); for (var i = 0; i < 12; i++) if (MRX[i][0] === w) return i; return -1; }
  function seasonMonths(t) {
    if (!t) return null; t = t.toLowerCase();
    if (/year[- ]round|all months|all year|ganzjährig|every month/.test(t)) return [0,1,2,3,4,5,6,7,8,9,10,11];
    var on = {}, any = false, re = /(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?(?:\s*(?:\d{1,2}\s*)?(?:–|-|to|until|bis)\s*(?:\d{1,2}\s+)?(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*)?/g, m;
    while ((m = re.exec(t))) { var a = monIdx(m[1]), b = m[2] ? monIdx(m[2]) : a; if (a < 0 || b < 0) continue; any = true; for (var k = 0, i = a; k < 12; k++, i = (i + 1) % 12) { on[i] = 1; if (i === b) break; } }
    return any ? Object.keys(on).map(Number) : null;
  }
  function cardLL(c) {
    var a = c.querySelector('a[href*="lat="][href*="lon="]'), m;
    if (a && (m = /[?&]lat=(-?[\d.]+)&(?:amp;)?lon=(-?[\d.]+)/.exec(a.getAttribute('href')))) return [+m[1], +m[2]];
    a = c.querySelector('a[href*="destination="]');
    if (a && (m = /destination=(-?[\d.]+),(-?[\d.]+)/.exec(a.getAttribute('href')))) return [+m[1], +m[2]];
    if (c.dataset.la && c.dataset.lo) return [+c.dataset.la, +c.dataset.lo];
    return null;
  }
  var ACT = [[/kite/i, 'surf', '#c2410c'], [/wing|windsurf/i, 'wind', '#7c3aed'], [/surf/i, 'surf', '#0369a1'], [/sail|yacht|regatta/i, 'boat', '#1d4ed8'], [/sup\b|paddle|stand.?up/i, 'kayak', '#0f766e'], [/kayak|canoe|rowing/i, 'kayak', '#0f766e'],
    [/dive|diving|scuba|freediv|snorkel/i, 'coral', '#be185d'], [/boat|pedal|motorboat|ferry|cruise/i, 'ship', '#1e40af'], [/fish|angl/i, 'fish', '#047857'], [/ice|skat|frozen/i, 'snow', '#0e7490'],
    [/waterfall/i, 'river', '#0369a1'], [/hot spring|thermal|spa|sauna/i, 'spa', '#b45309'], [/spring/i, 'drop', '#0891b2'], [/lagoon|cove|bay|beach/i, 'beach', '#d97706'], [/reservoir|lake/i, 'wave', '#0b6e7f'], [/river/i, 'river', '#0369a1'], [/swim|bath|pool|badi/i, 'swim', '#0b6e7f']];
  function actOf(t) { for (var i = 0; i < ACT.length; i++) if (ACT[i][0].test(t)) return ACT[i]; return [null, 'pin', '#0b6e7f']; }
  var DTI = { 'season': 'calendar', 'opening': 'calendar', 'address': 'pin', 'where': 'pin', 'getting there': 'compass', 'public transport': 'compass', 'parking': 'locate', 'access': 'shield', 'entry': 'tag', 'price': 'tag', 'operator': 'flag', 'setting': 'leaf', 'phone': 'phone', 'e-mail': 'mail', 'requirements': 'check', 'plan around': 'alert', 'sources': 'book' };
  /* 24.9.41 – real mini-maps: coastlines from Natural Earth (public domain), the place as a dot, neighbours as small dots */
  function realMini(la, lo, col, others, label, span) {
    span = span || 14; var w = span * 1.5, h = span, x0 = lo - w / 2, y0 = -la - h / 2;
    var od = (others || []).filter(function (q) { return Math.abs(q.lo - lo) < w / 2 && Math.abs(q.la - la) < h / 2; }).slice(0, 40).map(function (q) { return '<circle cx="' + q.lo.toFixed(2) + '" cy="' + (-q.la).toFixed(2) + '" r="' + (span / 60).toFixed(2) + '" fill="#5d7f86"/>'; }).join('');
    var r = span / 28;
    return '<svg class="dmCvLoc dmRealMini" viewBox="' + x0.toFixed(2) + ' ' + y0.toFixed(2) + ' ' + w.toFixed(2) + ' ' + h.toFixed(2) + '" preserveAspectRatio="xMidYMid slice" role="img" aria-label="' + esc(label || 'Map') + '"><rect x="' + x0.toFixed(2) + '" y="' + y0.toFixed(2) + '" width="' + w.toFixed(2) + '" height="' + h.toFixed(2) + '" fill="#cfe6ee"/><use href="/img/land-110m.svg#l" fill="#e9efe2" stroke="#a9c2b0" stroke-width="' + (span / 220).toFixed(3) + '"/>' + od +
      '<circle cx="' + lo.toFixed(2) + '" cy="' + (-la).toFixed(2) + '" r="' + (r * 2.2).toFixed(2) + '" fill="' + col + '" opacity=".22"/><circle cx="' + lo.toFixed(2) + '" cy="' + (-la).toFixed(2) + '" r="' + r.toFixed(2) + '" fill="' + col + '" stroke="#fff" stroke-width="' + (r / 2.5).toFixed(2) + '"/></svg>';
  }
  function vizCards() {
    var main = D.querySelector('main') || D.body; if (!main) return;  /* runs again later: a card whose photo the credit guard removed gets a strip then */
    var cards = [].slice.call(main.querySelectorAll('article')).filter(function (c) { return !c.closest('.prG,#prG,#prG1,.dmTabMap,.gxP,nav,footer') && cardLL(c); });
    if (!cards.length) return;
    var P = cards.map(function (c) { var ll = cardLL(c), h = c.querySelector('h2,h3'), n = h ? (h.childNodes[h.childNodes.length > 1 && h.firstChild.nodeName === 'SPAN' ? 1 : 0].textContent || h.textContent).trim() : ''; return { c: c, la: ll[0], lo: ll[1], n: n.replace(/\s*Verified$/, '') }; });
    var la0 = Math.min.apply(null, P.map(function (p) { return p.la; })), la1 = Math.max.apply(null, P.map(function (p) { return p.la; })), lo0 = Math.min.apply(null, P.map(function (p) { return p.lo; })), lo1 = Math.max.apply(null, P.map(function (p) { return p.lo; }));
    var sp = Math.max(la1 - la0, (lo1 - lo0) * Math.cos((la0 + la1) / 2 * Math.PI / 180), 0.02), cla = (la0 + la1) / 2, clo = (lo0 + lo1) / 2, kx = Math.cos(cla * Math.PI / 180);
    function xy(p) { return [32 + 26 * ((p.lo - clo) * kx) / (sp / 2 || 1), 32 - 26 * (p.la - cla) / (sp / 2 || 1)]; }
    /* a) one map above the list when the page has none */
    var hasMap = main.querySelector('.dmTabMap,.dmLeadMap,.dmOsm,.dmMini,.maplibregl-map,#map,.tmMap');
    if (!hasMap && P.length >= 2) {
      var cats = {}, pts = P.map(function (p, i) {
        if (!p.c.id) p.c.id = 'dmc' + i;
        var k = ((p.c.querySelector('.kind') || {}).textContent || '').split('·')[0].trim().toLowerCase() || 'place', a = actOf(p.n + ' ' + ((p.c.querySelector('.kind') || {}).textContent || '') + ' ' + D.title);
        if (!cats[k]) cats[k] = [k, k.charAt(0).toUpperCase() + k.slice(1), a[2], a[1]];
        return [p.n, p.la, p.lo, '#' + p.c.id, k, ((p.c.querySelector('.kind') || {}).textContent || '').trim()];
      });
      var first = P[0].c.closest('section') || P[0].c, box = D.createElement('section');
      box.className = 'dmTabMap dmAuto'; box.setAttribute('aria-label', 'Map of the places on this page');
      box.innerHTML = '<div class="tmHd"><h2><svg class="ic" aria-hidden="true" focusable="false"><use href="/icons.svg#i-map"/></svg> On the map</h2><p>Every place on this page – tap a dot to jump to it.</p></div><div class="tmMap" role="region" aria-label="Map of the places on this page"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div>';
      box._j = { pts: pts, cats: Object.keys(cats).map(function (k) { return cats[k]; }), ic: actOf(D.title)[1], col: actOf(D.title)[2] };
      first.parentNode.insertBefore(box, first);
      if (!seen(box, 'tm')) tabMap(box);
    }
    /* b) a picture strip on every card that has no picture */
    P.forEach(function (p) {
      var c = p.c; if (c.dataset.nocv || c.querySelector('.dmCv') || [].some.call(c.querySelectorAll('img:not(.fl),picture,canvas'), function (x) { return x.isConnected && !x.hidden && x.style.display !== 'none'; }) || c.querySelector('svg:not(.ic):not(.dmCvLoc)')) return;
      var kind = ((c.querySelector('.kind') || {}).textContent || ''), a = actOf(p.n + ' ' + kind + ' ' + D.title), t = c.textContent, pt = xy(p);
      var loc = realMini(p.la, p.lo, a[2], P.filter(function (q) { return q !== p; }), 'Where it is');
      var dd = '', ms = null;
      [].forEach.call(c.querySelectorAll('dt'), function (x) { if (/season|opening|best|when/i.test(x.textContent) && !ms) { var v = x.nextElementSibling; ms = seasonMonths(v ? v.textContent : ''); } });
      var chart = '';
      if (ms && ms.length) {
        chart = '<span class="dmCvM" role="img" aria-label="Open or in season: ' + ms.map(function (i) { return MN[i]; }).join(', ') + '">' + MN.map(function (m, i) { return '<i class="' + (ms.indexOf(i) >= 0 ? 'on' : '') + (i === M ? ' now' : '') + '" style="--c:' + a[2] + '"><b>' + m.charAt(0) + '</b></i>'; }).join('') + '</span><small>' + (ms.indexOf(M) >= 0 ? 'In season now' : 'Not in season now') + '</small>';
      } else {
        var lg = /in (\d+) languages|(\d+) language editions/.exec(t), n1 = /one language|1 languages/.test(t) ? 1 : lg ? +(lg[1] || lg[2]) : 0;
        if (n1) { var lv = Math.min(5, Math.max(1, Math.round(Math.log(n1 + 1) / Math.log(60) * 5))); chart = '<span class="dmCvK" role="img" aria-label="Known in ' + n1 + ' Wikipedia language editions">' + [1, 2, 3, 4, 5].map(function (i) { return '<i class="' + (i <= lv ? 'on' : '') + '" style="--c:' + a[2] + '"></i>'; }).join('') + '</span><small>Known in ' + n1 + ' language' + (n1 > 1 ? 's' : '') + '</small>'; }
        else { chart = ''; }  /* 24.9.39: no filler text – the locator says where it is */
      }
      var strip = D.createElement('div'); strip.className = 'dmCv'; strip.style.setProperty('--c', a[2]);
      strip.innerHTML = loc + '<span class="dmCvI" aria-hidden="true"><svg class="ic"><use href="/icons.svg#i-' + a[1] + '"/></svg></span><span class="dmCvT">' + chart + '</span>';
      c.insertBefore(strip, c.firstChild);
    });
    /* c) icons for the fact labels */
    each('dt', function (x) { if (x.querySelector('svg')) return; var k = x.textContent.trim().toLowerCase(), ic = DTI[k]; if (ic) x.insertAdjacentHTML('afterbegin', '<svg class="ic dmDtI" aria-hidden="true" focusable="false"><use href="/icons.svg#i-' + ic + '"/></svg>'); }, main);
  }
  /* d) table columns with percentages get an inline bar (bathing-water tables and similar) */
  function vizTables() {
    each('main table', function (tb) {
      if (seen(tb, 'tb')) return;
      [].forEach.call(tb.querySelectorAll('tbody td'), function (td) { var m = /^\s*(\d{1,3})%\s*$/.exec(td.textContent); if (m && +m[1] <= 100) td.innerHTML = '<span class="dmTdB"><i style="width:' + m[1] + '%"></i></span>' + m[1] + '%'; });
    });
  }
  /* e) plain link-only lists become icon tiles */
  function vizLists() {
    each('main ul, main ol', function (u) {
      if (seen(u, 'ul') || u.className || u.closest('nav,footer,.dmFind,.prBar')) return;
      var li = [].slice.call(u.children); if (li.length < 4) return;
      if (D.getElementById('map') || D.querySelector('.gate,#resultsPanel')) return;
      var only = li.every(function (l) { var a = l.children.length === 1 && l.children[0].tagName === 'A' ? l.children[0] : null; return a && !a.children.length && a.textContent.trim() && l.textContent.trim().length - a.textContent.trim().length < 40; }); if (!only) return;
      u.classList.add('dmTiles');
      li.forEach(function (l) { var a = l.querySelector('a'), x = actOf(a.textContent + ' ' + a.getAttribute('href')); if (!a.querySelector('svg')) a.insertAdjacentHTML('afterbegin', '<span class="dmTiI" style="--c:' + x[2] + '"><svg class="ic" aria-hidden="true" focusable="false"><use href="/icons.svg#i-' + x[1] + '"/></svg></span>'); });
    });
  }
  /* 24.9.39 – cards that point to an experience get its facts from the catalogue: photo, place, season strip, score and a locator */
  var RICH = null, PREQ = null;
  function withPre(cb) { if (W.dmPre && W.dmPreKey) return cb(); if (!PREQ) { PREQ = []; var sc = D.createElement('script'); sc.src = '/dm-photos.js'; sc.defer = true; sc.onload = function () { var q = PREQ; PREQ = []; q.forEach(function (f) { if (W.dmPre) f(); }); }; D.head.appendChild(sc); } PREQ.push(cb); }
  function richPicks() {
    var main = D.querySelector('main'); if (!main) return;
    var cards = [].slice.call(main.querySelectorAll('article')).filter(function (c) { if (c.dataset.rp || c.closest('nav,footer,.gxP')) return false; var a = c.querySelector('h2 a[href],h3 a[href]'); return a && /^\/(?:p\/)?pick-([a-z0-9-]+)$/.test(a.getAttribute('href')); });
    if (!cards.length) return;
    (W.dmPicksP = W.dmPicksP || fetch('/picks.json').then(function (r) { if (!r.ok) throw Error('x'); return r.json(); }).catch(function (e) { W.dmPicksP = null; throw e; })).then(function (L) {
      if (!RICH) { RICH = {}; (L || []).forEach(function (p) { if (p && p.id) RICH[p.id] = p; }); }
      cards.forEach(function (c) {
        if (c.dataset.rp) return; c.dataset.rp = '1';
        var id = /pick-([a-z0-9-]+)$/.exec(c.querySelector('h2 a,h3 a').getAttribute('href'))[1], p = RICH[id] || RICH[id.replace(/^(p-)/, '')];
        if (!p || p.la == null) return;
        c.dataset.la = p.la; c.dataset.lo = p.lo;
        var ms = seasonMonths(p.se || ''), now = new Date().getMonth(), sc = Math.max(0, Math.min(100, +p.s || 0));
        var meta = D.createElement('div'); meta.className = 'dmRpM';
        meta.innerHTML = '<span class="dmRpK"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + actOf(p.a + ' ' + p.n)[1] + '"/></svg>' + esc(p.a || '') + '</span>' +
          (p.g || p.ar ? '<span class="dmRpW"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-pin"/></svg>' + esc(p.g || (p.ar + ', ' + p.c)) + '</span>' : '') +
          (sc ? '<span class="dmRpS" title="DipMapper score: how strongly sources and our checks back this experience"><b>' + sc + '</b>/100</span>' : '') +
          (ms ? '<span class="dmRpC" role="img" aria-label="Season: ' + esc(p.se) + '">' + MN.map(function (m, i) { return '<i class="' + (ms.indexOf(i) >= 0 ? 'on' : '') + (i === now ? ' now' : '') + '">' + m.charAt(0) + '</i>'; }).join('') + '</span>' : '');
        if (ms && W.dmSeasonVerdict) meta.insertAdjacentHTML('beforeend', W.dmSeasonVerdict(ms, now));
        var h = c.querySelector('h2,h3'); h.parentNode.insertBefore(meta, h.nextSibling);
        withPre(function () { W.dmPre(W.dmPreKey(p.n, p.la, p.lo)).then(function (list) {
          var x = (list || []).filter(function (y) { return !y.t || relT(c.dataset.pn, y.t); })[0]; if (!x || !/^https:\/\/upload\.wikimedia\.org\//.test(x.s || '') || !x.a || !x.l || c.querySelector('.dmRpF')) return;
          var f = D.createElement('figure'); f.className = 'dmRpF';
          f.innerHTML = '<img src="' + esc(x.s) + '" alt="' + esc(p.n) + '" loading="lazy" decoding="async" referrerpolicy="no-referrer"><figcaption class="dmCred">' + esc(x.a) + ' · ' + esc(x.l) + ' · <a href="' + esc(x.p) + '" target="_blank" rel="noopener">Commons</a></figcaption>';
          var strip = c.querySelector('.dmCv'); if (strip) strip.remove();
          c.insertBefore(f, c.firstChild);
        }).catch(function () {}); });
      });
      try { vizCards(); } catch (e) {}
    }).catch(function () {});
  }
  /* 24.9.39 – any card that names its place (data-pn + coordinates) gets the photo found in advance for it */
  /* 24.9.43: a card photo must carry a distinctive word of the place name in its file name */
  function relT(name, title) {
    var GEN = /^(the|and|with|from|park|water|beach|lake|river|sea|bay|island|indoor|outdoor|national|nature|reserve|spring|springs|thermal|bath|baths|pool|falls|waterfall|cave|coast|harbour|harbor|port|marina|boat|trip|tour|tours|cruise|ferry|centre|center|aquarium|museum|world|resort|hotel|club|grand|great|little|small|blue|green|white|black|north|south|east|west|saint|santa|playa|plage|praia|strand|lago|laguna|lagoon|see|lac|swim|swimming|diving|snorkelling|kayaking|rafting|whale|watching|dolphin|place|town|city|old|new|spot|view|point)$/;
    var f = function (t) { return String(t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' '); };
    var w = f(name).split(' ').filter(function (x) { return x.length >= 4 && !GEN.test(x); }), t = f(title);
    if (!w.length) { var a = f(name).split(' ').filter(function (x) { return x.length >= 4; }); return a.length > 0 && a.every(function (x) { return t.indexOf(x) >= 0; }); }
    return w.some(function (x) { return t.indexOf(x) >= 0 || (x.length > 6 && t.indexOf(x.slice(0, 6)) >= 0); });
  }

  /* 24.9.43 – the Wikipedia story of a place, when the nightly run has not baked it yet: a geotagged article within 10 km
     that carries a distinctive word of the place name; the intro is shown unchanged, marked and licensed (CC BY-SA 4.0). */
  function wikiStory() {
    each('section.dsr[data-n][data-la]', function (sec) {
      if (seen(sec, 'wk') || sec.querySelector('.dsrWp')) return;
      var st = sec.querySelector('.dsr-story'); if (!st) return;
      lazy(sec, function () {
        var nm = sec.getAttribute('data-n').split(/,| in | at | near /)[0], la = sec.getAttribute('data-la'), lo = sec.getAttribute('data-lo');
        var GEN = /^(the|and|with|from|near|park|parks|water|beach|beaches|lake|lakes|river|sea|bay|island|islands|indoor|outdoor|national|nature|reserve|spring|springs|thermal|bath|baths|pool|falls|waterfall|cave|caves|coast|harbour|harbor|port|marina|boat|boats|trip|tour|tours|cruise|cruises|ferry|centre|center|aquarium|museum|world|resort|hotel|club|grand|great|little|small|blue|green|white|black|north|south|east|west|saint|santa|playa|plage|praia|strand|lago|laguna|lagoon|see|lac|swim|swimming|diving|snorkelling|snorkeling|kayak|kayaking|rafting|whale|watching|dolphin|place|area|town|city|old|new|spot|site|view|point)$/;
        var f = function (t) { return String(t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' '); };
        var tk = f(nm).split(' ').filter(function (w) { return w.length >= 4 && !GEN.test(w); }); if (!tk.length) return;
        var A = 'https://en.wikipedia.org/w/api.php?format=json&origin=*&';
        fetch(A + 'action=query&list=geosearch&gsradius=10000&gslimit=30&gscoord=' + la + '|' + lo).then(function (r) { return r.json(); }).then(function (j) {
          var best = null;
          ((j.query && j.query.geosearch) || []).forEach(function (c) { var t = ' ' + f(c.title) + ' ', h = tk.filter(function (w) { return t.indexOf(' ' + w + ' ') >= 0 || (w.length > 6 && t.indexOf(w.slice(0, 6)) >= 0); }).length; if (h && (!best || h > best.h || (h === best.h && c.dist < best.d))) best = {h: h, d: c.dist, t: c.title}; });
          if (!best) return null;
          return fetch('https://en.wikipedia.org/api/rest_v1/page/summary/' + encodeURIComponent(best.t.replace(/ /g, '_'))).then(function (r) { return r.ok ? r.json() : null; });
        }).then(function (x) {
          if (!x || !x.extract || x.extract.length < 120 || sec.querySelector('.dsrWp')) return;
          var u = (x.content_urls && x.content_urls.desktop && x.content_urls.desktop.page) || ('https://en.wikipedia.org/wiki/' + encodeURIComponent(x.title));
          st.insertAdjacentHTML('beforeend', '<blockquote class="dsrWp" lang="en"><p>' + esc(x.extract) + '</p><footer>From Wikipedia, <a href="' + esc(u) + '" target="_blank" rel="noopener">“' + esc(x.title) + '”</a>, text unchanged, <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a></footer></blockquote>');
        }).catch(function () {});
      }, '600px');
    });
  }
  function prePhotoCards() {
    [].forEach.call(D.querySelectorAll('main [data-pn][data-la][data-lo]:not([data-pp])'), function (c) {
      c.dataset.pp = '1';
      withPre(function () { W.dmPre(W.dmPreKey(c.dataset.pn, +c.dataset.la, +c.dataset.lo)).then(function (list) {
        var x = (list || []).filter(function (y) { return !y.t || relT(c.dataset.pn, y.t); })[0]; if (!x || !/^https:\/\/upload\.wikimedia\.org\//.test(x.s || '') || !x.a || !x.l || c.querySelector('.dmRpF')) return;
        var f = D.createElement('figure'); f.className = 'dmRpF';
        f.innerHTML = '<img src="' + esc(x.s) + '" alt="' + esc(c.dataset.pn) + '" loading="lazy" decoding="async" referrerpolicy="no-referrer"><figcaption class="dmCred">' + esc(x.a) + ' · ' + esc(x.l) + (c.tagName === 'A' ? ' · Wikimedia Commons' : ' · <a href="' + esc(x.p) + '" target="_blank" rel="noopener">Commons</a>') + '</figcaption>';
        var strip = c.querySelector('.dmCv'); if (strip) strip.remove(); c.insertBefore(f, c.firstChild);
      }).catch(function () {}); });
    });
  }
  /* 24.9.40 – town lists by country: nearest country first (or in season now), a photo on every town and a mini-map per country */
  function eatTowns() {
    var secs = [].slice.call(D.querySelectorAll('section.eatC')); if (!secs.length || secs[0].dataset.done) return;
    var loc = null; try { loc = JSON.parse(localStorage.getItem('dm_loc') || 'null'); } catch (e) {}
    var la0 = loc && (+loc.la || +loc.lat), lo0 = loc && (+loc.lo || +loc.lon), now = new Date().getMonth(), MS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'];
    secs.forEach(function (sec) {
      sec.dataset.done = '1';
      var T = [].slice.call(sec.querySelectorAll('a[data-tla][data-tlo]')); if (!T.length) return;
      var la = 0, lo = 0, inS = 0; T.forEach(function (a) { la += +a.dataset.tla; lo += +a.dataset.tlo; var b = (a.querySelector('.eatB') || {}).textContent || ''; if (b.toLowerCase().indexOf(MS[now]) >= 0) inS++; });
      la /= T.length; lo /= T.length; sec._d = isFinite(la0) && isFinite(lo0) && la0 ? Math.hypot(la - la0, (lo - lo0) * Math.cos(la * Math.PI / 180)) : null; sec._s = inS;
      /* photos: the town pages' own pictures, found in advance */
      T.forEach(function (a) { a.dataset.pn = a.dataset.tn; a.dataset.la = a.dataset.tla; a.dataset.lo = a.dataset.tlo; });
      /* mini-map: the towns of this country, placed relative to each other */
      var a0 = Math.min.apply(null, T.map(function (a) { return +a.dataset.tla; })), a1 = Math.max.apply(null, T.map(function (a) { return +a.dataset.tla; })), b0 = Math.min.apply(null, T.map(function (a) { return +a.dataset.tlo; })), b1 = Math.max.apply(null, T.map(function (a) { return +a.dataset.tlo; }));
      var k = Math.cos((a0 + a1) / 2 * Math.PI / 180), sp = Math.max(a1 - a0, (b1 - b0) * k, 0.3), W = 300, H = 160;
      function xy(a) { return [W / 2 + (W / 2 - 30) * ((+a.dataset.tlo - (b0 + b1) / 2) * k) / (sp / 2), H / 2 - (H / 2 - 22) * (+a.dataset.tla - (a0 + a1) / 2) / (sp / 2)]; }
      var dots = T.map(function (a) { var p = xy(a); return '<a href="' + esc(a.getAttribute('href')) + '"><circle cx="' + p[0].toFixed(1) + '" cy="' + p[1].toFixed(1) + '" r="6" fill="#0e7490" stroke="#fff" stroke-width="2"/><text x="' + (p[0] + 9).toFixed(1) + '" y="' + (p[1] + 4).toFixed(1) + '" font-size="11" font-weight="700" fill="#06343c">' + esc(a.dataset.tn) + '</text></a>'; }).join('');
      if (T.length < 2) return;
      var fig = D.createElement('figure'); fig.className = 'eatMap';
      var cLa = (a0 + a1) / 2, cLo = (b0 + b1) / 2, spn = Math.max(a1 - a0, (b1 - b0) / 1.5, 1.2) * 1.35, tw = spn * 1.5, th = spn;
      var placed = [], xr = cLo + tw / 2;
      var marks = T.map(function (a) {
        var x = +a.dataset.tlo, y = -a.dataset.tla, fs = spn / 14, lw = a.dataset.tn.length * fs * 0.55, right = x + spn / 30 + lw > xr - spn / 40, lx = right ? x - spn / 30 - lw : x + spn / 30;
        var ok = T.length <= 12 && !placed.some(function (b) { return Math.abs(b[1] - y) < fs * 1.1 && lx < b[0] + b[2] && lx + lw > b[0]; });
        if (ok) placed.push([lx, y, lw]);
        return '<a href="' + esc(a.getAttribute('href')) + '"><circle cx="' + x.toFixed(3) + '" cy="' + y.toFixed(3) + '" r="' + (spn / 45).toFixed(3) + '" fill="#0e7490" stroke="#fff" stroke-width="' + (spn / 160).toFixed(3) + '"><title>' + esc(a.dataset.tn) + '</title></circle>' + (ok ? '<text x="' + lx.toFixed(3) + '" y="' + (y + spn / 90).toFixed(3) + '" font-size="' + fs.toFixed(3) + '" font-weight="700" fill="#06343c" stroke="#fff" stroke-width="' + (spn / 110).toFixed(3) + '" paint-order="stroke">' + esc(a.dataset.tn) + '</text>' : '') + '</a>'; }).join('');
      fig.innerHTML = '<svg viewBox="' + (cLo - tw / 2).toFixed(3) + ' ' + (-cLa - th / 2).toFixed(3) + ' ' + tw.toFixed(3) + ' ' + th.toFixed(3) + '" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Where the towns lie"><rect x="' + (cLo - tw / 2).toFixed(3) + '" y="' + (-cLa - th / 2).toFixed(3) + '" width="' + tw.toFixed(3) + '" height="' + th.toFixed(3) + '" fill="#cfe6ee"/><use href="/img/land-110m.svg#l" fill="#e9efe2" stroke="#a9c2b0" stroke-width="' + (spn / 300).toFixed(4) + '"/>' + marks + '</svg><figcaption>' + T.length + ' town' + (T.length > 1 ? 's' : '') + (inS ? ' · ' + inS + ' at their best this month' : '') + '</figcaption>';
      var h3 = sec.querySelector('h3'); h3.parentNode.insertBefore(fig, h3.nextSibling);
    });
    var box = secs[0].parentNode, ord = secs.slice().sort(function (x, y) { if (x._d != null && y._d != null) return x._d - y._d; return y._s - x._s; });
    ord.forEach(function (sc) { box.appendChild(sc); });
    var lab = D.getElementById('eatOrd'); if (lab) lab.textContent = secs[0]._d != null ? 'Countries closest to you come first.' : 'Countries with towns at their best this month come first.';
    var toc = D.querySelector('.dmIdToc'); if (toc) ord.forEach(function (sc) { var h = sc.querySelector('h3'); var l = h && toc.querySelector('a[href="#' + h.id + '"]'); if (l) toc.appendChild(l); });
  }
  function run() { months(); minis(); tabMaps(); selRow(); hotels(); fishWxAll(); destBox(); try { eatTowns(); richPicks(); wikiStory(); prePhotoCards(); vizCards(); vizTables(); vizLists(); } catch (e) {} }
  W.dmPlaceRun = run;   // 24.9.78: re-run after a page part is swapped in place
  W.addEventListener('load', function () { setTimeout(function () { try { vizCards(); } catch (e) {} }, 6000); });
  /* 24.9.37: every experience page links into the knowledge graph */
  (function () { var m = /^\/pick\/([a-z0-9-]+)/.exec(location.pathname), main = D.querySelector('main'); if (!m || !main || D.querySelector('.kgGx')) return;
    var p = D.createElement('p'); p.className = 'kgGx'; p.innerHTML = '<a class="kgCta" href="/graph?id=x:' + m[1] + '">See everything linked to this experience</a>'; main.appendChild(p); })();
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', run); else run();
  W.addEventListener('load', run);
  if (D.getElementById('dmActBar') || D.getElementById('resultsPanel')) { setInterval(function () { selRow(); destBox(); }, 700); W.addEventListener('resize', function () { setTimeout(selRow, 50); }); }
  D.addEventListener('dm:section-shown', function () { months(); });
})(window, document);
