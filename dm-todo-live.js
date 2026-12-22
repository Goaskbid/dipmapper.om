/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. dipmapper.com/terms */
/*! DipMapper 24.9.6 – Things to do: more than the curated places. Around the visitor (or the place they look at), a bounded live
   OpenStreetMap search finds what is there today: boat, SUP and kayak hire, dive shops, surf/sail/kite schools, pools and water
   parks, saunas and public baths, marinas and ferries, fishing shops. One query per place and day (cached), three mirrors,
   visible progress. Data © OpenStreetMap contributors, ODbL. */
(function (W, D) {
  'use strict';
  var MIR = ['https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://overpass.kumi.systems/api/interpreter'];
  var CATS = [
    ['hire', 'kayak', 'Boat, SUP and kayak hire', function (t) { return t.amenity === 'boat_rental' || t['boat:rental'] || /kayak|sup|paddle|canoe|boat/i.test(t.rental || ''); }],
    ['dive', 'mask', 'Dive and snorkel centres', function (t) { return t.shop === 'scuba_diving' || /scuba|diving|snorkel/i.test(t.sport || '') || t.club === 'scuba_diving'; }],
    ['school', 'surf', 'Surf, sailing and kite schools', function (t) { return /surf|sailing|kite|windsurf|wakeboard|rowing|canoe/i.test(t.sport || ''); }],
    ['pool', 'swim', 'Pools and water parks', function (t) { return t.leisure === 'water_park' || (t.leisure === 'sports_centre' && /swimming/.test(t.sport || '')) || t.leisure === 'swimming_pool'; }],
    ['spa', 'spa', 'Saunas and public baths', function (t) { return t.leisure === 'sauna' || t.amenity === 'public_bath'; }],
    ['boat', 'ship', 'Marinas, ferries and boat trips', function (t) { return t.leisure === 'marina' || t.amenity === 'ferry_terminal' || /boat|cruise|schiff|bateau|barca/i.test((t.tourism === 'attraction' ? t.name : '') || ''); }],
    ['fish', 'fish', 'Fishing shops and licences', function (t) { return t.shop === 'fishing'; }]
  ];
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function ic(n) { return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + n + '"/></svg>'; }
  function km(a, b, c, d) { var R = Math.PI / 180, x = Math.sin((c - a) * R / 2), y = Math.sin((d - b) * R / 2); return 12742 * Math.asin(Math.sqrt(x * x + Math.cos(a * R) * Math.cos(c * R) * y * y)); }
  function query(la, lo, r) {
    var A = '(around:' + r + ',' + la.toFixed(4) + ',' + lo.toFixed(4) + ')';
    return '[out:json][timeout:25];(nwr' + A + '[amenity=boat_rental];nwr' + A + '["boat:rental"];nwr' + A + '[shop=scuba_diving];nwr' + A + '[sport~"scuba_diving|surfing|sailing|kitesurfing|windsurfing|wakeboarding|rowing|canoe"][name];' +
      'nwr' + A + '[leisure=water_park][name];nwr' + A + '[leisure=sports_centre][sport~"swimming"][name];nwr' + A + '[leisure=swimming_pool][name][access!~"private|customers"];nwr' + A + '[leisure=sauna][name];nwr' + A + '[amenity=public_bath][name];' +
      'nwr' + A + '[leisure=marina][name];nwr' + A + '[amenity=ferry_terminal][name];nwr' + A + '[shop=fishing][name];);out center tags 300;';
  }
  function fetchOSM(q) {
    var i = 0;
    function next() {
      if (i >= MIR.length) return Promise.reject(Error('busy'));
      var u = MIR[i++], ctl = W.AbortController ? new AbortController() : null, t = setTimeout(function () { if (ctl) ctl.abort(); }, 26000);
      return fetch(u, { method: 'POST', body: 'data=' + encodeURIComponent(q), headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, signal: ctl ? ctl.signal : undefined })
        .then(function (r) { clearTimeout(t); if (!r.ok) throw Error(r.status); return r.json(); }).then(function (j) { if (!j || !Array.isArray(j.elements) || j.remark && /error|timeout/i.test(j.remark)) throw Error('incomplete'); return j; })
        .catch(function () { clearTimeout(t); return next(); });
    }
    return next();
  }
  function load(la, lo) {
    var key = 'dm_todo_live_' + la.toFixed(2) + '_' + lo.toFixed(2);
    try { var c = JSON.parse(localStorage.getItem(key) || 'null'); if (c && Date.now() - c.at < 864e5) return Promise.resolve(c.r); } catch (e) {}
    return fetchOSM(query(la, lo, 15000)).then(function (j) {
      var seen = {}, r = [];
      j.elements.forEach(function (x) {
        var t = x.tags || {}, p = x.center || x; if (!t.name || p.lat == null) return;
        var k = (t.name + Math.round(p.lat * 500) + Math.round(p.lon * 500)); if (seen[k]) return; seen[k] = 1;
        var cat = null; for (var i = 0; i < CATS.length; i++) if (CATS[i][3](t)) { cat = CATS[i][0]; break; }
        if (!cat) return;
        r.push({ c: cat, n: t.name, la: p.lat, lo: p.lon, o: t.opening_hours || '', w: t.website || t['contact:website'] || '', ph: t.phone || t['contact:phone'] || '', id: x.type + '/' + x.id });
      });
      try { localStorage.setItem(key, JSON.stringify({ at: Date.now(), r: r })); } catch (e) {}
      return r;
    });
  }
  function render(box, la, lo, where) {
    var st = box.querySelector('.tlS'), tabs = box.querySelector('.tlT'), ul = box.querySelector('.tlL');
    var t0 = Date.now(), tick = setInterval(function () { st.innerHTML = '<i class="eaSpin"></i> Looking for rentals, schools, dive centres, pools and more around ' + E(where) + ' … ' + Math.round((Date.now() - t0) / 1000) + ' s'; }, 1000);
    st.innerHTML = '<i class="eaSpin"></i> Looking for rentals, schools, dive centres, pools and more around ' + E(where) + ' …';
    load(la, lo).then(function (r) {
      clearInterval(tick);
      r.forEach(function (x) { x.d = km(la, lo, x.la, x.lo); }); r.sort(function (a, b) { return a.d - b.d; });
      var have = CATS.filter(function (c) { return r.some(function (x) { return x.c === c[0]; }); });
      if (!r.length) { st.textContent = 'Nothing mapped within 15 km of ' + where + ' yet – the curated places above still apply.'; tabs.innerHTML = ''; ul.innerHTML = ''; return; }
      st.innerHTML = '<b>' + r.length + ' more places</b> around ' + E(where) + ' that are not in the guide, found today on OpenStreetMap:';
      var cur = 'all';
      function show() {
        tabs.innerHTML = '<button type="button" data-c="all" class="' + (cur === 'all' ? 'on' : '') + '" aria-pressed="' + (cur === 'all') + '">All ' + r.length + '</button>' + have.map(function (c) { var n = r.filter(function (x) { return x.c === c[0]; }).length; return '<button type="button" data-c="' + c[0] + '" class="' + (cur === c[0] ? 'on' : '') + '" aria-pressed="' + (cur === c[0]) + '">' + ic(c[1]) + c[2] + ' <small>' + n + '</small></button>'; }).join('');
        var list = r.filter(function (x) { return cur === 'all' || x.c === cur; }).slice(0, 30);
        ul.innerHTML = list.map(function (x) {
          var c = CATS.filter(function (k) { return k[0] === x.c; })[0];
          return '<li><span class="tlI">' + ic(c[1]) + '</span><div><b>' + E(x.n) + '</b><small>' + E(c[2]) + ' · ' + (x.d < 10 ? x.d.toFixed(1) : Math.round(x.d)) + ' km' + (x.o ? ' · ' + E(x.o.slice(0, 60)) : '') + '</small><p class="eaA"><a href="/spots?lat=' + x.la.toFixed(5) + '&amp;lon=' + x.lo.toFixed(5) + '&amp;name=' + encodeURIComponent(x.n) + '">' + ic('map') + ' Map</a><a href="https://www.openstreetmap.org/directions?to=' + x.la.toFixed(5) + '%2C' + x.lo.toFixed(5) + '" target="_blank" rel="noopener">' + ic('pin') + ' Directions</a>' + (/^https?:\/\//.test(x.w) ? '<a href="' + E(x.w) + '" target="_blank" rel="noopener nofollow">' + ic('globe') + ' Website</a>' : '') + '</p></div></li>';
        }).join('');
      }
      tabs.onclick = function (e) { var b = e.target.closest('button'); if (!b) return; cur = b.getAttribute('data-c'); show(); };
      show();
    }, function () { clearInterval(tick); st.innerHTML = 'OpenStreetMap is busy right now. <button type="button" class="tlRe">Try again</button>'; st.querySelector('.tlRe').onclick = function () { render(box, la, lo, where); }; });
  }
  function start() {
    var host = D.querySelector('main .xgrid'); if (!host) return;
    var box = D.createElement('section'); box.className = 'tlBox'; box.id = 'around';
    box.innerHTML = '<h2>' + ic('compass') + ' Also around you today</h2><p class="tlS"></p><div class="tlT" role="group" aria-label="Kind of place"></div><ul class="tlL"></ul><p class="tlC">Rentals, schools, dive centres, pools, saunas, marinas and fishing shops from OpenStreetMap (© contributors, ODbL) – not checked by us. Opening hours as mapped.</p>';
    host.parentNode.insertBefore(box, host.nextSibling);
    /* 24.9.48: an explicit destination or country beats the remembered position */
    W.addEventListener('dm:dest', function (e) { var d = e.detail || {}; if (typeof d.la !== 'number') return; box.querySelector('h2').innerHTML = ic('compass') + ' Also around ' + E(d.name || 'your destination'); render(box, d.la, d.lo, d.name || 'your destination'); });
    W.addEventListener('dm:xcc', function (e) { var k = (e.detail || {}).cc; if (!k) return; box.querySelector('h2').innerHTML = ic('compass') + ' Around your destination'; box.querySelector('.tlT').innerHTML = ''; box.querySelector('.tlL').innerHTML = ''; box.querySelector('.tlS').textContent = 'Type a town or island in ' + k + ' into the destination box above to see boat and SUP hire, dive centres, schools, pools and saunas around it.'; });
    var c = null; try { c = JSON.parse(localStorage.getItem('dm_loc') || 'null'); } catch (e) {}
    if (c && typeof c.la === 'number') { if (c.name) box.querySelector('h2').innerHTML = ic('compass') + ' Also around ' + E(c.name); return render(box, c.la, c.lo, c.name || 'you'); }
    var st = box.querySelector('.tlS');
    st.innerHTML = '<button type="button" class="tlLoc">' + ic('locate') + ' Show what is around me</button> – boat and SUP hire, dive centres, schools, pools, saunas and more.';
    st.querySelector('.tlLoc').onclick = function () {
      if (!navigator.geolocation) return;
      st.innerHTML = '<i class="eaSpin"></i> Finding you …';
      navigator.geolocation.getCurrentPosition(function (g) { var la = g.coords.latitude, lo = g.coords.longitude; try { localStorage.setItem('dm_loc', JSON.stringify({ la: la, lo: lo, t: Date.now(), acc: Math.round(g.coords.accuracy || 0) })); } catch (e) {} render(box, la, lo, 'you'); },
        function () { st.textContent = 'Location blocked – allow it in the browser to see what is around you.'; }, { timeout: 12000, maximumAge: 600000 });
    };
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start); else start();
})(window, document);
