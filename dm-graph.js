/* DipMapper link explorer (24.9.36): pick any node of the water knowledge graph and see what it is tied to.
   Runs in the browser on water/kg/graph.json; nothing is sent anywhere. */
(function () {
  var D = document, N = null, IDX = {}, cur = null;
  var TY = { T: ['Town guide', '#c2410c', 'city'], P: ['Water place', '#0b6e7f', 'pin'], W: ['Wildlife', '#6741d9', 'binoculars'], R: ['Protected wetland', '#2f855a', 'leaf'], X: ['Experience', '#b45309', 'star'], A: ['Water feature', '#0369a1', 'drop'], H: ['Highlight', '#db2777', 'star'], E: ['Water event', '#ea580c', 'calendar'], S: ['Spot guide', '#c2410c', 'wind'] };
  var REACH = { T: 40, P: 12, W: 60, R: 30, X: 40, A: 20, S: 40, H: 80, E: 60 };
  var MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function km(a, b, c, d) { var p = Math.PI / 180, x = Math.sin((c - a) * p / 2), y = Math.sin((d - b) * p / 2); return 12742 * Math.asin(Math.sqrt(x * x + Math.cos(a * p) * Math.cos(c * p) * y * y)); }
  function rel(c, n, d) {
    var t = n[1], dd = d < 1 ? Math.round(d * 1000) + ' m' : d < 10 ? d.toFixed(1) + ' km' : Math.round(d) + ' km';
    if (t === 'T') return 'nearest town guide · ' + dd;
    if (t === 'W') return 'wildlife within reach · ' + dd + (n[8] && n[8].length ? ' · best ' + n[8].slice(0, 3).map(function (m) { return MN[m - 1]; }).join(' ') : '');
    if (t === 'R') return 'protected wetland (Ramsar) · ' + dd;
    if (t === 'X') return 'curated experience · ' + dd;
    if (t === 'A') return (n[6] || 'water feature') + ' in the atlas · ' + dd;
    if (t === 'S') return (n[6] || 'spot guide') + ' · ' + dd;
    if (t === 'H') return 'highlight worth the trip · ' + dd;
    if (t === 'E') return 'water event' + (n[6] ? ' · ' + n[6] : '') + ' · ' + dd;
    return (n[6] || 'place') + ' · ' + dd;
  }
  function links(c) {
    var out = [];
    N.forEach(function (n) {
      if (n === c || Math.abs(n[3] - c[3]) > 0.7 || Math.abs(n[4] - c[4]) > 1.2) return;
      var d = km(c[3], c[4], n[3], n[4]); if (d <= REACH[n[1]]) out.push([d, n]);
    });
    out.sort(function (a, b) { return a[0] - b[0]; });
    var by = {}, pick = [];
    out.forEach(function (x) { var k = x[1][1] + (x[1][1] === 'P' ? x[1][8] || x[1][6] : ''); by[k] = (by[k] || 0) + 1; if (by[k] <= (x[1][1] === 'P' ? 2 : 2)) pick.push(x); });
    return { all: out, pick: pick.slice(0, 18) };
  }
  function show(id, push) {
    var c = IDX[id]; if (!c) return; cur = c;
    var L = links(c), v = D.getElementById('gxV'), W = 340, H = 340, cx = W / 2, cy = H / 2, R = 128;
    var nodes = L.pick.map(function (x, i) { var a = -Math.PI / 2 + 2 * Math.PI * i / Math.max(1, L.pick.length); return { x: cx + R * Math.cos(a), y: cy + R * Math.sin(a), d: x[0], n: x[1], i: i + 1 }; });
    var svg = '<svg class="gxG" viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Links of ' + E(c[2]) + '">' +
      nodes.map(function (o) { return '<line x1="' + cx + '" y1="' + cy + '" x2="' + o.x.toFixed(1) + '" y2="' + o.y.toFixed(1) + '" stroke="' + TY[o.n[1]][1] + '" stroke-opacity=".35" stroke-width="' + Math.max(1, 4 - o.d / 10).toFixed(1) + '"/>'; }).join('') +
      '<circle cx="' + cx + '" cy="' + cy + '" r="30" fill="' + TY[c[1]][1] + '"/><text x="' + cx + '" y="' + (cy + 5) + '" text-anchor="middle" font-size="14" font-weight="800" fill="#fff">' + c[1] + '</text>' +
      nodes.map(function (o) { return '<g class="gxN" data-id="' + E(o.n[0]) + '" tabindex="0" role="button" aria-label="' + E(o.n[2]) + '"><circle cx="' + o.x.toFixed(1) + '" cy="' + o.y.toFixed(1) + '" r="16" fill="#fff" stroke="' + TY[o.n[1]][1] + '" stroke-width="3"/><text x="' + o.x.toFixed(1) + '" y="' + (o.y + 5).toFixed(1) + '" text-anchor="middle" font-size="13" font-weight="800" fill="' + TY[o.n[1]][1] + '">' + o.i + '</text></g>'; }).join('') + '</svg>';
    var cnt = {}; L.all.forEach(function (x) { cnt[x[1][1]] = (cnt[x[1][1]] || 0) + 1; });
    v.innerHTML = '<div class="gxC"><h2>' + E(c[2]) + '</h2><p>' + E(TY[c[1]][0]) + (c[6] && c[1] === 'P' ? ' · ' + E(c[6]) : '') + (c[5] ? ' · <a href="' + E(c[5]) + '">open its page</a>' : '') + '</p>' +
      '<div class="gxK">' + Object.keys(TY).filter(function (k) { return cnt[k]; }).map(function (k) { return '<span style="--c:' + TY[k][1] + '"><b>' + cnt[k] + '</b>' + E(TY[k][0]) + (cnt[k] > 1 ? 's' : '') + '</span>'; }).join('') + '</div></div>' + svg +
      '<ol class="gxO">' + nodes.map(function (o) { return '<li style="--c:' + TY[o.n[1]][1] + '"><button type="button" data-id="' + E(o.n[0]) + '"><i>' + o.i + '</i><span><b>' + E(o.n[2]) + '</b><small>' + E(rel(c, o.n, o.d)) + '</small></span></button></li>'; }).join('') + '</ol>' +
      (nodes.length ? '' : '<p class="gxH">Nothing in the graph lies within reach of this place yet – the directory grows every night.</p>');
    if (push !== false) try { history.pushState({ id: id }, '', '/graph?id=' + encodeURIComponent(id)); } catch (e) {}
  }
  function search(q) {
    var l = D.getElementById('gxL'); q = q.trim().toLowerCase(); if (q.length < 2) { l.innerHTML = ''; return; }
    var r = []; for (var i = 0; i < N.length && r.length < 12; i++) if (N[i][2].toLowerCase().indexOf(q) >= 0) r.push(N[i]);
    r.sort(function (a, b) { return (a[2].toLowerCase().indexOf(q) === 0 ? 0 : 1) - (b[2].toLowerCase().indexOf(q) === 0 ? 0 : 1) || 'THEXSAPWR'.indexOf(a[1]) - 'THEXSAPWR'.indexOf(b[1]); });
    l.innerHTML = r.map(function (n) { return '<button type="button" role="option" data-id="' + E(n[0]) + '" style="--c:' + TY[n[1]][1] + '"><b>' + E(n[2]) + '</b><small>' + E(n[1] === 'P' ? n[6] : TY[n[1]][0]) + (n[7] ? ' · ' + E(n[7].toUpperCase()) : '') + '</small></button>'; }).join('') || '<p class="gxH">No match yet.</p>';
  }
  function init() {
    var q = D.getElementById('gxQ'); if (!q) return;
    D.addEventListener('click', function (e) { var b = e.target.closest('[data-id]'); if (!b || !N) return; e.preventDefault(); D.getElementById('gxL').innerHTML = ''; show(b.getAttribute('data-id')); var v = D.getElementById('gxV'); if (v.scrollIntoView) v.scrollIntoView({ behavior: 'smooth', block: 'start' }); });
    D.addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && e.target.classList && e.target.classList.contains('gxN')) { e.preventDefault(); show(e.target.getAttribute('data-id')); } });
    window.addEventListener('popstate', function (e) { if (e.state && e.state.id) show(e.state.id, false); });
    q.addEventListener('input', function () { if (N) search(q.value); });
    D.getElementById('gxV').insertAdjacentHTML('beforeend', '<p class="gxH" id="gxLoad">Loading the graph …</p>');
    function add(L) { L.forEach(function (n) { if (n[1] === 'A' && n.length === 5) { var pg = n[0].slice(2, n[0].indexOf('.')), k = pg.split('-')[0]; n.push('/atlas/' + pg + '#' + n[0].slice(n[0].indexOf('.') + 1), k === 'hot' ? 'Hot spring' : k.charAt(0).toUpperCase() + k.slice(1), ''); } IDX[n[0]] = n; }); }
    fetch('/water/kg/graph.json?d=' + (D.documentElement.getAttribute('data-built') || Date.now().toString(36).slice(0, -5))).then(function (r) { return r.json(); }).then(function (j) {
      var more = j.more || []; add(j.n); var all = j.n;
      return Promise.all(more.map(function (m) { return fetch('/water/kg/' + m + '?d=' + (j.built || '')).then(function (r) { return r.json(); }).catch(function () { return []; }); })).then(function (parts) {
        parts.forEach(function (L) { add(L); all = all.concat(L); }); N = all; var x = D.getElementById('gxLoad'); if (x) x.remove();
        var id = new URLSearchParams(location.search).get('id'); if (id && IDX[id]) show(id, false); else if (q.value) search(q.value);
      });
    }).catch(function () { var x = D.getElementById('gxLoad'); if (x) x.textContent = 'The graph could not be loaded – please try again.'; });
  }
  D.readyState === 'loading' ? D.addEventListener('DOMContentLoaded', init) : init();
})();
