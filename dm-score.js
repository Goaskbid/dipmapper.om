/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/*! DipMapper 24.9.45 – “Today” score on every place card: how well the place suits a visit today, from its season, the
   weather now (MET Norway, CC BY 4.0), daylight and the hazard seasons of the register. Our own estimate, not a review –
   the reasons are always shown next to the number. Weather is fetched only for cards in view and kept for an hour. */
(function (W, D) {
  'use strict';
  var HZ = null, Q = [], RUN = 0;
  var CAT = {swim: /beach|swim|lido|pool|bath(ing)? place|lagoon|drive-on|surf park|water park|cave swim|river/i, warm: /thermal|hot spring|spa|sauna|geyser/i,
    dive: /div|snorkel|reef|wreck|glass-bottom/i, wild: /whale|dolphin|seal|bird|turtle|penguin|shark|wildlife|aquarium|salmon|flamingo|polar/i,
    boat: /boat|cruise|ferry|kayak|paddle|raft|sail|kite|wind|surf|jet ski|marina|canoe|row/i, nature: /fall|fjord|lake|glacier|ice|wetland|island/i,
    eat: /restaurant|bar|café|cafe|fish|seafood|pub/i};
  function kind(a) { for (var k in CAT) if (CAT[k].test(a || '')) return k; return 'nature'; }
  function hz() { return HZ || (HZ = fetch('/water/kg/hazards.json').then(function (r) { return r.ok ? r.json() : {r: []}; }).then(function (j) { return j.r || []; }).catch(function () { return []; })); }
  function sunAlt(t, la, lo) { var r = Math.PI / 180, J = t / 864e5 + 2440587.5 - 2451545, M = r * (357.5291 + .98560028 * J), L = M + r * (1.9148 * Math.sin(M) + .02 * Math.sin(2 * M) + .0003 * Math.sin(3 * M)) + r * 102.9372 + Math.PI, dec = Math.asin(Math.sin(L) * Math.sin(r * 23.4397)), ra = Math.atan2(Math.sin(L) * Math.cos(r * 23.4397), Math.cos(L)), H = r * (280.16 + 360.9856235 * J) + r * lo - ra; return Math.asin(Math.sin(r * la) * Math.sin(dec) + Math.cos(r * la) * Math.cos(dec) * Math.cos(H)) / r; }
  function wx(la, lo) {
    var k = 'dm_wx_' + la.toFixed(1) + '_' + lo.toFixed(1);
    try { var c = JSON.parse(sessionStorage.getItem(k) || 'null'); if (c && Date.now() - c.t < 36e5) return Promise.resolve(c.v); } catch (e) {}
    return fetch('https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=' + la.toFixed(2) + '&lon=' + lo.toFixed(2)).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) {
      var t = j.properties.timeseries[0], d = t.data.instant.details, n1 = t.data.next_1_hours || t.data.next_6_hours || {};
      var v = {t: d.air_temperature, w: d.wind_speed, c: d.cloud_area_fraction, p: (n1.details || {}).precipitation_amount || 0, s: (n1.summary || {}).symbol_code || ''};
      try { sessionStorage.setItem(k, JSON.stringify({t: Date.now(), v: v})); } catch (e) {} return v;
    }).catch(function () { return null; });
  }
  function score(o, H, w) {
    var mo = new Date().getMonth() + 1, k = kind(o.a), s = 50, why = [];
    var ms = o.ms || [];
    if (ms.length) { var on = ms.indexOf(mo) >= 0, edge = ms.indexOf(mo % 12 + 1) >= 0 || ms.indexOf((mo + 10) % 12 + 1) >= 0; if (ms.length === 12) { s += 10; why.push('good all year'); } else if (on) { s += 22; why.push('in season'); } else if (edge) { s += 4; why.push('edge of the season'); } else { s -= 22; why.push('out of season'); } }
    if (w) {
      var t = Math.round(w.t), rain = w.p >= 0.5 || /rain|sleet|snow|thunder/.test(w.s), storm = /thunder/.test(w.s);
      if (k === 'swim') { if (t >= 24) { s += 16; why.push(t + ' °C'); } else if (t >= 19) { s += 7; why.push(t + ' °C'); } else { s -= 14; why.push('only ' + t + ' °C air'); } }
      else if (k === 'warm') { if (t <= 10) { s += 12; why.push(t + ' °C – perfect for warm water'); } else why.push(t + ' °C'); }
      else { why.push(t + ' °C'); if (t < 0 && k !== 'nature') s -= 6; }
      if (k === 'boat' || k === 'wild' || k === 'dive') { if (w.w > 11) { s -= 20; why.push('strong wind ' + Math.round(w.w * 3.6) + ' km/h'); } else if (w.w > 7) { s -= 8; why.push('breezy'); } else { s += 8; why.push('light wind'); } }
      if (/kite|wind|surf|sail/i.test(o.a || '') && w.w >= 6 && w.w <= 12) { s += 16; why.push('good wind'); }
      if (rain && k !== 'warm') { s -= 12; why.push('rain'); }
      if (storm) { s -= 20; why.push('thunderstorms'); }
      if (!rain && (w.c || 0) < 40 && k !== 'warm') { s += 5; why.push('sunny'); }
    }
    var act = H.filter(function (h) { return h[2].some(function (b) { return o.la >= b[0] && o.la <= b[2] && o.lo >= b[1] && o.lo <= b[3]; }) && h[3].length < 12 && h[3].indexOf(mo) >= 0; });
    act.forEach(function (h) { var pk = h[4].indexOf(mo) >= 0; s -= pk ? 14 : 6; why.push((pk ? 'peak of ' : '') + h[1].split('–')[0].replace(/ season/i, '').trim().toLowerCase() + ' season'); });
    var alt = sunAlt(Date.now(), o.la, o.lo);
    if (k !== 'warm' && k !== 'eat') { if (alt < -6) { s -= 10; why.push('dark now'); } else if (alt < 8) why.push('golden hour'); }
    s = Math.max(5, Math.min(98, Math.round(s)));
    return {s: s, why: why, label: s >= 75 ? 'Great today' : s >= 60 ? 'Good today' : s >= 45 ? 'Possible today' : 'Not today'};
  }
  function months(el) {
    var m = el.getAttribute('data-m'); if (m) return m.split(/\s+/).map(Number).filter(Boolean);
    var i = [].slice.call(el.querySelectorAll('.hlM i, .evM i, .mstrip i, .dmMs i')); if (!i.length) return [];
    return i.map(function (x, k) { return /\b(on|y)\b/.test(x.className) ? k + 1 : 0; }).filter(Boolean);
  }
  function badge(r) { return '<span class="scB" style="--s:' + r.s + '" title="Our estimate for today, not a review"><b>' + r.s + '</b></span><span class="scT"><b>' + r.label + '</b><small>' + r.why.slice(0, 4).join(' · ') + '</small></span>'; }
  function pump() {
    while (RUN < 4 && Q.length) {
      var it = Q.shift(); RUN++;
      (function (it) { Promise.all([hz(), wx(it.o.la, it.o.lo)]).then(function (r) { var res = score(it.o, r[0], r[1]); it.box.innerHTML = badge(res); it.box.classList.add('on'); }).then(function () { RUN--; pump(); }, function () { RUN--; pump(); }); })(it);
    }
  }
  function card(el) {
    if (el.__sc) return; el.__sc = 1;
    var la = +el.getAttribute('data-la'), lo = +el.getAttribute('data-lo'); if (!isFinite(la) || !isFinite(lo) || !el.getAttribute('data-la')) return;
    var a = (el.querySelector('.hlH small, .kind, .kick .pill, .evH small') || {}).textContent || '';
    var box = D.createElement('p'); box.className = 'scL'; box.innerHTML = '<span class="scB scW"><b>…</b></span><span class="scT"><small>Checking today …</small></span>';
    var anchor = null; ['.hlM', '.evM', '.months', '.kind', '.dmRpM', 'h3', 'h2'].some(function (q) { anchor = el.querySelector(q); return !!anchor; }); if (anchor) anchor.insertAdjacentElement('afterend', box); else el.appendChild(box);
    var it = {o: {la: la, lo: lo, a: a, ms: months(el)}, box: box};
    if ('IntersectionObserver' in W) { var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { io.disconnect(); Q.push(it); pump(); } }); }, {rootMargin: '300px'}); io.observe(el); }
    else { Q.push(it); pump(); }
  }
  function scan() { [].forEach.call(D.querySelectorAll('article.hlC[data-la], article.cuS[data-la], li.card[data-la], article.tpC, article.evC[data-la]'), function (el) { if (el.classList.contains('dzC') || el.classList.contains('mrC') || el.classList.contains('enC')) return;  /* 24.9.63: no 'possible today' guess on marinas or wildlife encounters – their cards carry their own seasons */ card(el); }); }
  W.dmScore = {forPlace: function (o) { return Promise.all([hz(), wx(o.la, o.lo)]).then(function (r) { return score(o, r[0], r[1]); }); }, html: badge};
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', scan); else scan();
  if (W.MutationObserver) { var t; new MutationObserver(function () { clearTimeout(t); t = setTimeout(scan, 500); }).observe(D.documentElement, {childList: true, subtree: true}); }
})(window, document);
