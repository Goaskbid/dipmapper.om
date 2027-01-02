/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/* 24.9.70: a second layer (data-src2) joins the same map, switched off until the visitor turns it on – one map, not two */
window.dmTabData = window.dmTabData || function (box) {
  if (box._jp) return box._jp;
  box._jp = fetch(box.dataset.src).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) {
    if (!box.dataset.src2) return j;
    return fetch(box.dataset.src2).then(function (r) { return r.json(); }).then(function (k) { (k.cats || []).forEach(function (c) { c = c.slice(); c[4] = c[4] === 'on' ? 'on' : 'off'; (j.cats = j.cats || []).push(c); box._on = box._on || {}; if (c[4] === 'off') box._on[c[0]] = false; }); j.pts = (j.pts || []).concat(k.pts || []); return j; }).catch(function () { return j; });
  });
  return box._jp;
};
/* 24.9.48 – the discovery shell: every page with a map of its places shows map and results as one system.
   Desktop: map and a searchable, sortable result list side by side; mobile: the map stays on top, the list follows.
   Picking a result flies the map to it and rings it; tapping a dot picks its result. Same component on every category. */
(function (W, D) {
  'use strict';
  var MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'], NOW = new Date().getMonth() + 1;
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); };
  var km = function (a, b, c, d) { var R = Math.PI / 180, x = (d - b) * R * Math.cos((a + c) / 2 * R), y = (c - a) * R; return 6371 * Math.sqrt(x * x + y * y); };
  function me() { try { var l = JSON.parse(localStorage.getItem('dm_loc') || 'null'); if (l && isFinite(l.la) && Date.now() - (l.t || 0) < 2592e6) return [l.la, l.lo]; } catch (e) {} return null; }
  function ctx(u) {   // what the page itself says about this result: its card, flag, text and photo
    if (!u) return {};
    var el = null, h = u.indexOf('#');
    if (h >= 0 && (h === 0 || u.slice(0, h).replace(/\.html$/, '') === location.pathname.replace(/\.html$/, ''))) el = D.getElementById(u.slice(h + 1));
    if (!el) { var a = [].filter.call(D.querySelectorAll('main a[href="' + u.replace(/"/g, '') + '"]'), function (x) { return !x.closest('.dxS, nav, .dsr, .dmPlSw'); })[0]; if (a) { el = a.closest('article, li, .card, tr') || a; if (el !== a && (el.querySelectorAll('h2, h3').length > 2 || el.querySelectorAll('a[href]').length > 12)) el = a.closest('p, li') || a; } }   /* 24.9.70: never the whole page section – its first small line belonged to a marina card */
    if (!el) return {};
    var fl = el.querySelector('img[src*="/flags/"]');
    var p = [].filter.call(el.querySelectorAll('p'), function (x) { return x.textContent.trim().length > 50 && !x.closest('.scL, .dsrV, .g3'); })[0];
    var sm = el.querySelector('small, .kind, .dmRpW');
    return {flag: fl ? fl.getAttribute('src') : '', txt: p ? p.textContent.trim().replace(/\s+/g, ' ') : '', sub: sm ? sm.textContent.trim().replace(/\s+/g, ' ').slice(0, 70) : ''};
  }
  function first(t) { t = String(t || ''); /* 25.2.1: a sentence does not end at an abbreviation ("in St. Pauli", "Mt. Cook", "Dr.") */ var re = /[.!?](?=\s|$)/g, m; while ((m = re.exec(t))) { var i = m.index + 1; if (i < 30) continue; if (i > 180) break; if (/(?:^|[\s(])(?:St|Ste|Mt|Dr|Mr|Mrs|Nr|No|Av|Ave|Rd|Jr|Sr|ca|approx|inc|Co|vs|[A-Z])\.$/.test(t.slice(Math.max(0, i - 8), i))) continue; return t.slice(0, i); } return t.length > 160 ? t.slice(0, 160).replace(/\s+\S*$/, '') + '…' : t; }
  function verdict(ms) { if (!ms || !ms.length) return ''; if (ms.length === 12) return '<i class="dxV on">All year</i>'; return ms.indexOf(NOW) >= 0 ? '<i class="dxV on">In season</i>' : '<i class="dxV">Best ' + range(ms) + '</i>'; }
  function range(ms) { var on = []; for (var i = 1; i <= 12; i++) on[i] = ms.indexOf(i) >= 0; var st = 1; while (on[st] && st < 12) st++; var out = [], k = 0; for (var c = 0; c < 12; c++) { var j = (st + c - 1) % 12 + 1, pj = (j + 10) % 12 + 1, nj = j % 12 + 1; if (on[j] && !on[pj]) k = j; if (on[j] && !on[nj]) out.push(k === j ? MN[k - 1] : MN[k - 1] + '–' + MN[j - 1]); } return out.slice(0, 2).join(', '); }
  /* 24.9.51: opening hours (OpenStreetMap syntax, the common subset) -> true open, false closed, null unknown */
  var DN = { Mo: 1, Tu: 2, We: 3, Th: 4, Fr: 5, Sa: 6, Su: 0 };
  function ohOpen(oh, d) {
    if (!oh) return null; oh = String(oh).trim(); if (oh === '24/7') return true;
    if (/PH|SH|\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\b|sunrise|sunset|week|\[|"/.test(oh)) return null;
    d = d || new Date(); var wd = d.getDay(), mins = d.getHours() * 60 + d.getMinutes(), res = null, prevDay = (wd + 6) % 7;
    var rules = oh.split(';'), hit = false, open = false;
    for (var i = 0; i < rules.length; i++) {
      var r = rules[i].trim(); if (!r) continue;
      var m = r.match(/^((?:(?:Mo|Tu|We|Th|Fr|Sa|Su)(?:-(?:Mo|Tu|We|Th|Fr|Sa|Su))?)(?:,(?:Mo|Tu|We|Th|Fr|Sa|Su)(?:-(?:Mo|Tu|We|Th|Fr|Sa|Su))?)*)?\s*(.*)$/);
      if (!m) return null;
      var days = m[1], times = m[2].trim();
      function inDays(x) { if (!days) return true; return days.split(',').some(function (g) { var a = g.split('-'); var s = DN[a[0]], e = a[1] ? DN[a[1]] : s; return s <= e ? x >= s && x <= e : x >= s || x <= e; }); }
      if (times === 'off' || times === 'closed') { if (inDays(wd)) { hit = true; open = false; } continue; }
      if (!/^\d{1,2}:\d{2}-\d{1,2}:\d{2}(,\s*\d{1,2}:\d{2}-\d{1,2}:\d{2})*$/.test(times)) return null;
      var spans = times.split(','), today = false, now = false;
      spans.forEach(function (sp) {
        var t = sp.trim().split('-'), a = t[0].split(':'), b = t[1].split(':'), s1 = +a[0] * 60 + +a[1], e1 = +b[0] * 60 + +b[1];
        if (e1 <= s1) { if (inDays(wd) && mins >= s1) now = true; if (inDays(prevDay) && mins < e1) now = true; }
        else if (inDays(wd) && mins >= s1 && mins < e1) now = true;
      });
      if (inDays(wd) || inDays(prevDay)) { if (inDays(wd)) { hit = true; open = now; } else if (now) { hit = true; open = true; } }
    }
    return hit ? open : (rules.length ? false : null);
  }
  W.dmOhOpen = ohOpen;
  var FX = [['open', 'Open now', 'clock'], ['out', 'Tables outside', 'sunrise'], ['wc', 'Wheelchair access', 'access'], ['free', 'Free entry', 'coin'], ['web', 'Has a website', 'globe']];
  function shell(box) {
    if (box.__dx) return; box.__dx = 1;
    var map = box.querySelector('.tmMap'); if (!map) return;
    var head = box.querySelector('h2'), bar = box.querySelector('.tmBar');
    box.classList.add('dxS');
    var tools = D.createElement('div'); tools.className = 'dxTools';
    tools.innerHTML = '<label class="dxQ"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-search"/></svg><input type="search" placeholder="Search these places" aria-label="Search these places"></label>' +
      '<div class="dxSort" role="group" aria-label="Order"><button type="button" data-s="best" class="on">Best</button><button type="button" data-s="season">In season</button><button type="button" data-s="near">Nearest</button></div><span class="dxN" aria-live="polite"></span>';
    var grid = D.createElement('div'); grid.className = 'dxGrid';
    var list = D.createElement('div'); list.className = 'dxList'; list.setAttribute('role', 'list');
    map.parentNode.insertBefore(grid, map); grid.appendChild(map); grid.appendChild(list);
    var hd = box.querySelector('.tmHd') || head;
    if (hd && hd.parentNode === box) hd.insertAdjacentElement('afterend', tools); else box.insertBefore(tools, grid);
    if (bar) tools.insertAdjacentElement('afterend', bar);
    var P = [], sel = null, sort = 'best', ins = false, q = '', here = me(), fon = {};   /* 24.9.70: 'In season' is a filter that combines with Best or Nearest */
    function dedupe(t) { var seen = {}; return t.split(' · ').filter(function (x) { x = x.trim().toLowerCase(); if (!x || seen[x]) return false; seen[x] = 1; return true; }).join(' · '); }
    function ohBadge(p) {
      var f = p[11]; if (!f) return '';
      var o = ohOpen(f.oh), b = [];
      if (o === true) b.push('<i class="dxO dxO1">Open now</i>'); else if (o === false) b.push('<i class="dxO dxO0">Closed now</i>');
      if (f.cu) b.push('<i class="dxO">' + esc(f.cu.split(';').slice(0, 2).join(', ')) + '</i>');
      if (f.out) b.push('<i class="dxO">Tables outside</i>');
      return b.length ? '<span class="dxOs">' + b.join('') + '</span>' : '';
    }
    function row(p, i) {
      var c = p._c || (p._c = ctx(p[3]));
      if (!c.flag && p[7]) c.flag = '/flags/' + p[7] + '.png';
      if (!c.sub && p[8]) c.sub = p[8];
      if (!c.txt && p[10]) c.txt = p[10];
      return '<div class="dxR' + (p === sel ? ' sel' : '') + '" role="listitem" data-i="' + p._i + '"><span class="dxRk">' + (i + 1) + '</span><span class="dxT" data-q="' + esc(p[0]) + '" data-la="' + p[1] + '" data-lo="' + p[2] + '"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + esc(p._ic) + '"/></svg></span><span class="dxB"><b>' + (c.flag ? '<img src="' + esc(c.flag) + '" alt="" width="18" height="13"> ' : '') + esc(p[0]) + '</b><small>' + esc(dedupe([p[5] || p._cn, c.sub && c.sub !== p[0] ? c.sub : ''].filter(Boolean).join(' · '))) + (p._d != null ? ' · ' + (p._d < 10 ? p._d.toFixed(1) : Math.round(p._d)) + ' km' : '') + (p[9] ? ' · <i class="dxAp" title="Placed at its island, bay or town – the exact address is on its card">area position</i>' : '') + '</small>' + ohBadge(p) + (c.txt ? '<span class="dxX">' + esc(first(c.txt)) + '</span>' : '') + verdict(p[6]) + '</span>' + (p[3] ? '<a class="dxGo" href="' + esc(p[3]) + '" aria-label="Open ' + esc(p[0]) + '"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-arrow"/></svg></a>' : '') + '</div>';
    }
    function facet(p) {
      for (var k in fon) { if (!fon[k]) continue; var f = p[11] || {};
        if (k === 'open') { if (ohOpen(f.oh) !== true) return false; } else if (!f[k]) return false; }
      return true;
    }
    function facets() {
      var have = FX.filter(function (x) { return P.some(function (p) { var f = p[11] || {}; return x[0] === 'open' ? f.oh : f[x[0]]; }); });
      if (!have.length) return;
      var g = D.createElement('div'); g.className = 'dxF'; g.setAttribute('role', 'group'); g.setAttribute('aria-label', 'Filter');
      g.innerHTML = have.map(function (x) {
        var n = P.filter(function (p) { var f = p[11] || {}; return x[0] === 'open' ? ohOpen(f.oh) === true : f[x[0]]; }).length;
        return '<button type="button" data-f="' + x[0] + '" aria-pressed="false"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + x[2] + '"/></svg>' + x[1] + ' <small>' + n + '</small></button>';
      }).join('');
      tools.insertAdjacentElement('afterend', g);
      g.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; var k = b.dataset.f; fon[k] = !fon[k]; b.setAttribute('aria-pressed', fon[k] ? 'true' : 'false'); b.classList.toggle('on', !!fon[k]); shown = 30; draw(); });
    }
    function anyF() { for (var k in fon) if (fon[k]) return true; return false; }
    var shown = 30;
    function view() {
      var v = P.filter(function (p) { return (!q || (p[0] + ' ' + (p[5] || '') + ' ' + (p._cn || '') + ' ' + (p[8] || '') + ' ' + ((p._c && p._c.sub) || '')).toLowerCase().indexOf(q) >= 0) && (!box._on || !p[4] || box._on[p[4]] !== false) && facet(p); });
      if (ins) v = v.filter(function (p) { return p[6] && p[6].indexOf(NOW) >= 0; });
      if (sort === 'near' && here) { v.forEach(function (p) { p._d = km(here[0], here[1], p[1], p[2]); }); v.sort(function (a, b) { return a._d - b._d; }); }
      else { v.forEach(function (p) { p._d = null; }); v.sort(function (a, b) { return a._o - b._o; }); }
      return v;
    }
    function draw() {
      var v = view();
      list.innerHTML = v.slice(0, shown).map(row).join('') + (v.length > shown ? '<button type="button" class="dxMore">Show ' + Math.min(30, v.length - shown) + ' more of ' + (v.length - shown) + '</button>' : '') + (v.length ? '' : '<p class="dxNone">Nothing matches – clear the search or switch a kind back on.</p>');
      tools.querySelector('.dxN').textContent = v.length.toLocaleString('en') + (v.length === 1 ? ' place' : ' places') + (ins ? ' in season in ' + MN[NOW - 1] : '');
      thumbs();
      if (box._map && box._map.getSource && box._map.getSource('tm') && (q || ins || anyF())) {
        var ids = {}; v.forEach(function (p) { ids[p[3] + '|' + p[0]] = 1; });
        try { box._map.setFilter('tm', ['in', ['concat', ['get', 'u'], '|', ['get', 'n']], ['literal', Object.keys(ids)]]); } catch (e) {}
      } else if (box._map && box._map.getLayer && box._map.getLayer('tm')) { try { box._map.setFilter('tm', null); } catch (e) {} }
    }
    var io = 'IntersectionObserver' in W ? new IntersectionObserver(function (es) { es.forEach(function (e) { if (!e.isIntersecting) return; io.unobserve(e.target); pic(e.target); }); }, {root: list, rootMargin: '200px'}) : null;
    function thumbs() { [].forEach.call(list.querySelectorAll('.dxT:not([data-w])'), function (t) { t.setAttribute('data-w', 1); if (io) io.observe(t); }); }
    function pic(t) {
      var go = function () { if (!W.dmTourPhoto) return; W.dmTourPhoto(t.dataset.q, 400, (+t.dataset.la).toFixed(4) + '|' + (+t.dataset.lo).toFixed(4)).then(function (v) { if (v && v.src) { t.style.backgroundImage = 'url("' + v.src.replace(/"/g, '') + '")'; t.classList.add('ph'); t.title = 'Photo: ' + (v.by || '') + ' · ' + (v.lic || ''); } }).catch(function () {}); };
      if (W.dmTourPhoto) go(); else { var s = D.getElementById('dmTourJs'); if (!s) { s = D.createElement('script'); s.id = 'dmTourJs'; s.src = '/dm-tour.js?v=' + (W.DM_TOUR_V || '0'); D.head.appendChild(s); } s.addEventListener('load', go); }
    }
    function pick(p, fly) {
      sel = p; [].forEach.call(list.querySelectorAll('.dxR.sel'), function (r) { r.classList.remove('sel'); });
      var r = list.querySelector('.dxR[data-i="' + p._i + '"]'); if (r) { r.classList.add('sel'); var lt = r.offsetTop - list.offsetTop; if (lt < list.scrollTop || lt > list.scrollTop + list.clientHeight - 80) list.scrollTo({top: lt - 20, behavior: 'smooth'}); }
      var m = box._map; if (!m) return;
      try {
        var gj = {type: 'FeatureCollection', features: [{type: 'Feature', geometry: {type: 'Point', coordinates: [p[2], p[1]]}, properties: {}}]};
        if (m.getSource('dxSel')) m.getSource('dxSel').setData(gj);
        else { m.addSource('dxSel', {type: 'geojson', data: gj}); m.addLayer({id: 'dxSel', type: 'circle', source: 'dxSel', paint: {'circle-radius': 16, 'circle-color': 'rgba(219,39,119,.12)', 'circle-stroke-color': '#db2777', 'circle-stroke-width': 3}}); }
        if (fly) m.flyTo({center: [p[2], p[1]], zoom: Math.max(m.getZoom(), 8), duration: 900, essential: true});
      } catch (e) {}
    }
    list.addEventListener('click', function (e) {
      var mb = e.target.closest('.dxMore'); if (mb) { shown += 30; draw(); return; }
      if (e.target.closest('.dxGo')) return;
      var r = e.target.closest('.dxR'); if (!r) return; var p = P[+r.dataset.i]; if (p) pick(p, true);
    });
    var hvR = null, hvT = 0;   /* 24.9.63: PC – resting on a row for half a second zooms the map to it */
    if (W.matchMedia && matchMedia('(hover:hover) and (pointer:fine)').matches) { list.addEventListener('mouseover', function (e) { var r = e.target.closest('.dxR'); if (r === hvR) return; clearTimeout(hvT); hvR = r; if (!r) return; hvT = setTimeout(function () { var p = P[+r.dataset.i]; var m = box._map; if (m && !m.__dmHome) m.__dmHome = {c: m.getCenter(), z: m.getZoom()}; if (p) pick(p, true); clearTimeout(box.__idle); box.__idle = setTimeout(function () { var m2 = box._map; if (m2 && m2.__dmHome) { try { m2.flyTo({center: m2.__dmHome.c, zoom: m2.__dmHome.z, duration: 900, essential: true}); } catch (e) {} m2.__dmHome = null; } }, 5000); }, 500); }); list.addEventListener('mouseleave', function () { clearTimeout(hvT); hvR = null; }); }
    list.addEventListener('dblclick', function (e) { var r = e.target.closest('.dxR'); if (!r) return; var p = P[+r.dataset.i]; if (p && p[3]) location.href = p[3]; });
    tools.querySelector('input').addEventListener('input', function () { q = this.value.trim().toLowerCase(); shown = 30; draw(); });
    tools.querySelector('.dxSort').addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      if (b.dataset.s === 'season') { ins = !ins; b.classList.toggle('on', ins); b.setAttribute('aria-pressed', String(ins)); shown = 30; draw(); return; }
      sort = b.dataset.s;
      [].forEach.call(this.querySelectorAll('button'), function (x) { if (x.dataset.s !== 'season') x.classList.toggle('on', x === b); });
      if (sort === 'near' && !here) {
        b.disabled = true; b.textContent = 'Locating …';
        if (!navigator.geolocation) { b.disabled = false; b.textContent = 'Nearest'; return; }
        navigator.geolocation.getCurrentPosition(function (pos) { here = [pos.coords.latitude, pos.coords.longitude]; try { localStorage.setItem('dm_loc', JSON.stringify({la: here[0], lo: here[1], t: Date.now()})); } catch (e2) {} b.disabled = false; b.textContent = 'Nearest'; shown = 30; draw(); var v = view(); if (v[0]) pick(v[0], true); },
          function () { b.disabled = false; b.textContent = 'Nearest'; sort = 'best'; [].forEach.call(tools.querySelectorAll('.dxSort button'), function (x) { if (x.dataset.s !== 'season') x.classList.toggle('on', x.dataset.s === 'best'); }); draw(); }, {timeout: 9000, maximumAge: 6e5});
        return;
      }
      shown = 30; draw();
    });
    if (bar) bar.addEventListener('click', function () { setTimeout(draw, 30); });
    function link() {
      var m = box._map; if (!m || m.__dx) return; m.__dx = 1;
      setTimeout(function () { try { m.resize(); } catch (e) {} }, 50);
      m.on('click', 'tm', function (e) { var f = e.features && e.features[0]; if (!f) return; var p = P.filter(function (x) { return x[0] === f.properties.n && (x[3] || '') === (f.properties.u || ''); })[0]; if (p) { var v = view(), i = v.indexOf(p); if (i >= shown) { shown = i + 10; draw(); } pick(p, false); } });
      if (q || ins) draw();
    }
    box.addEventListener('dm:tm-ready', link);
    (window.dmTabData ? window.dmTabData(box) : fetch(box.dataset.src).then(function (r) { return r.json(); })).then(function (j) {
      box._j = j;
      var cats = {}; (j.cats || []).forEach(function (c) { cats[c[0]] = c; });
      P = (j.pts || []).map(function (p, i) { p._i = i; var c = cats[p[4]]; p._cn = c ? c[1] : ''; p._ic = c && c[3] || j.ic || 'pin'; return p; });
      /* "Best" follows the page's own ranking: the order of its cards (ranked #1, #2 … where the page ranks them) */
      var all = [].slice.call(D.querySelectorAll('main article[id], main li[id], main a[href]'));
      var pos = new Map(); var here0 = location.pathname.replace(/\.html$/, ''); all.forEach(function (e, k) { var key = e.id ? '#' + e.id : e.getAttribute('href'); if (e.id) { if (!pos.has(here0 + '#' + e.id)) pos.set(here0 + '#' + e.id, k); } if (key && !pos.has(key) && !e.closest('.dxS, nav, .dmPlSw, .dsr')) pos.set(key, k); });
      P.forEach(function (p) { p._o = pos.has(p[3]) ? pos.get(p[3]) : 1e6 + p._i; });
      if (P.length < 2) { box.classList.add('dxOne'); return; }
      facets(); draw(); if (box._map) link();
    }).catch(function () {});
  }
  function run() { [].forEach.call(D.querySelectorAll('section.dmTabMap'), shell); }
  W.dmDiscoRun = run;
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', run); else run();
})(window, document);
