/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/* 24.9.18 – swim map: golden-hour swimming, beach hazards on the map (hurricanes and cyclones live from GDACS, tsunami zones,
   shark-incident regions, algae blooms, crocodiles) and the warnings that apply to the searched place, in the bar above the map. */
(function () {
  'use strict';
  var D = document, W = window;
  var C = {storm: '#c2410c', tsunami: '#6741d9', shark: '#b4231a', algae: '#2f9e44', croc: '#7c4a03', live: '#e03131'};
  var ICON = {storm: 'storm', tsunami: 'wave', shark: 'shark', algae: 'leaf', croc: 'croc', live: 'siren'};
  var ALL = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12];
  // [kind, name, boxes [s,w,n,e], months, peak, what, source name, source url]
  var R = [
    ['storm', 'Atlantic hurricane season', [[8, -98, 46, -10]], [6, 7, 8, 9, 10, 11], [8, 9, 10], 'Hurricanes bring dangerous surf, rip currents, storm surge and beach closures. Season 1 June – 30 November, peak August–October.', 'NOAA National Hurricane Center', 'https://www.nhc.noaa.gov/climo/'],
    ['storm', 'Eastern Pacific hurricane season', [[5, -120, 30, -92], [5, -92, 15.5, -86]], [5, 6, 7, 8, 9, 10, 11], [7, 8, 9], 'Hurricanes off Mexico and Central America, 15 May – 30 November.', 'NOAA National Hurricane Center', 'https://www.nhc.noaa.gov/climo/'],
    ['storm', 'Typhoon season (north-west Pacific)', [[5, 105, 40, 160]], [5, 6, 7, 8, 9, 10, 11], [8, 9], 'Typhoons can strike the Philippines, Taiwan, southern China, Japan and Korea in any month, most from July to October.', 'Japan Meteorological Agency', 'https://www.jma.go.jp/jma/indexe.html'],
    ['storm', 'Australian cyclone season', [[-26, 110, -9, 155]], [11, 12, 1, 2, 3, 4], [1, 2, 3], 'Cyclones affect northern Australia from November to April: rough seas, closures, cancelled reef trips.', 'Bureau of Meteorology', 'http://www.bom.gov.au/cyclone/'],
    ['storm', 'South Pacific cyclone season', [[-25, 160, -8, 180], [-25, -180, -8, -150]], [11, 12, 1, 2, 3, 4], [1, 2], 'Fiji, Vanuatu, Tonga, Samoa and New Caledonia: cyclones from November to April.', 'Fiji Meteorological Service', 'https://www.met.gov.fj/'],
    ['storm', 'South Indian Ocean cyclone season', [[-30, 30, -5, 90]], [11, 12, 1, 2, 3, 4], [1, 2, 3], 'Madagascar, Mauritius, Réunion, Mozambique: cyclones from November to April.', 'Météo-France La Réunion', 'https://meteofrance.re/'],
    ['storm', 'North Indian Ocean cyclones', [[0, 50, 25, 100]], [4, 5, 6, 10, 11, 12], [5, 11], 'Bay of Bengal and Arabian Sea: cyclones before and after the monsoon.', 'India Meteorological Department', 'https://mausam.imd.gov.in/'],
    ['tsunami', 'Tsunami zone – Japan', [[24, 122, 46, 146]], ALL, [], 'If you feel a strong or long earthquake on the coast, or the sea suddenly pulls back, go to high ground at once – do not wait for a warning. Follow the blue tsunami-evacuation signs.', 'UNESCO IOC Tsunami Programme', 'https://www.ioc.unesco.org/en/tsunamis'],
    ['tsunami', 'Tsunami zone – Indonesia and Timor', [[-11, 95, 6, 141]], ALL, [], 'Strong quake or the sea pulling back: go to high ground at once. Follow tsunami-evacuation signs.', 'UNESCO IOC Tsunami Programme', 'https://www.ioc.unesco.org/en/tsunamis'],
    ['tsunami', 'Tsunami zone – Philippines', [[5, 116, 19, 127]], ALL, [], 'Strong quake or the sea pulling back: go to high ground at once.', 'UNESCO IOC Tsunami Programme', 'https://www.ioc.unesco.org/en/tsunamis'],
    ['tsunami', 'Tsunami zone – Chile and Peru', [[-56, -80, -3, -69]], ALL, [], 'Strong quake or the sea pulling back: go to high ground at once. Coastal towns post evacuation routes.', 'SHOA Chile tsunami service', 'https://www.shoa.cl/'],
    ['tsunami', 'Tsunami zone – Alaska and Aleutians', [[51, -180, 61, -130]], ALL, [], 'Strong quake or the sea pulling back: go to high ground at once.', 'NOAA Tsunami Warning Centers', 'https://www.tsunami.gov/'],
    ['tsunami', 'Tsunami zone – Pacific north-west coast', [[40, -126, 49, -122]], ALL, [], 'The Cascadia fault can send a tsunami within minutes of a quake: go inland or uphill at once.', 'NOAA Tsunami Warning Centers', 'https://www.tsunami.gov/'],
    ['tsunami', 'Tsunami zone – Hawaii', [[18, -161, 23, -154]], ALL, [], 'Sirens and evacuation maps cover the coast; a strong quake means go to high ground.', 'NOAA Pacific Tsunami Warning Center', 'https://www.tsunami.gov/'],
    ['tsunami', 'Tsunami zone – New Zealand', [[-47, 166, -34, 179]], ALL, [], '"Long or strong, get gone": after a long or strong quake, move to high ground or inland at once.', 'NZ Civil Defence', 'https://getready.govt.nz/'],
    ['tsunami', 'Tsunami zone – Pacific islands', [[-23, 166, -12, 180], [-23, -180, -12, -169], [-12, 141, 0, 163]], ALL, [], 'Strong quake or the sea pulling back: go to high ground at once.', 'UNESCO IOC Tsunami Programme', 'https://www.ioc.unesco.org/en/tsunamis'],
    ['tsunami', 'Tsunami zone – Central America Pacific coast', [[7, -106, 20, -85]], ALL, [], 'Strong quake or the sea pulling back: go to high ground at once.', 'UNESCO IOC Tsunami Programme', 'https://www.ioc.unesco.org/en/tsunamis'],
    ['tsunami', 'Tsunami zone – Caribbean', [[10, -86, 20, -59]], ALL, [], 'Rare but possible: a strong quake or the sea pulling back means go to high ground.', 'UNESCO IOC CARIBE-EWS', 'https://www.ioc.unesco.org/en/tsunamis'],
    ['tsunami', 'Tsunami zone – eastern Mediterranean', [[34, 12, 41, 30]], ALL, [], 'Greece, Turkey and southern Italy have had tsunamis: a strong quake or the sea pulling back means go to high ground.', 'UNESCO IOC NEAMTWS', 'https://www.ioc.unesco.org/en/tsunamis'],
    ['tsunami', 'Tsunami zone – Andaman Sea and Sri Lanka', [[5, 79, 15, 100]], ALL, [], 'The 2004 tsunami hit these coasts: a strong quake or the sea pulling back means go to high ground. Follow evacuation signs.', 'UNESCO IOC IOTWMS', 'https://www.ioc.unesco.org/en/tsunamis'],
    ['shark', 'Shark-incident region – Florida Atlantic coast', [[26.5, -81.4, 30.8, -79.9]], ALL, [], 'Florida records more unprovoked shark bites than anywhere else, mostly small blacktip bites in murky surf. Avoid swimming at dusk, near fishing piers and in schools of baitfish.', 'International Shark Attack File (Florida Museum)', 'https://www.floridamuseum.ufl.edu/shark-attacks/'],
    ['shark', 'Shark-incident region – Western Australia', [[-35.5, 113, -27, 118.5]], ALL, [], 'White sharks visit the south-west coast. Check SharkSmart sightings before you swim and stay near patrolled beaches.', 'SharkSmart WA', 'https://www.sharksmart.com.au/'],
    ['shark', 'Shark-incident region – New South Wales', [[-37.5, 149.5, -28.1, 153.7]], ALL, [], 'Many beaches have shark nets, drumlines and SharkSmart listening stations. Swim between the flags, avoid dusk and murky water.', 'SharkSmart NSW', 'https://www.sharksmart.nsw.gov.au/'],
    ['shark', 'Shark-incident region – Réunion', [[-21.5, 55.1, -20.8, 55.9]], ALL, [], 'After a series of fatal attacks, swimming and surfing are restricted to guarded, netted zones by prefectural order. Obey the local rules.', 'Préfecture de La Réunion', 'https://www.reunion.gouv.fr/'],
    ['shark', 'Shark-incident region – Recife, Brazil', [[-8.5, -35.1, -7.8, -34.8]], ALL, [], 'Signs warn of shark incidents along Boa Viagem and nearby beaches. Stay in shallow water inside the reef and avoid swimming at high tide and in murky water.', 'CEMIT Pernambuco', 'https://www.pe.gov.br/'],
    ['shark', 'Shark-incident region – South Africa (east coast)', [[-34.5, 24, -27, 33]], ALL, [], 'KwaZulu-Natal beaches are protected by shark nets; swim only at netted, lifeguarded beaches.', 'KwaZulu-Natal Sharks Board', 'https://www.shark.co.za/'],
    ['shark', 'Shark-incident region – Hawaii', [[18.8, -160.5, 22.3, -154.7]], ALL, [], 'Tiger-shark bites happen every year. Avoid murky water after rain, river mouths and dusk; obey posted shark warnings.', 'Hawaii DLNR shark information', 'https://dlnr.hawaii.gov/sharks/'],
    ['shark', 'Shark-incident region – Egyptian Red Sea', [[23.5, 33, 28.5, 36]], ALL, [], 'Beaches around Hurghada, Marsa Alam and Sharm el-Sheikh have been closed after shark incidents. Follow the resort and ministry notices.', 'Egyptian Ministry of Environment', 'https://www.eeaa.gov.eg/'],
    ['algae', 'Blue-green algae season – Baltic Sea', [[53.5, 9.5, 66, 30]], [7, 8], [7, 8], 'In warm, calm weeks, cyanobacteria blooms make the water green, streaky or soupy. Do not swim in it, keep children and dogs out.', 'SYKE Finnish Environment Institute', 'https://www.syke.fi/en'],
    ['algae', 'Harmful algal blooms – Lake Erie', [[41.3, -83.6, 42.1, -82.3]], [7, 8, 9, 10], [8, 9], 'Western Lake Erie has toxic algae blooms most summers. Check the NOAA bloom forecast and avoid scummy water.', 'NOAA GLERL', 'https://www.glerl.noaa.gov/res/HABs_and_Hypoxia/'],
    ['algae', 'Red tide – Florida Gulf coast', [[25, -83.5, 28.5, -81.5]], [8, 9, 10, 11, 12, 1], [], 'Red tide can cause coughing and kills fish; it is most common from late summer to winter. Check the FWC red-tide status before you go.', 'Florida FWC red tide status', 'https://myfwc.com/research/redtide/statewide/'],
    ['algae', 'Sargassum seaweed – Caribbean', [[10, -90, 27, -59]], [4, 5, 6, 7, 8, 9], [6, 7], 'Rotting sargassum piles up on beaches and smells of rotten eggs. Pick a beach facing away from the swell or check local reports.', 'USF Optical Oceanography Lab', 'https://optics.marine.usf.edu/projects/SaWS.html'],
    ['croc', 'Saltwater crocodiles – northern Australia', [[-20, 121, -10, 146]], ALL, [], 'Estuarine crocodiles live in rivers, estuaries and along beaches. Never swim where signs warn – be Crocwise.', 'Queensland Government – Be Crocwise', 'https://www.qld.gov.au/environment/plants-animals/animals/crocodiles']
  ];
  function esc(x) { return String(x == null ? '' : x).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); }
  var MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); }
  function inBox(la, lo, b) { return la >= b[0] && la <= b[2] && lo >= b[1] && lo <= b[3]; }
  function km(a, b, c, d) { var p = Math.PI / 180, x = Math.sin((c - a) * p / 2), y = Math.sin((d - b) * p / 2); return 12742 * Math.asin(Math.sqrt(x * x + Math.cos(a * p) * Math.cos(c * p) * y * y)); }
  function center() { try { return state && state.center ? state.center : null; } catch (e) { return null; } }
  function bar() { return D.getElementById('dmMapBar'); }

  /* ---------- golden hour (sun 6° above to 0.8° below the horizon) – shown as time from now, so no time zone is needed ---------- */
  function sunAlt(d, la, lo) {
    var rad = Math.PI / 180, J = d / 864e5 + 2440587.5 - 2451545, M = rad * (357.5291 + 0.98560028 * J),
      L = M + rad * (1.9148 * Math.sin(M) + 0.02 * Math.sin(2 * M) + 0.0003 * Math.sin(3 * M)) + rad * 102.9372 + Math.PI,
      dec = Math.asin(Math.sin(L) * Math.sin(rad * 23.4397)), ra = Math.atan2(Math.sin(L) * Math.cos(rad * 23.4397), Math.cos(L)),
      th = rad * (280.16 + 360.9856235 * J) - rad * -lo, H = th - ra;
    return Math.asin(Math.sin(rad * la) * Math.sin(dec) + Math.cos(rad * la) * Math.cos(dec) * Math.cos(H)) / rad;
  }
  function golden(la, lo) {
    var now = Date.now(), t, a, prev = sunAlt(now, la, lo), win = null;
    for (t = now + 6e4 * 5; t < now + 864e5 * 1.2; t += 6e4 * 5) {
      a = sunAlt(t, la, lo);
      if (!win && prev > 6 && a <= 6) win = {s: t};
      if (win && !win.e && a <= -0.8) { win.e = t; break; }
      prev = a;
    }
    var cur = sunAlt(now, la, lo), inNow = cur <= 6 && cur > -0.8 && sunAlt(now + 9e5, la, lo) < cur;
    return {now: inNow, win: win};
  }
  function dur(ms) { var m = Math.max(0, Math.round(ms / 6e4)), h = Math.floor(m / 60); return (h ? h + ' h ' : '') + (m % 60) + ' min'; }
  function goldenChip(c) {
    var g = golden(c[0], c[1]), txt;
    if (g.now) txt = '<b>Golden hour now</b><small>Warm low light on the water – the calmest, prettiest swim of the day</small>';
    else if (g.win && g.win.e) txt = '<b>Golden-hour swim in ' + dur(g.win.s - Date.now()) + '</b><small>Lasts about ' + dur(g.win.e - g.win.s) + ', until sunset</small>';
    else txt = '<b>No golden hour today</b><small>The sun stays too high or too low here at this time of year</small>';
    return '<div class="rkGold rkChip" style="--k:#b45309"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-sunrise"/></svg><span>' + txt + '</span></div>';
  }

  /* ---------- live warnings: GDACS (Global Disaster Alert and Coordination System, UN/EC) ---------- */
  var LIVE = null, LIVEP = null;
  function liveLoad() {
    if (LIVEP) return LIVEP;
    var d = new Date(), f = new Date(d.valueOf() - 10 * 864e5), ymd = function (x) { return x.toISOString().slice(0, 10); };
    var url = 'https://www.gdacs.org/gdacsapi/api/events/geteventlist/SEARCH?eventlist=TC;EQ;TS;FL;VO&fromdate=' + ymd(f) + '&todate=' + ymd(d) + '&alertlevel=green;orange;red';
    LIVEP = fetch(url, {cache: 'no-store'}).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) { if (!j || !j.features) throw 0; return j; })
      .catch(function () { return fetch('/water/alerts.json', {cache: 'no-store'}).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; }); })
      .then(function (j) {
        var fs = (j && j.features) || [];
        LIVE = fs.map(function (f) {
          var p = f.properties || {}, g = f.geometry || {}, c = g.type === 'Point' ? g.coordinates : (p.centroid && p.centroid.coordinates) || null;
          if (!c) return null;
          var lvl = String(p.alertlevel || '').toLowerCase(), type = String(p.eventtype || '');
          if (p.iscurrent === false || p.iscurrent === 'false') return null;
          if (type !== 'TC' && lvl === 'green') return null;
          return {t: type, lvl: lvl, name: p.name || p.eventname || '', la: +c[1], lo: +c[0], url: (p.url && (p.url.report || p.url.details)) || 'https://www.gdacs.org/', ctry: p.country || ''};
        }).filter(Boolean);
        return LIVE;
      });
    return LIVEP;
  }
  var REACH = {TC: 1200, EQ: 600, TS: 2000, FL: 250, VO: 100}, TNAME = {TC: 'Tropical cyclone', EQ: 'Earthquake', TS: 'Tsunami', FL: 'Flood', VO: 'Volcano'};

  /* ---------- the bar above the map ---------- */
  function here(c) {
    var m = new Date().getMonth() + 1, out = [];
    R.forEach(function (r) {
      if (!r[2].some(function (b) { return inBox(c[0], c[1], b); })) return;
      var on = r[3].indexOf(m) >= 0, pk = r[4].indexOf(m) >= 0;
      if (r[0] === 'storm' || r[0] === 'algae') { if (!on) return; }
      out.push({r: r, pk: pk});
    });
    return out;
  }
  function chip(k, title, sub, body, src, url) {
    return '<details class="rkChip" style="--k:' + C[k] + '"><summary><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + ICON[k] + '"/></svg><span><b>' + E(title) + '</b><small>' + E(sub) + '</small></span></summary><p>' + E(body) + ' <a href="' + E(url) + '" target="_blank" rel="noopener">' + E(src) + '</a></p></details>';
  }
  var SIG = '';
  function render() {
    var c = center(), b = bar(); if (!c || !b) return;
    var sig = c[0].toFixed(2) + ',' + c[1].toFixed(2) + ',' + (LIVE ? LIVE.length : 'x') + ',' + Math.floor(Date.now() / 3e5);
    if (sig === SIG && b.querySelector('.rkBox')) return; SIG = sig;
    var box = b.querySelector('.rkBox'); if (!box) { box = D.createElement('div'); box.className = 'rkBox'; b.appendChild(box); }
    var h = goldenChip(c);
    (LIVE || []).forEach(function (ev) {
      var d = km(c[0], c[1], ev.la, ev.lo); if (d > (REACH[ev.t] || 300)) return;
      h = chip('live', 'Active ' + (TNAME[ev.t] || 'warning').toLowerCase() + (ev.name ? ': ' + ev.name : ''), (ev.lvl ? ev.lvl.charAt(0).toUpperCase() + ev.lvl.slice(1) + ' alert · ' : '') + Math.round(d) + ' km away', 'Live alert from the Global Disaster Alert and Coordination System. Follow local authorities and lifeguards; beaches may close at short notice.', 'GDACS report', ev.url) + h;
    });
    here(c).forEach(function (x) {
      var r = x.r, sub = r[0] === 'tsunami' ? 'All year · know the way to high ground' : r[0] === 'shark' ? 'All year · follow local shark advice' : r[0] === 'croc' ? 'All year · swim only where it is safe' : (x.pk ? 'Peak month now' : 'In season now') + ' · ' + r[3].map(function (m) { return MN[m - 1]; })[0] + '–' + MN[r[3][r[3].length - 1] - 1];
      h += chip(r[0], r[1], sub, r[5], r[6], r[7]);
    });
    box.innerHTML = h;
  }

  /* ---------- the same hazards drawn on the map ---------- */
  function fc() {
    var m = new Date().getMonth() + 1, fs = [];
    R.forEach(function (r) {
      if ((r[0] === 'storm' || r[0] === 'algae') && r[3].indexOf(m) < 0) return;
      var mt = (r[3].length >= 12 ? 'All year' : MN[r[3][0] - 1] + '–' + MN[r[3][r[3].length - 1] - 1]) + (r[4] && r[4].length && r[3].length < 12 ? ' · peak ' + MN[r[4][0] - 1] + (r[4].length > 1 ? '–' + MN[r[4][r[4].length - 1] - 1] : '') : '');
      r[2].forEach(function (b) { fs.push({type: 'Feature', properties: {k: r[0], c: C[r[0]], n: r[1], mt: mt, w: r[5], sn: r[6], su: r[7]}, geometry: {type: 'Polygon', coordinates: [[[b[1], b[0]], [b[3], b[0]], [b[3], b[2]], [b[1], b[2]], [b[1], b[0]]]]}}); });
    });
    return {type: 'FeatureCollection', features: fs};
  }
  function lfc() { return {type: 'FeatureCollection', features: (LIVE || []).map(function (e) { return {type: 'Feature', properties: {c: C.live}, geometry: {type: 'Point', coordinates: [e.lo, e.la]}}; })}; }
  function paint() {
    var V = W.__dmVec, m = V && V.ok && V.m; if (!m || !m.isStyleLoaded || !m.isStyleLoaded()) return;
    try {
      if (!m.getSource('dmRisk')) {
        m.addSource('dmRisk', {type: 'geojson', data: fc()});
        m.addLayer({id: 'dmRiskF', type: 'fill', source: 'dmRisk', paint: {'fill-color': ['get', 'c'], 'fill-opacity': 0.07}});
        m.addLayer({id: 'dmRiskL', type: 'line', source: 'dmRisk', paint: {'line-color': ['get', 'c'], 'line-width': 1.4, 'line-dasharray': [3, 2], 'line-opacity': 0.75}});
        /* 24.9.78: every hazard zone says what it is and when – name and main months on the map, the full note on a tap */
        m.addLayer({id: 'dmRiskT', type: 'symbol', source: 'dmRisk', layout: {'text-field': ['format', ['get', 'n'], {'font-scale': 1}, '\n', {}, ['get', 'mt'], {'font-scale': 0.9}], 'text-font': ['Noto Sans Regular'], 'text-size': ['interpolate', ['linear'], ['zoom'], 2, 10, 6, 13], 'text-max-width': 14, 'symbol-placement': 'point', 'text-allow-overlap': false, 'text-padding': 8}, paint: {'text-color': ['get', 'c'], 'text-halo-color': 'rgba(255,255,255,.92)', 'text-halo-width': 1.6}});
        m.on('click', 'dmRiskF', function (e) {
          if (e.originalEvent && e.originalEvent._dm) return; var f = e.features && e.features[0]; if (!f) return; var q = f.properties;
          if (m.queryRenderedFeatures(e.point).some(function (x) { return x.layer && x.layer.id !== 'dmRiskF' && x.layer.id !== 'dmRiskL' && x.layer.id !== 'dmRiskT' && x.layer.type !== 'fill' && x.source !== 'openmaptiles'; })) return;
          if (W.maplibregl) new maplibregl.Popup({maxWidth: '300px', offset: 6}).setLngLat(e.lngLat).setHTML('<div class="rkPop" style="--c:' + q.c + '"><b>' + esc(q.n) + '</b><small>' + esc(q.mt) + '</small><p>' + esc(q.w) + '</p>' + (q.su ? '<a href="' + esc(q.su) + '" target="_blank" rel="noopener">Source: ' + esc(q.sn) + '</a> · ' : '') + '<a href="/danger-zones">All danger zones</a></div>').addTo(m);
        });
        m.on('mouseenter', 'dmRiskF', function () { m.getCanvas().style.cursor = 'help'; }); m.on('mouseleave', 'dmRiskF', function () { m.getCanvas().style.cursor = ''; });
      }
      if (!m.getSource('dmLive')) {
        m.addSource('dmLive', {type: 'geojson', data: lfc()});
        m.addLayer({id: 'dmLiveC', type: 'circle', source: 'dmLive', paint: {'circle-radius': 9, 'circle-color': C.live, 'circle-opacity': 0.85, 'circle-stroke-color': '#fff', 'circle-stroke-width': 2.5}});
      } else m.getSource('dmLive').setData(lfc());
    } catch (e) {}
  }
  function tick() { render(); paint(); }
  function init() {
    if (!D.getElementById('map')) return;
    liveLoad().then(tick);
    setInterval(tick, 3000);
    var t = setInterval(function () { var V = W.__dmVec; if (V && V.ok && V.m) { clearInterval(t); V.m.on('styledata', paint); paint(); } }, 500);
  }
  W.DM_RISK_REGIONS = R;
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', init); else init();
})();
