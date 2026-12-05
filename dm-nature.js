/*! DipMapper 23.89 – Nature explorer: islands, waterfalls, lakes, wetlands, hot springs, reserves, beaches and lighthouses around any place (Wikidata, CC0). */
(function (W, D) {
  'use strict';
  var K = W.DMKG, root = D.getElementById('nxApp'); if (!K || !root) return;
  var CATS = [['islands', 'Islands', 'palm', ['Q23442']], ['waterfalls', 'Waterfalls', 'drop', ['Q34038']], ['lakes', 'Lakes', 'wave', ['Q23397', 'Q131681']], ['wetlands', 'Wetlands and lagoons', 'bird', ['Q170321', 'Q187223']], ['springs', 'Hot springs', 'spa', ['Q177380']], ['reserves', 'Nature reserves and parks', 'leaf', ['Q179049', 'Q46169']], ['beaches', 'Beaches', 'beach', ['Q40080']], ['lighthouses', 'Lighthouses', 'flag', ['Q39715']]];
  var st = { la: 47.3769, lo: 8.5417, name: 'Zurich', cat: 'islands', r: 50 };
  try { var lo = JSON.parse(localStorage.getItem('dm_last_origin') || 'null'); if (lo && isFinite(lo.lat)) { st.la = lo.lat; st.lo = lo.lon; st.name = lo.label || 'your last search'; } } catch (e) {}
  var q = new URLSearchParams(location.search); if (isFinite(parseFloat(q.get('lat'))) && isFinite(parseFloat(q.get('lon')))) { st.la = +q.get('lat'); st.lo = +q.get('lon'); st.name = q.get('name') || 'this place'; }
  if (q.get('cat') && CATS.some(function (c) { return c[0] === q.get('cat'); })) st.cat = q.get('cat');
  root.innerHTML = '<div class="nxBar"><form class="nxF"><span class="dmClrW"><input id="nxQ" type="search" placeholder="Town, island or region" aria-label="Place to explore around"></span><button type="submit">Search</button><button type="button" class="nxLoc">' + K.ic('locate') + ' My location</button></form><div class="nxR" role="group" aria-label="Radius">' + [25, 50, 100].map(function (r) { return '<button type="button" data-r="' + r + '">' + r + ' km</button>'; }).join('') + '</div></div><div class="nxC" role="group" aria-label="What to find">' + CATS.map(function (c) { return '<button type="button" data-c="' + c[0] + '">' + K.ic(c[2]) + c[1] + '</button>'; }).join('') + '</div><p class="nxS" aria-live="polite"></p><div class="nxGrid"><div id="nxMap" class="nxMap" role="img" aria-label="Map of the results"></div><ul class="nxL"></ul></div><p class="kgNote">Places and facts: Wikidata (CC0), edited by volunteers. Photos: Wikimedia Commons – author and licence on each file page. A place on this list says nothing about access, swimming permission or safety.</p>';
  var map = null, mks = [];
  function ensureMap(cb) {
    if (map) return cb();
    var go = function () { try { map = new maplibregl.Map({ container: 'nxMap', style: 'https://tiles.openfreemap.org/styles/liberty', center: [st.lo, st.la], zoom: 8, cooperativeGestures: true, attributionControl: { compact: true } }); map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right'); } catch (e) { D.getElementById('nxMap').hidden = true; } cb(); };
    if (W.maplibregl) return go();
    var l = D.createElement('link'); l.rel = 'stylesheet'; l.href = '/vendor/maplibre-gl@4.7.1/maplibre-gl.css'; D.head.appendChild(l);
    var s = D.createElement('script'); s.src = '/vendor/maplibre-gl@4.7.1/maplibre-gl.js'; s.onload = go; s.onerror = function () { D.getElementById('nxMap').hidden = true; cb(); }; D.head.appendChild(s);
  }
  function sync() {
    [].forEach.call(root.querySelectorAll('.nxR button'), function (b) { b.classList.toggle('on', +b.dataset.r === st.r); });
    [].forEach.call(root.querySelectorAll('.nxC button'), function (b) { b.classList.toggle('on', b.dataset.c === st.cat); });
  }
  function load() {
    sync();
    var cat = CATS.filter(function (c) { return c[0] === st.cat; })[0], s = root.querySelector('.nxS'), ul = root.querySelector('.nxL');
    s.textContent = 'Looking for ' + cat[1].toLowerCase() + ' within ' + st.r + ' km of ' + st.name + ' …';
    var key = 'dm_nx_' + st.la.toFixed(2) + ',' + st.lo.toFixed(2) + ',' + st.cat + ',' + st.r, c = K.lsGet(key, 7 * 864e5);
    (c ? Promise.resolve(c) : K.sparql(K.nearbyQuery(st.la, st.lo, st.r, cat[3], 80)).then(function (j) { var r = K.rows(j); K.lsSet(key, r); return r; })).then(function (rs) {
      s.textContent = rs.length ? rs.length + ' ' + cat[1].toLowerCase() + ' within ' + st.r + ' km of ' + st.name + ', nearest first.' : 'No ' + cat[1].toLowerCase() + ' recorded within ' + st.r + ' km of ' + st.name + ' – try a larger radius or another place.';
      ul.innerHTML = rs.map(function (r) {
        return '<li>' + (r.img ? '<a class="nxI" href="' + K.esc(K.page(r.img)) + '" target="_blank" rel="noopener" title="Photo, author and licence"><img src="' + K.esc(K.thumb(r.img, 240)) + '" alt="" loading="lazy"></a>' : '<span class="nxI nxI0">' + K.ic(cat[2]) + '</span>') + '<div><b>' + K.esc(r.n) + '</b><small>' + r.d.toFixed(1) + ' km away' + (r.area ? ' · ' + K.fmtN(r.area, 'km²') : '') + (r.pop ? ' · ' + Math.round(r.pop).toLocaleString('en') + ' people' : '') + '</small><span class="nxA">' + (r.la != null ? '<a href="/spots?lat=' + r.la.toFixed(5) + '&amp;lon=' + r.lo.toFixed(5) + '&amp;name=' + encodeURIComponent(r.n) + '">' + K.ic('swim') + ' Swim spots here</a><a href="https://www.google.com/maps/dir/?api=1&amp;destination=' + r.la.toFixed(5) + ',' + r.lo.toFixed(5) + '" target="_blank" rel="noopener">' + K.ic('compass') + ' Directions</a>' : '') + '<a href="https://www.wikidata.org/wiki/' + r.id + '" target="_blank" rel="noopener">' + K.ic('book') + ' Facts</a></span></div></li>';
      }).join('');
      ensureMap(function () {
        if (!map) return; mks.forEach(function (m) { m.remove(); }); mks = [];
        var b = new maplibregl.LngLatBounds(); b.extend([st.lo, st.la]);
        var me = D.createElement('div'); me.className = 'dmMiniPin'; mks.push(new maplibregl.Marker({ element: me, anchor: 'bottom' }).setLngLat([st.lo, st.la]).addTo(map));
        rs.forEach(function (r) { if (r.la == null) return; var e = D.createElement('button'); e.type = 'button'; e.className = 'fPin r'; e.title = r.n; e.setAttribute('aria-label', r.n); e.onclick = function () { new maplibregl.Popup({ offset: 10 }).setLngLat([r.lo, r.la]).setHTML('<b>' + K.esc(r.n) + '</b><br><small>' + r.d.toFixed(1) + ' km</small>').addTo(map); }; mks.push(new maplibregl.Marker({ element: e }).setLngLat([r.lo, r.la]).addTo(map)); b.extend([r.lo, r.la]); });
        try { map.fitBounds(b, { padding: 40, maxZoom: 11, duration: 0 }); } catch (e) {}
      });
    }).catch(function () { s.textContent = 'Wikidata did not answer right now – try again in a minute.'; ul.innerHTML = ''; });
  }
  root.querySelector('.nxR').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; st.r = +b.dataset.r; load(); });
  root.querySelector('.nxC').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; st.cat = b.dataset.c; load(); });
  root.querySelector('.nxLoc').addEventListener('click', function () {
    if (!navigator.geolocation) return;
    navigator.geolocation.getCurrentPosition(function (p) { st.la = p.coords.latitude; st.lo = p.coords.longitude; st.name = 'your location'; load(); }, function () { root.querySelector('.nxS').textContent = 'Your browser did not share the location – search a place instead.'; }, { timeout: 10000, maximumAge: 600000 });
  });
  root.querySelector('.nxF').addEventListener('submit', function (e) {
    e.preventDefault(); var v = D.getElementById('nxQ').value.trim(); if (!v) return;
    root.querySelector('.nxS').textContent = 'Finding ' + v + ' …';
    K.getJSON('https://www.wikidata.org/w/api.php?action=wbsearchentities&format=json&origin=*&language=en&type=item&limit=8&search=' + encodeURIComponent(v)).then(function (j) {
      var ids = (j.search || []).map(function (x) { return x.id; }); if (!ids.length) throw 0;
      return K.getJSON('https://www.wikidata.org/w/api.php?action=wbgetentities&format=json&origin=*&props=claims|labels&languages=en&ids=' + ids.join('|')).then(function (g) {
        for (var i = 0; i < ids.length; i++) { var e = g.entities[ids[i]], c = e && e.claims && e.claims.P625 && e.claims.P625[0].mainsnak.datavalue; if (c) { st.la = c.value.latitude; st.lo = c.value.longitude; st.name = (e.labels.en && e.labels.en.value) || v; return load(); } }
        throw 0;
      });
    }).catch(function () { root.querySelector('.nxS').textContent = 'No place with map coordinates found for "' + v + '".'; });
  });
  load();
})(window, document);
