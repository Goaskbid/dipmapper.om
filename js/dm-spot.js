/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. */
/*! DipMapper 24.9.26 spot pages: photo, context and the year at this spot from DipMapper's own nightly copy. */
(function (W, D) {
  'use strict';
  var el = D.querySelector('.dxSpot'); if (!el) return;
  var k = el.getAttribute('data-k'), la = +el.getAttribute('data-la'), lo = +el.getAttribute('data-lo'), M = ['J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N', 'D'];
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]; }); }
  fetch('/water/xs/guide-enrich.json').then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
    var e = j && j.s && j.s[k + ':' + la.toFixed(3) + ',' + lo.toFixed(3)]; if (!e) return;
    var h = '';
    var facBlock = function(f) {
      /* 24.9.30: what OpenStreetMap shows around the spot – launch, rental, schools, parking, toilets, showers, lifeguards */
      if (!f || !f.c) return '';
      var L = [['slipway', 'boat', 'slipway', 'slipways'], ['marina', 'ship', 'marina', 'marinas'], ['school', 'flag', 'school or club', 'schools and clubs'], ['rental', 'kayak', 'rental or shop', 'rentals and shops'], ['parking', 'pin', 'car park', 'car parks'], ['toilets', 'drop', 'toilet', 'toilets'], ['shower', 'swim', 'shower', 'showers'], ['lifeguard', 'lifebuoy', 'lifeguard post', 'lifeguard posts']];
      var it = L.filter(function (x) { return f.c[x[0]]; }).map(function (x) { var n = f.c[x[0]]; return '<span><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + x[1] + '"/></svg><b>' + n + '</b> ' + (n === 1 ? x[2] : x[3]) + '</span>'; });
      var miss = L.filter(function (x) { return !f.c[x[0]]; }).map(function (x) { return x[3]; });
      return '<section class="gxFac"><h3>Mapped around the spot</h3>' + (it.length ? '<div class="gxFacL">' + it.join('') + '</div>' : '<p>Nothing mapped yet within 3 km.</p>') +
        (f.n && f.n.length ? '<p class="gxFacN">' + f.n.map(function (z) { return esc(z[0]) + ' <small>(' + z[2] + ' km)</small>'; }).join(' · ') + '</p>' : '') +
        '<small>Launch, rental and schools within 3 km, services within 2 km, from OpenStreetMap (ODbL), checked ' + esc(f.at) + '. ' + (miss.length ? 'Not mapped: ' + miss.join(', ') + ' – that does not prove they are missing.' : '') + '</small></section>';
        };
    
    h += facBlock(e.fac);
    if (e.wiki) { var w = e.wiki, ok = w.img && w.lic; h += '<section class="wkB">' + (ok ? '<img src="' + esc(w.img) + '" alt="' + esc(w.t) + '" loading="lazy">' : '') + '<div><h3>' + esc(w.t) + '</h3><p>' + esc(w.x) + '</p><small>Text: <a href="https://en.wikipedia.org/wiki/' + encodeURIComponent(w.t.replace(/ /g, '_')) + '" rel="noopener">Wikipedia</a> (<a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="noopener license">CC BY-SA 4.0</a>)' + (ok ? ' · Photo: ' + esc(w.by) + ' · ' + (w.lu ? '<a href="' + esc(w.lu) + '" rel="noopener license">' + esc(w.lic) + '</a>' : esc(w.lic)) + ' · <a href="' + esc(w.file) + '" rel="noopener">Wikimedia Commons</a>' : '') + '</small></div></section>'; }
    var c = e.clim;
    if (c && c.wind_kn) {
      var mx = Math.max.apply(null, c.wind_kn.filter(function (v) { return v != null; })) || 1, cur = new Date().getMonth();
      h += '<h3>The year here <span class="dxSrc" style="--sc:#6741d9">NASA POWER · long-term averages</span></h3><div class="clG">' + M.map(function (m, i) { var w = c.wind_kn[i], t = c.air_c && c.air_c[i], cl = c.cloud_pct && c.cloud_pct[i]; return '<span class="' + (i === cur ? 'cur' : '') + '"><i style="height:' + (w == null ? 0 : Math.max(6, 100 * w / mx)) + '%"></i><em>' + (w == null ? '–' : Math.round(w)) + '</em><small>' + (t == null ? '' : Math.round(t) + '°') + '</small><small>' + (cl == null ? '' : Math.round(cl) + '%☁') + '</small><b>' + m + '</b></span>'; }).join('') + '</div><p class="dxNote">' + (k === 'surf' ? 'Average wind' : 'Average wind') + ' in knots, air temperature and cloud per month.</p>';
    }
    el.innerHTML = h;
  }).catch(function () {});
})(window, document);
