/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. dipmapper.com/terms */
/*! DipMapper 24.9.6 – Today's top 3: three things to do on the water picked for where you are, today's weather and the date.
   Reads the curated catalogue (picks.json), the MET Norway forecast and the season of every place; writes each pick up in plain
   words with everything worth knowing – why today, how far, the season, contacts and the way there. */
(function (W, D) {
  'use strict';
  var MON = 'January February March April May June July August September October November December'.split(' '), MS = MON.map(function (m) { return m.slice(0, 3); });
  var G = { warm: ['Thermal bath', 'Sauna & swim', 'Hot spring'], indoor: ['Aquarium', 'Water park'], swim: ['Beach', 'Lake and river swimming', 'Ocean or tidal pool', 'Swimming', 'Waterfall swim', 'Snorkelling', 'Snorkelling trip', 'Kayaking', 'Rafting', 'Surf park', 'Wind sports'],
    boat: ['Scenic cruise', 'Ferry', 'Boat trip', 'Island boat trip', 'Culinary cruise', 'Glass-bottom boat', 'Glow-worm boat', 'Bioluminescence', 'Boat rental', 'Fjord', 'Lagoon'],
    wild: ['Whale watching', 'Seal watching', 'Dolphin watching', 'Seabirds', 'Wildlife boat trip', 'Seal centre', 'Turtle watching', 'Marine wildlife', 'Shore wildlife', 'Waterfall'], dive: ['Diving', 'Wreck dive'] };
  function grp(a) { for (var k in G) if (G[k].indexOf(a) >= 0) return k; return 'other'; }
  var TIP = { indoor: 'Weekday mornings are the quietest; tickets bought online are often cheaper and skip the queue.', warm: 'Bring a towel and flip-flops; weekday mornings and late evenings are usually the quietest.', swim: 'Check the flag or the local water notice when you arrive, and keep something warm for afterwards.',
    boat: 'Be at the pier ten minutes early and sit on the open deck on the way out – the views are best from there.', wild: 'Pick an operator that keeps its distance from the animals; mornings tend to be calmer on the water.',
    dive: 'Bring your certification card and log book; most centres want to see them before the first dive.', other: 'Opening times can change at short notice – check before you set off.' };
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function ic(n) { return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + n + '"/></svg>'; }
  function km(a, b, c, d) { var R = Math.PI / 180, x = Math.sin((c - a) * R / 2), y = Math.sin((d - b) * R / 2); return 12742 * Math.asin(Math.sqrt(x * x + Math.cos(a * R) * Math.cos(c * R) * y * y)); }
  function season(se, m) {   /* true in season, false out, null unknown, 'all' all year */
    se = se || ''; if (/^all year/i.test(se)) return 'all';
    var on = {}, mm = se.match(new RegExp('(' + MS.join('|') + ')\\w*\\s*[–-]\\s*(' + MS.join('|') + ')', 'i'));
    if (mm) { var a = MS.indexOf(mm[1].slice(0, 3)), b = MS.indexOf(mm[2].slice(0, 3)), i = a; for (var n = 0; n < 12; n++) { on[i] = 1; if (i === b) break; i = (i + 1) % 12; } }
    (se.match(new RegExp('\\b(' + MS.join('|') + ')\\b', 'g')) || []).forEach(function (t) { on[MS.indexOf(t)] = 1; });
    return Object.keys(on).length ? !!on[m] : null;
  }
  function weather(la, lo) {
    var ctl = W.AbortController ? new AbortController() : null; setTimeout(function () { if (ctl) ctl.abort(); }, 6000);
    return fetch('https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=' + la.toFixed(3) + '&lon=' + lo.toFixed(3), { signal: ctl ? ctl.signal : undefined }).then(function (r) { return r.json(); }).then(function (j) {
      var s = j.properties.timeseries[0].data, d = s.instant.details, n1 = (s.next_1_hours || s.next_6_hours || {});
      return { t: d.air_temperature, w: d.wind_speed || 0, rain: (n1.details || {}).precipitation_amount || 0, sym: ((n1.summary || {}).symbol_code || '').replace(/_(day|night|polartwilight)$/, '') };
    }).catch(function () { return null; });
  }
  function mood(wx, m, h) {
    if (!wx) return { k: m >= 5 && m <= 8 ? 'warm' : 'cold', txt: (m >= 5 && m <= 8 ? 'It is summer' : m >= 11 || m <= 2 ? 'It is the cold season' : 'It is ' + (m < 5 ? 'spring' : 'autumn')) + ', ' + MON[m] + '.' };
    var t = Math.round(wx.t), wet = wx.rain > 0.2 || /rain|sleet|snow|shower/.test(wx.sym), windy = wx.w >= 9, sunny = /clear|fair/.test(wx.sym);
    var k = wet || t < 12 ? 'cold' : t >= 22 && !windy ? 'hot' : windy ? 'windy' : 'mild';
    var txt = k === 'cold' ? (wet ? 'Wet' : 'Cold') + ' and ' + t + ' °C right now – a day for warm water or something under a roof.' :
      k === 'hot' ? (sunny ? 'Sunny, ' : '') + t + ' °C and hardly any wind – a day to get into the water.' :
      k === 'windy' ? t + ' °C with a strong wind of ' + Math.round(wx.w * 3.6) + ' km/h – sheltered spots and indoor water win today.' :
      t + ' °C and calm – good for being out on the water, a little fresh for a long swim.';
    if (h >= 17 && k !== 'hot') txt += ' And with the evening coming, warm water and boats with dinner are the classics.';
    return { k: k, txt: txt };
  }
  function score(p, d, k, m, h) {
    var g = grp(p.a), s = (p.s || 50) / 2, se = season(p.se, m);
    s += se === true ? 30 : se === 'all' ? 12 : se === false ? -60 : 0;
    s -= d < 40 ? d / 6 : 6.7 + (d - 40) / 3;   /* nearby matters: beyond 40 km every 3 km costs a point */
    if (k === 'cold') s += g === 'warm' ? 50 : g === 'indoor' ? 35 : g === 'swim' ? -55 : g === 'boat' ? -5 : g === 'wild' ? -10 : 0;
    if (k === 'hot') s += g === 'swim' ? 45 : g === 'boat' ? 15 : g === 'warm' ? -25 : g === 'indoor' ? -15 : 0;
    if (k === 'windy') s += p.a === 'Wind sports' ? 40 : g === 'warm' || g === 'indoor' ? 30 : g === 'boat' || g === 'wild' ? -30 : g === 'swim' ? -20 : 0;
    if (k === 'mild') s += g === 'boat' || g === 'wild' ? 25 : g === 'warm' ? 10 : 0;
    if (h >= 17) s += g === 'warm' ? 10 : p.a === 'Culinary cruise' ? 20 : 0;
    return s;
  }
  function write(p, d, mo, m, where) {
    var se = season(p.se, m), drive = d < 2 ? 'a short walk' : d < 25 ? 'about ' + Math.max(10, Math.round(d * 1.4)) + ' minutes by car' : d < 60 ? 'about an hour by car' : '';
    var WHY = { cold: { warm: 'Warm water is the best answer to a day like this.', indoor: 'Under a roof, whatever the weather does.', boat: 'Heated cabins and big windows make a grey day on the water surprisingly good.', wild: 'Dress warmly – cold days often bring the calmest water.', swim: 'Only for the hardy today.', dive: 'Under water the weather matters less than up here.', other: '' },
      hot: { swim: 'Exactly the day it is made for.', boat: 'The breeze on deck is the best air-conditioning there is.', warm: 'Better saved for the evening.', indoor: 'A cool escape from the heat.', wild: 'Calm, clear days are the best for spotting animals.', dive: 'Warm, calm days mean the best visibility.', other: '' },
      windy: { warm: 'Sheltered and warm while the wind blows.', indoor: 'Under a roof, out of the wind.', swim: 'Pick the sheltered side of the water today.', boat: 'Expect some waves today.', wild: 'Rough water – check that trips are running.', dive: 'Ask about conditions before you go.', other: '' },
      mild: { boat: 'Calm and fresh – ideal for an hour on the water.', wild: 'Calm water makes for good sightings.', warm: 'A warm soak finishes a fresh day perfectly.', indoor: 'Good for any weather.', swim: 'Bracing, but doable for the brave.', dive: 'Ask the centre about visibility today.', other: '' } };
    var parts = [];
    parts.push((WHY[mo.k] || WHY.mild)[grp(p.a)] || '');
    parts.push(E(p.n) + ' is ' + (d < 1 ? 'right here' : Math.round(d) + ' km from ' + E(where)) + (drive ? ' – ' + drive : '') + '.');
    if (p.w) parts.push(E(p.w));
    parts.push(se === true ? 'It is in season now' + (p.se ? ' (' + E(p.se.replace(/^Best\s*/i, 'best ').replace(/^Listed months:\s*/i, '')) + ')' : '') + '.' : se === 'all' ? 'It works all year round.' : p.se ? (/^season/i.test(p.se) ? E(p.se) : 'Season: ' + E(p.se)) + '.' : '');
    parts.push(TIP[grp(p.a)]);
    return parts.filter(Boolean).join(' ');
  }
  function photo(el, p) {
    function go() { if (!W.dmTourPhoto) return; W.dmTourPhoto(p.n, 800, p.la.toFixed(4) + '|' + p.lo.toFixed(4)).then(function (v) { if (!v) return; var im = new Image(); im.onload = function () { el.style.backgroundImage = 'url("' + v.src + '")'; el.classList.add('on'); el.title = 'Photo: ' + (v.by || '') + ' · ' + (v.lic || ''); }; im.src = v.src; }).catch(function () {}); }
    if (W.dmTourPhoto) return go();
    var q = W.__dm3Q || (W.__dm3Q = []); q.push(go); if (q.length > 1) return;
    var prev = W.__dmTourCb; W.__dmTourCb = function () { (W.__dm3Q || []).forEach(function (f) { f(); }); W.__dm3Q = []; if (prev) prev(); };
    if (!D.getElementById('dmTourJs')) { var s = D.createElement('script'); s.id = 'dmTourJs'; s.src = '/dm-tour.js?v=' + (W.DM_TOUR_V || '0'); D.head.appendChild(s); }
  }
  var ROUTES = {}; try { ROUTES = JSON.parse((D.getElementById('dm-experience-routes') || {}).textContent || '{}'); } catch (e) {}
  function run(box, la, lo, where) {
    var now = new Date(), m = now.getMonth(), h = now.getHours();
    box.querySelector('.t3S').innerHTML = '<i class="eaSpin"></i> Reading today’s weather and seasons around ' + E(where) + ' …';
    Promise.all([(window.dmPicksP=window.dmPicksP||fetch('/picks.json').then(function(r){if(!r.ok)throw Error('Catalogue unavailable');return r.json()}).catch(function(e){window.dmPicksP=null;throw e})), weather(la, lo)]).then(function (res) {
      var P = res[0].filter(function (p) { return p.la != null; }), wx = res[1], mo = mood(wx, m, h);
      var pool = P.map(function (p) { return [p, km(la, lo, p.la, p.lo)]; }).filter(function (x) { return x[1] <= 250; });
      if (pool.length < 6) pool = P.map(function (p) { return [p, km(la, lo, p.la, p.lo)]; }).filter(function (x) { return x[1] <= 900; });
      pool.forEach(function (x) { x[2] = score(x[0], x[1], mo.k, m, h); }); pool.sort(function (a, b) { return b[2] - a[2]; });
      var pick = [], used = {};
      pool.forEach(function (x) { var g = grp(x[0].a) + (grp(x[0].a) === 'other' ? x[0].a : ''); if (pick.length < 3 && !used[g + (pick.length === 2 ? '' : '')]) { used[g] = 1; pick.push(x); } });
      if (pick.length < 3) pool.forEach(function (x) { if (pick.length < 3 && pick.indexOf(x) < 0 && !pick.some(function (y) { return y[0].a === x[0].a; })) pick.push(x); });
      if (pick.length < 3) pool.forEach(function (x) { if (pick.length < 3 && pick.indexOf(x) < 0) pick.push(x); });
      box.querySelector('.t3S').innerHTML = now.toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' }) + ', ' + E(where) + ': ' + E(mo.txt);
      box.querySelector('.t3L').innerHTML = pick.map(function (x, i) {
        var p = x[0], d = x[1], se = season(p.se, m), guide = ROUTES[p.id] || (p.pg ? '/' + p.pg + '#' + p.id : '');
        return '<li><div class="t3P" data-i="' + i + '"><span class="t3N">' + (i + 1) + '</span></div><div class="t3B"><p class="t3K">' + E(p.i || '') + ' ' + E(p.a) + ' · ' + E(p.g || p.c || '') + '</p><h3>' + E(p.n) + '</h3>' +
          '<p class="t3C"><span>' + ic('pin') + (d < 10 ? d.toFixed(1) : Math.round(d)) + ' km</span><span>' + ic('calendar') + (se === true ? 'In season' : se === 'all' ? 'All year' : 'Check season') + '</span>' + (wx ? '<span>' + ic('sunrise') + Math.round(wx.t) + ' °C now</span>' : '') + '</p>' +
          '<p class="t3D">' + write(p, d, mo, m, where) + '</p>' +
          '<p class="eaA">' + (guide ? '<a href="' + E(guide) + '">' + ic('book') + ' Full guide</a>' : '') + '<a href="https://www.openstreetmap.org/directions?to=' + p.la + '%2C' + p.lo + '" target="_blank" rel="noopener">' + ic('pin') + ' Directions</a>' + (p.u ? '<a href="' + E(p.u) + '" target="_blank" rel="noopener nofollow">' + ic('globe') + ' Website</a>' : '') + (p.p ? '<a href="tel:' + E(p.p.replace(/[^+\d]/g, '')) + '">' + ic('phone') + ' ' + E(p.p) + '</a>' : '') + '</p></div></li>';
      }).join('');
      [].forEach.call(box.querySelectorAll('.t3P'), function (el) { photo(el, pick[+el.getAttribute('data-i')][0]); });
    }).catch(function () { box.querySelector('.t3S').textContent = 'Today’s picks could not be loaded – the full list below still works.'; });
  }
  function start() {
    var col = D.getElementById('xStat'); if (!col) return;
    var box = D.createElement('section'); box.className = 't3Box'; box.id = 'today';
    box.innerHTML = '<h2>' + ic('sparkle') + ' Today’s top 3 for you</h2><p class="t3S"></p><ol class="t3L"></ol>';
    col.parentNode.insertBefore(box, col);
    var c = null; try { c = JSON.parse(localStorage.getItem('dm_loc') || 'null'); } catch (e) {}
    if (c && typeof c.la === 'number') return run(box, c.la, c.lo, c.name || 'your area');
    var s = box.querySelector('.t3S');
    s.innerHTML = '<button type="button" class="tlLoc">' + ic('locate') + ' Use my location</button> and get the three best things to do on the water today – picked for your weather and the season.';
    s.querySelector('button').onclick = function () {
      if (!navigator.geolocation) return; s.innerHTML = '<i class="eaSpin"></i> Finding you …';
      navigator.geolocation.getCurrentPosition(function (g) { var la = g.coords.latitude, lo = g.coords.longitude; try { localStorage.setItem('dm_loc', JSON.stringify({ la: la, lo: lo, t: Date.now(), acc: Math.round(g.coords.accuracy || 0) })); } catch (e) {} run(box, la, lo, 'your area'); },
        function () { s.textContent = 'Location blocked – allow it in the browser for today’s picks near you.'; }, { timeout: 12000, maximumAge: 600000 });
    };
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start); else start();
})(window, document);
