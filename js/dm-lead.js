/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. */
/*! DipMapper 24.9.20 lead maps: every country, fishing and bathing-water page opens with its own map – official bathing waters by class,
   known water places and curated experiences – with counts underneath and a tap that never leaves you waiting. */
(function (W, D) {
'use strict';
var box = D.querySelector('.dmLead'); if (!box) return;
var el = box.querySelector('.dmLeadMap'), info = box.querySelector('.dmLeadInfo'), key = box.querySelector('.dmLeadKey');
var cc = box.getAttribute('data-cc'), ctr = (box.getAttribute('data-c') || '').split(',').map(Number), risk = box.getAttribute('data-risk');
var K = {b: ['Official bathing waters', '#1864ab'], p: ['Known water places', '#087f5b'], x: ['Experiences', '#c2410c'], r: ['Risk regions', '#c92a2a']};
var CL = {E: ['excellent', '#2f9e44'], G: ['good', '#1971c2'], S: ['sufficient', '#e8a33d'], P: ['poor', '#c92a2a']};
function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]; }); }
var P = [], ON = {b: 1, p: 1, x: 1, r: 1}, map;
function data() {
  if (risk) return new Promise(function (res) {
    function go() { var R = W.DM_RISK_REGIONS || [], f = []; R.forEach(function (r) { if (risk.split(',').indexOf(r[0]) < 0) return; r[2].forEach(function (b) { f.push([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2, 'r', r[1], r[5] || '', b]); }); }); res(f); }
    if (W.DM_RISK_REGIONS) return go();
    var s = D.createElement('script'); s.src = '/dm-risk.js'; s.onload = go; s.onerror = function () { res([]); }; D.head.appendChild(s);
  });
  return fetch('/water/cc/' + cc + '.json').then(function (r) { return r.ok ? r.json() : {p: []}; }).then(function (j) { return j.p || []; });
}
function fc() {
  return {type: 'FeatureCollection', features: P.filter(function (p) { return ON[p[2]]; }).map(function (p, i) {
    var c = p[2] === 'b' && CL[p[4]] ? CL[p[4]][1] : K[p[2]][1];
    if (p[2] === 'r') { var b = p[5]; return {type: 'Feature', id: i, properties: {i: P.indexOf(p), c: c}, geometry: {type: 'Polygon', coordinates: [[[b[1], b[0]], [b[3], b[0]], [b[3], b[2]], [b[1], b[2]], [b[1], b[0]]]]}}; }
    return {type: 'Feature', id: i, properties: {i: P.indexOf(p), c: c}, geometry: {type: 'Point', coordinates: [p[1], p[0]]}};
  })};
}
function stats() {
  var n = {}; P.forEach(function (p) { n[p[2]] = (n[p[2]] || 0) + 1; });
  var ex = P.filter(function (p) { return p[2] === 'b' && p[4] === 'E'; }).length;
  key.innerHTML = Object.keys(K).filter(function (k) { return n[k]; }).map(function (k) { return '<button type="button" data-k="' + k + '" aria-pressed="true" style="--gc:' + K[k][1] + '"><b>' + n[k].toLocaleString('en') + '</b><span>' + K[k][0] + '</span></button>'; }).join('') +
    (n.b ? '<p class="dmLeadEx"><b>' + Math.round(100 * ex / n.b) + '%</b><span>of the official bathing waters rated excellent in the latest season</span></p>' : '');
}
function show(p) {
  if (p[2] === 'r') { info.innerHTML = '<b>' + esc(p[3]) + '</b> ' + esc(p[4]); return; }
  var what = p[2] === 'b' ? 'Official bathing water' + (CL[p[4]] ? ' · rated ' + CL[p[4]][0] : '') : p[2] === 'x' ? 'Experience' : (p[4] ? String(p[4]).charAt(0).toUpperCase() + String(p[4]).slice(1) : 'Water place');
  var more = p[2] === 'x' && p[4] ? '<a href="/' + esc(p[4]) + '">Read more</a> · ' : '';
  info.innerHTML = '<b>' + esc(p[3]) + '</b> <span>' + esc(what) + '</span> ' + more + '<a href="/spots?lat=' + p[0] + '&amp;lon=' + p[1] + '&amp;name=' + encodeURIComponent(p[3]) + '">Open on the swim map</a>';
}
function bounds() {
  if (ctr.length === 3 && isFinite(ctr[0])) return null;
  var la = P.map(function (p) { return p[0]; }).sort(function (a, b) { return a - b; }), lo = P.map(function (p) { return p[1]; }).sort(function (a, b) { return a - b; });
  if (!la.length) return [[-170, -55], [175, 72]];
  var q = function (a, f) { return a[Math.min(a.length - 1, Math.max(0, Math.round(f * (a.length - 1))))]; }, t = P.length > 40 ? .02 : 0;
  return [[q(lo, t) - .3, q(la, t) - .3], [q(lo, 1 - t) + .3, q(la, 1 - t) + .3]];
}
function start() {
  data().then(function (d) {
    P = d; stats();
    var b = bounds();
    map = new maplibregl.Map(Object.assign({container: el, style: 'https://tiles.openfreemap.org/styles/liberty', attributionControl: {compact: true}, cooperativeGestures: true}, b ? {bounds: b, fitBoundsOptions: {padding: 20}} : {center: [ctr[1], ctr[0]], zoom: ctr[2]}));
    map.addControl(new maplibregl.NavigationControl({showCompass: false}), 'top-right');
    map.on('load', function () {
      var w = el.querySelector('.wgWait'); if (w) w.remove();
      map.addSource('ld', {type: 'geojson', data: fc()});
      map.addLayer({id: 'ldF', type: 'fill', source: 'ld', filter: ['==', ['geometry-type'], 'Polygon'], paint: {'fill-color': ['get', 'c'], 'fill-opacity': .18}});
      map.addLayer({id: 'ldP', type: 'circle', source: 'ld', filter: ['==', ['geometry-type'], 'Point'], paint: {'circle-radius': ['interpolate', ['linear'], ['zoom'], 3, 2.4, 8, 4.5, 12, 7], 'circle-color': ['get', 'c'], 'circle-stroke-color': '#fff', 'circle-stroke-width': .8, 'circle-opacity': .9}});
      ['ldF', 'ldP'].forEach(function (l) {
        map.on('click', l, function (e) { show(P[e.features[0].properties.i]); });
        map.on('mouseenter', l, function () { map.getCanvas().style.cursor = 'pointer'; }); map.on('mouseleave', l, function () { map.getCanvas().style.cursor = ''; });
      });
      info.textContent = P.length ? (P.some(function (p) { return p[2] === 'b'; }) ? 'Tap a dot for its name, its rating and the way to it.' : 'Tap a dot for its name and the way to it.') : 'No mapped places here yet.';
    });
  });
}
key.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b || !map) return; var k = b.getAttribute('data-k'), on = !ON[k]; ON[k] = on ? 1 : 0; b.setAttribute('aria-pressed', !!on); if (map.getSource('ld')) map.getSource('ld').setData(fc()); });
function load() {
  info.innerHTML = '<span class="dmLeadSpin" aria-hidden="true"></span> Loading the map…';
  if (W.maplibregl) return start();
  var l = D.createElement('link'); l.rel = 'stylesheet'; l.href = '/vendor/maplibre-gl@4.7.1/maplibre-gl.css'; D.head.appendChild(l);
  var s = D.createElement('script'); s.src = '/vendor/maplibre-gl@4.7.1/maplibre-gl.js'; s.onload = start; s.onerror = function () { info.textContent = 'The map could not load right now.'; }; D.head.appendChild(s);
}
if ('IntersectionObserver' in W) { var io = new IntersectionObserver(function (x) { if (x[0].isIntersecting) { io.disconnect(); load(); } }); io.observe(el); } else load();
})(window, document);
