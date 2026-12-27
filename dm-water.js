/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/*! DipMapper 23.89 – "Should I dip?" score, nature and water knowledge (Wikidata, GBIF), welcome intro, quick search (Ctrl+K), poster, offline copy and embed. dipmapper.com/terms */
(function (W, D) {
  'use strict';
  var LS = {}; try { LS = W.localStorage; } catch (e) { LS = null; }
  function lsGet(k, maxAge) { try { var o = JSON.parse(LS.getItem(k) || 'null'); if (o && Date.now() - o.t < maxAge) return o.v; } catch (e) {} return null; }
  function lsSet(k, v) { try { LS.setItem(k, JSON.stringify({ t: Date.now(), v: v })); } catch (e) {} }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function ic(n) { return '<svg class="ic" aria-hidden="true" focusable="false"><use href="/icons.svg#i-' + n + '"/></svg>'; }
  function each(s, f, r) { [].forEach.call((r || D).querySelectorAll(s), f); }
  function lazy(el, f, m) { if (!('IntersectionObserver' in W)) return f(); var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { io.disconnect(); f(); } }); }, { rootMargin: m || '400px' }); io.observe(el); }
  function okLL(la, lo) { return isFinite(la) && isFinite(lo) && Math.abs(la) <= 90 && Math.abs(lo) <= 180 && !(la === 0 && lo === 0); }
  function getJSON(u, ms) {
    var c = W.AbortController ? new AbortController() : null, t = c ? setTimeout(function () { c.abort(); }, ms || 15000) : 0;
    return fetch(u, c ? { signal: c.signal, headers: { Accept: 'application/json' } } : {}).then(function (r) { clearTimeout(t); if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); });
  }
  var DAY = 864e5;

  /* ---------- 1. Should I dip? Seven days scored for swimming, water clarity, sun window, wetsuit and gear ---------- */
  function sunElev(lat, lon, date) {
    var rad = Math.PI / 180, d = (date - Date.UTC(2000, 0, 1, 12)) / DAY, g = (357.529 + 0.98560028 * d) * rad, q = 280.459 + 0.98564736 * d;
    var L = (q + 1.915 * Math.sin(g) + 0.020 * Math.sin(2 * g)) * rad, e = (23.439 - 0.00000036 * d) * rad;
    var ra = Math.atan2(Math.cos(e) * Math.sin(L), Math.cos(L)), dec = Math.asin(Math.sin(e) * Math.sin(L));
    var gmst = (18.697374558 + 24.06570982441908 * d) % 24, lst = (gmst * 15 + lon) * rad, ha = lst - ra;
    return Math.asin(Math.sin(lat * rad) * Math.sin(dec) + Math.cos(lat * rad) * Math.cos(dec) * Math.cos(ha)) / rad;
  }
  function wetsuit(t) {
    if (t == null) return 'The water temperature is not measured here (lakes and rivers often are not) – check the board or the lifeguard before you go in.';
    t = Math.round(t);
    if (t >= 24) return 'About ' + Math.round(t) + ' °C: no wetsuit needed.';
    if (t >= 21) return 'About ' + Math.round(t) + ' °C: comfortable; a thin shorty or rash vest for long swims.';
    if (t >= 18) return 'About ' + Math.round(t) + ' °C: fresh – a shorty or 2 mm suit for anything longer than a dip.';
    if (t >= 15) return 'About ' + Math.round(t) + ' °C: cold – a 3/2 mm full suit for swims; go in slowly and stay near the shore.';
    if (t >= 12) return 'About ' + Math.round(t) + ' °C: very cold – 4/3 mm suit, cap and gloves; short swims only, never alone.';
    return 'About ' + Math.round(t) + ' °C: cold-water shock is likely – 5 mm suit, boots and gloves, very short swims with someone on the shore.';
  }
  function dayScore(d) {
    var s = 100, why = [];
    if (d.tx != null) { if (d.tx < 14) { s -= 35; why.push('cool air'); } else if (d.tx < 18) { s -= 20; why.push('fresh air'); } else if (d.tx < 22) { s -= 8; } else if (d.tx > 34) { s -= 10; why.push('heat'); } }
    if (d.sst != null) { if (d.sst < 14) { s -= 30; why.push('cold water'); } else if (d.sst < 17) { s -= 18; why.push('chilly water'); } else if (d.sst < 20) s -= 8; }
    if (d.w > 40) { s -= 35; why.push('strong wind'); } else if (d.w > 30) { s -= 20; why.push('windy'); } else if (d.w > 20) s -= 8;
    if (d.g > 60) { s -= 15; why.push('gusts'); }
    if (d.wave != null) { if (d.wave > 2) { s -= 35; why.push('big waves'); } else if (d.wave > 1.2) { s -= 20; why.push('waves'); } else if (d.wave > 0.6) s -= 8; }
    if (d.r > 10) { s -= 15; why.push('rain'); } else if (d.r > 3) s -= 6;
    return { s: Math.max(0, Math.min(100, Math.round(s))), why: why };
  }
  function verdict(s) { return s >= 75 ? ['great', 'Great day for a dip'] : s >= 55 ? ['good', 'Good, with the usual care'] : s >= 35 ? ['fair', 'Marginal – check on site'] : ['poor', 'Better another day']; }
  var GEAR = {
    beach: ['Towel and a dry layer', 'Water bottle', 'Sun cream (reef-safe) and a hat', 'Cash or card for parking and a drink'],
    under: ['Mask, snorkel and fins (or your rental booking)', 'Rash vest or wetsuit', 'Reef-safe sun cream', 'Certification card and log book for dives'],
    wild: ['Binoculars', 'Warm, windproof layer for the boat', 'Seasickness tablets', 'Camera with a strap'],
    boat: ['Ticket or booking', 'Warm layer for the open deck', 'Sunglasses and sun cream'],
    paddle: ['Buoyancy aid', 'Dry bag for phone and keys', 'Water and a snack', 'Sun cream and a cap with a strap'],
    spa: ['Towel, bathing robe and flip-flops if not included', 'Water bottle', 'Hair tie and a bag for wet things'],
    fun: ['Board, kite or rental booking', 'Wetsuit or rash vest', 'Water and sun protection'],
    fishing: ['Permit and the local rules', 'Landing net and pliers', 'Layers and rain gear']
  };
  function pT(t, off) { t = String(t || ''); return /Z$|[+-]\d\d:\d\d$/.test(t) ? Date.parse(t) : Date.parse(t + 'Z') - off; }
  function hm(t, off) { if (!t) return '–'; var x = pT(t, off); return isFinite(x) ? new Date(x + off).toISOString().slice(11, 16) : String(t).slice(11, 16); }
  function dip(box) {
    var la = +box.dataset.la, lo = +box.dataset.lo, body = box.querySelector('.dipB'), kind = box.dataset.kind || 'beach';
    if (!body || !okLL(la, lo)) { box.hidden = true; return; }
    var key = 'dm_dip_' + la.toFixed(2) + ',' + lo.toFixed(2), cached = lsGet(key, 3 * 36e5);
    var fu = 'https://api.open-meteo.com/v1/forecast?latitude=' + la.toFixed(3) + '&longitude=' + lo.toFixed(3) + '&daily=temperature_2m_max,precipitation_sum,wind_speed_10m_max,wind_gusts_10m_max,uv_index_max,sunrise,sunset&hourly=precipitation&past_days=3&forecast_days=7&timezone=auto';
    var mu = 'https://marine-api.open-meteo.com/v1/marine?latitude=' + la.toFixed(3) + '&longitude=' + lo.toFixed(3) + '&daily=wave_height_max&hourly=sea_surface_temperature&forecast_days=7&timezone=auto';
    var pu = 'https://api.open-meteo.com/v1/forecast?latitude=' + la.toFixed(3) + '&longitude=' + lo.toFixed(3) + '&daily=precipitation_sum&past_days=14&forecast_days=1&timezone=auto';
    var go = cached ? Promise.resolve(cached) : Promise.all([getJSON(fu), getJSON(mu).catch(function () { return null; }), getJSON(pu).catch(function () { return null; })]).then(function (r) { lsSet(key, r); return r; });
    go.then(function (r) {
      var f = r[0], m = r[1], pr = r[2], dd = f.daily, n = dd.time.length, days = [], off = (f.utc_offset_seconds || 0) * 1000;
      var hp = (f.hourly && f.hourly.precipitation) || [], ht = (f.hourly && f.hourly.time) || [], now = Date.now(), rain72 = 0, pastH = 0;
      for (var i = 0; i < ht.length; i++) { var tt = pT(ht[i], off); if (tt <= now && tt > now - 72 * 36e5) { rain72 += hp[i] || 0; pastH++; } }
      var today0 = new Date(now + off).toISOString().slice(0, 10), rainKnown = pastH >= 48;
      if (!rainKnown && pr && pr.daily && pr.daily.time) { var rs = 0, rn = 0; pr.daily.time.forEach(function (t, i) { var age = (Date.parse(today0) - Date.parse(t)) / 864e5; if (age >= 1 && age <= 3 && pr.daily.precipitation_sum[i] != null) { rs += pr.daily.precipitation_sum[i]; rn++; } }); if (rn >= 2) { rain72 = rs; rainKnown = true; } }
      var sstDay = {};
      if (m && m.hourly && m.hourly.time && m.hourly.sea_surface_temperature) m.hourly.time.forEach(function (t, i) { var v = m.hourly.sea_surface_temperature[i]; if (v == null) return; var k = /Z$/.test(t) ? new Date(Date.parse(t) + off).toISOString().slice(0, 10) : t.slice(0, 10); (sstDay[k] = sstDay[k] || []).push(v); });
      if (m && m.current && m.current.sea_surface_temperature != null && !sstDay[today0]) sstDay[today0] = [m.current.sea_surface_temperature];
      var waveDay = {}; if (m && m.daily && m.daily.time) m.daily.time.forEach(function (t, i) { waveDay[t] = m.daily.wave_height_max[i]; });
      var today = new Date(now + off).toISOString().slice(0, 10);
      for (var j = 0; j < n; j++) {
        var k = dd.time[j]; if (k < today) continue;
        var sa = sstDay[k], d = { k: k, tx: dd.temperature_2m_max[j], r: dd.precipitation_sum[j] || 0, w: dd.wind_speed_10m_max[j] || 0, g: dd.wind_gusts_10m_max[j] || 0, uv: dd.uv_index_max[j], sr: dd.sunrise[j], ss: dd.sunset[j], sst: sa ? sa.reduce(function (a, b) { return a + b; }, 0) / sa.length : null, wave: waveDay[k] != null ? waveDay[k] : null };
        d.sc = dayScore(d); days.push(d);
      }
      if (!days.length) throw new Error('no days');
      var t0 = days[0], v = verdict(t0.sc.s), best = days.slice().sort(function (a, b) { return b.sc.s - a.sc.s; })[0];
      var clar = !rainKnown ? (t0.w > 35 || (t0.wave != null && t0.wave > 1.5) ? ['runoff', 'Murky water likely', 'strong wind or waves stir up sediment (rain of the last days is not known right now)'] : t0.w < 20 && (t0.wave == null || t0.wave < 0.6) && t0.r < 3 ? ['moderate', 'Calm water today', 'calm wind and water; rain of the last days is not known right now, so clarity after rain could not be checked'] : ['moderate', 'Moderate visibility', 'a breeze or some rain (rain of the last days is not known right now)']) : rain72 > 20 || (t0.wave != null && t0.wave > 1.5) || t0.w > 35 ? ['runoff', 'Murky water likely', 'heavy rain in the last 3 days (' + rain72.toFixed(0) + ' mm) or rough water stirs up sediment and runoff'] : rain72 < 5 && t0.w < 20 && (t0.wave == null || t0.wave < 0.6) ? ['clear', 'Clear water likely', 'little rain in 3 days (' + rain72.toFixed(1) + ' mm) and calm conditions'] : ['moderate', 'Moderate visibility', 'some rain (' + rain72.toFixed(1) + ' mm in 3 days) or a breeze'];
      // sun window today: hours with the sun higher than 20° (strongest warmth and light on open water; hills and buildings are not counted)
      var dayStart = Date.parse(t0.k + 'T00:00Z') - off, hi = [];
      for (var h = 0; h < 24; h++) { var tm = dayStart + h * 36e5 + 18e5; if (sunElev(la, lo, tm) > 20) hi.push(h); }
      var hh = function (x) { return (x < 10 ? '0' : '') + x + ':00'; };
      var run = [], bestRun = []; hi.forEach(function (x) { if (run.length && x !== run[run.length - 1] + 1) run = []; run.push(x); if (run.length > bestRun.length) bestRun = run.slice(); });
      var sunTxt = bestRun.length ? 'High sun from about ' + hh(bestRun[0]) + ' to ' + hh(bestRun[bestRun.length - 1] + 1) + ' (local time)' : 'The sun stays low all day';
      var gear = (GEAR[kind] || GEAR.beach).slice();
      if (t0.uv >= 6) gear.push('Strong UV (' + Math.round(t0.uv) + '): shade between 11:00 and 15:00, UV shirt');
      if (t0.w > 25) gear.push('Windproof jacket – it feels colder on the water');
      if (t0.r > 3) gear.push('Rain layer and a dry bag');
      if (t0.sst != null && t0.sst < 18) gear.push('Wetsuit (see below) and a warm drink for afterwards');
      if (t0.tx != null && t0.tx > 30) gear.push('Extra water – at least 2 litres per person');
      var html = '<div class="dipTop ' + v[0] + '"><div class="dipS"><b>' + t0.sc.s + '</b><small>/100</small></div><div><h3>' + esc(v[1]) + '</h3><p>' + (t0.sc.why.length ? 'Held back by: ' + esc(t0.sc.why.join(', ')) + '.' : 'Nothing in the forecast holds you back.') + (best.k !== t0.k ? ' Best day this week: <b>' + new Date(best.k + 'T12:00Z').toLocaleDateString([], { weekday: 'long', timeZone: 'UTC' }) + '</b> (' + best.sc.s + ').' : '') + '</p></div></div>';
      html += '<div class="dipWeek" role="list">' + days.map(function (d) { var vv = verdict(d.sc.s); return '<div role="listitem" class="' + vv[0] + '"><b>' + new Date(d.k + 'T12:00Z').toLocaleDateString([], { weekday: 'short', timeZone: 'UTC' }) + '</b><span class="n">' + d.sc.s + '</span><small>' + Math.round(d.tx) + ' °C' + (d.sst != null ? ' · water ' + Math.round(d.sst) + '°' : '') + '</small><small>wind ' + Math.round(d.w) + (d.wave != null ? ' · ' + d.wave.toFixed(1) + ' m' : '') + '</small></div>'; }).join('') + '</div>';
      html += '<div class="dipGrid"><div class="dipC"><h4>' + ic('eye') + ' Water clarity</h4><p class="cl ' + clar[0] + '">' + clar[1] + '</p><p>' + esc(clar[2]) + '. An estimate for snorkelling and diving, not a measurement. <a href="/reading-the-forecast">Reading the forecast</a></p></div>';
      html += '<div class="dipC"><h4>' + ic('sunrise') + ' Sun on the water</h4><p>' + esc(sunTxt) + '. Sunrise about ' + esc(hm(t0.sr, off)) + ', sunset about ' + esc(hm(t0.ss, off)) + (t0.uv != null ? ', UV up to ' + Math.round(t0.uv) : '') + '.</p></div>';
      html += '<div class="dipC"><h4>' + ic('drop') + ' Wetsuit</h4><p>' + esc(wetsuit(t0.sst)) + ' <a href="/wetsuit-guide">Wetsuit guide</a></p></div>';
      html += '<div class="dipC"><h4>' + ic('bag') + ' Pack for today</h4><ul>' + gear.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul></div></div>';
      html += '<p class="dipNote">How the score works: it starts at 100 and loses points for cool air or water, wind, gusts, waves and rain (every factor is listed above). Forecast: MET Norway (CC BY 4.0). Waves: NOAA WAVEWATCH III; sea temperature: NOAA Coral Reef Watch satellite analysis (both public domain). It is a planning aid, not a safety assessment – flags, lifeguards and local rules always come first.</p>';
      body.innerHTML = html;
    }).catch(function () { var sc0 = body.closest('section') || body.parentNode; if (sc0) sc0.hidden = true; });
  }

  /* ---------- 2. Water and nature around this place: Wikidata (facts, relations) and GBIF (species) ---------- */
  var CLS = { Q23397: ['Lakes', 'wave'], Q4022: ['Rivers', 'river'], Q131681: ['Reservoirs', 'wave'], Q34038: ['Waterfalls', 'drop'], Q40080: ['Beaches', 'beach'], Q23442: ['Islands', 'palm'], Q39594: ['Bays', 'wave'], Q187223: ['Lagoons', 'wave'], Q179049: ['Nature reserves', 'leaf'], Q46169: ['National parks', 'leaf'], Q170321: ['Wetlands', 'bird'], Q177380: ['Hot springs', 'spa'], Q39715: ['Lighthouses', 'flag'], Q44782: ['Ports', 'ship'] };
  var WATER = { Q23397: 1, Q4022: 1, Q131681: 1, Q39594: 1, Q187223: 1 };
  function sparql(q) { return getJSON('https://query.wikidata.org/sparql?format=json&query=' + encodeURIComponent(q), 20000); }
  function commonsThumb(u, w) { if (!u) return ''; var f = decodeURIComponent(String(u).split('/').pop()); return 'https://commons.wikimedia.org/wiki/Special:FilePath/' + encodeURIComponent(f) + '?width=' + (w || 160); }
  function commonsPage(u) { return 'https://commons.wikimedia.org/wiki/File:' + encodeURIComponent(decodeURIComponent(String(u).split('/').pop())); }
  function nearbyQuery(la, lo, km, classes, lim) {
    return 'SELECT ?item ?itemLabel ?cls ?dist ?img ?loc ?area ?pop WHERE { VALUES ?cls { ' + classes.map(function (q) { return 'wd:' + q; }).join(' ') + ' } SERVICE wikibase:around { ?item wdt:P625 ?loc . bd:serviceParam wikibase:center "Point(' + lo + ' ' + la + ')"^^geo:wktLiteral . bd:serviceParam wikibase:radius "' + km + '" . bd:serviceParam wikibase:distance ?dist . } ?item wdt:P31 ?cls . OPTIONAL { ?item wdt:P18 ?img } OPTIONAL { ?item wdt:P2046 ?area } OPTIONAL { ?item wdt:P1082 ?pop } SERVICE wikibase:label { bd:serviceParam wikibase:language "en" . } } ORDER BY ?dist LIMIT ' + (lim || 60);
  }
  function rows(j) {
    var seen = {}, out = [];
    ((j && j.results && j.results.bindings) || []).forEach(function (b) {
      var id = b.item.value.split('/').pop(); if (seen[id]) return; var nm = b.itemLabel && b.itemLabel.value; if (!nm || /^Q\d+$/.test(nm)) return; seen[id] = 1;
      var pt = /Point\(([-0-9.]+) ([-0-9.]+)\)/.exec(b.loc ? b.loc.value : '');
      out.push({ id: id, n: nm, c: b.cls.value.split('/').pop(), d: +b.dist.value, img: b.img ? b.img.value : '', la: pt ? +pt[2] : null, lo: pt ? +pt[1] : null, area: b.area ? +b.area.value : null, pop: b.pop ? +b.pop.value : null });
    });
    return out;
  }
  function claimsOf(e, p) { return ((e.claims || {})[p] || []).filter(function (c) { return c.rank !== 'deprecated' && c.mainsnak && c.mainsnak.datavalue; }).map(function (c) { return c.mainsnak.datavalue.value; }); }
  function qty(e, p) { var v = claimsOf(e, p)[0]; return v && v.amount ? +v.amount : null; }
  function ents(ids, props) { if (!ids.length) return Promise.resolve({}); return getJSON('https://www.wikidata.org/w/api.php?action=wbgetentities&format=json&origin=*&languages=en&props=' + props + '&ids=' + ids.slice(0, 50).join('|')).then(function (j) { return j.entities || {}; }); }
  function profile(item) {
    return ents([item.id], 'claims|sitelinks|labels|descriptions').then(function (es) {
      var e = es[item.id] || {}, refs = {};
      ['P200', 'P201', 'P403', 'P885', 'P361', 'P17'].forEach(function (p) { claimsOf(e, p).forEach(function (v) { if (v.id) refs[v.id] = 1; }); });
      return ents(Object.keys(refs), 'labels').then(function (ls) {
        var lab = function (v) { return v && v.id && ls[v.id] && ls[v.id].labels && ls[v.id].labels.en ? ls[v.id].labels.en.value : null; };
        var list = function (p) { return claimsOf(e, p).map(lab).filter(Boolean); };
        return { id: item.id, n: (e.labels && e.labels.en && e.labels.en.value) || item.n, desc: e.descriptions && e.descriptions.en ? e.descriptions.en.value : '', area: qty(e, 'P2046'), elev: qty(e, 'P2044'), depth: qty(e, 'P4511'), len: qty(e, 'P2043'), vol: qty(e, 'P2234'), inflow: list('P200'), outflow: list('P201'), mouth: list('P403'), source: list('P885'), part: list('P361'), country: list('P17'), wiki: e.sitelinks && e.sitelinks.enwiki ? 'https://en.wikipedia.org/wiki/' + encodeURIComponent(e.sitelinks.enwiki.title.replace(/ /g, '_')) : '', img: claimsOf(e, 'P18')[0] || item.img || '' };
      });
    });
  }
  function fmtN(x, u) { if (x == null) return null; return (x >= 100 ? Math.round(x).toLocaleString('en') : (+x.toFixed(1)).toLocaleString('en')) + ' ' + u; }
  function kg(box) {
    var la = +box.dataset.la, lo = +box.dataset.lo, body = box.querySelector('.kgB'), name = box.dataset.name || 'this place';
    if (!body || !okLL(la, lo)) { box.hidden = true; return; }
    var key = 'dm_kg_' + la.toFixed(3) + ',' + lo.toFixed(3), cached = lsGet(key, 30 * DAY);
    var go = cached ? Promise.resolve(cached) : sparql(nearbyQuery(la, lo, 15, Object.keys(CLS), 70)).then(function (j) {
      var rs = rows(j), w = rs.filter(function (r) { return WATER[r.c] && r.d <= 6; })[0];
      return (w ? profile(w).catch(function () { return null; }) : Promise.resolve(null)).then(function (p) { var v = { rs: rs, p: p }; lsSet(key, v); return v; });
    });
    go.then(function (v) {
      var rs = v.rs, p = v.p, html = '';
      if (p) {
        var facts = [['Area', fmtN(p.area, 'km²')], ['Elevation', fmtN(p.elev, 'm')], ['Deepest point', fmtN(p.depth, 'm')], ['Length', fmtN(p.len, 'km')], ['Country', p.country.join(', ')], ['Part of', p.part.join(', ')]].filter(function (x) { return x[1]; });
        var rel = [['Rivers flowing in', p.inflow], ['Flows out through', p.outflow], ['Starts at', p.source], ['Flows into', p.mouth]].filter(function (x) { return x[1].length; });
        html += '<div class="kgP">' + (p.img ? '<a class="kgPi" href="' + esc(commonsPage(p.img)) + '" target="_blank" rel="noopener" title="Photo, author and licence on Wikimedia Commons"><img src="' + esc(commonsThumb(p.img, 480)) + '" alt="' + esc(p.n) + '" loading="lazy"></a>' : '') + '<div><h3>' + esc(p.n) + '</h3>' + (p.desc ? '<p class="kgD">' + esc(p.desc[0].toUpperCase() + p.desc.slice(1)) + '</p>' : '') + (facts.length ? '<dl class="kgF">' + facts.map(function (f) { return '<div><dt>' + esc(f[0]) + '</dt><dd>' + esc(f[1]) + '</dd></div>'; }).join('') + '</dl>' : '') + (rel.length ? '<ul class="kgR">' + rel.map(function (r) { return '<li>' + ic('river') + '<b>' + esc(r[0]) + ':</b> ' + esc(r[1].slice(0, 8).join(', ')) + (r[1].length > 8 ? ' and ' + (r[1].length - 8) + ' more' : '') + '</li>'; }).join('') + '</ul>' : '') + (p.wiki ? '<p><a href="' + esc(p.wiki) + '" target="_blank" rel="noopener">Read more on Wikipedia</a></p>' : '') + '</div></div>';
      }
      var groups = {};
      rs.forEach(function (r) { if (p && r.id === p.id) return; var g = CLS[r.c]; if (!g) return; (groups[g[0]] = groups[g[0]] || { ic: g[1], l: [] }).l.push(r); });
      var gk = Object.keys(groups);
      if (gk.length) html += '<div class="kgN">' + gk.map(function (g) {
        return '<section><h4>' + ic(groups[g].ic) + ' ' + esc(g) + ' <small>' + groups[g].l.length + '</small></h4><ul>' + groups[g].l.slice(0, 6).map(function (r) {
          return '<li>' + (r.img ? '<img src="' + esc(commonsThumb(r.img, 120)) + '" alt="" loading="lazy">' : '<span class="kgI">' + ic(groups[g].ic) + '</span>') + '<span><a href="' + (r.la != null ? '/spots?lat=' + r.la.toFixed(5) + '&amp;lon=' + r.lo.toFixed(5) + '&amp;name=' + encodeURIComponent(r.n) : 'https://www.wikidata.org/wiki/' + r.id) + '">' + esc(r.n) + '</a><small>' + r.d.toFixed(1) + ' km' + (r.area ? ' · ' + fmtN(r.area, 'km²') : '') + (r.pop ? ' · ' + Math.round(r.pop).toLocaleString('en') + ' people' : '') + '</small></span></li>';
        }).join('') + '</ul></section>';
      }).join('') + '</div>';
      if (!html) { var sc2 = body.closest('section'); if (sc2) sc2.hidden = true; return; }
      body.innerHTML = html + '<p class="kgNote">Facts, relations and nearby places: <a href="https://www.wikidata.org/" target="_blank" rel="noopener">Wikidata</a> (CC0), within 15 km. Photos: Wikimedia Commons, author and licence on each file page. Wikidata is edited by volunteers – it says nothing about swimming permission, water quality or safety.</p>';
    }).catch(function () { var sc0 = body.closest('section') || body.parentNode; if (sc0) sc0.hidden = true; });
  }
  var KIN = { Aves: ['Birds', 'bird'], Actinopterygii: ['Fish', 'fish'], Mammalia: ['Mammals', 'seal'], Reptilia: ['Reptiles', 'turtle'], Amphibia: ['Amphibians', 'leaf'], Insecta: ['Insects', 'leaf'], Magnoliopsida: ['Plants', 'leaf'], Liliopsida: ['Plants', 'leaf'], Elasmobranchii: ['Sharks and rays', 'shark'], Anthozoa: ['Corals and anemones', 'coral'], Cephalopoda: ['Octopus and squid', 'jelly'], Gastropoda: ['Snails and slugs', 'leaf'], Malacostraca: ['Crabs and shrimps', 'fish'], Scyphozoa: ['Jellyfish', 'jelly'] };
  function bio(box) {
    var la = +box.dataset.la, lo = +box.dataset.lo, body = box.querySelector('.bioB');
    if (!body || !okLL(la, lo)) { box.hidden = true; return; }
    var key = 'dm_bio_' + la.toFixed(3) + ',' + lo.toFixed(3), cached = lsGet(key, 30 * DAY), dl = 0.045, dn = 0.045 / Math.max(0.2, Math.cos(la * Math.PI / 180));
    var base = 'https://api.gbif.org/v1/occurrence/search?decimalLatitude=' + (la - dl).toFixed(4) + ',' + (la + dl).toFixed(4) + '&decimalLongitude=' + (lo - dn).toFixed(4) + ',' + (lo + dn).toFixed(4) + '&license=CC0_1_0&license=CC_BY_4_0&occurrenceStatus=PRESENT&hasCoordinate=true';
    var go = cached ? Promise.resolve(cached) : getJSON(base + '&limit=0&facet=speciesKey&facetLimit=16').then(function (j) {
      var cs = (j.facets && j.facets[0] && j.facets[0].counts) || [];
      return Promise.all(cs.slice(0, 16).map(function (c) { return getJSON('https://api.gbif.org/v1/species/' + c.name).then(function (s) { return { k: c.name, c: c.count, sci: s.canonicalName || s.scientificName, en: s.vernacularName || '', cls: s['class'] || '', kd: s.kingdom || '' }; }).catch(function () { return null; }); })).then(function (sp) { var v = { total: j.count || 0, sp: sp.filter(Boolean) }; lsSet(key, v); return v; });
    });
    go.then(function (v) {
      if (!v.sp.length) { var sc1 = body.closest('section'); if (sc1) sc1.hidden = true; return; }
      body.innerHTML = '<p class="bioSum"><b>' + v.total.toLocaleString('en') + '</b> openly licensed observations of plants and animals within about 5 km. The species seen most often:</p><ul class="bioL">' + v.sp.map(function (s) { var k = KIN[s.cls] || [s.kd === 'Plantae' ? 'Plants' : s.cls || 'Other', s.kd === 'Plantae' ? 'leaf' : 'binoculars']; return '<li><span class="kgI">' + ic(k[1]) + '</span><span><a href="https://www.gbif.org/species/' + esc(s.k) + '" target="_blank" rel="noopener">' + esc(s.en || s.sci) + '</a><small>' + (s.en ? '<i>' + esc(s.sci) + '</i> · ' : '') + esc(k[0]) + ' · ' + s.c.toLocaleString('en') + ' records</small></span></li>'; }).join('') + '</ul><p class="kgNote">Species records: <a href="https://www.gbif.org/" target="_blank" rel="noopener">GBIF.org</a>, only records under CC0 or CC BY 4.0. Counts show where people looked, not how common an animal is; sensitive species are hidden or blurred by the data publishers.</p>';
    }).catch(function () { var sc0 = body.closest('section') || body.parentNode; if (sc0) sc0.hidden = true; });
  }

  /* ---------- 3. Welcome intro at the start of the site – all things water ---------- */
  var BRT = { todo: ['Things to do', 'star'], places: ['Places', 'city'], waters: ['Fishing waters', 'river'], fish: ['Fish', 'fish'], sealife: ['Sea life', 'whale'], fishrules: ['Fishing by country', 'scale'], countries: ['Countries', 'globe'], guides: ['Guides', 'book'], knowhow: ['Water know-how', 'lifebuoy'], tools: ['Tools', 'compass'] };
  var TILES = [['/spots', 'swim', 'Swim spots', 'Beaches, lakes, pools and baths near you'], ['/explore', 'star', 'Things to do', '1,000 water experiences worldwide'], ['/waterfront-towns', 'city', 'Places', 'Beach towns, fish restaurants, reef hotels'], ['/wildlife-calendar', 'whale', 'Sea life', 'Whales, turtles, seals – where and when'], ['/diving', 'mask', 'Diving', 'Dive and snorkel spots, seasons, safety'], ['/fishing', 'fish', 'Fishing', '166 waters, rules and fishing weather'], ['/nature-explorer', 'leaf', 'Nature explorer', 'Islands, waterfalls, wetlands near you'], ['/plan', 'calendar', 'Plan a trip', 'The best month for every town']];
  function intro(force) {
    if (D.getElementById('dmIntro')) return;
    var el = D.createElement('div'); el.id = 'dmIntro'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-labelledby', 'dmIntroH');
    el.innerHTML = '<div class="diBox"><button type="button" class="diX" aria-label="Close">×</button><p class="diK">' + ic('drop') + ' DipMapper</p><h2 id="dmIntroH">All things water – in one place</h2><p class="diP">Swim spots and beaches, beach towns, sea life, diving, fishing, boat trips and thermal baths – worldwide, with the best time to go, live conditions and the rules that matter. Free, no account.</p><form class="diF" action="/spots"><input name="q" type="search" placeholder="Town, island, lake or beach" aria-label="Search a place"><button type="submit">Search</button></form><button type="button" class="diLoc">' + ic('locate') + ' Use my location</button><div class="diT">' + TILES.map(function (t) { return '<a href="' + t[0] + '">' + ic(t[1]) + '<b>' + t[2] + '</b><small>' + t[3] + '</small></a>'; }).join('') + '</div><button type="button" class="diGo">Start exploring</button></div>';
    D.body.appendChild(el); D.documentElement.classList.add('dmIntroOn');
    var close = function () { el.remove(); D.documentElement.classList.remove('dmIntroOn'); try { LS.setItem('dm_intro_2497', '1'); } catch (e) {} };
    el.querySelector('.diX').onclick = close; el.querySelector('.diGo').onclick = close;
    el.addEventListener('click', function (e) { if (e.target === el) close(); });
    D.addEventListener('keydown', function k(e) { if (e.key === 'Escape') { close(); D.removeEventListener('keydown', k); } });
    el.querySelector('.diLoc').onclick = function () { try { sessionStorage.setItem('dm_want_loc', '1'); LS.setItem('dm_intro_2497', '1'); } catch (e) {} location.href = '/spots'; };
    el.querySelectorAll('a,form').forEach(function (a) { a.addEventListener(a.tagName === 'FORM' ? 'submit' : 'click', function () { try { LS.setItem('dm_intro_2497', '1'); } catch (e) {} }); });
    setTimeout(function () { var i = el.querySelector('input'); if (i && W.innerWidth > 700) i.focus(); }, 50);
  }

  /* ---------- 4. Quick search and actions (Ctrl+K or /) ---------- */
  var IDX = null;
  function palette() {
    if (D.getElementById('dmCmd')) return;
    var el = D.createElement('div'); el.id = 'dmCmd'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-label', 'Quick search');
    el.innerHTML = '<div class="cmB"><input type="search" placeholder="Search places, towns, fish, sea life, guides …" aria-label="Quick search"><ul role="listbox"></ul><p class="cmH">Enter opens · Esc closes · works on every page with Ctrl+K</p></div>';
    D.body.appendChild(el);
    var inp = el.querySelector('input'), ul = el.querySelector('ul'), sel = 0, cur = [];
    var ACTS = TILES.map(function (t) { return { title: t[2], url: t[0], type: t[3], ic: t[1] }; }).concat([{ title: 'What DipMapper can do', url: '/capabilities', type: 'All capabilities, coverage and history', ic: 'check' }]);
    if (D.querySelector('.dmMini')) ACTS.unshift({ title: 'Print a poster of this page', url: '?print=poster', type: 'A4 sheet with a QR code', ic: 'book' });
    [['TixTerex', 'https://tixterex.com', 'What\'s on near you'], ['Nestlyzer', 'https://nestlyzer.com', 'Where to live'], ['CurveScout', 'https://curvescout.com', 'Motorcycle routes'], ['Stoffknacker', 'https://stoffknacker.com', 'Free exam preparation']].forEach(function (a) { ACTS.push({ title: a[0], url: a[1], type: a[2] + ' – sister site', ic: 'globe' }); });
    function close() { el.remove(); }
    function draw() {
      var q = inp.value.trim().toLowerCase(), r = [];
      if (!q) r = ACTS.slice(0, 12);
      else {
        var terms = q.split(/\s+/);
        r = ACTS.filter(function (a) { return a.title.toLowerCase().indexOf(q) >= 0; });
        (IDX || []).forEach(function (x) { var s = (x.title + ' ' + (x.country || '') + ' ' + (x.type || '')).toLowerCase(); if (terms.every(function (t) { return s.indexOf(t) >= 0; })) r.push({ title: x.title, url: x.url, type: (x.type || '') + (x.country ? ' · ' + x.country : ''), ic: x.type === 'Things to do' ? 'star' : x.type === 'Places' ? 'city' : x.type === 'Water know-how' ? 'lifebuoy' : x.type === 'Sea life' ? 'whale' : /fish/.test(x.type) ? 'fish' : /water/.test(x.type) ? 'river' : /sea|wild|species/.test(x.type) ? 'whale' : 'pin' }); });
        r = r.slice(0, 30);
      }
      cur = r; sel = 0;
      ul.innerHTML = r.length ? r.map(function (a, i) { return '<li role="option"' + (i ? '' : ' aria-selected="true"') + '><a href="' + esc(a.url) + '">' + ic(a.ic) + '<span><b>' + esc(a.title) + '</b><small>' + esc(a.type || '') + '</small></span></a></li>'; }).join('') : '<li class="cmE">Nothing found – try a town, a country or an animal.</li>';
    }
    inp.addEventListener('input', draw);
    inp.addEventListener('keydown', function (e) {
      var lis = ul.querySelectorAll('li[role=option]');
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); if (!lis.length) return; lis[sel].removeAttribute('aria-selected'); sel = (sel + (e.key === 'ArrowDown' ? 1 : lis.length - 1)) % lis.length; lis[sel].setAttribute('aria-selected', 'true'); lis[sel].scrollIntoView({ block: 'nearest' }); }
      else if (e.key === 'Enter') { e.preventDefault(); var a = lis[sel] && lis[sel].querySelector('a'); if (a) location.href = a.getAttribute('href'); }
      else if (e.key === 'Escape') close();
    });
    el.addEventListener('click', function (e) { if (e.target === el) close(); });
    draw(); inp.focus();
    if (!IDX) getJSON('/browse-index.json').then(function (j) { IDX = (j.r || []).map(function (x) { return { title: x.t, url: x.u, country: x.c, type: (BRT[x.y] || [x.y])[0] }; }); if (inp.value) draw(); }).catch(function () { IDX = []; });
  }
  D.addEventListener('keydown', function (e) {
    var t = e.target, typing = t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable);
    if ((e.key === 'k' || e.key === 'K') && (e.ctrlKey || e.metaKey)) { e.preventDefault(); palette(); }
    else if (e.key === '/' && !typing && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); palette(); }
  });
  function cmdButton() {
    if (D.querySelector('.dmCmdB')) return;
    var menu = [].filter.call(D.querySelectorAll('header button, .hdr button, .h2top button'), function (b) { return /menu/i.test(b.textContent || ''); })[0];
    if (!menu) return;
    var b = D.createElement('button'); b.type = 'button'; b.className = 'dmCmdB'; b.setAttribute('aria-label', 'Quick search (Ctrl+K)'); b.title = 'Quick search (Ctrl+K)'; b.innerHTML = ic('search') + '<span>Search</span>';
    b.onclick = palette; menu.parentNode.insertBefore(b, menu);
  }

  /* ---------- 5. Poster, offline copy and embed – buttons under every minimap ---------- */
  function poster() {
    var h1 = D.querySelector('main h1, h1'), lede = D.querySelector('main .lede, main p'), mini = D.querySelector('.dmMini'), url = (D.querySelector('link[rel=canonical]') || {}).href || location.href.split('?')[0];
    var facts = D.querySelector('main dl.dmFacts, main dl.wFacts'), months = D.querySelector('.t63s, .t63Mo');
    var el = D.createElement('section'); el.id = 'dmPoster';
    el.innerHTML = '<div class="poT"><img src="/icon-192.png" alt="" width="54" height="54"><span>DipMapper · all things water</span></div><h1>' + esc(h1 ? h1.textContent.trim() : D.title) + '</h1>' + (lede ? '<p class="poL">' + esc(lede.textContent.trim().slice(0, 420)) + '</p>' : '') + (facts ? '<dl class="poF">' + facts.innerHTML + '</dl>' : '') + (months ? '<div class="poM">' + months.outerHTML + '</div>' : '') + '<div class="poQ"><div id="poQr"></div><p>Scan for live weather, the best time to go, the map and directions:<br><b>' + esc(url.replace(/^https?:\/\//, '')) + '</b></p></div>' + (mini ? '<p class="poC">Position ' + esc(mini.dataset.la) + ', ' + esc(mini.dataset.lo) + '</p>' : '') + '<p class="poS">Information from published sources, checked on the live page. Flags, lifeguards and local rules come first.</p>';
    D.body.appendChild(el); D.documentElement.classList.add('dmPosterOn');
    var draw = function () { try { var qr = W.qrcode(0, 'M'); qr.addData(url); qr.make(); D.getElementById('poQr').innerHTML = qr.createSvgTag({ cellSize: 5, margin: 0, scalable: true }); } catch (e) {} setTimeout(function () { W.print(); }, 300); };
    if (W.qrcode) draw(); else { var s = D.createElement('script'); s.src = '/vendor/qrcode-generator@1.4.4/qrcode.js'; s.onload = draw; s.onerror = function () { setTimeout(function () { W.print(); }, 300); }; D.head.appendChild(s); }
    W.addEventListener('afterprint', function () { el.remove(); D.documentElement.classList.remove('dmPosterOn'); try { history.replaceState(null, '', location.pathname + location.hash); } catch (e) {} }, { once: true });
  }
  function miniTools() {
    each('.dmMini .dmMiniBar', function (bar) {
      if (bar.querySelector('.dmMiniX')) return;
      var mini = bar.closest('.dmMini'), wrap = D.createElement('span'); wrap.className = 'dmMiniX';
      wrap.innerHTML = '<button type="button" class="dmMiniB" data-a="poster">' + ic('book') + ' Print poster</button><button type="button" class="dmMiniB" data-a="save">' + ic('heart') + ' Save offline</button><button type="button" class="dmMiniB" data-a="embed">' + ic('share') + ' Embed</button>';
      bar.insertBefore(wrap, bar.querySelector('.dmMiniC'));
      wrap.addEventListener('click', function (e) {
        var b = e.target.closest('button'); if (!b) return; var a = b.dataset.a;
        if (a === 'poster') poster();
        else if (a === 'save') {
          if (!W.caches) { b.textContent = 'Not supported in this browser'; return; }
          caches.open('dipmapper-pages').then(function (c) { return c.add(location.pathname).then(function () { return c.add('/offline.html').catch(function () {}); }); }).then(function () { b.innerHTML = ic('check') + ' Saved – opens without signal'; }).catch(function () { b.textContent = 'Could not save'; });
        } else if (a === 'embed') {
          var ex = mini.querySelector('.dmEmbed'); if (ex) { ex.remove(); return; }
          var u = 'https://dipmapper.com/embed-spot?lat=' + mini.dataset.la + '&lon=' + mini.dataset.lo + '&name=' + encodeURIComponent(mini.dataset.name || '') + '&u=' + encodeURIComponent(location.pathname);
          var code = '<iframe src="' + u + '" title="' + (mini.dataset.name || 'DipMapper') + ' – conditions by DipMapper" width="340" height="300" loading="lazy" style="border:0;border-radius:14px"></iframe>';
          var div = D.createElement('div'); div.className = 'dmEmbed'; div.innerHTML = '<p>Show today\'s conditions for this place on your club or community website – free, no tracking, with a link back to this page.</p><textarea readonly rows="3"></textarea><button type="button" class="dmMiniB">Copy code</button>';
          div.querySelector('textarea').value = code; mini.appendChild(div);
          div.querySelector('button').onclick = function () { var ta = div.querySelector('textarea'); ta.select(); try { navigator.clipboard.writeText(code); } catch (er) { D.execCommand('copy'); } this.textContent = 'Copied'; };
        }
      });
    });
  }

  function run() {
    each('.dmDip', function (b) { if (b.__d) return; b.__d = 1; lazy(b, function () { dip(b); }, '300px'); });
    each('.dmKG', function (b) { if (b.__d) return; b.__d = 1; lazy(b, function () { kg(b); }, '300px'); });
    each('.dmBio', function (b) { if (b.__d) return; b.__d = 1; lazy(b, function () { bio(b); }, '200px'); });
    miniTools(); cmdButton();
    var p = location.pathname.replace(/\.html$/, '');
    var force = /[?&]intro=1/.test(location.search);
    if ((p === '/' || p === '/index') && (force || !(LS && LS.getItem('dm_intro_2497')))) { if (!force) playTour(); else intro(force); }
    if (/[?&]print=poster/.test(location.search)) setTimeout(poster, 900);
    if (p === '/spots') { try { if (sessionStorage.getItem('dm_want_loc')) { sessionStorage.removeItem('dm_want_loc'); var t = 0, iv = setInterval(function () { var b = D.getElementById('useLoc'); if (b && !b.disabled) { clearInterval(iv); b.click(); } if (++t > 40) clearInterval(iv); }, 250); } } catch (e) {} }
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', run); else run();
  W.dmIntro = function () { intro(true); }; W.dmPalette = palette;
  // 23.90 – one hero picture on place pages: if the photo rotator found a real photo, the second placeholder goes;
  // if only the single hero found one, the rotator placeholder goes; two placeholders never show together.
  (function heroOnce() {
    var rot = D.querySelector('.dmRot'), hero = D.querySelector('.dmSpHero'); if (!rot || !hero) return; var n = 0;
    var t = setInterval(function () {
      n++; var rv = !rot.hidden && rot.offsetHeight > 0, rph = rv && /No free photo/.test(rot.textContent || ''), hp = hero.classList.contains('hasPh');
      if (rv && !rph) { hero.style.display = 'none'; clearInterval(t); }
      else if (rv && rph && hp) { rot.style.display = 'none'; clearInterval(t); }
      else if (rv && rph && n > 16) { hero.style.display = 'none'; clearInterval(t); }
      if (n > 40) clearInterval(t);
    }, 500);
  })();


  // 23.90 – town finder: type a town or country, tap a suggestion (or press Enter) and the planner / comparison updates at once.
  // Works on top of the existing town lists (#plT on /plan, .cmT on /compare); the list itself stays as a fallback.
  function tNorm(x) { return String(x || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/\s+/g, ' ').trim(); }
  function townPick(sel, after) {
    if (!sel || sel.__tp) return; sel.__tp = 1;
    var opts = [].slice.call(sel.options).filter(function (o) { return o.value && o.value !== 'near'; }).map(function (o) { return { v: o.value, t: o.textContent, n: tNorm(o.textContent) }; });
    if (!opts.length) return;
    var w = D.createElement('div'); w.className = 'tpW';
    w.innerHTML = '<input type="search" class="tpI" placeholder="Type a town or country, e.g. Nice or Spain" autocomplete="off" aria-label="Find a town" aria-autocomplete="list"><ul class="tpL" role="listbox" hidden></ul>';
    sel.parentNode.insertBefore(w, sel);
    var inp = w.querySelector('input'), ul = w.querySelector('ul'), cur = [];
    function show() {
      var q = tNorm(inp.value); if (!q) { ul.hidden = true; cur = []; return; }
      cur = opts.filter(function (o) { return o.n.indexOf(q) >= 0; }).sort(function (a, b) { return (b.n.indexOf(q) === 0) - (a.n.indexOf(q) === 0) || a.n.localeCompare(b.n); }).slice(0, 8);
      ul.innerHTML = cur.length ? cur.map(function (o, i) { return '<li><button type="button" role="option" data-i="' + i + '">' + esc(o.t) + '</button></li>'; }).join('') : '<li class="tp0">No town by that name here yet – try the country, or pick from the list below.</li>';
      ul.hidden = false;
    }
    function pick(o) { sel.value = o.v; inp.value = o.t; ul.hidden = true; sel.dispatchEvent(new Event('change', { bubbles: true })); if (after) after(o); }
    inp.addEventListener('input', show); inp.addEventListener('focus', function () { if (inp.value && !sel.value) show(); });
    inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); show(); if (cur[0]) pick(cur[0]); } else if (e.key === 'Escape') ul.hidden = true; else if (e.key === 'ArrowDown' && !ul.hidden) { e.preventDefault(); var b = ul.querySelector('button'); if (b) b.focus(); } });
    ul.addEventListener('keydown', function (e) { var b = e.target.closest('li'); if (!b) return; if (e.key === 'ArrowDown' && b.nextElementSibling) { e.preventDefault(); b.nextElementSibling.querySelector('button').focus(); } if (e.key === 'ArrowUp') { e.preventDefault(); (b.previousElementSibling ? b.previousElementSibling.querySelector('button') : inp).focus(); } });
    ul.addEventListener('click', function (e) { var b = e.target.closest('button[data-i]'); if (b) pick(cur[+b.dataset.i]); });
    D.addEventListener('click', function (e) { if (!w.contains(e.target)) ul.hidden = true; });
    sel.addEventListener('change', function () { var o = opts.filter(function (x) { return x.v === sel.value; })[0]; if (o && D.activeElement !== inp) inp.value = o.t; if (!sel.value) inp.value = ''; });
    var o0 = opts.filter(function (x) { return x.v === sel.value; })[0]; if (o0) inp.value = o0.t;
  }
  function townPickers() {
    townPick(D.getElementById('plT'), function () { var r = D.getElementById('plOut'); if (r) setTimeout(function () { r.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 150); });
    [].forEach.call(D.querySelectorAll('select.cmT'), function (s) { townPick(s); });
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', townPickers); else townPickers();

  /* ---------- 23.90 Everything A–Z: one sorted, searchable list of every page, with compare ---------- */
  function browse() {
    var root = D.getElementById('brApp'); if (!root) return;
    var q0 = new URLSearchParams(location.search), st = { q: q0.get('q') || '', y: q0.get('type') || '', c: q0.get('c') || '', s: q0.get('sort') || 'az', n: 60 }, R = [], cmp = [];
    try { cmp = JSON.parse(sessionStorage.getItem('dm_cmp') || '[]'); } catch (e) {}
    root.innerHTML = '<div class="brBar"><span class="dmClrW"><input id="brQ" type="search" placeholder="Filter: a town, a fish, a country, an activity …" aria-label="Filter the list" autocomplete="off"></span>' +
      '<select id="brC" aria-label="Country"><option value="">All countries</option></select><select id="brS" aria-label="Sort"><option value="az">A–Z</option><option value="za">Z–A</option><option value="c">By country</option><option value="y">By type</option></select></div>' +
      '<div class="brTypes" role="group" aria-label="What to show"></div><div class="brCmp" hidden></div><p class="brN" aria-live="polite">Loading the list …</p><ul class="brL"></ul><p class="brMoreW"><button type="button" class="brMore" hidden>Show more</button></p>';
    var qI = root.querySelector('#brQ'), cS = root.querySelector('#brC'), sS = root.querySelector('#brS'), tW = root.querySelector('.brTypes'), ul = root.querySelector('.brL'), nP = root.querySelector('.brN'), mB = root.querySelector('.brMore'), cB = root.querySelector('.brCmp');
    qI.value = st.q; sS.value = st.s;
    function url() { var u = new URLSearchParams(); if (st.q) u.set('q', st.q); if (st.y) u.set('type', st.y); if (st.c) u.set('c', st.c); if (st.s !== 'az') u.set('sort', st.s); history.replaceState(null, '', location.pathname + (u.toString() ? '?' + u : '')); }
    function cmpBar() {
      try { sessionStorage.setItem('dm_cmp', JSON.stringify(cmp)); } catch (e) {}
      cB.hidden = !cmp.length;
      cB.innerHTML = '<b>' + ic('scale') + ' Compare (' + cmp.length + ' of 3):</b> ' + cmp.map(function (c) { return '<span>' + esc(c.t) + ' <button type="button" data-x="' + esc(c.id) + '" aria-label="Remove ' + esc(c.t) + '">×</button></span>'; }).join('') + (cmp.length > 1 ? '<a class="brGo" href="/compare?t=' + cmp.map(function (c) { return c.id; }).join(',') + '">Compare now</a>' : '<small>Add one more place to compare</small>');
      [].forEach.call(ul.querySelectorAll('.brAdd'), function (b) { var on = cmp.some(function (c) { return c.id === b.dataset.id; }); b.classList.toggle('on', on); b.textContent = on ? '✓ Comparing' : '+ Compare'; });
    }
    cB.addEventListener('click', function (e) { var b = e.target.closest('button[data-x]'); if (!b) return; cmp = cmp.filter(function (c) { return c.id !== b.dataset.x; }); cmpBar(); });
    function draw() {
      var q = tNorm(st.q), terms = q ? q.split(' ') : [];
      var hit = R.filter(function (x) { return (!st.y || x.y === st.y) && (!st.c || x.c === st.c) && (!terms.length || terms.every(function (t) { return x.k.indexOf(t) >= 0; })); });
      var cnt = {}; R.forEach(function (x) { if ((!st.c || x.c === st.c) && (!terms.length || terms.every(function (t) { return x.k.indexOf(t) >= 0; }))) cnt[x.y] = (cnt[x.y] || 0) + 1; });
      var tot = Object.keys(cnt).reduce(function (a, k) { return a + cnt[k]; }, 0);
      tW.innerHTML = '<button type="button" data-y=""' + (st.y ? '' : ' class="on"') + '>All <small>' + tot + '</small></button>' + Object.keys(BRT).filter(function (k) { return cnt[k]; }).map(function (k) { return '<button type="button" data-y="' + k + '"' + (st.y === k ? ' class="on"' : '') + '>' + ic(BRT[k][1]) + BRT[k][0] + ' <small>' + cnt[k] + '</small></button>'; }).join('');
      var cmpf = st.s === 'za' ? function (a, b) { return b.t.localeCompare(a.t); } : st.s === 'c' ? function (a, b) { return (a.c || '~').localeCompare(b.c || '~') || a.t.localeCompare(b.t); } : st.s === 'y' ? function (a, b) { return a.y.localeCompare(b.y) || a.t.localeCompare(b.t); } : function (a, b) { return a.t.localeCompare(b.t); };
      hit.sort(cmpf);
      nP.textContent = hit.length ? hit.length + (hit.length === 1 ? ' page' : ' pages') + (st.y ? ' · ' + BRT[st.y][0] : '') + (st.c ? ' · ' + st.c : '') + (st.q ? ' · “' + st.q + '”' : '') : 'Nothing matches – clear a filter or try another word.';
      var head = '', out = [];
      hit.slice(0, st.n).forEach(function (x) {
        var g = st.s === 'c' ? (x.c || 'Worldwide') : st.s === 'y' ? BRT[x.y][0] : x.t.charAt(0).toUpperCase();
        if (g !== head) { head = g; out.push('<li class="brH">' + esc(g) + '</li>'); }
        out.push('<li class="brI"><a href="' + esc(x.u) + '"><span class="brIc">' + ic(BRT[x.y][1]) + '</span><span><b>' + esc(x.t) + '</b><small>' + esc(BRT[x.y][0]) + (x.c ? ' · ' + esc(x.c) : '') + (x.a ? ' · ' + esc(x.a) : '') + '</small>' + (x.s ? '<em>' + esc(x.s) + '</em>' : '') + '</span></a>' + (x.y === 'places' ? '<button type="button" class="brAdd" data-id="' + esc(x.u.replace(/^\//, '')) + '" data-t="' + esc(x.t) + '">+ Compare</button>' : '') + '</li>');
      });
      ul.innerHTML = out.join(''); mB.hidden = hit.length <= st.n; mB.textContent = 'Show more (' + (hit.length - st.n) + ' left)';
      cmpBar(); url();
    }
    tW.addEventListener('click', function (e) { var b = e.target.closest('button[data-y]'); if (!b) return; st.y = b.dataset.y; st.n = 60; draw(); });
    var tq; qI.addEventListener('input', function () { clearTimeout(tq); tq = setTimeout(function () { st.q = qI.value.trim(); st.n = 60; draw(); }, 120); });
    cS.addEventListener('change', function () { st.c = cS.value; st.n = 60; draw(); });
    sS.addEventListener('change', function () { st.s = sS.value; draw(); });
    mB.addEventListener('click', function () { st.n += 120; draw(); });
    ul.addEventListener('click', function (e) {
      var b = e.target.closest('.brAdd'); if (!b) return; e.preventDefault();
      var i = cmp.map(function (c) { return c.id; }).indexOf(b.dataset.id);
      if (i >= 0) cmp.splice(i, 1); else { if (cmp.length >= 3) cmp.shift(); cmp.push({ id: b.dataset.id, t: b.dataset.t }); }
      cmpBar();
    });
    getJSON('/browse-index.json').then(function (j) {
      R = (j.r || []).filter(function (x) { return BRT[x.y]; }).map(function (x) { x.k = tNorm(x.t + ' ' + (x.c || '') + ' ' + (x.a || '') + ' ' + BRT[x.y][0] + ' ' + (x.s || '')); return x; });
      var cs = {}; R.forEach(function (x) { if (x.c) cs[x.c] = (cs[x.c] || 0) + 1; });
      cS.innerHTML = '<option value="">All countries</option>' + Object.keys(cs).sort().map(function (c) { return '<option value="' + esc(c) + '">' + esc(c) + ' (' + cs[c] + ')</option>'; }).join('');
      cS.value = st.c; if (st.y && !BRT[st.y]) st.y = '';
      draw();
    }).catch(function () { nP.innerHTML = 'The list could not be loaded. <a href="/browse">Try again</a>'; });
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', browse); else browse();

  /* ---------- 23.90 your place is remembered the moment you choose it (not only when the map has finished searching) ---------- */
  function lastPlace() { try { var o = JSON.parse(LS.getItem('dm_last_origin') || 'null'); return o && isFinite(o.lat) && isFinite(o.lon) && Date.now() - o.t < 31536e6 ? o : null; } catch (e) { return null; } }
  function rememberPlace() {
    if (!/^\/spots/.test(location.pathname)) return;
    setInterval(function () {
      try {
        var s = typeof state !== 'undefined' ? state : null; if (!s || !s.center || W.__dmExample) return;
        var lab = String(s.label || ''); if (!lab || /example location/i.test(lab)) return;
        var v = { lat: +s.center[0], lon: +s.center[1], label: lab, radius: (D.getElementById('radius') || {}).value || '5', t: Date.now() }, o = lastPlace();
        if (!okLL(v.lat, v.lon)) return;
        if (!o || Math.abs(o.lat - v.lat) > 1e-4 || Math.abs(o.lon - v.lon) > 1e-4 || o.label !== v.label) { LS.setItem('dm_last_origin', JSON.stringify(v)); LS.setItem('dm_seen', '1'); }
      } catch (e) {}
    }, 1500);
  }
  // GPS first: if this browser already allowed DipMapper to use the location, the map opens where you are; otherwise on the town you searched last
  function gpsFirst() {
    if (!/^\/spots/.test(location.pathname) || /[?&](lat|q|find|name)=/.test(location.search)) return;
    try { if (sessionStorage.getItem('dm_want_loc')) return; } catch (e) {}
    if (!navigator.permissions || !navigator.geolocation) return;
    navigator.permissions.query({ name: 'geolocation' }).then(function (p) {
      if (p.state !== 'granted') return;
      var n = 0, iv = setInterval(function () { var b = D.getElementById('useLoc'); n++; if (b && b.offsetParent !== null) { clearInterval(iv); b.click(); } else if (b && n > 6) { clearInterval(iv); b.click(); } if (n > 40) clearInterval(iv); }, 250);
    }).catch(function () {});
  }
  function homePlace() {
    var hero = D.querySelector('.hHero'), o = lastPlace(); if (!hero || !o || D.getElementById('hLast')) return;
    var n = String(o.label || 'your last place').split(',')[0].slice(0, 40), ll = 'lat=' + o.lat.toFixed(5) + '&lon=' + o.lon.toFixed(5) + '&name=' + encodeURIComponent(n);
    var d = D.createElement('div'); d.id = 'hLast'; d.className = 'hLast';
    d.innerHTML = '<span>' + ic('pin') + ' Welcome back – <b>' + esc(n) + '</b></span><a href="/spots?' + ll + '">' + ic('swim') + ' Swim spots</a><a href="/nature-explorer">' + ic('leaf') + ' Nature nearby</a><a href="/plan">' + ic('calendar') + ' Plan</a>';
    var q = hero.querySelector('.hQk'), f = hero.querySelector('form'); if (q && q.parentNode) q.parentNode.insertBefore(d, q); else if (f && f.parentNode) f.parentNode.insertBefore(d, f.nextSibling); else hero.appendChild(d);
  }
  /* ---------- 23.90 the tour: a 10-second film of everything DipMapper does ---------- */
  function playTour(o) { if (W.dmTour) return W.dmTour(o); W.__dmTourQ = o || {}; if (D.getElementById('dmTourJs')) return; var s = D.createElement('script'); s.id = 'dmTourJs'; s.src = '/dm-tour.js?v=' + (W.DM_TOUR_V || '0'); D.head.appendChild(s); }
  W.dmPlayTour = playTour;
  function tourLinks() { [].forEach.call(D.querySelectorAll('[data-tour]'), function (a) { if (a.__t) return; a.__t = 1; a.addEventListener('click', function (e) { e.preventDefault(); playTour(); }); }); }
  function run90() { rememberPlace(); gpsFirst(); homePlace(); tourLinks(); if (/^\/tour\/?$/.test(location.pathname.replace(/\.html$/, ''))) playTour(); }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', run90); else run90();

  /* ---------- 23.90 every tap answers at once: the tapped item lights up and a bar runs along the top while the next page loads ---------- */
  function tapFeedback() {
    var bar = D.createElement('div'); bar.id = 'dmNavBar'; bar.setAttribute('aria-hidden', 'true'); D.body.appendChild(bar);
    function go() { bar.className = ''; void bar.offsetWidth; bar.className = 'run'; }
    function flash(el) { el.classList.add('dmTap'); setTimeout(function () { el.classList.remove('dmTap'); }, 650); }
    D.addEventListener('pointerdown', function (e) { var el = e.target.closest && e.target.closest('a,button,[role=button],label,summary,.marker,.maplibregl-marker'); if (el) flash(el); }, { passive: true, capture: true });
    D.addEventListener('click', function (e) {
      if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      var a = e.target.closest && e.target.closest('a[href]'); if (!a || a.target === '_blank' || a.hasAttribute('download')) return;
      var u; try { u = new URL(a.href, location.href); } catch (x) { return; }
      if (u.origin !== location.origin || (u.pathname === location.pathname && u.search === location.search && u.hash)) return;
      go(); var tab = a.closest('.dmTab,nav'); if (tab) { [].forEach.call(tab.querySelectorAll('a[aria-current]'), function (x) { x.removeAttribute('aria-current'); }); a.setAttribute('aria-current', 'page'); }
    });
    D.addEventListener('submit', function (e) { if (!e.defaultPrevented) setTimeout(function () { if (!e.defaultPrevented) go(); }, 0); });
    W.addEventListener('pageshow', function () { bar.className = ''; });
    W.dmBusy = go;
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', tapFeedback); else tapFeedback();

  /* 23.95 – one loader for the photo module (hero photos and card photos share it) */
  var TQ = [];
  function withTour(f) {
    if (W.dmTourPhoto) return f();
    TQ.push(f); W.__dmTourCb = function () { var q = TQ; TQ = []; q.forEach(function (g) { try { g(); } catch (e) {} }); };
    if (!D.getElementById('dmTourJs')) { var s = D.createElement('script'); s.id = 'dmTourJs'; s.src = '/dm-tour.js?v=' + (W.DM_TOUR_V || '0'); D.head.appendChild(s); }
  }
  /* 23.95 – card photos: free Wikimedia Commons pictures, author and licence on the card */
  function cardPhotos() {
    each('.dmPhoto[data-q]', function (el) {
      if (el.__ph) return; el.__ph = 1;
      lazy(el, function () {
        withTour(function () {
          W.dmTourPhoto(el.getAttribute('data-q'), 800, el.getAttribute('data-ll')).then(function (v) {
            if (!v) { el.classList.add('none'); return; }
            var im = new Image(); im.onload = function () { el.style.backgroundImage = 'url("' + v.src + '")'; el.classList.add('on'); };
            im.src = v.src;
            el.innerHTML = '<small class="phC">Photo: <a href="' + esc(v.page) + '" target="_blank" rel="noopener">' + esc(v.by) + '</a> · ' + esc(v.lic) + '</small>';
          });
        });
      }, '500px');
    });
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', cardPhotos); else cardPhotos();

  /* ---------- 23.91 the home hero carries a large free photo that changes every few seconds ---------- */
  function heroPhotos() {
    var h = D.querySelector('[data-heroph]'); if (!h || h.__ph) return; h.__ph = 1;
    var reduce = W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var Q = h.getAttribute('data-heroph') ? h.getAttribute('data-heroph').split('|') : ['turquoise sea beach aerial', 'lake swimming Switzerland', 'coral reef snorkeling', 'humpback whale breaching', 'mountain lake', 'mediterranean harbour town'];
    var wd = W.innerWidth > 900 ? 1920 : 1280, a = [], cur = 0;
    var s1 = D.createElement('div'); s1.className = 'hPhS'; h.insertBefore(s1, h.firstChild);
    var ph = [D.createElement('div'), D.createElement('div')]; ph.forEach(function (p) { p.className = 'hPh'; h.insertBefore(p, h.firstChild); });
    var cr = D.createElement('p'); cr.className = 'hPhC'; (h.querySelector('.wrap') || h).appendChild(cr);
    var front = 0, n = 0;
    function show(v) { var im = new Image(); im.onload = function () { var nx = ph[1 - front]; nx.style.backgroundImage = 'url("' + v.src + '")'; nx.classList.add('on'); ph[front].classList.remove('on'); front = 1 - front; cr.innerHTML = 'Photo: <a href="' + esc(v.page) + '" target="_blank" rel="noopener">' + esc(v.by) + '</a> · ' + esc(v.lic); }; im.src = v.src; }
    function next() { if (!a.length || D.hidden) return; show(a[cur % a.length]); cur++; }
    function start() {
      var P = W.dmTourPhoto; if (!P) return;
      (reduce ? Q.slice(0, 1) : Q).forEach(function (q, i) { P(q, wd).then(function (v) { if (v) { a.push(v); if (a.length === 1) next(); } }); });
      if (!reduce) setInterval(next, 7000);
    }
    var go = function () { withTour(start); };
    var idle = function () { if (W.requestIdleCallback) W.requestIdleCallback(go, { timeout: 2000 }); else setTimeout(go, 800); };
    go();   /* 24.6.2: the hero picture is the first thing people see – photos are found in advance now, so start at once */
  }
  W.dmHeroPhotos = heroPhotos;  /* 25.0: the Places switch swaps the header photo without a reload */
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', heroPhotos); else heroPhotos();

  /* ---------- 23.95 Sun, moon and solunar fishing times – computed in the browser (astronomy after SunCalc, BSD) ---------- */
  var AS = (function () {
    var R = Math.PI / 180, e = R * 23.4397;
    function days(ms) { return ms / 864e5 - 0.5 + 2440588 - 2451545; }
    function ra(l, b) { return Math.atan2(Math.sin(l) * Math.cos(e) - Math.tan(b) * Math.sin(e), Math.cos(l)); }
    function dec(l, b) { return Math.asin(Math.sin(b) * Math.cos(e) + Math.cos(b) * Math.sin(e) * Math.sin(l)); }
    function alt(H, phi, d) { return Math.asin(Math.sin(phi) * Math.sin(d) + Math.cos(phi) * Math.cos(d) * Math.cos(H)); }
    function sid(d, lw) { return R * (280.16 + 360.9856235 * d) - lw; }
    function sun(d) { var M = R * (357.5291 + 0.98560028 * d), L = M + R * (1.9148 * Math.sin(M) + 0.02 * Math.sin(2 * M) + 0.0003 * Math.sin(3 * M)) + R * 102.9372 + Math.PI; return { dec: dec(L, 0), ra: ra(L, 0) }; }
    function moon(d) { var L = R * (218.316 + 13.176396 * d), M = R * (134.963 + 13.064993 * d), F = R * (93.272 + 13.229350 * d), l = L + R * 6.289 * Math.sin(M), b = R * 5.128 * Math.sin(F); return { ra: ra(l, b), dec: dec(l, b), dist: 385001 - 20905 * Math.cos(M) }; }
    function sunAlt(ms, la, lo) { var d = days(ms), c = sun(d); return alt(sid(d, R * -lo) - c.ra, R * la, c.dec) / R; }
    function moonAlt(ms, la, lo) { var d = days(ms), c = moon(d); return alt(sid(d, R * -lo) - c.ra, R * la, c.dec) / R; }
    function illum(ms) { var d = days(ms), s = sun(d), m = moon(d), sd = 149598000, ph = Math.acos(Math.sin(s.dec) * Math.sin(m.dec) + Math.cos(s.dec) * Math.cos(m.dec) * Math.cos(s.ra - m.ra)), inc = Math.atan2(sd * Math.sin(ph), m.dist - sd * Math.cos(ph)), an = Math.atan2(Math.cos(s.dec) * Math.sin(s.ra - m.ra), Math.sin(s.dec) * Math.cos(m.dec) - Math.cos(s.dec) * Math.sin(m.dec) * Math.cos(s.ra - m.ra)); return { f: (1 + Math.cos(inc)) / 2, p: 0.5 + 0.5 * inc * (an < 0 ? -1 : 1) / Math.PI }; }
    function day(t0, t1, la, lo) {
      var st = 3e5, out = { mr: null, ms: null, sr: null, ss: null, tr: null, uf: null }, pm = moonAlt(t0, la, lo), ps = sunAlt(t0, la, lo), mx = -99, mn = 99, last = t0;
      for (var t = t0 + st; t <= t1; t += st) {
        var m = moonAlt(t, la, lo), s = sunAlt(t, la, lo);
        var x = function (a, b, h) { return t - st * (b - h) / (b - a); };
        if (pm < 0.13 && m >= 0.13 && !out.mr) out.mr = x(pm, m, 0.13); if (pm >= 0.13 && m < 0.13 && !out.ms) out.ms = x(pm, m, 0.13);
        if (ps < -0.833 && s >= -0.833 && !out.sr) out.sr = x(ps, s, -0.833); if (ps >= -0.833 && s < -0.833 && !out.ss) out.ss = x(ps, s, -0.833);
        if (m > mx) { mx = m; out.tr = t; } if (m < mn) { mn = m; out.uf = t; }
        pm = m; ps = s; last = t;
      }
      // a maximum or minimum at the very edge of the day belongs to the neighbouring day
      if (out.tr <= t0 + st || out.tr >= last) out.tr = null; if (out.uf <= t0 + st || out.uf >= last) out.uf = null;
      out.il = illum((t0 + t1) / 2); return out;
    }
    return { day: day, illum: illum };
  })();
  // time zone of the water (IANA name set at build time; the visitor's own zone for "near me")
  function tzOff(tz, t) {
    try { var p = {}; new Intl.DateTimeFormat('en-US', { timeZone: tz, hourCycle: 'h23', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric' }).formatToParts(new Date(t)).forEach(function (x) { p[x.type] = +x.value; });
      return Date.UTC(p.year, p.month - 1, p.day, p.hour % 24, p.minute) - Math.floor(t / 6e4) * 6e4; } catch (e) { return null; }
  }
  function zoneFor(box) {
    var tz = box.dataset.tz || (box.dataset.here ? (Intl.DateTimeFormat().resolvedOptions().timeZone || '') : ''), lo = +box.dataset.lo;
    var off = function (t) { var o = tz ? tzOff(tz, t) : null; return o == null ? 36e5 * Math.round(lo / 15) : o; };
    return { off: off, named: !!tz };
  }
  function moonSvg(p, f) {
    var waxing = p < 0.5, w = (14 * Math.abs(1 - 2 * f)).toFixed(2), gib = f > 0.5, d;
    if (waxing) d = 'M16 2A14 14 0 0 1 16 30A' + w + ' 14 0 0 ' + (gib ? 1 : 0) + ' 16 2Z';
    else d = 'M16 2A14 14 0 0 0 16 30A' + w + ' 14 0 0 ' + (gib ? 0 : 1) + ' 16 2Z';
    return '<svg class="mnI" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="14" fill="#24404a"/>' + (f > 0.02 ? '<path d="' + d + '" fill="#fff4c2"/>' : '') + '<circle cx="16" cy="16" r="14" fill="none" stroke="rgba(255,255,255,.25)"/></svg>';
  }
  function phaseName(p) { return p < 0.03 || p > 0.97 ? 'New moon' : p < 0.22 ? 'Waxing crescent' : p < 0.28 ? 'First quarter' : p < 0.47 ? 'Waxing gibbous' : p < 0.53 ? 'Full moon' : p < 0.72 ? 'Waning gibbous' : p < 0.78 ? 'Last quarter' : 'Waning crescent'; }
  function nextPhases(now) {
    var nf = null, nn = null, pp = AS.illum(now).p;
    for (var h = 1; h < 31 * 24 && (nf == null || nn == null); h++) { var p = AS.illum(now + h * 36e5).p; if (nf == null && pp < 0.5 && p >= 0.5) nf = h; if (nn == null && pp > 0.9 && p < 0.1) nn = h; pp = p; }
    return { full: nf, nw: nn };
  }
  function solunar(box) {
    var la = +box.dataset.la, lo = +box.dataset.lo; if (!okLL(la, lo)) return;
    var out = box.querySelector('.slB') || box, Z = zoneFor(box), now = Date.now(), rows = [], best = null;
    var f = function (t) { if (t == null) return '–'; return new Date(t + Z.off(t)).toISOString().slice(11, 16); };
    var mid = function (t) { var o = Z.off(t), l = new Date(t + o); return Date.UTC(l.getUTCFullYear(), l.getUTCMonth(), l.getUTCDate()) - o; };
    var t0 = mid(now), win = function (c, h) { return c == null ? null : [c - h, c + h]; };
    for (var k = 0; k < 7; k++) {
      var a = mid(t0 + k * 864e5 + 432e5), z = mid(a + 864e5 + 432e5), d = AS.day(a, z, la, lo), ph = d.il.p;
      var maj = [win(d.tr, 36e5), win(d.uf, 36e5)].filter(Boolean).sort(function (x, y) { return x[0] - y[0]; }), mnr = [win(d.mr, 18e5), win(d.ms, 18e5)].filter(Boolean).sort(function (x, y) { return x[0] - y[0]; });
      var sc = 1, dn = Math.min(ph, 1 - ph), fu = Math.abs(ph - 0.5);
      if (dn < 0.07 || fu < 0.07) sc += 2; else if (dn < 0.15 || fu < 0.15) sc += 1;
      var near = function (w) { return [d.sr, d.ss].some(function (s) { return s && w[0] < s + 36e5 && w[1] > s - 36e5; }); };
      if (maj.concat(mnr).some(near)) sc += 1; sc = Math.min(4, sc);
      var dl = new Date(a + Z.off(a) + 432e5).toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', timeZone: 'UTC' });
      var r = { dl: dl, d: d, maj: maj, mnr: mnr, sc: sc, ph: ph, f: d.il.f }; rows.push(r);
      if (!best || sc > best.sc) best = r;
    }
    var r0 = rows[0], np = nextPhases(now), span = function (w) { return f(w[0]) + '–' + f(w[1]); };
    var dots = function (n) { return '<span class="slS" role="img" aria-label="Rating ' + n + ' of 4"><b>' + '●●●●'.slice(0, n) + '</b>' + '●●●●'.slice(n) + '</span>'; };
    var nx = (np.full != null ? 'Full moon in ' + Math.max(1, Math.round(np.full / 24)) + ' d' : '') + (np.full != null && np.nw != null ? ' · ' : '') + (np.nw != null ? 'new moon in ' + Math.max(1, Math.round(np.nw / 24)) + ' d' : '');
    out.innerHTML = '<div class="slTop">' + moonSvg(r0.ph, r0.f) + '<div class="slTx"><b>' + phaseName(r0.ph) + ' · ' + Math.round(r0.f * 100) + '% lit</b><small>' + nx + '</small></div><div class="slToday">' + dots(r0.sc) + '<small>today</small></div></div>' +
      '<div class="slGrid"><div><span class="slH">Major</span><p>' + (r0.maj.length ? r0.maj.map(span).join('<br>') : '–') + '</p></div>' +
      '<div><span class="slH">Minor</span><p>' + (r0.mnr.length ? r0.mnr.map(span).join('<br>') : '–') + '</p></div>' +
      '<div><span class="slH">Sunrise – sunset</span><p>' + f(r0.d.sr) + ' – ' + f(r0.d.ss) + '</p></div>' +
      '<div><span class="slH">Moonrise – moonset</span><p>' + f(r0.d.mr) + ' – ' + f(r0.d.ms) + '</p></div></div>' +
      '<p class="slKey"><b>Major</b>: moon overhead or underfoot, about two hours – the strongest windows. <b>Minor</b>: moonrise and moonset, about an hour. Periods that meet dawn or dusk, and days near new or full moon, rate higher.</p>' +
      '<span class="slH slWkH">Next 7 days</span><ol class="slWeek">' + rows.map(function (r) { return '<li' + (r === best ? ' class="best"' : '') + '>' + moonSvg(r.ph, r.f) + '<b>' + esc(r.dl) + '</b>' + dots(r.sc) + '<small>' + (r.maj[0] ? span(r.maj[0]) : '–') + '</small></li>'; }).join('') + '</ol>' +
      '<p class="slNote">Local time at this water' + (Z.named ? '' : ' (approximate)') + ', calculated from the positions of sun and moon. A rule of thumb – wind, pressure, tide and water temperature matter at least as much.</p>';
  }
  function moonTonight(box) {
    var la = +box.dataset.la, lo = +box.dataset.lo; if (!okLL(la, lo)) return;
    var out = box.querySelector('.slB') || box, Z = zoneFor(box), now = Date.now(), rows = [];
    for (var k = 0; k < 30; k++) { var tt = now + k * 864e5, il = AS.illum(tt); rows.push({ t: tt, f: il.f, p: il.p }); }
    var dark = rows.filter(function (r) { return r.f < 0.15; }), r0 = rows[0];
    var dl = function (t) { return new Date(t + Z.off(t)).toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short', timeZone: 'UTC' }); };
    var verdict = r0.f < 0.15 ? 'A dark night – the best conditions for glowing water and stars.' : r0.f < 0.45 ? 'Some moonlight – still good, best after moonset.' : 'A bright moon – the glow is much weaker; pick a darker night if you can.';
    out.innerHTML = '<div class="slTop">' + moonSvg(r0.p, r0.f) + '<div class="slTx"><b>Tonight: ' + phaseName(r0.p) + ' · ' + Math.round(r0.f * 100) + '% lit</b><small>' + verdict + '</small></div></div>' +
      '<p class="mnDark"><b>Darkest nights in the next 30 days:</b> ' + (dark.length ? dark.slice(0, 9).map(function (r) { return esc(dl(r.t)); }).join(' · ') : 'none in this window') + '</p>' +
      '<p class="slNote">Bioluminescence, night snorkels and star-gazing are best on dark, moonless nights. Calculated here from the moon\'s phase.</p>';
  }
  function astro() {
    each('.dmSol', function (b) { lazy(b, function () { solunar(b); }); });
    each('.dmMoon', function (b) { lazy(b, function () { moonTonight(b); }); });
    var hb = D.getElementById('slHub'); if (!hb) return;
    var lb = D.getElementById('slWhere');
    var set = function (la, lo, name) { hb.dataset.la = (+la).toFixed(3); hb.dataset.lo = (+lo).toFixed(3); hb.dataset.here = '1'; if (lb) lb.textContent = name; solunar(hb); };
    var o = lastPlace(); set(o ? o.lat : 47.37, o ? o.lon : 8.54, o ? String(o.label || 'your last search').split(',')[0] : 'Zurich');
    var bt = D.getElementById('slFind');
    if (bt) bt.addEventListener('click', function () {
      if (!navigator.geolocation) return; bt.disabled = true; bt.textContent = 'Finding you …';
      navigator.geolocation.getCurrentPosition(function (p) { set(p.coords.latitude, p.coords.longitude, 'your location'); bt.disabled = false; bt.textContent = 'Use my location'; },
        function () { bt.disabled = false; bt.textContent = 'Use my location'; }, { timeout: 9000, maximumAge: 6e5 });
    });
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', astro); else astro();

  /* 23.95 – catch log, kept only in this browser */
  function catchLog() {
    var sec = D.getElementById('catch-log'); if (!sec) return;
    var f = sec.querySelector('.lgF'), out = sec.querySelector('.lgList'), K = 'dm_catch';
    var load = function () { try { var a = JSON.parse(LS.getItem(K) || '[]'); return Array.isArray(a) ? a : []; } catch (e) { return []; } };
    var save = function (a) { try { LS.setItem(K, JSON.stringify(a.slice(0, 500))); } catch (e) {} };
    var o = lastPlace(); if (o && f.wa && !f.wa.value) f.wa.placeholder = String(o.label || '').split(',')[0] || f.wa.placeholder;
    function draw() {
      var a = load();
      if (!a.length) { out.innerHTML = '<p class="lgSum">No catches yet – your first one will appear here.</p>'; return; }
      var rel = a.filter(function (x) { return x.rl; }).length, big = a.reduce(function (m, x) { return +x.cm > +(m && m.cm || 0) ? x : m; }, null);
      out.innerHTML = '<p class="lgSum">' + a.length + ' catch' + (a.length > 1 ? 'es' : '') + ' · ' + rel + ' released' + (big && big.cm ? ' · longest: ' + esc(big.sp) + ' ' + esc(big.cm) + ' cm' : '') + '</p>' +
        '<table><thead><tr><th>Date</th><th>Fish</th><th>Where</th><th>Size</th><th>Method</th><th>Moon</th><th></th></tr></thead><tbody>' +
        a.map(function (x, i) { return '<tr><td>' + esc(x.d) + '</td><td><b>' + esc(x.sp) + '</b>' + (x.rl ? ' · released' : '') + '</td><td>' + esc(x.wa || '') + '</td><td>' + (x.cm ? esc(x.cm) + ' cm' : '') + (x.kg ? ' ' + esc(x.kg) + ' kg' : '') + '</td><td>' + esc(x.me || '') + '</td><td>' + esc(x.mn || '') + '</td><td><button type="button" class="lgDel" data-i="' + i + '" aria-label="Delete this catch">Delete</button></td></tr>'; }).join('') +
        '</tbody></table><div class="lgTools"><button type="button" class="lgCsv">Download as CSV</button></div>';
    }
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var il = AS.illum(Date.now()), a = load();
      a.unshift({ d: new Date().toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' }), sp: f.sp.value.trim(), wa: f.wa.value.trim(), cm: f.cm.value, kg: f.kg.value, me: f.me.value.trim(), rl: f.rl.checked, mn: phaseName(il.p) + (/moon/i.test(phaseName(il.p)) ? '' : ' moon') + ', ' + Math.round(il.f * 100) + '% lit' });
      save(a); f.reset(); draw();
      var b = f.querySelector('.lgSave'); if (b) { b.classList.add('dmTap'); setTimeout(function () { b.classList.remove('dmTap'); }, 400); }
    });
    out.addEventListener('click', function (e) {
      var d = e.target.closest('.lgDel'); if (d) { var a = load(); a.splice(+d.dataset.i, 1); save(a); draw(); return; }
      if (e.target.closest('.lgCsv')) {
        var rows = [['date', 'fish', 'water', 'length_cm', 'weight_kg', 'method', 'released', 'moon']].concat(load().map(function (x) { return [x.d, x.sp, x.wa, x.cm, x.kg, x.me, x.rl ? 'yes' : 'no', x.mn]; }));
        var csv = rows.map(function (r) { return r.map(function (v) { return '"' + String(v == null ? '' : v).replace(/"/g, '""') + '"'; }).join(','); }).join('\n');
        var u = URL.createObjectURL(new Blob([csv], { type: 'text/csv' })), l = D.createElement('a'); l.href = u; l.download = 'dipmapper-catch-log.csv'; D.body.appendChild(l); l.click(); l.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 2000);
      }
    });
    draw();
  }
  /* 23.95 – islands: region chips filter the cards */
  function islandChips() {
    var nav = D.querySelector('.isRg'); if (!nav) return;
    var q = D.getElementById('isQ'), more = D.querySelector('.isMore'), rg = '', lim = 24, cards = [].slice.call(D.querySelectorAll('.isC'));
    function draw() {
      var t = (q && q.value || '').trim().toLowerCase(), n = 0, hit = 0;
      cards.forEach(function (c) {
        var ok = (!rg || c.dataset.rg === rg) && (!t || c.textContent.toLowerCase().indexOf(t) >= 0);
        if (ok) hit++;
        c.hidden = !ok || (!t && ++n > lim);
      });
      if (more) { more.parentNode.hidden = t || hit <= lim; more.textContent = 'Show more ' + (more.getAttribute('data-n') || 'islands') + ' (' + (hit - Math.min(hit, lim)) + ' more)'; }
    }
    nav.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return; rg = b.dataset.rg; lim = 24;
      each('button', function (x) { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', String(x === b)); }, nav);
      draw();
    });
    if (q) q.addEventListener('input', draw);
    if (more) more.addEventListener('click', function () { lim += 24; draw(); });
    if (location.hash && D.querySelector('.isC' + location.hash)) { var h = D.querySelector('.isC' + location.hash); h.hidden = false; }
    draw();
    var h2 = location.hash && D.querySelector('.isC' + location.hash); if (h2) { h2.hidden = false; }
    W.addEventListener('hashchange', function () { var c = D.querySelector('.isC' + location.hash); if (c) { c.hidden = false; c.scrollIntoView(); } });
  }
  function run95() { catchLog(); islandChips(); }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', run95); else run95();
  W.dmAstro = AS;

  W.DMKG = { nearbyQuery: nearbyQuery, rows: rows, sparql: sparql, thumb: commonsThumb, page: commonsPage, CLS: CLS, esc: esc, ic: ic, getJSON: getJSON, lsGet: lsGet, lsSet: lsSet, fmtN: fmtN };
})(window, document);
