/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. */
/*! DipMapper 24.9.20: search understands activity questions ("best sailing lakes in Europe") and offers the matching explorer first. */
(function (W, D) {
'use strict';
var X = [
  [/\bkite|kiteboard/i, 'kitesurfing-explorer', 'Kitesurfing explorer', 'Kite spots, launch rules, wind rose and kite score', 'i-wind', '#c2410c'],
  [/windsurf|wing ?foil/i, 'windsurfing-explorer', 'Windsurfing explorer', 'Windsurf spots, schools, wind and season', 'i-wind', '#0b6e7f'],
  [/\bsail(ing|boat|ors?|s)?\b|yacht|marina|regatta|dinghy|catamaran/i, 'sailing-explorer', 'Sailing explorer', 'Sailing waters, marinas, clubs and a wind score per level', 'i-boat', '#1864ab'],
  [/\bsurf(ing|er|ers|s)?\b|surf ?break|swell/i, 'surfing-explorer', 'Surfing explorer', 'Surf breaks, swell height and period, surf score', 'i-surf', '#2b6cb0'],
  [/wetland|marsh|swamp|\bbogs?\b|\bfens?\b|mangrove|ramsar|estuar|\bdeltas?\b|birdwatch|birding|bird ?watching/i, 'wetlands-explorer', 'Wetlands explorer', 'Marshes, lagoons, Ramsar sites and their birds', 'i-bird', '#087f5b'],
  [/dark ?sky|stargaz|star ?gaz|milky ?way|night sky|astronom|observator|stars? at night/i, 'dark-sky-explorer', 'Dark sky explorer', 'Certified dark places, moon and clouds tonight', 'i-star', '#3b2f7a']
];
function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]; }); }
function hit(q) { for (var i = 0; i < X.length; i++) if (X[i][0].test(q)) return X[i]; return null; }
function card(q, x) {
  var a = D.createElement('a'); a.className = 'dmIntent'; a.href = '/' + x[1] + '?q=' + encodeURIComponent(q);
  a.setAttribute('style', 'display:grid;grid-template-columns:40px minmax(0,1fr);gap:2px 12px;align-items:center;margin:12px 0;padding:12px 14px;border:1px solid #d8e7e4;border-left:5px solid ' + x[5] + ';border-radius:8px;background:#fff;color:#0b3b43;text-decoration:none');
  a.innerHTML = '<span style="grid-row:1/3;display:flex;align-items:center;justify-content:center;width:40px;height:40px;border-radius:8px;background:#f3f8f7;color:' + x[5] + '"><svg class="ic" aria-hidden="true"><use href="/icons.svg#' + x[4] + '"/></svg></span><b style="font-size:16px">' + esc(x[2]) + ' for “' + esc(q) + '”</b><small style="font-size:14px;color:#4a575b">' + esc(x[3]) + ' →</small>';
  return a;
}
function show(q, where, before) {
  q = (q || '').trim(); var x = q && hit(q); var old = D.querySelector('.dmIntent'); if (old) old.remove();
  if (!x || !where) return;
  var c = card(q, x); if (before) where.parentNode.insertBefore(c, where); else where.insertBefore(c, where.firstChild);
}
var res = D.getElementById('journey-results'), f = D.getElementById('hForm'), i = D.getElementById('hQ');
if (f && i && res) {
  f.addEventListener('submit', function () { var q = i.value; setTimeout(function () { show(q, res); }, 60); }, true);
  var u = new URL(location.href).searchParams.get('find'); if (u) setTimeout(function () { show(u, res); }, 400);
}
var mp = D.getElementById('mapPanel');
if (mp) { var q = new URL(location.href).searchParams.get('q'); if (q) { var t = mp.nextElementSibling || mp; show(q, t, true); } }
W.DM_INTENT = hit;
})(window, document);
