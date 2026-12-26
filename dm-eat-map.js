/* 24.9.58: a short, useful write-up for every place to get on the water – what it is, what to expect, what to ask before you go */
(function (W) {
  var T = {
    divecentre: [['{n} is a dive centre{in}{by}.', 'A dive shop and school{in}, {n} runs trips, courses and kit hire{by}.'],
      ['Ask what visibility and water temperature have been like this week, and whether the boat dives or the shore dives suit your level. Bring your logbook and certification card – without them most centres start you on a check dive.',
       'Beginners usually start with a try-dive in the shallows; certified divers can join the daily boat. Book a day ahead in high season, and leave 24 hours between your last dive and a flight.']],
    divesite: [['{n} is a dive and snorkel club or spot{in}{by}.', 'Divers and snorkellers meet at {n}{in}{by}.'],
      ['Clubs often know the local entry points, currents and seasons better than anyone – visiting divers are usually welcome on club dives if they ask first. Never dive alone, and fly a dive flag where boats pass.']],
    surfschool: [['{n} is a surf school and shop{in}{by}.', 'Boards, wetsuits and lessons: {n}{in}{by}.'],
      ['A first lesson is usually two hours on a soft-top in the white water, wetsuit included. Ask which beach they use on the day – schools move with the swell and the wind – and what the tide is doing.',
       'Board and wetsuit hire is usually by the half day. Tell them your level honestly: the right board size makes the difference between standing up and swimming all session.']],
    kite: [['{n} is a kite and windsurf spot or centre{in}{by}.', 'Wind sports at {n}{in}{by}.'],
      ['Ask which wind direction works here – onshore and cross-shore are friendly, offshore is for experts with a rescue boat. Lessons start on the beach with a trainer kite; plan three days before you ride on your own.']],
    paddlehire: [['{n} hires out SUP boards, kayaks or canoes{in}{by}.', 'Paddle gear to rent at {n}{in}{by}.'],
      ['Hire is usually by the hour; a life jacket should be included – ask for one if not. Paddle into the wind first, so the way back is the easy part, and stay off the water when thunderstorms are forecast.']],
    watersports: [['{n} is a water-sports shop{in}{by}.', 'Gear for the water: {n}{in}{by}.'],
      ['Shops like this often rent as well as sell – wetsuits, boards, fins and dry bags – and the staff know where the wind, waves and quiet water are this week.']],
    boathire: [['{n} rents out boats{in}{by}.', 'Boat hire at {n}{in}{by}.'],
      ['Small electric and motor boats usually need no licence; bigger engines and sailing boats do. Bring ID, check what is included (fuel, life jackets, cover) and how far you may go – most hire areas have limits.']],
    sailing: [['{n} is a sailing club or school{in}{by}.', 'Sailing at {n}{in}{by}.'],
      ['Many clubs offer taster sessions and courses from dinghies to keelboats, and visiting sailors can often ask for a guest mooring or a spot as crew on race evenings.']],
    paddleclub: [['{n} is a rowing, canoe or kayak club{in}{by}.', 'Paddlers and rowers train at {n}{in}{by}.'],
      ['Clubs run beginner courses each season and some open their boathouse for guests. Ask about the house rules on the water – there is usually a set direction of travel along the bank.']],
    cablepark: [['{n} is a wakeboard and water-ski park{in}{by}.', 'Cable riding at {n}{in}{by}.'],
      ['A cable needs no boat – first-timers start on a kneeboard or on the beginner cable and are usually riding within the hour. Boards, helmets and vests are for hire; book a slot on summer weekends.']],
    waterpark: [['{n} is a water park{in}{by}.', 'Slides and pools at {n}{in}{by}.'],
      ['Check the season and the opening hours before you go – many outdoor parks close in winter or open only on fine days – and look for family or evening tickets.']],
    marina: [['{n} is a marina and harbour{in}{by}.', 'Boats come and go at {n}{in}{by}.'],
      ['Marinas are good places for a harbour walk, a fish restaurant and boat trips or hire. Visiting boats call the harbour master for a berth; fuel, water and showers are usually on site.']],
    putin: [['A put-in or take-out for canoes and kayaks{in}{by}.', 'Paddlers launch here{in}{by}.'],
      ['Check the river level and any weirs downstream before you set off, and plan your take-out first. Respect closed sections during bird-breeding season.']],
    slipway: [['A slipway for boats{in}{by}.', 'Launch your boat here{in}{by}.'],
      ['Slipways can be slippery with algae – walk them with care. Some charge a launch fee or need a key; leave the ramp clear once your boat is in the water.']],
    ferry: [['{n} is a ferry and water-taxi pier{in}{by}.', 'Boats leave from {n}{in}{by}.'],
      ['A ferry ride is often the cheapest boat trip there is. Check the timetable for the last boat back – winter services run less often.']]
  };
  function h(s) { var x = 0; for (var i = 0; i < s.length; i++) x = (x * 31 + s.charCodeAt(i)) | 0; return Math.abs(x); }
  W.DMWaterText = function (x) {
    var t = T[x.k]; if (!t) return '';
    var r = h(x.n + x.k), by = x.wt && x.wt.indexOf(x.n) < 0 ? ', ' + x.wt.charAt(0).toLowerCase() + x.wt.slice(1) : '';
    var a = t[0][r % t[0].length].replace('{n}', x.n).replace('{in}', x.town ? ' in ' + x.town : '').replace('{by}', by);
    return a + ' ' + t[1][(r >> 3) % t[1].length];
  };
})(window);
/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. dipmapper.com/terms */
/*! DipMapper 24.8 – "Eat & drink" layer on the swim map: fish restaurants, beach and waterfront bars, cafés.
   Places checked in advance by the nightly job (water/osm) appear at once; when zoomed in, a bounded live OpenStreetMap
   search adds the rest of the view. One tap shows hours, open now, cuisine, parking, website and directions.
   Data © OpenStreetMap contributors, ODbL. A mapped place is not a booking or a verified opening time. */
(function (W, D) {
  'use strict';
  var map, layer, btn, sheet, note, on = false, userOn = false, sig = '', loaded = {}, items = {}, IX = null, live = {}, liveT = 0, busy = 0;
  var KIND = { fish: ['fish', 'Fish & seafood'], bars: ['sunrise', 'Beach & waterfront bar'], water: ['bowl', 'By the water'], food: ['bowl', 'Restaurant'], camp: ['leaf', 'Campsite'] };
  /* 24.9.53: the world layer – every class of DipMapper's ontology (water/world, filled by the nightly OpenStreetMap pass) */
  var GRP = { fish: 'eat', bars: 'drink', water: 'eat', food: 'eat', camp: 'stay' }, GCOL = {}, GOFF = {}, WIX = null, wl = {}, PH = null, fbar = null;
  function wIndex() { if (!WIX) WIX = fetch('/water/world/index.json').then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; }).then(function (ix) {
      (ix.classes || []).forEach(function (c) { KIND[c[0]] = [c[3], c[2]]; GRP[c[0]] = c[1]; }); (ix.groups || []).forEach(function (g) { GCOL[g[0]] = g[3]; }); W.DMWorldIx = ix; filters(ix); return ix; }); return WIX; }
  function photos() { if (!PH) PH = fetch('/water/cur/photos.json').then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; }).then(function (d) { return d.p || {}; }); return PH; }
  function filters(ix) {
    if (!btn || fbar || !(ix.groups || []).length) return;
    fbar = D.createElement('div'); fbar.className = 'eaF2'; fbar.hidden = !on;
    fbar.innerHTML = ix.groups.map(function (g) { return '<button type="button" aria-pressed="true" data-g="' + E(g[0]) + '" style="--c:' + E(g[3]) + '">' + ic(g[2]) + '<span>' + E(g[1]) + '</span></button>'; }).join('');
    btn.parentNode.insertBefore(fbar, note);
    fbar.onclick = function (e) { var b = e.target.closest('button'); if (!b) return; e.preventDefault(); e.stopPropagation(); var g = b.getAttribute('data-g'); GOFF[g] = !GOFF[g]; b.setAttribute('aria-pressed', GOFF[g] ? 'false' : 'true'); sig = ''; draw(); };
  }
  function wRow(r) {
    var id = r[10] ? ({ n: 'node/', w: 'way/', r: 'relation/', a: 'way/' }[r[10][0]] || '') + r[10].slice(1) : 'w' + r[2] + r[3];
    if (items[id] && items[id].src !== 'w') return;
    var wp = (r[5] || '').split('|');
    items[id] = { id: id, k: r[0], n: r[1] || (KIND[r[0]] || KIND.food)[1], la: r[2], lo: r[3], o: r[7] || '', cu: r[11] || '', wb: r[8] || '', ou: (r[9] || '').indexOf('o') >= 0, wc: (r[9] || '').indexOf('w') >= 0,
      wt: r[4] >= 0 && r[4] <= 1000 ? (r[4] < 60 ? 'Right at ' : r[4] + ' m from ') + (wp[0] ? wp[0] + ' (' + wp[1] + ')' : 'the ' + (wp[1] || 'water')) : '', town: r[6] || '', q: r[12] || '', near: r[4], src: 'w', pk: '',
      osm: r[10] ? 'https://www.openstreetmap.org/' + id : '' };
  }
  function world(v) {
    if (v.z < 8) return Promise.resolve();
    return wIndex().then(function (ix) {
      var have = {}; (ix.tiles || []).forEach(function (k) { have[k] = 1; }); var want = [];
      for (var a = Math.floor(v.s); a <= Math.floor(v.n); a++) for (var b = Math.floor(v.wst); b <= Math.floor(v.e); b++) { var k = a + '_' + b; if (have[k] && !wl[k]) want.push(k); }
      return Promise.all(want.slice(0, 16).map(function (k) { wl[k] = 1;
        return fetch('/water/world/' + k.split('_')[0] + '/' + k + '.json').then(function (r) { return r.ok ? r.json() : null; }).then(function (d) { (d && d.e || []).forEach(wRow); }).catch(function () { wl[k] = 0; }); }));
    });
  }
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function ic(n) { return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + n + '"/></svg>'; }
  function S() { try { return state; } catch (e) { return null; } }           /* the swim map's own state (js/app.js) */
  function P(la, lo, z) { try { return project(la, lo, z); } catch (e) { return null; } }
  function U(x, y, z) { try { return unproject(x, y, z); } catch (e) { return null; } }
  function view() {
    var s = S(); if (!s || !map) return null;
    var r = map.getBoundingClientRect(), c = s.mapCenter || s.center; if (!c || !r.width) return null;
    var z = s.zoom, p = P(c[0], c[1], z); if (!p) return null;
    var x0 = p[0] - r.width / 2, y0 = p[1] - r.height / 2, nw = U(x0, y0, z), se = U(x0 + r.width, y0 + r.height, z);
    return nw && se ? { z: z, x0: x0, y0: y0, w: r.width, h: r.height, n: nw[0], wst: nw[1], s: se[0], e: se[1] } : null;
  }
  function add(k, x) {
    var p = x.center || x, t = x.tags || x;
    var name = t.name || x.n; if (!name || p.lat == null && x.la == null) return;
    var id = x.id && x.type ? x.type + '/' + x.id : (x.id || name + p.lat);
    if (k === 'all') k = (x.t && KIND[x.t]) ? x.t : 'restaurant';
    if (items[id] && (items[id].k === 'fish' || items[id].src === 'w')) { if (items[id].src === 'w' && x.im) items[id].im = x.im; return; }
    items[id] = { id: id, k: k, n: name, la: p.lat != null ? p.lat : x.la, lo: p.lon != null ? p.lon : x.lo,
      o: t.opening_hours || x.o || '', cu: (t.cuisine || x.cu || '').replace(/_/g, ' ').replace(/;/g, ', '), wb: t.website || t['contact:website'] || x.wb || '',
      pk: t['dm:parking'] || '', wt: t['dm:water'] || '', ou: t.outdoor_seating === 'yes' || x.ou, im: x.im || '', osm: x.type ? 'https://www.openstreetmap.org/' + x.type + '/' + x.id : (x.id ? 'https://www.openstreetmap.org/' + x.id : '') };
  }
  function baked(v) {
    if (!IX) IX = fetch('/water/osm/index.json').then(function (r) { return r.ok ? r.json() : { k: [] }; }).catch(function () { return { k: [] }; });
    return Promise.all([world(v), IX]).then(function (aa) { var ix = aa[1];
      var want = (ix.k || []).filter(function (k) { var a = k.split('_').map(Number); return a[0] > v.s - 0.1 && a[0] < v.n + 0.1 && a[1] > v.wst - 0.1 && a[1] < v.e + 0.1 && !loaded[k]; }).slice(0, 8);
      return Promise.all(want.map(function (k) {
        loaded[k] = 1;
        return fetch('/water/osm/' + k + '.json').then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
          if (!d) return; (d.fish || []).forEach(function (x) { add('fish', x); }); (d.bars || []).forEach(function (x) { add('bars', x); }); (d.food || []).forEach(function (x) { add(x.tags && /seafood|fish|oyster/i.test(x.tags.cuisine || '') ? 'fish' : 'food', x); });
        }).catch(function () {});
      }));
    });
  }
  function liveSearch(v) {
    if (!userOn && v.z < 15) return Promise.resolve();   /* 24.9.53: the live OpenStreetMap search runs once the visitor turns the layer on or zooms right in – the checked-in-advance places show for everyone */
    if (!W.DMNear || v.z < 13) return Promise.resolve();
    var key = [v.s, v.wst, v.n, v.e].map(function (x) { return x.toFixed(2); }).join(',');
    if (live[key]) return live[key];
    return (live[key] = Promise.all(['fish', 'bars', 'water', 'camp'].concat(v.z >= 14 ? ['all'] : []).map(function (k) {
      return DMNear.bbox(k, v.s, v.wst, v.n, v.e).then(function (a) { a.forEach(function (x) { add(k, x); }); }).catch(function () {});
    })));
  }
  function needNear(cb) {
    if (W.DMNear) return cb();
    var s = D.createElement('script'); s.src = '/dm-osm-near.js?v=' + (W.DM_OSM_V || '0'); s.defer = true; s.onload = cb; s.onerror = cb; D.head.appendChild(s);
  }
  function status(t, spin) { if (!note) return; note.hidden = !t; note.innerHTML = t ? (spin ? '<i class="eaSpin"></i>' : '') + t : ''; }
  /* 24.9.63: what does not fit the chosen activity is greyed out and drawn underneath (e.g. dive shops in ice mode) */
  var ACTW = {swim: ['waterpark'], paddle: ['paddlehire', 'watersports', 'paddleclub', 'putin', 'slipway', 'boathire'], kayak: ['paddlehire', 'watersports', 'paddleclub', 'putin', 'slipway', 'boathire'],
    dive: ['divecentre', 'divesite', 'watersports'], sport: ['surfschool', 'kite', 'cablepark', 'watersports', 'paddlehire', 'sailing'], water: ['surfschool', 'kite', 'cablepark', 'watersports', 'paddlehire', 'sailing'],
    sail: ['marina', 'sailing', 'slipway', 'watersports', 'kite', 'surfschool', 'boathire'],
    boat: ['boathire', 'marina', 'ferry', 'sailing', 'slipway'], raft: ['putin', 'paddleclub', 'paddlehire'], ice: []};
  function curAct() { var b = D.querySelector('#dmActBar [aria-checked="true"],#dmActBar [aria-pressed="true"]'); var a = b ? b.getAttribute('data-a') : ''; if (!a) { try { a = sessionStorage.getItem('dm_act_pick') || ''; } catch (e) {} } return a || ''; }
  function actOk(k) {
    if (GRP[k] !== 'water') return true;
    var a = curAct(); if (!a) return true;
    for (var key in ACTW) if (a.indexOf(key) === 0) return ACTW[key].indexOf(k) >= 0;
    return true;
  }
  D.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('#dmActBar button')) setTimeout(function () { try { draw(); } catch (er) {} }, 60); }, true);
  /* 24.9.63: a place the map already shows (swim spot, pick, town) is not drawn a second time by this layer */
  function nrm(n) { return String(n || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/\b(badeanlage|strandbad|seebad|freibad|flussbad|bad|lido|plage|playa|spiaggia|beach|bathing area|bathing place|baths?)\b/g, '').replace(/[^a-z0-9]+/g, ''); }
  var DUP = null, DUPT = 0, BATH = /(^|[^a-z])(strandbad|seebad|freibad|flussbad|naturbad|badi|badeanlage|badeplatz|schwimmbad|hallenbad)/i;
  function dupe(n) {
    if (!DUP || Date.now() - DUPT > 1500) { DUP = {}; DUPT = Date.now();
      [].forEach.call(D.querySelectorAll('#map .marker,#map .dmStar,#map [data-mid],.resultName'), function (e) { var t = nrm(String(e.getAttribute('aria-label') || e.getAttribute('title') || e.textContent).replace(/^DipMapper pick:\s*/, '').split(' · ')[0]); if (t.length > 3) DUP[t] = 1; }); }
    var k = nrm(n); return k.length > 3 && !!DUP[k];
  }
  function draw() {
    var v = view(); if (!v || !layer) return;
    var h = '', n = 0, cell = {}, G = v.z >= 15 ? 0 : 26;
    function rank(x) { return (actOk(x.k) ? 0 : 6) + (curAct() && GRP[x.k] !== 'water' ? 3 : 0) + (x.k === 'fish' || x.k === 'bars' || x.k === 'beachbar' ? 0 : 2) + (x.near >= 0 && x.near <= 300 || x.wt ? 0 : 1); }
    Object.keys(items).sort(function (a, b) { return rank(items[a]) - rank(items[b]); }).forEach(function (id) {
      var x = items[id]; if (GOFF[GRP[x.k] || 'eat']) return; if (dupe(x.n) || (BATH.test(x.n) && (GRP[x.k] === 'water' || x.k === 'beachbar'))) return; var dim = !actOk(x.k), sec = !dim && !!curAct() && GRP[x.k] !== 'water';   /* 24.9.70: with an activity chosen, food, stays, sights and practical places stay small and underneath – the activity ranks highest */ if (x.la < v.s || x.la > v.n || x.lo < v.wst || x.lo > v.e) return;
      var p = P(x.la, x.lo, v.z), l = p[0] - v.x0, t = p[1] - v.y0; n++;
      if (G) { var c = Math.floor(l / G) + '_' + Math.floor(t / G); if (cell[c]) return; cell[c] = 1; }   /* one pin per small square until zoomed in: no pile-ups */
      h += '<button type="button" class="eaPin k-' + x.k + (dim ? ' dim' : '') + (sec ? ' sec' : '') + '" data-id="' + E(id) + '" style="' + (GCOL[GRP[x.k]] && !/^(fish|bars|water)$/.test(x.k) ? 'background:' + GCOL[GRP[x.k]] + ';' : '') + 'left:' + l.toFixed(1) + 'px;top:' + t.toFixed(1) + 'px" aria-label="' + E(x.n) + '">' + ic((KIND[x.k] || KIND.food)[0]) + '</button>';
    });
    layer.innerHTML = h;
    return n;
  }
  function refresh() {
    var v = view(); if (!v) return;
    if (v.z < 11) { layer.innerHTML = ''; status('Zoom in to see where to get on the water, eat, drink and stay'); return; }
    var my = ++busy; status('Finding dive centres, hire, clubs, places to eat, drink and stay …', 1);
    baked(v).then(function () { if (my === busy) draw(); return new Promise(function (ok) { needNear(ok); }); }).then(function () { return liveSearch(v); }).then(function () {
      if (my !== busy) return; var n = draw();
      status(n ? n + ' places in view – tap one' + (v.z < 14 ? ' · zoom in for every restaurant, bar and café' : '') : (v.z < 13 ? 'Zoom in further to search this area live' : 'Nothing mapped in this view yet'));
      if (n) setTimeout(function () { if (my === busy) status(''); }, 3500);
    });
  }
  function openNow(o) { try { return W.DMNear && DMNear.open ? DMNear.open(o) : null; } catch (e) { return null; } }
  function show(id) {
    var x = items[id]; if (!x) return;
    var k = KIND[x.k] || KIND.food, op = x.o ? openNow(x.o) : null;
    var dir = 'https://www.openstreetmap.org/directions?to=' + x.la.toFixed(5) + '%2C' + x.lo.toFixed(5);
    var lead = (x.src === 'w' ? k[1] + (x.town ? ' in ' + x.town : '') + (x.wt ? ', ' + x.wt.charAt(0).toLowerCase() + x.wt.slice(1) : '') + '.' + (x.ou ? ' Tables outside.' : '') + (x.wc ? ' Step-free access mapped.' : '') : ''); if (x.src === 'w' && W.DMWaterText) { var wtx = W.DMWaterText(x); if (wtx) lead = wtx; } if (x.k === 'marina' && W.dmMarinaInfo) lead = (lead ? lead + ' ' : '') + W.dmMarinaInfo({type: 'marina', la: x.la, lo: x.lo, osm: x.t || null}, !!(W.dmIsCH && W.dmIsCH(x.la, x.lo)));
    sheet.innerHTML = '<button type="button" class="eaX" aria-label="Close">×</button>' + (x.im ? '<img class="eaPh" src="' + E(x.im) + '" alt="' + E(x.n) + '" loading="lazy" decoding="async" width="480" height="270" onerror="this.remove()">' : '') + '<p class="eaK k-' + x.k + '">' + ic(k[0]) + k[1] + (x.cu && k[1].toLowerCase().indexOf(x.cu.toLowerCase()) < 0 ? ' · ' + E(x.cu) : '') + '</p><h3>' + E(x.n) + '</h3>' + (lead ? '<p class="eaD">' + E(lead) + '</p>' : '') +
      '<ul class="eaF">' + (x.o ? '<li>' + ic('calendar') + (op === true ? '<b class="eaOpen">Open now</b> · ' : op === false ? '<b class="eaShut">Closed now</b> · ' : '') + E(x.o) + '</li>' : '<li>' + ic('calendar') + 'Opening hours not mapped – check before you go</li>') +
      (x.wt && x.src !== 'w' ? '<li>' + ic('wave') + 'By the ' + E(x.wt) + '</li>' : '') + (x.ou ? '<li>' + ic('sunrise') + 'Outdoor seating</li>' : '') + (x.pk ? '<li><span class="eaP">P</span>Parking ' + E(x.pk) + '</li>' : '') + '</ul>' +
      '<p class="eaA"><a href="' + dir + '" target="_blank" rel="noopener">' + ic('pin') + ' Directions</a>' + (/^https?:\/\//.test(x.wb) ? '<a href="' + E(x.wb) + '" target="_blank" rel="noopener nofollow">' + ic('globe') + ' Website</a>' : '') + (x.osm ? '<a href="' + x.osm + '" target="_blank" rel="noopener">' + ic('map') + ' Map entry</a>' : '') + '</p>' +
      '<p class="eaC">© OpenStreetMap contributors · hours as mapped</p>';
    sheet.hidden = false; sheet.querySelector('.eaX').onclick = function () { sheet.hidden = true; };
    if (!x.im && x.q) photos().then(function (p) { var f = p[x.q]; if (!f || x.im) return; x.im = 'https://commons.wikimedia.org/wiki/Special:FilePath/' + f + '?width=480'; if (!sheet.hidden && sheet.querySelector('h3') && sheet.querySelector('h3').textContent === x.n) show(id); });
  }
  function toggle(v) {
    on = v == null ? !on : v; if (v == null) { try { localStorage.setItem('dm_eat_layer', on ? 'on' : 'off'); } catch (e) {} } btn.setAttribute('aria-pressed', on ? 'true' : 'false'); btn.classList.toggle('on', on);
    layer.hidden = !on; if (fbar) fbar.hidden = !on; if (on) wIndex(); if (!on) { sheet.hidden = true; status(''); busy++; return; }
    sig = ''; refresh();
  }
  function mount() {
    map = D.getElementById('map'); if (!map || !S()) return false;
    if (!btn || !D.body.contains(btn)) {
      var bar = D.createElement('div'); bar.className = 'eaBar';
      bar.innerHTML = '<button type="button" class="eaBtn' + (on ? ' on' : '') + '" aria-pressed="' + on + '">' + ic('bowl') + '<span><b>On the water, eat, drink &amp; stay</b><small>everything around you</small></span></button><p class="eaNote" aria-live="polite" hidden></p>';
      map.appendChild(bar);
      btn = bar.querySelector('.eaBtn'); note = bar.querySelector('.eaNote'); btn.onclick = function (e) { e.preventDefault(); e.stopPropagation(); userOn = true; toggle(); };
    }
    return true;
  }
  function ensureLayer() {
    if (!map) return;
    mount();
    if (!layer || !map.contains(layer)) { layer = D.createElement('div'); layer.className = 'eaLayer'; layer.hidden = !on; var ov = map.querySelector('.dmOverlay'); if (ov) map.insertBefore(layer, ov); else map.appendChild(layer);
      layer.addEventListener('click', function (e) { var b = e.target.closest('.eaPin'); if (b) { e.preventDefault(); e.stopPropagation(); show(b.getAttribute('data-id')); } }, true); }
    if (!sheet || !map.contains(sheet)) { sheet = D.createElement('div'); sheet.className = 'eaSheet'; sheet.hidden = true; map.appendChild(sheet); }
  }

  /* 24.8.1: official beach programmes outside Europe (US EPA BEACH Act, NSW Beachwatch) – always shown when zoomed in */
  var OGI = null, ogT = {}, ogL = null, ogSig = '';
  var OGS = { epa: ['US EPA BEACH Act', 'Monitored for water quality by the state under the US BEACH Act. Check the local advisory before you swim.'], nsw: ['NSW Beachwatch', 'Monitored by NSW Beachwatch. Rating of the latest sample: 1 = good … 4 = poor.'] };
  function og() {
    var v = view(); if (!v || !map) return;
    if (!ogL || !map.contains(ogL)) { ogL = D.createElement('div'); ogL.className = 'eaLayer ogLayer'; var ov = map.querySelector('.dmOverlay'); if (ov) map.insertBefore(ogL, ov); else map.appendChild(ogL);
      ogL.addEventListener('click', function (e) { var b = e.target.closest('.ogPin'); if (!b) return; e.preventDefault(); e.stopPropagation(); var r = JSON.parse(b.getAttribute('data-r')), S2 = OGS[r[4]] || ['Official programme', ''];
        sheet.innerHTML = '<button type="button" class="eaX" aria-label="Close">×</button><p class="eaK">' + ic('shield') + 'Official beach · ' + E(S2[0]) + (r[5] ? ' · ' + E(r[4] === 'nsw' ? 'latest rating ' + r[5] : r[5]) : '') + '</p><h3>' + E(r[2]) + '</h3><p class="eaC" style="font-size:14px;color:#24393e">' + E(S2[1]) + '</p><p class="eaA"><a href="https://www.openstreetmap.org/directions?to=' + r[0] + '%2C' + r[1] + '" target="_blank" rel="noopener">' + ic('pin') + ' Directions</a><a href="' + E(r[6]) + '" target="_blank" rel="noopener">' + ic('globe') + ' Source</a></p>';
        sheet.hidden = false; sheet.querySelector('.eaX').onclick = function () { sheet.hidden = true; }; }, true); }
    if (v.z < 8) { ogL.innerHTML = ''; return; }
    if (!OGI) OGI = fetch('/water/og/index.json').then(function (r) { return r.ok ? r.json() : { tiles: [] }; }).catch(function () { return { tiles: [] }; });
    OGI.then(function (ix) {
      var ks = (ix.tiles || []).filter(function (k) { var a = k.split('_').map(Number); return a[0] <= v.n && a[0] + 2 >= v.s && a[1] <= v.e && a[1] + 2 >= v.wst; }).slice(0, 6);
      return Promise.all(ks.map(function (k) { return ogT[k] || (ogT[k] = fetch('/water/og/' + k + '.json').then(function (r) { return r.ok ? r.json() : { p: [] }; }).catch(function () { return { p: [] }; })); }));
    }).then(function (ts) {
      var v2 = view(); if (!v2) return; var h = '';
      ts.forEach(function (t) { (t.p || []).forEach(function (r) { if (r[0] < v2.s || r[0] > v2.n || r[1] < v2.wst || r[1] > v2.e) return; var p = P(r[0], r[1], v2.z);
        h += '<button type="button" class="ogPin" style="left:' + (p[0] - v2.x0).toFixed(1) + 'px;top:' + (p[1] - v2.y0).toFixed(1) + 'px" data-r="' + E(JSON.stringify(r)) + '" aria-label="' + E(r[2]) + ' – official beach">' + ic('shield') + '</button>'; }); });
      ogL.innerHTML = h;
    });
  }
  function loop() {
    ensureLayer();
    var s0 = S(), c0 = s0 && (s0.mapCenter || s0.center); var g0 = c0 ? c0[0].toFixed(3) + c0[1].toFixed(3) + s0.zoom : ''; if (g0 && g0 !== ogSig) { ogSig = g0; og(); }
    if (on) { var s = S(), c = s && (s.mapCenter || s.center), r = map.getBoundingClientRect(); var g = c ? c[0].toFixed(4) + c[1].toFixed(4) + s.zoom + '|' + Math.round(r.width) + 'x' + Math.round(r.height) : '';
      if (g !== sig) { sig = g; draw(); clearTimeout(liveT); liveT = setTimeout(refresh, 450); } }
    W.requestAnimationFrame(loop);
  }
  function start() {
    if (!mount()) return setTimeout(start, 300);
    ensureLayer(); loop();
    var pref = null; try { pref = localStorage.getItem('dm_eat_layer'); } catch (e) {}
    if (/[?&]eat=1\b/.test(location.search)) userOn = true;
    if (pref !== 'off') setTimeout(function () { toggle(true); }, 600);   /* 24.9.53: on by default – places to eat, drink, stay and explore show on the live map at once */
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start); else start();
})(window, document);
