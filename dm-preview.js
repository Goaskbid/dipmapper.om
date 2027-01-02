/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/*! DipMapper 24.9.44 – map preview card. A tap on a map marker opens a card instead of a tooltip: photo, why it is worth it,
   what you do there, its season this month (and what kind of season), one safety line, places that combine with it – each with
   the reason – and Save, Share, Directions, Open the guide. Bottom sheet on phones, side card on wide screens. */
(function (W, D) {
  'use strict';
  var MN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var CAT = {warm: ['Thermal bath', 'Hot spring', 'Sauna & swim', 'Geysers'], nature: ['Waterfall', 'Lagoon', 'Fjord', 'Cave swimming', 'Glow-worm boat', 'Mountain lake', 'Ice trek', 'Fountains'],
    boat: ['Kayaking', 'Rafting', 'Scenic cruise', 'Ferry', 'Boat trip', 'Island boat trip', 'Boat rental', 'Kayak rental', 'Jet ski', 'Wind sports', 'Culinary cruise', 'Conservation paddle', 'River tubing'],
    swim: ['Beach', 'Drive-on beach', 'Swimming', 'Pool', 'Water park', 'Surf park', 'Surfing'],
    dive: ['Diving', 'Snorkelling', 'Snorkelling trip', 'Wreck dive', 'Snorkel trail', 'Underwater art', 'Glass-bottom boat', 'Underwater heritage', 'Submarine'],
    sea: ['Whale watching', 'Seal watching', 'Dolphin watching', 'Seabirds', 'Marine wildlife', 'Wildlife boat trip', 'Turtle watching', 'Shore wildlife', 'Shark watch', 'Seal centre', 'Bioluminescence', 'Salmon leap', 'Aquarium', 'Penguin watching', 'Polar bear watching', 'Flamingos']};
  var ICO = {warm: 'spa', nature: 'leaf', boat: 'boat', swim: 'wave', dive: 'mask', sea: 'whale', eat: 'bowl', other: 'pin'};
  var WORD = {warm: 'warm water to soak in', nature: 'water landscape to walk to and look at', boat: 'time on the water by boat or paddle', swim: 'a place to swim', dive: 'snorkelling or diving under the surface', sea: 'wildlife from the shore or a boat', eat: 'a meal or a drink by the water', other: 'a water experience'};
  var PAIR = {swim: {dive: 'snorkel the same water', boat: 'see the shore from the water', warm: 'warm up after a cold swim', sea: 'add wildlife to a beach day', nature: 'a walk to the water before the swim'},
    dive: {swim: 'a lazy beach afternoon after the dives', boat: 'a surface day between dives', sea: 'more marine life, from above', warm: 'rest the body after diving', nature: 'a land day without decompression worries'},
    boat: {swim: 'a swim stop on the way', dive: 'look under the water you sailed on', warm: 'warm up after the wind', sea: 'wildlife on the same water', nature: 'the same landscape from land'},
    warm: {swim: 'a cold dip before the warm one', boat: 'a day on the water, an evening in warm water', nature: 'a walk, then a soak', dive: 'a soak after diving days', sea: 'wildlife by day, warm water by night'},
    sea: {swim: 'a swim after the boat trip', boat: 'more time on the same water', dive: 'meet the animals under water too', warm: 'warm up after a cold boat ride', nature: 'the landscape the animals live in'},
    nature: {swim: 'a swim near the walk', boat: 'the same water from a boat', warm: 'a soak after the walk', dive: 'the coast from below', sea: 'animals in the same landscape'}};
  function cat(a) { for (var k in CAT) if (CAT[k].indexOf(a) >= 0) return k; var s = String(a || '').toLowerCase(); return /swim|beach|lido|pool|bath/.test(s) ? 'swim' : /dive|snork/.test(s) ? 'dive' : /boat|ferry|cruise|marina|kayak|paddle|sail|kite|surf|wind/.test(s) ? 'boat' : /thermal|spring|spa|sauna/.test(s) ? 'warm' : /whale|seal|bird|dolphin|wildlife|turtle/.test(s) ? 'sea' : /fall|lake|lagoon|fjord|island|wetland|reserve/.test(s) ? 'nature' : /caf|restaurant|bar\b|pub|bistro|food|seafood|ice cream|biergarten/.test(s) ? 'eat' : 'other'; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]; }); }
  function ic(n) { return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + n + '"/></svg>'; }
  function km(a, b, c, d) { var p = Math.PI / 180, x = Math.sin((c - a) * p / 2), y = Math.sin((d - b) * p / 2); return 12742 * Math.asin(Math.sqrt(x * x + Math.cos(a * p) * Math.cos(c * p) * y * y)); }
  function satT(la, lo) { var z = 13, n = Math.pow(2, z), x = Math.floor((+lo + 180) / 360 * n), r = la * Math.PI / 180, y = Math.floor((1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * n); return 'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/' + z + '/' + y + '/' + x + '.jpg'; }
  function miniMap(la, lo, L) {  // 24.9.78: where the pairings lie around this place – north up, true bearings, scaled to the farthest
    var k = Math.cos(la * Math.PI / 180), P = L.map(function (x) { return [(x.p.lo - lo) * k, x.p.la - la]; }), m = Math.max.apply(null, P.map(function (q) { return Math.max(Math.abs(q[0]), Math.abs(q[1])); }).concat([1e-4]));
    var W0 = 300, H0 = 120, cx = W0 / 2, cy = H0 / 2, sx = (W0 / 2 - 22) / m, sy = (H0 / 2 - 16) / m, sc = Math.min(sx, sy * 1.0);
    var g = '<rect width="300" height="120" rx="12" fill="#e6f4f1"/><path d="M0 60H300M150 0V120" stroke="#cfe6e1" stroke-dasharray="3 4"/><text x="292" y="14" text-anchor="end" font-size="10" fill="#3d5d63">N ↑</text>';
    P.forEach(function (q, i) { var x = cx + q[0] * sc, y = cy - q[1] * sc; g += '<line x1="' + cx + '" y1="' + cy + '" x2="' + x.toFixed(1) + '" y2="' + y.toFixed(1) + '" stroke="#0b6e7f" stroke-width="1.5" stroke-dasharray="4 3"/><circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="10" fill="#0b6e7f" stroke="#fff" stroke-width="2"/><text x="' + x.toFixed(1) + '" y="' + (y + 4).toFixed(1) + '" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">' + (i + 1) + '</text>'; });
    g += '<circle cx="' + cx + '" cy="' + cy + '" r="8" fill="#e8590c" stroke="#fff" stroke-width="3"/>';
    return '<svg class="pvMini" viewBox="0 0 300 120" role="img" aria-label="Where the suggestions lie from here">' + g + '</svg>';
  }

  function fk(d) { return d < 1 ? Math.round(d * 1000) + ' m' : d < 10 ? d.toFixed(1) + ' km' : Math.round(d) + ' km'; }
  function months(mask) { var o = []; for (var i = 0; i < 12; i++) if (mask >> i & 1) o.push(i + 1); return o; }
  function mlist(ms) {
    if (!ms.length) return ''; if (ms.length === 12) return 'all year';
    var r = [], c = [ms[0]]; for (var i = 1; i < ms.length; i++) { if (ms[i] === c[c.length - 1] + 1) c.push(ms[i]); else { r.push(c); c = [ms[i]]; } } r.push(c);
    if (r.length > 1 && r[0][0] === 1 && r[r.length - 1][r[r.length - 1].length - 1] === 12) { r[0] = r.pop().concat(r[0]); }
    return r.map(function (x) { return x.length === 1 ? MN[x[0] - 1] : MN[x[0] - 1].slice(0, 3) + '–' + MN[x[x.length - 1] - 1].slice(0, 3); }).join(', ');
  }
  function kindOfSeason(c) { return c === 'sea' ? 'natural season – sightings are likely, never guaranteed' : (c === 'boat' || c === 'dive') ? 'operator season – boats and centres run in these months' : c === 'warm' ? 'open all year at most places' : 'best conditions'; }
  function seasonChip(ms, mo, c) {
    if (!ms.length) return '';
    var on = ms.indexOf(mo) >= 0, near = ms.indexOf(mo % 12 + 1) >= 0 || ms.indexOf((mo + 10) % 12 + 1) >= 0;
    var cls = on ? 'on' : near ? 'near' : 'off', lab = on ? (ms.length === 12 ? 'Good all year' : 'In season in ' + MN[mo - 1]) : near ? 'Edge of the season in ' + MN[mo - 1] : 'Off season in ' + MN[mo - 1];
    return '<p class="pvS pvS-' + cls + '"><b>' + esc(lab) + '</b><small>Best: ' + esc(mlist(ms)) + ' · ' + esc(kindOfSeason(c)) + '</small></p>' +
      '<span class="pvM" aria-hidden="true">' + MN.map(function (m, i) { return '<i class="' + (ms.indexOf(i + 1) >= 0 ? 'y' : '') + (i + 1 === mo ? ' now' : '') + '">' + m[0] + '</i>'; }).join('') + '</span>';
  }
  var IX = null, HZ = null;
  function get(u) { return fetch(u).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; }); }
  function index() { return IX || (IX = get('/home-index.json').then(function (j) { return (j && j.p) || []; })); }
  function hazards() { return HZ || (HZ = get('/water/kg/hazards.json').then(function (j) { return (j && j.r) || []; })); }
  function photo(n, la, lo) {
    function go() {
      if (!W.dmPre || !W.dmPreKey) return Promise.resolve(null);
      var k = W.dmPreKey(n, la, lo); if (!k) return Promise.resolve(null);
      return W.dmPre(k).then(function (L) {
        var x = (L || []).filter(function (y) { return y && y.s && /^https:\/\/upload\.wikimedia\.org\//.test(y.s) && y.a && y.l && (!y.t || !W.dmPhotoRel || W.dmPhotoRel({title: y.t}, {dataset: {name: n}})); })[0];
        return x || null;
      }).catch(function () { return null; });
    }
    if (W.dmPre) return go();
    return new Promise(function (res) {
      var s = D.createElement('script'); s.src = '/dm-photos.js?v=' + (W.DM_PHOTOS_V || '24944'); s.onload = function () { go().then(res); }; s.onerror = function () { res(null); }; D.head.appendChild(s);
    });
  }
  function card(name, kindTxt, why, img, link) {
    var c = D.createElement('canvas'); c.width = 1080; c.height = 1350; var g = c.getContext('2d');
    var gr = g.createLinearGradient(0, 0, 0, 1350); gr.addColorStop(0, '#053b46'); gr.addColorStop(1, '#0b6e7f'); g.fillStyle = gr; g.fillRect(0, 0, 1080, 1350);
    function wrap(t, x, y, w, lh, max) { var words = String(t || '').split(' '), line = '', n = 0; for (var i = 0; i < words.length; i++) { var test = line + words[i] + ' '; if (g.measureText(test).width > w && line) { g.fillText(line, x, y); line = words[i] + ' '; y += lh; if (++n >= max) return y; } else line = test; } g.fillText(line, x, y); return y + lh; }
    var p = new Promise(function (res) { if (!img || !img.src) return res(); var im = new Image(); im.crossOrigin = 'anonymous'; im.onload = function () { var r = Math.max(1080 / im.width, 700 / im.height), w = im.width * r, h = im.height * r; g.drawImage(im, (1080 - w) / 2, (700 - h) / 2, w, h); res(); }; im.onerror = function () { res(); }; im.src = img.src; setTimeout(res, 6000); });
    return p.then(function () {
      g.fillStyle = '#5eead4'; g.font = '700 34px Manrope, system-ui, sans-serif'; g.fillText(String(kindTxt || '').toUpperCase().slice(0, 40), 60, 790);
      g.fillStyle = '#fff'; g.font = '800 72px Manrope, system-ui, sans-serif'; var y = wrap(name, 60, 875, 960, 80, 2);
      g.fillStyle = '#e6f7f7'; g.font = '500 36px Manrope, system-ui, sans-serif'; wrap(why, 60, y + 20, 960, 50, 5);
      return new Promise(function (res) { var lg = new Image(); lg.onload = function () { g.drawImage(lg, 60, 1240, 240, 59); res(); }; lg.onerror = res; lg.src = '/img/logo25-a5bb62b7bc.webp'; });
    }).then(function () { g.fillStyle = '#cdeff0'; g.font = '600 28px Manrope, system-ui, sans-serif'; g.fillText('dipmapper.com', 800, 1280); return new Promise(function (res) { try { c.toBlob(res, 'image/jpeg', .86); } catch (e) { res(null); } }); });
  }
  var box = null, last = null;
  function close() { if (!box) return; box.classList.remove('on'); box.setAttribute('aria-hidden', 'true'); setTimeout(function () { if (box && !box.classList.contains('on')) box.hidden = true; }, 220); if (last && last.focus) try { last.focus(); } catch (e) {} }
  function shell() {
    if (box) return box;
    box = D.createElement('aside'); box.id = 'dmPv'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', 'Place preview'); box.hidden = true;
    D.body.appendChild(box);
    D.addEventListener('keydown', function (e) { if (e.key === 'Escape' && box && box.classList.contains('on')) close(); });
    var y0 = null; box.addEventListener('touchstart', function (e) { if (e.target.closest('.pvGrip')) y0 = e.touches[0].clientY; }, {passive: true});
    box.addEventListener('touchend', function (e) { if (y0 == null) return; var dy = e.changedTouches[0].clientY - y0; if (dy > 60) close(); else if (dy < -40) box.classList.add('tall'); y0 = null; }, {passive: true});
    return box;
  }
  function fromCard(el) {
    if (!el) return null;
    var h = el.querySelector('h2,h3'), kind = el.querySelector('.kind, .hlH small, .evH small'), p = el.querySelector('.dsrT') || el.querySelector(':scope > p:not(.src):not(.hlL):not(.evL):not(.scL)');
    var rows = [].slice.call(el.querySelectorAll('.dsrV dt')).filter(function (dt) { return !/combine/i.test(dt.textContent); }).slice(0, 4).map(function (dt) { return [dt.textContent.trim(), dt.nextElementSibling ? dt.nextElementSibling.innerHTML : '']; });
    var ms = [].slice.call(el.querySelectorAll('.hlM i, .evM i')).map(function (i, k) { return i.classList.contains('on') ? k + 1 : 0; }).filter(Boolean);
    return {title: h ? h.textContent.trim() : '', kind: kind ? kind.textContent.trim() : '', desc: p ? p.textContent.trim() : '', rows: rows, ms: ms, pn: el.getAttribute('data-pn')};
  }
  function open(o) {
    last = D.activeElement; shell();
    var mo = +(o.mo || (W.dmMapMonth || 0)) || (new Date().getMonth() + 1);
    var hp = String(o.u || '').split('#'), here = location.pathname.replace(/\.html$/, '');
    var hashEl = hp.length > 1 && (hp[0] === '' || hp[0].replace(/\.html$/, '') === here) ? D.getElementById(hp[1]) : null;
    if (hashEl) o.u = '#' + hp[1];
    var card = fromCard(hashEl);
    box.hidden = false; box.classList.remove('tall');
    box.innerHTML = '<div class="pvGrip" aria-hidden="true"></div><button type="button" class="pvX" aria-label="Close">' + ic('x') + '</button><figure class="pvPh pvLoad"></figure><div class="pvB"><p class="pvK"></p><h2 class="pvT">' + esc(o.n) + '</h2><p class="pvW pvLoad">Loading what we know about it …</p></div>';
    requestAnimationFrame(function () { box.classList.add('on'); box.setAttribute('aria-hidden', 'false'); });
    box.querySelector('.pvX').onclick = close; box.querySelector('.pvX').focus({preventScroll: true});
    Promise.all([index(), hazards()]).then(function (r) {
      var L = r[0], H = r[1], me = null;
      if (o.u && o.u.charAt(0) === '/') me = L.filter(function (p) { return p.u === o.u; })[0];
      if (!me) me = L.filter(function (p) { return p.n === o.n && Math.abs(p.la - o.la) < 0.05 && Math.abs(p.lo - o.lo) < 0.05; })[0];
      var a = (me && me.a) || o.a || (card && card.kind.split('·')[0].trim()) || '', c = cat(a), la = +o.la, lo = +o.lo;
      var ms = me && me.m ? months(me.m) : (card && card.ms.length ? card.ms : (o.m || []));
      var why = (me && me.w) || o.w || (card && card.desc) || o.s || '';
      var cut = /…$/.test(why); var sn = why.replace(/…$/, '').split(/(?<=[.!?])\s/); if (cut && sn.length > 1) sn.pop(); why = sn.slice(0, 2).join(' ') + (cut && sn.length === 1 && !/[.!?]$/.test(sn[0]) ? ' …' : '');
      var where = (me && me.sub) || (card && card.kind.split('·').slice(1).join('·').trim()) || '';
      var hz = H.filter(function (h) { return h[2].some(function (b) { return la >= b[0] && la <= b[2] && lo >= b[1] && lo <= b[3]; }) && (h[3].length === 12 || h[3].indexOf(mo) >= 0); });
      var near = [];
      L.forEach(function (p) { if (p === me || p.la == null || p.n === o.n) return; var d = km(la, lo, p.la, p.lo); if (d < 60 && d > 0.05) near.push({d: d, p: p}); });
      near.sort(function (x, y) { return x.d - y.d; });
      var comp = [], alt = [];
      near.forEach(function (x) { var cc = cat(x.p.a); if (cc === c) { if (alt.length < 1) alt.push(x); } else if (comp.length < 2 && !comp.some(function (y) { return cat(y.p.a) === cc; })) comp.push(x); });
      var RN = 0;
      var rel = comp.concat(alt).slice(0, 3).map(function (x) {
        var cc = cat(x.p.a), pm = x.p.m ? months(x.p.m) : [], both = ms.length && pm.length && ms.filter(function (m) { return pm.indexOf(m) >= 0; });
        var an = String(x.p.a).toLowerCase(); an = /ing$/.test(an) ? an + ' spot' : an; var reason = cc === c ? 'Alternative – another ' + an : 'Pairs well – ' + ((PAIR[c] || {})[cc] || 'a different side of the same trip');
        if (both && both.length && both.length < 12) reason += '; in season together ' + mlist(both);
        // 24.9.78: every pairing gets a picture (satellite view first, a photo when one is found) and a number on the mini map
        return '<li class="pvLi"><span class="pvLp dmSat" data-q="' + esc(x.p.n) + '" data-la="' + x.p.la + '" data-lo="' + x.p.lo + '" style="background-image:url(&quot;' + satT(x.p.la, x.p.lo) + '&quot;)"><b>' + (++RN) + '</b></span><span class="pvLt"><a href="' + esc(x.p.u || '/spots?lat=' + x.p.la + '&lon=' + x.p.lo) + '">' + esc(x.p.n) + '</a><small>' + esc(reason) + ' · ' + fk(x.d) + ' (straight line)</small></span></li>';
      }).join('');
      var mini = rel ? miniMap(la, lo, comp.concat(alt).slice(0, 3)) : '';
      var url = o.u && o.u.charAt(0) === '/' ? o.u : (o.u && o.u.charAt(0) === '#' ? location.pathname.replace(/\.html$/, '') + o.u : '/spots?lat=' + la + '&lon=' + lo + '&name=' + encodeURIComponent(o.n));
      var abs = 'https://dipmapper.com' + url;
      var rows = card && card.rows.length ? '<dl class="pvR">' + card.rows.map(function (r2) { return '<dt>' + esc(r2[0]) + '</dt><dd>' + r2[1] + '</dd>'; }).join('') + '</dl>' : '';
      var b = box.querySelector('.pvB');
      b.innerHTML = '<p class="pvK" style="--c:' + esc((W.dmKindCol && W.dmKindCol(a)) || '#0b6e7f') + '">' + ic(ICO[c] || 'pin') + '<span>' + esc(a || 'Water place') + (where ? ' · ' + esc(where) : '') + '</span></p>' +
        '<h2 class="pvT">' + esc(o.n) + '</h2>' + (why ? '<p class="pvW">' + esc(why) + '</p>' : '') +
        '<p class="pvA"><button type="button" class="pvSave">' + ic('heart') + '<span>Save</span></button><button type="button" class="pvShare">' + ic('share') + '<span>Share</span></button><a class="pvDir" href="https://www.google.com/maps/dir/?api=1&amp;destination=' + la + ',' + lo + '" target="_blank" rel="noopener">' + ic('compass') + '<span>Directions</span></a><a class="pvGo" href="' + esc(url) + '">' + ic('book') + '<span>Open the guide</span></a></p>' +
        '<p class="pvDo">' + ic('sparkle') + '<span><b>What you do here:</b> ' + esc(WORD[c]) + '.</span></p>' +
        '<p class="scL pvScore"><span class="scB scW"><b>…</b></span><span class="scT"><small>Checking today …</small></span></p>' +
        seasonChip(ms, mo, c) +
        (hz.length ? '<p class="pvH">' + ic('shield') + '<span><b>Know before:</b> ' + esc(hz.slice(0, 2).map(function (h) { return h[1]; }).join('; ')) + ' – <a href="/danger-zones">what to do</a></span></p>' : '') +
        rows +
        (rel ? '<h3 class="pvC">' + ic('pin') + ' Combine it with</h3>' + mini + '<ul class="pvL">' + rel + '</ul>' : '') +
'';
      [].forEach.call(b.querySelectorAll('.pvLp'), function (el) { if (!W.dmTourPhoto) return; W.dmTourPhoto(el.dataset.q, 200, (+el.dataset.la).toFixed(4) + '|' + (+el.dataset.lo).toFixed(4)).then(function (v) { if (v && v.src) { el.style.backgroundImage = 'url("' + v.src.replace(/"/g, '') + '")'; el.classList.remove('dmSat'); } }).catch(function () {}); });
      try { var sl = b.querySelector('.pvLi'); if (sl && sl.parentNode && !b.querySelector('.dmSatC')) { var sc = document.createElement('p'); sc.className = 'dmSatC'; sc.innerHTML = 'Satellite thumbnails: <a href="https://s2maps.eu" target="_blank" rel="noopener">Sentinel-2 cloudless 2016 by EOX IT Services GmbH</a> (contains modified Copernicus Sentinel data 2016 &amp; 2017) · CC BY 4.0'; sl.parentNode.parentNode.insertBefore(sc, sl.parentNode.nextSibling); } } catch (e) {}
      var sv = b.querySelector('.pvSave');
      function inTrip() { try { var s = JSON.parse(localStorage.getItem('dm_trips') || 'null'); return !!(s && s.t && s.t.some(function (t) { return t.items.some(function (x) { return x.n === o.n; }); })); } catch (e) { return false; } }
      function paint() { var on = inTrip(); sv.setAttribute('aria-pressed', on ? 'true' : 'false'); sv.lastChild.textContent = on ? 'Saved' : 'Save'; }
      paint();
      sv.onclick = function () { if (W.dmTrips && !inTrip()) { W.dmTrips.add([{n: o.n, u: url, la: la, lo: lo, a: a}]); } paint(); sv.classList.add('pop'); setTimeout(function () { sv.classList.remove('pop'); }, 350); };
      var text = 'Look at this: ' + o.n + (why ? ' – ' + why.split(/(?<=[.!?])\s/)[0] : '') + ' Shall we go?';
      b.querySelector('.pvShare').onclick = function () {
        var m = box.querySelector('.pvShM'); if (m) { m.remove(); return; }
        var wsrc = '/embed-place?lat=' + la + '&lon=' + lo + '&name=' + encodeURIComponent(o.n) + (url.charAt(0) === '/' && url.indexOf('?') < 0 ? '&u=' + encodeURIComponent(url) : '');
        var code = '<iframe src="https://dipmapper.com' + wsrc + '" width="100%" height="560" style="border:0;max-width:520px" loading="lazy" title="' + o.n.replace(/"/g, '') + ' – DipMapper"></iframe>';
        b.querySelector('.pvA').insertAdjacentHTML('afterend', '<div class="pvShM"><a class="pvWa" href="https://wa.me/?text=' + encodeURIComponent(text + ' ' + abs) + '" target="_blank" rel="noopener">' + ic('whatsapp') + 'WhatsApp</a><a href="mailto:?subject=' + encodeURIComponent(o.n + ' – a place for our next trip') + '&body=' + encodeURIComponent(text + '\n\n' + abs + '\n\nFound on DipMapper') + '">' + ic('mail') + 'Email</a><button type="button" class="pvCard">' + ic('camera') + 'Photo card</button><button type="button" class="pvCopy">' + ic('link') + 'Copy link</button><details class="pvWid"><summary>' + ic('map') + 'Widget for your website</summary><p>Hotels, lidos, schools and tourist offices can show this place with live season, weather score, map and photo – free, with a link back.</p><textarea readonly rows="3">' + esc(code) + '</textarea><p><a href="' + esc(wsrc) + '" target="_blank" rel="noopener">See the widget</a></p></details></div>');
        var m2 = box.querySelector('.pvShM');
        m2.querySelector('.pvCopy').onclick = function () { var bt = this; (navigator.clipboard ? navigator.clipboard.writeText(abs) : Promise.reject()).then(function () { bt.lastChild.textContent = 'Copied'; }).catch(function () { prompt('Copy this link', abs); }); };
        m2.querySelector('textarea').onclick = function () { this.select(); };
        m2.querySelector('.pvCard').onclick = function () { var bt = this; bt.disabled = true; card(o.n, a, why, box.querySelector('.pvPh img'), abs).then(function (blob) { bt.disabled = false; if (!blob) return; var f = new File([blob], 'dipmapper-place.jpg', {type: 'image/jpeg'});
          if (navigator.canShare && navigator.canShare({files: [f]})) navigator.share({files: [f], text: text + ' ' + abs, title: o.n}).catch(function () {}); else { var l = D.createElement('a'); l.href = URL.createObjectURL(blob); l.download = 'dipmapper-place.jpg'; D.body.appendChild(l); l.click(); setTimeout(function () { URL.revokeObjectURL(l.href); l.remove(); }, 1500); } }); };
        if (navigator.share) { var nb = D.createElement('button'); nb.type = 'button'; nb.innerHTML = ic('share') + 'More apps'; nb.onclick = function () { navigator.share({title: o.n, text: text, url: abs}).catch(function () {}); }; m2.insertBefore(nb, m2.querySelector('details')); }
      };
      if (W.dmScore) W.dmScore.forPlace({la: la, lo: lo, a: a, ms: ms}).then(function (r) { var sl = box.querySelector('.pvScore'); if (sl) sl.innerHTML = W.dmScore.html(r); });
      else { var sc = D.createElement('script'); sc.src = '/dm-score.js?v=' + (W.DM_SCORE_V || '1'); sc.onload = function () { if (W.dmScore) W.dmScore.forPlace({la: la, lo: lo, a: a, ms: ms}).then(function (r) { var sl = box.querySelector('.pvScore'); if (sl) sl.innerHTML = W.dmScore.html(r); }); }; D.head.appendChild(sc); }
      var go = b.querySelector('.pvGo');
      if (hashEl) go.onclick = function (e) { e.preventDefault(); close(); hashEl.scrollIntoView({behavior: 'smooth', block: 'start'}); };
      photo((card && card.pn) || o.n, (card && card.pn) ? (hashEl && hashEl.getAttribute('data-la')) : la, (card && card.pn) ? (hashEl && hashEl.getAttribute('data-lo')) : lo).then(function (x) {
        var f = box.querySelector('.pvPh'); if (!f) return;
        if (!x) { f.classList.remove('pvLoad'); f.classList.add('pvNo'); f.style.setProperty('--c', (W.dmKindCol && W.dmKindCol(a)) || '#0b6e7f'); f.innerHTML = ic(ICO[c] || 'pin'); return; }
        f.classList.remove('pvLoad'); f.innerHTML = '<img src="' + esc(x.s) + '" alt="' + esc(o.n) + '" referrerpolicy="no-referrer"><figcaption>' + esc(x.a) + ' · ' + esc(x.l) + ' · <a href="' + esc(x.p) + '" target="_blank" rel="noopener">Commons</a></figcaption>';
      });
    });
  }
  W.dmPreview = {open: open, close: close};
})(window, document);
