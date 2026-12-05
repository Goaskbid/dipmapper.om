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
    if (t == null) return 'The water temperature is not modelled here (lakes and rivers often are not) – check the board or the lifeguard before you go in.';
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
  function dip(box) {
    var la = +box.dataset.la, lo = +box.dataset.lo, body = box.querySelector('.dipB'), kind = box.dataset.kind || 'beach';
    if (!body || !okLL(la, lo)) { box.hidden = true; return; }
    var key = 'dm_dip_' + la.toFixed(2) + ',' + lo.toFixed(2), cached = lsGet(key, 3 * 36e5);
    var fu = 'https://api.open-meteo.com/v1/forecast?latitude=' + la.toFixed(3) + '&longitude=' + lo.toFixed(3) + '&daily=temperature_2m_max,precipitation_sum,wind_speed_10m_max,wind_gusts_10m_max,uv_index_max,sunrise,sunset&hourly=precipitation&past_days=3&forecast_days=7&timezone=auto';
    var mu = 'https://marine-api.open-meteo.com/v1/marine?latitude=' + la.toFixed(3) + '&longitude=' + lo.toFixed(3) + '&daily=wave_height_max&hourly=sea_surface_temperature&forecast_days=7&timezone=auto';
    var go = cached ? Promise.resolve(cached) : Promise.all([getJSON(fu), getJSON(mu).catch(function () { return null; })]).then(function (r) { lsSet(key, r); return r; });
    go.then(function (r) {
      var f = r[0], m = r[1], dd = f.daily, n = dd.time.length, days = [], off = (f.utc_offset_seconds || 0) * 1000;
      var hp = (f.hourly && f.hourly.precipitation) || [], ht = (f.hourly && f.hourly.time) || [], now = Date.now(), rain72 = 0;
      for (var i = 0; i < ht.length; i++) { var tt = Date.parse(ht[i] + 'Z') - off; if (tt <= now && tt > now - 72 * 36e5) rain72 += hp[i] || 0; }
      var sstDay = {};
      if (m && m.hourly && m.hourly.time) m.hourly.time.forEach(function (t, i) { var v = m.hourly.sea_surface_temperature[i]; if (v == null) return; var k = t.slice(0, 10); (sstDay[k] = sstDay[k] || []).push(v); });
      var waveDay = {}; if (m && m.daily && m.daily.time) m.daily.time.forEach(function (t, i) { waveDay[t] = m.daily.wave_height_max[i]; });
      var today = new Date(now + off).toISOString().slice(0, 10);
      for (var j = 0; j < n; j++) {
        var k = dd.time[j]; if (k < today) continue;
        var sa = sstDay[k], d = { k: k, tx: dd.temperature_2m_max[j], r: dd.precipitation_sum[j] || 0, w: dd.wind_speed_10m_max[j] || 0, g: dd.wind_gusts_10m_max[j] || 0, uv: dd.uv_index_max[j], sr: dd.sunrise[j], ss: dd.sunset[j], sst: sa ? sa.reduce(function (a, b) { return a + b; }, 0) / sa.length : null, wave: waveDay[k] != null ? waveDay[k] : null };
        d.sc = dayScore(d); days.push(d);
      }
      if (!days.length) throw new Error('no days');
      var t0 = days[0], v = verdict(t0.sc.s), best = days.slice().sort(function (a, b) { return b.sc.s - a.sc.s; })[0];
      var clar = rain72 > 20 || (t0.wave != null && t0.wave > 1.5) || t0.w > 35 ? ['runoff', 'Murky water likely', 'heavy rain in the last 3 days (' + rain72.toFixed(0) + ' mm) or rough water stirs up sediment and runoff'] : rain72 < 5 && t0.w < 20 && (t0.wave == null || t0.wave < 0.6) ? ['clear', 'Clear water likely', 'little rain in 3 days (' + rain72.toFixed(1) + ' mm) and calm conditions'] : ['moderate', 'Moderate visibility', 'some rain (' + rain72.toFixed(1) + ' mm in 3 days) or a breeze'];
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
      html += '<div class="dipGrid"><div class="dipC"><h4>' + ic('eye') + ' Water clarity</h4><p class="cl ' + clar[0] + '">' + clar[1] + '</p><p>' + esc(clar[2]) + '. An estimate for snorkelling and diving, not a measurement.</p></div>';
      html += '<div class="dipC"><h4>' + ic('sunrise') + ' Sun on the water</h4><p>' + esc(sunTxt) + '. Sunrise ' + esc((t0.sr || '').slice(11)) + ', sunset ' + esc((t0.ss || '').slice(11)) + (t0.uv != null ? ', UV up to ' + Math.round(t0.uv) : '') + '.</p></div>';
      html += '<div class="dipC"><h4>' + ic('drop') + ' Wetsuit</h4><p>' + esc(wetsuit(t0.sst)) + '</p></div>';
      html += '<div class="dipC"><h4>' + ic('bag') + ' Pack for today</h4><ul>' + gear.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul></div></div>';
      html += '<p class="dipNote">How the score works: it starts at 100 and loses points for cool air or water, wind, gusts, waves and rain (every factor is listed above). Forecast and water temperature: Open-Meteo. It is a planning aid, not a safety assessment – flags, lifeguards and local rules always come first.</p>';
      body.innerHTML = html;
    }).catch(function () { body.innerHTML = '<p class="dipNote">The weather service did not answer right now, so no score is shown – nothing is guessed. Try again later.</p>'; });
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
      if (!html) { html = '<p class="kgNote">No lakes, rivers, waterfalls, islands or nature reserves are recorded in Wikidata within 15 km of ' + esc(name) + '.</p>'; }
      body.innerHTML = html + '<p class="kgNote">Facts, relations and nearby places: <a href="https://www.wikidata.org/" target="_blank" rel="noopener">Wikidata</a> (CC0), within 15 km. Photos: Wikimedia Commons, author and licence on each file page. Wikidata is edited by volunteers – it says nothing about swimming permission, water quality or safety.</p>';
    }).catch(function () { body.innerHTML = '<p class="kgNote">Wikidata did not answer right now – try again later. Nothing is shown rather than guessed.</p>'; });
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
      if (!v.sp.length) { body.innerHTML = '<p class="kgNote">No openly licensed species records within about 5 km in GBIF yet.</p>'; return; }
      body.innerHTML = '<p class="bioSum"><b>' + v.total.toLocaleString('en') + '</b> openly licensed observations of plants and animals within about 5 km. The species seen most often:</p><ul class="bioL">' + v.sp.map(function (s) { var k = KIN[s.cls] || [s.kd === 'Plantae' ? 'Plants' : s.cls || 'Other', s.kd === 'Plantae' ? 'leaf' : 'binoculars']; return '<li><span class="kgI">' + ic(k[1]) + '</span><span><a href="https://www.gbif.org/species/' + esc(s.k) + '" target="_blank" rel="noopener">' + esc(s.en || s.sci) + '</a><small>' + (s.en ? '<i>' + esc(s.sci) + '</i> · ' : '') + esc(k[0]) + ' · ' + s.c.toLocaleString('en') + ' records</small></span></li>'; }).join('') + '</ul><p class="kgNote">Species records: <a href="https://www.gbif.org/" target="_blank" rel="noopener">GBIF.org</a>, only records under CC0 or CC BY 4.0. Counts show where people looked, not how common an animal is; sensitive species are hidden or blurred by the data publishers.</p>';
    }).catch(function () { body.innerHTML = '<p class="kgNote">GBIF did not answer right now – try again later.</p>'; });
  }

  /* ---------- 3. Welcome intro at the start of the site – all things water ---------- */
  var TILES = [['/spots', 'swim', 'Swim spots', 'Beaches, lakes, pools and baths near you'], ['/explore', 'star', 'Things to do', '775 water experiences worldwide'], ['/waterfront-towns', 'city', 'Places', 'Beach towns, fish restaurants, reef hotels'], ['/wildlife-calendar', 'whale', 'Sea life', 'Whales, turtles, seals – where and when'], ['/diving', 'mask', 'Diving', 'Dive and snorkel spots, seasons, safety'], ['/fishing', 'fish', 'Fishing', '166 waters, rules and fishing weather'], ['/nature-explorer', 'leaf', 'Nature explorer', 'Islands, waterfalls, wetlands near you'], ['/plan', 'calendar', 'Plan a trip', 'The best month for every town']];
  function intro(force) {
    if (D.getElementById('dmIntro')) return;
    var el = D.createElement('div'); el.id = 'dmIntro'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-labelledby', 'dmIntroH');
    el.innerHTML = '<div class="diBox"><button type="button" class="diX" aria-label="Close">×</button><p class="diK">' + ic('drop') + ' DipMapper</p><h2 id="dmIntroH">All things water – in one place</h2><p class="diP">Swim spots and beaches, beach towns, sea life, diving, fishing, boat trips and thermal baths – worldwide, with the best time to go, live conditions and the rules that matter. Free, no account.</p><form class="diF" action="/spots"><input name="q" type="search" placeholder="Town, island, lake or beach" aria-label="Search a place"><button type="submit">Search</button></form><button type="button" class="diLoc">' + ic('locate') + ' Use my location</button><div class="diT">' + TILES.map(function (t) { return '<a href="' + t[0] + '">' + ic(t[1]) + '<b>' + t[2] + '</b><small>' + t[3] + '</small></a>'; }).join('') + '</div><button type="button" class="diGo">Start exploring</button></div>';
    D.body.appendChild(el); D.documentElement.classList.add('dmIntroOn');
    var close = function () { el.remove(); D.documentElement.classList.remove('dmIntroOn'); try { LS.setItem('dm_intro_89', '1'); } catch (e) {} };
    el.querySelector('.diX').onclick = close; el.querySelector('.diGo').onclick = close;
    el.addEventListener('click', function (e) { if (e.target === el) close(); });
    D.addEventListener('keydown', function k(e) { if (e.key === 'Escape') { close(); D.removeEventListener('keydown', k); } });
    el.querySelector('.diLoc').onclick = function () { try { sessionStorage.setItem('dm_want_loc', '1'); LS.setItem('dm_intro_89', '1'); } catch (e) {} location.href = '/spots'; };
    el.querySelectorAll('a,form').forEach(function (a) { a.addEventListener(a.tagName === 'FORM' ? 'submit' : 'click', function () { try { LS.setItem('dm_intro_89', '1'); } catch (e) {} }); });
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
        (IDX || []).forEach(function (x) { var s = (x.title + ' ' + (x.country || '') + ' ' + (x.type || '')).toLowerCase(); if (terms.every(function (t) { return s.indexOf(t) >= 0; })) r.push({ title: x.title, url: x.url, type: (x.type || '') + (x.country ? ' · ' + x.country : ''), ic: x.type === 'experience' ? 'star' : x.type === 'town' ? 'city' : /fish/.test(x.type) ? 'fish' : /water/.test(x.type) ? 'river' : /sea|wild|species/.test(x.type) ? 'whale' : 'pin' }); });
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
    if (!IDX) getJSON('/journey-index.json').then(function (j) { IDX = (j.records || []).filter(function (x) { return x.url && !x.noindex; }); if (inp.value) draw(); }).catch(function () { IDX = []; });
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
    if ((p === '/' || p === '/index') && (force || !(LS && LS.getItem('dm_intro_89')))) intro(force);
    if (/[?&]print=poster/.test(location.search)) setTimeout(poster, 900);
    if (p === '/spots') { try { if (sessionStorage.getItem('dm_want_loc')) { sessionStorage.removeItem('dm_want_loc'); var t = 0, iv = setInterval(function () { var b = D.getElementById('useLoc'); if (b && !b.disabled) { clearInterval(iv); b.click(); } if (++t > 40) clearInterval(iv); }, 250); } } catch (e) {} }
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', run); else run();
  W.dmIntro = function () { intro(true); }; W.dmPalette = palette;
  W.DMKG = { nearbyQuery: nearbyQuery, rows: rows, sparql: sparql, thumb: commonsThumb, page: commonsPage, CLS: CLS, esc: esc, ic: ic, getJSON: getJSON, lsGet: lsGet, lsSet: lsSet, fmtN: fmtN };
})(window, document);
