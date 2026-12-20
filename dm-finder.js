/* DipMapper destination finder (24.9.35): reads the knowledge graph's town file and answers
   "where can I do these activities, and what else is there in that month?" – all in the browser, no tracking. */
(function () {
  var D = document, T = null, SEL = {}, MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var A = { diving: ['Diving and snorkelling', 'coral', '#be185d'], boating: ['Boat hire', 'ship', '#1e40af'], sailing: ['Sailing', 'boat', '#1d4ed8'], paddling: ['Canoe, kayak, SUP and rowing', 'kayak', '#0f766e'], surfing: ['Surfing', 'surf', '#0369a1'], wind: ['Kite, windsurf and wing', 'wind', '#c2410c'], wake: ['Wakeboard and water-ski', 'wave', '#7c3aed'], swimming: ['Swimming', 'swim', '#0b6e7f'], harbour: ['Marinas', 'ship', '#334155'], pools: ['Pools and water parks', 'swim', '#0891b2'], thermal: ['Thermal baths and hot springs', 'spa', '#b45309'], ice: ['Ice skating', 'snow', '#0e7490'], boats: ['Ferries and boat ramps', 'ship', '#475569'] };
  var Q = { E: 'excellent', G: 'good', S: 'sufficient', P: 'poor' };
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function draw() {
    var r = D.getElementById('dfR'), n = D.getElementById('dfN'), m = +D.getElementById('dfMon').value, want = Object.keys(SEL).filter(function (k) { return SEL[k]; });
    if (!T) { n.textContent = 'Loading the graph …'; return; }
    if (!want.length) { n.textContent = 'Pick one or more activities.'; r.innerHTML = ''; return; }
    var L = Object.keys(T).map(function (s) { var o = T[s], hit = want.filter(function (a) { return o.acts[a]; }), vol = hit.reduce(function (x, a) { return x + o.acts[a].n; }, 0);
      var wl = (o.wild || []).filter(function (w) { return !w[2].length || w[2].indexOf(m) >= 0; }); return { s: s, o: o, hit: hit, vol: vol, wl: wl }; })
      .filter(function (x) { return x.hit.length; }).sort(function (a, b) { return b.hit.length - a.hit.length || b.wl.length - a.wl.length || b.vol - a.vol; }).slice(0, 24);
    var full = L.filter(function (x) { return x.hit.length === want.length; }).length;
    n.textContent = full ? full + ' destination' + (full > 1 ? 's offer' : ' offers') + ' everything you picked' + (L.length > full ? ', plus ' + (L.length - full) + ' with part of it.' : '.') : 'No town has all of it yet – here are the closest matches.';
    r.innerHTML = L.map(function (x) {
      var o = x.o, bw = o.bw || {}, tot = Object.keys(bw).reduce(function (s, k) { return s + bw[k]; }, 0);
      return '<article class="dfC"><h3><a href="/' + E(x.s) + '">' + E(o.name) + '</a><span>' + x.hit.length + ' of ' + want.length + '</span></h3><div class="dfT">' +
        want.map(function (a) { var v = o.acts[a]; return '<span class="' + (v ? 'on' : '') + '" style="--c:' + A[a][2] + '"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + A[a][1] + '"/></svg>' + (v ? v.n + ' · ' + E(v.ex[0][0]) + ', ' + v.ex[0][2] + ' km' : 'none mapped yet') + '</span>'; }).join('') + '</div>' +
        (x.wl.length ? '<p>In ' + MON[m - 1] + ': ' + x.wl.slice(0, 2).map(function (w) { return E(w[0]) + ' (' + w[1] + ' km)'; }).join(', ') + '</p>' : '') +
        (tot ? '<p>' + tot + ' official bathing waters within 15 km, ' + Math.round(100 * (bw.E || 0) / tot) + '% excellent.</p>' : '') +
        ((o.ramsar || [])[0] ? '<p>Wetland: ' + E(o.ramsar[0][0]) + ', ' + o.ramsar[0][1] + ' km.</p>' : '') + '</article>';
    }).join('');
  }
  function init() {
    var mon = D.getElementById('dfMon'); if (!mon) return; mon.value = String(new Date().getMonth() + 1); mon.addEventListener('change', draw);
    [].forEach.call(D.querySelectorAll('.dfA'), function (b) { b.addEventListener('click', function () { var a = b.getAttribute('data-a'); SEL[a] = !SEL[a]; b.setAttribute('aria-pressed', SEL[a] ? 'true' : 'false'); draw(); }); });
    fetch('/water/kg/towns.json').then(function (r) { return r.json(); }).then(function (j) { T = j; draw(); }).catch(function () { D.getElementById('dfN').textContent = 'The graph could not be loaded – please try again.'; });
  }
  D.readyState === 'loading' ? D.addEventListener('DOMContentLoaded', init) : init();
})();
