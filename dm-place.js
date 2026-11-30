/*! DipMapper 23.87 – place minimaps, month marks, one filter row for every activity, fish and hotel list pictures. dipmapper.com/terms */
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
    var s = D.createElement('script'); s.src = ML + '.js'; s.async = true;
    s.onload = function () { var q = mlq; mlq = null; q.forEach(function (f) { f(); }); };
    s.onerror = function () { var q = mlq; mlq = null; q.forEach(function (f) { f(1); }); };
    D.head.appendChild(s);
  }
  function mini(box) {
    var la = +box.dataset.la, lo = +box.dataset.lo, el = box.querySelector('.dmMiniMap');
    if (!el || !isFinite(la) || !isFinite(lo)) return;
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
  function minis() { each('.dmMini', function (b) { if (seen(b, 'mm')) return; lazy(b, function () { mini(b); }, '500px'); }); }

  /* 3 – map page: one filter row in the panel for every activity, from Swim to Ice */
  function selRow() {
    var pad = D.querySelector('#resultsPanel .pad'), bar = D.getElementById('dmActBar');
    if (!pad || !bar) return;
    var box = D.getElementById('dmSel');
    if (!box) { box = D.createElement('div'); box.id = 'dmSel'; box.className = 'dmSel'; box.setAttribute('role', 'group'); box.setAttribute('aria-label', 'Narrow down'); }
    var after = pad.querySelector(':scope > .quick') || pad.querySelector(':scope > .controls') || bar;
    if (box.parentNode !== pad || box.previousElementSibling !== after) pad.insertBefore(box, after.nextSibling);
    ['dmFiltersBtn', 'filters', 'dmMoreFilters', 'dmActChips', 'dmActChipsMore'].forEach(function (id) {
      var e = D.getElementById(id); if (!e) return;
      if (e.parentNode !== box) box.appendChild(e);
      if (id === 'filters') { e.__home = box; e.__next = null; }
    });
    var order = ['dmFiltersBtn', 'filters', 'dmMoreFilters', 'dmActChips', 'dmActChipsMore'].map(function (id) { return D.getElementById(id); }).filter(function (e) { return e && e.parentNode === box; });
    for (var i = 0; i < order.length; i++) if (box.children[i] !== order[i]) box.insertBefore(order[i], box.children[i] || null);
    var f = D.getElementById('filters'), mb = D.getElementById('dmMoreFilters');
    if (f && mb) {
      if (!mb.__dm) {
        mb.__dm = 1;
        mb.addEventListener('click', function () { setTimeout(function () { box.__open = !f.classList.contains('dmCollapsed'); fsync(); }, 0); });
      }
      if (!box.__open && !f.classList.contains('dmCollapsed')) {
        var a = f.querySelector('.filter.active');
        if (!a || a.getBoundingClientRect().top - f.getBoundingClientRect().top < 70) f.classList.add('dmCollapsed'); else box.__open = true;
      }
      fsync();
    }
    function fsync() { var n = f.querySelectorAll('.filter').length, t = f.classList.contains('dmCollapsed') ? 'Show all ' + n + ' filters' : 'Show fewer filters'; if (mb.textContent !== t) mb.textContent = t; mb.setAttribute('aria-expanded', f.classList.contains('dmCollapsed') ? 'false' : 'true'); }
  }

  /* 4 – house-reef hotel list: picture, official star category and map position from OpenStreetMap */
  var OP = ['https://overpass.private.coffee/api/interpreter', 'https://overpass.kumi.systems/api/interpreter'];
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
  function stars(n) { n = parseFloat(n); if (!(n >= 1 && n <= 7)) return ''; var f = Math.floor(n); return '<span class="hrSt" title="Official category ' + n + ' stars, as mapped in OpenStreetMap">' + '★★★★★★★'.slice(0, f) + (n > f ? '½' : '') + ' <small>category</small></span>'; }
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
            var cand = els.filter(function (e) { return fold(e.n).indexOf(k) >= 0 && isFinite(e.la) && isFinite(e.lo); });
            cand.sort(function (a, b) { var sa = (/hotel|resort/.test(a.t) ? 2 : 0) + (a.s ? 2 : 0) + (a.i ? 1 : 0), sb = (/hotel|resort/.test(b.t) ? 2 : 0) + (b.s ? 2 : 0) + (b.i ? 1 : 0); return sb - sa; });
            var e = cand[0], x = li.querySelector('.hrX'), p = li.querySelector('.hrPic'); if (!e || !x) return; nf++;
            x.innerHTML = (e.s ? stars(e.s) : '') + '<a class="hrMap" href="/spots?lat=' + (+e.la).toFixed(5) + '&lon=' + (+e.lo).toFixed(5) + '&name=' + encodeURIComponent(names[i]) + '">Map</a>' + '<a class="hrMap" href="https://www.openstreetmap.org/' + e.id + '" target="_blank" rel="noopener" title="Position and details from OpenStreetMap">OSM</a>';
            li.dataset.la = e.la; li.dataset.lo = e.lo;
            var put = function (src, cap) { if (!src || !p) return; var keep = p.innerHTML, im = new Image(); im.alt = ''; im.decoding = 'async'; im.onload = function () { p.innerHTML = ''; p.appendChild(im); p.title = cap || ''; p.classList.add('on'); }; im.onerror = function () { p.innerHTML = keep; }; im.src = src; };
            if (e.i) put(e.i, 'Photo: Wikimedia Commons (linked in OpenStreetMap)');
            else lazy(li, function () { commonsNear(+e.la, +e.lo).then(function (b) { if (b) put(b.src, 'Photo taken near the resort: ' + b.by + ' · ' + b.lic + ' · Wikimedia Commons'); }).catch(function () {}); }, '200px');
          });
          var st = sec.querySelector('.hrStat'); if (!st) { st = D.createElement('p'); st.className = 'hrStat'; var ul = sec.querySelector('ul.hrL'); ul.parentNode.insertBefore(st, ul); }
          st.textContent = nf + ' of ' + lis.length + ' found on OpenStreetMap: position, and the official star category where it is mapped.';
        }).catch(function () {});
      }, '600px');
    });
  }

  function run() { months(); minis(); selRow(); hotels(); }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', run); else run();
  W.addEventListener('load', run);
  if (D.getElementById('dmActBar') || D.getElementById('resultsPanel')) { setInterval(selRow, 700); W.addEventListener('resize', function () { setTimeout(selRow, 50); }); }
  D.addEventListener('dm:section-shown', function () { months(); });
})(window, document);
