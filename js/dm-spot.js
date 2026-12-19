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
    if (e.wiki) { var w = e.wiki, ok = w.img && w.lic; h += '<section class="wkB">' + (ok ? '<img src="' + esc(w.img) + '" alt="' + esc(w.t) + '" loading="lazy">' : '') + '<div><h3>' + esc(w.t) + '</h3><p>' + esc(w.x) + '</p><small>Text: <a href="https://en.wikipedia.org/wiki/' + encodeURIComponent(w.t.replace(/ /g, '_')) + '" rel="noopener">Wikipedia</a> (<a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="noopener license">CC BY-SA 4.0</a>)' + (ok ? ' · Photo: ' + esc(w.by) + ' · ' + (w.lu ? '<a href="' + esc(w.lu) + '" rel="noopener license">' + esc(w.lic) + '</a>' : esc(w.lic)) + ' · <a href="' + esc(w.file) + '" rel="noopener">Wikimedia Commons</a>' : '') + '</small></div></section>'; }
    var c = e.clim;
    if (c && c.wind_kn) {
      var mx = Math.max.apply(null, c.wind_kn.filter(function (v) { return v != null; })) || 1, cur = new Date().getMonth();
      h += '<h3>The year here <span class="dxSrc" style="--sc:#6741d9">NASA POWER · long-term averages</span></h3><div class="clG">' + M.map(function (m, i) { var w = c.wind_kn[i], t = c.air_c && c.air_c[i], cl = c.cloud_pct && c.cloud_pct[i]; return '<span class="' + (i === cur ? 'cur' : '') + '"><i style="height:' + (w == null ? 0 : Math.max(6, 100 * w / mx)) + '%"></i><em>' + (w == null ? '–' : Math.round(w)) + '</em><small>' + (t == null ? '' : Math.round(t) + '°') + '</small><small>' + (cl == null ? '' : Math.round(cl) + '%☁') + '</small><b>' + m + '</b></span>'; }).join('') + '</div><p class="dxNote">' + (k === 'surf' ? 'Average wind' : 'Average wind') + ' in knots, air temperature and cloud per month.</p>';
    }
    el.innerHTML = h;
  }).catch(function () {});
})(window, document);
