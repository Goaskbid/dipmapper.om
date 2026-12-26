/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/*! DipMapper 24.9.43 – trip lists: put any place, experience, restaurant or event into a trip, keep several trips, see them as a
   catalogue with photos, map, route and the months that suit all of them, and send a trip by WhatsApp or any app with a photo card.
   Stored only in this browser (localStorage "dm_trips"); a shared trip travels inside the link itself. */
(function (W, D) {
  'use strict';
  var KEY = 'dm_trips', MAX = 60;
  var MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]; }); }
  function ic(n) { return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + n + '"/></svg>'; }
  function km(a, b, c, d) { var p = Math.PI / 180, x = Math.sin((c - a) * p / 2), y = Math.sin((d - b) * p / 2); return 12742 * Math.asin(Math.sqrt(x * x + Math.cos(a * p) * Math.cos(c * p) * y * y)); }
  function fk(d) { return d < 1 ? Math.round(d * 1000) + ' m' : d < 10 ? d.toFixed(1) + ' km' : Math.round(d).toLocaleString('en') + ' km'; }
  function okU(u) { return typeof u === 'string' && (u === '' || /^\/(?![\/\\])[^\s<>"]*$/.test(u)); }
  function clean(x) {
    if (!x || typeof x !== 'object') return null;
    var n = String(x.n || '').replace(/\s+/g, ' ').trim().slice(0, 140); if (!n) return null;
    var la = +x.la, lo = +x.lo, u = okU(x.u) ? x.u : '';
    return {n: n, u: u.slice(0, 300), la: isFinite(la) && Math.abs(la) <= 90 && x.la !== '' && x.la != null ? Math.round(la * 1e4) / 1e4 : null, lo: isFinite(lo) && Math.abs(lo) <= 180 && x.lo !== '' && x.lo != null ? Math.round(lo * 1e4) / 1e4 : null, a: String(x.a || '').slice(0, 60), w: String(x.w || '').slice(0, 80), note: String(x.note || '').slice(0, 400), d: Math.max(0, Math.min(30, +x.d || 0))};
  }
  function load() {
    var s = null; try { s = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) {}
    if (!s || !Array.isArray(s.t) || !s.t.length) s = {v: 1, cur: 't1', t: [{id: 't1', name: 'My next trip', items: []}]};
    s.t = s.t.filter(function (t) { return t && t.id && Array.isArray(t.items); }).slice(0, 20);
    var mig = false; s.t.forEach(function (t) { if (/^t\d{1,2}$/.test(t.id)) { var nid = 't' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6); if (s.cur === t.id) s.cur = nid; t.id = nid; mig = true; } t.from = /^\d{4}-\d\d-\d\d$/.test(t.from || '') ? t.from : ''; t.days = Math.max(0, Math.min(30, +t.days || 0)); });
    if (mig) save(s);
    s.t.forEach(function (t) { t.month = (+t.month >= 1 && +t.month <= 12) ? +t.month : 0; t.name = String(t.name || 'Trip').slice(0, 60); t.items = t.items.map(clean).filter(Boolean).slice(0, MAX); });
    if (!s.t.length) s.t = [{id: 't1', name: 'My next trip', items: []}];
    if (!s.t.some(function (t) { return t.id === s.cur; })) s.cur = s.t[0].id;
    return s;
  }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); return true; } catch (e) { return false; } }
  function cur(s) { return s.t.filter(function (t) { return t.id === s.cur; })[0]; }
  function same(a, b) { return a.n.toLowerCase() === b.n.toLowerCase() && (a.u === b.u || !a.u || !b.u); }
  function has(s, it) { return cur(s).items.some(function (x) { return same(x, it); }); }
  function add(items) {
    var s = load(), t = cur(s), n = 0;
    items.map(clean).filter(Boolean).forEach(function (it) { if (!t.items.some(function (x) { return same(x, it); }) && t.items.length < MAX) { t.items.push(it); n++; } });
    save(s); sync(); return n;
  }
  function remove(it) { var s = load(), t = cur(s); t.items = t.items.filter(function (x) { return !same(x, it); }); save(s); sync(); }

  /* ---------- toast + dock ---------- */
  var toastT;
  function toast(html) {
    var t = D.getElementById('dmTT'); if (!t) { t = D.createElement('div'); t.id = 'dmTT'; t.setAttribute('role', 'status'); t.setAttribute('aria-live', 'polite'); D.body.appendChild(t); }
    t.innerHTML = html; t.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(function () { t.classList.remove('on'); }, 4200);
  }
  function dock() {
    if (/^\/trips(\.html)?$/.test(location.pathname)) return;
    var s = load(), n = cur(s).items.length, d = D.getElementById('dmTD');
    if (!n) { if (d) d.hidden = true; return; }
    if (!d) { d = D.createElement('a'); d.id = 'dmTD'; d.href = '/trips'; D.body.appendChild(d); }
    d.hidden = false; d.innerHTML = ic('suitcase') + '<span><b>' + esc(cur(s).name) + '</b><small>' + n + (n === 1 ? ' place' : ' places') + ' · open</small></span>';
  }
  /* ---------- buttons on cards and pages ---------- */
  function txt(el) { return el ? el.textContent.replace(/\s+/g, ' ').trim() : ''; }
  function fromCard(c) {
    var h = c.querySelector('h3,h2,b'), la = c.getAttribute('data-la'), lo = c.getAttribute('data-lo'), sm = c.querySelector('.hlH small, .kind, .evH small, small');
    var p = sm ? txt(sm).split('·').map(function (x) { return x.trim(); }) : [], kindFirst = sm && sm.classList.contains('kind');
    var a = kindFirst ? p[0] : (p.length > 1 ? p[p.length - 1] : p[0] || ''), w = kindFirst ? (p[1] || '') : (p.length > 1 ? p[0] : '');
    var lk = c.querySelector('a[href^="/curated/"], a[href^="/hl/"]');
    var u = lk ? lk.getAttribute('href') : location.pathname.replace(/\.html$/, '') + (c.id ? '#' + c.id : '');
    return {n: txt(h), la: la, lo: lo, u: u, a: a, w: w};
  }
  function button(it, small) {
    var b = D.createElement('button'); b.type = 'button'; b.className = 'dmTA' + (small ? ' sm' : ''); b._it = it;
    b.addEventListener('click', function (e) {
      e.preventDefault(); e.stopPropagation();
      var s = load();
      if (has(s, clean(it))) { remove(clean(it)); toast('Removed from <b>' + esc(cur(load()).name) + '</b>'); }
      else { add([it]); var t = cur(load()); toast(ic('heart') + ' <span>Saved to <b>' + esc(t.name) + '</b> – ' + t.items.length + (t.items.length === 1 ? ' place' : ' places') + '</span> <a href="/trips">Open your list</a>'); }
      b.classList.add('pop'); setTimeout(function () { b.classList.remove('pop'); }, 400);
    });
    return b;
  }
  function paint(b) {
    var on = has(load(), clean(b._it) || {n: '', u: ''});
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
    b.innerHTML = b.classList.contains('page') && !b.classList.contains('hero') ? ic('suitcase') + '<span>' + (on ? 'In my trip' : 'Add to trip') + '</span>' : ic('heart') + '<span>' + (on ? 'Saved' : 'Save') + '</span>';
    b.setAttribute('aria-label', (on ? 'Remove ' : 'Add ') + b._it.n + (on ? ' from your trip' : ' to your trip'));
  }
  function sync() { [].forEach.call(D.querySelectorAll('.dmTA'), function (b) { if (b._it) paint(b); }); dock(); if (W.__dmTripsRender) W.__dmTripsRender(); }
  function inject() {
    [].forEach.call(D.querySelectorAll('article.hlC, article.cuS, article.evC, article.ehC'), function (c) {
      if (c.__ta || c.classList.contains('dzC')) return; c.__ta = 1;
      var it = fromCard(c); if (!it.n) return;
      var b = button(it, true), row = c.querySelector('.hlL, .evL'), h = c.querySelector('h2, .ehC > div > small');
      if (row) row.insertBefore(b, row.firstChild); else if (h) h.insertAdjacentElement('afterend', b); else return;
      paint(b);
    });
    var hero = D.querySelector('.dmRot[data-hero][data-name][data-la]') || (/^\/town-/.test(location.pathname) && D.querySelector('.dmRot[data-name][data-la]'));
    if (hero && !D.querySelector('.dmTA.page') && (D.querySelector('dl.dmFacts') || /^\/(spot\/|town-|pick)/.test(location.pathname))) {
      var act = ''; [].forEach.call(D.querySelectorAll('dl.dmFacts dt'), function (dt) { if (/^activity$/i.test(txt(dt))) act = txt(dt.nextElementSibling); });
      var it = {n: hero.getAttribute('data-name'), la: hero.getAttribute('data-la'), lo: hero.getAttribute('data-lo'), u: location.pathname.replace(/\.html$/, ''), a: act};
      var b = button(it, false); b.classList.add('page');
      var sv = D.querySelector('.svB');
      if (sv) { b.classList.add('hero'); sv.insertAdjacentElement('beforebegin', b); sv.remove(); }   /* 24.9.44: one save action – the old list button hands over to trips */
      else if (D.querySelector('.thero .dmActs')) { D.querySelector('.thero .dmActs').appendChild(b); }   /* 24.9.70: sits with Save and Share in the hero, not as a second 'Save' under it */
      else { var anchor = D.querySelector('main .lede') || hero; anchor.insertAdjacentElement('afterend', b); }
      paint(b);
    }
    [].forEach.call(D.querySelectorAll('.dsrTrip[data-trip-items]'), function (b) {
      if (b.__ta) return; b.__ta = 1;
      b.addEventListener('click', function () {
        var arr = []; try { arr = JSON.parse(b.getAttribute('data-trip-items')); } catch (e) {}
        var self = location.pathname.replace(/\.html$/, '');
        var n = add(arr.map(function (x, i) { return {n: x[0], u: x[1] || (i === 0 ? self : ''), la: x[2], lo: x[3]}; }));
        var t = cur(load()); toast(ic('check') + ' <span>' + n + ' added to <b>' + esc(t.name) + '</b></span> <a href="/trips">Open the trip</a>');
      });
    });
  }
  /* ---------- 24.9.66: wish list -> a plausible, doable holiday (days, budget per person, from where you live) ---------- */
  // Rough daily cost per person by country (bed in a shared double room in a mid-range hotel, meals, local transport), EUR.
  var DAY = {ch: 230, no: 200, is: 210, dk: 180, se: 170, fi: 160, ie: 160, gb: 160, lu: 160, nl: 150, be: 140, fr: 140, de: 130, at: 140, it: 130, mc: 260, us: 190, ca: 160, au: 160, nz: 150, jp: 140, sg: 170, ae: 170, il: 170,
    es: 110, pt: 100, gr: 105, mt: 110, cy: 105, si: 100, hr: 105, cz: 85, ee: 95, lv: 85, lt: 80, pl: 80, sk: 85, hu: 80, me: 80, al: 65, ba: 65, rs: 65, bg: 65, ro: 70, tr: 75, ma: 70, tn: 60, eg: 65, jo: 95, mx: 95, cr: 110, cu: 85, do: 100, br: 90, ar: 80, cl: 95, pe: 75, co: 75, za: 85, ke: 100, tz: 110, mu: 140, sc: 190, mv: 260, th: 65, vn: 55, id: 60, ph: 60, my: 65, kh: 55, lk: 60, in: 55, cn: 85, kr: 110, tw: 100, fj: 150, pf: 260};
  function dayCost(cc) { return DAY[String(cc || '').toLowerCase()] || 120; }
  function travelCost(d) {   // return trip per person, EUR, by distance from home
    if (d < 150) return {m: 'car or train', e: Math.round(d * 0.4), h: Math.max(1, Math.round(d / 80))};
    if (d < 900) return {m: 'train or car', e: Math.round(60 + d * 0.22), h: Math.round(d / 95)};
    if (d < 3500) return {m: 'flight', e: Math.round(180 + d * 0.08), h: Math.round(3 + d / 750)};
    return {m: 'long-haul flight', e: Math.round(500 + d * 0.065), h: Math.round(4 + d / 800)};
  }
  function home() { try { var l = JSON.parse(localStorage.getItem('dm_loc') || 'null'); if (l && isFinite(l.la)) return l; } catch (e) {} return null; }
  function design(wish, days, budget, month) {
    var me = home(), pts = wish.filter(function (x) { return x.la != null; });
    if (!pts.length) return {err: 'Put a few places on your wish list first – tap “Add to trip” or the heart on anything you like.'};
    // regions: places within 250 km of a seed form one holiday region
    var regions = [], used = {};
    pts.forEach(function (p, i) {
      if (used[i]) return; var R = [p]; used[i] = 1;
      pts.forEach(function (q, j) { if (!used[j] && km(p.la, p.lo, q.la, q.lo) <= 250) { R.push(q); used[j] = 1; } });
      regions.push(R);
    });
    var best = null;
    regions.forEach(function (R) {
      var cla = R.reduce(function (a, x) { return a + x.la; }, 0) / R.length, clo = R.reduce(function (a, x) { return a + x.lo; }, 0) / R.length;
      var d = me ? km(me.la, me.lo, cla, clo) : 800, t = travelCost(d), travelDays = t.h > 6 ? 2 : t.h > 3 ? 1 : 0;
      var cc = (R.filter(function (x) { return x.cc; })[0] || {}).cc, per = dayCost(cc);
      var inS = month ? R.filter(function (x) { return !x.m || (x.m >> (month - 1) & 1); }) : R;
      var stay = Math.max(1, days - travelDays), fit = Math.min(inS.length, stay * 2);
      var cost = t.e + per * days + fit * 35;   // 35 EUR per activity on average (tickets, hire, boat)
      var nights = days, afford = budget ? Math.min(days, Math.floor((budget - t.e) / (per + 15))) : days;
      var score = fit * 10 - Math.max(0, cost - (budget || cost)) / 20 - travelDays * 3 + (inS.length === R.length ? 2 : 0);
      if (!best || score > best.score) best = {R: inS.length ? inS : R, all: R, d: d, t: t, td: travelDays, per: per, cc: cc, cost: cost, stay: stay, fit: fit, score: score, afford: afford, cla: cla, clo: clo};
    });
    var b = best, plan = [], left = order(b.R).items.slice(0, b.stay * 2), dn = 1;
    if (b.td) { plan.push({d: 1, t: 'Travel day: ' + b.t.m + ', about ' + b.t.h + ' h'}); dn = 2; }
    var perDay = Math.max(1, Math.ceil(left.length / Math.max(1, b.stay)));
    for (var i = 0; i < b.stay; i++) { var its = left.splice(0, perDay); plan.push({d: dn + i, its: its, t: its.length ? '' : 'Free day – swim, rest or explore the town'}); }
    if (b.td > 1) plan.push({d: days, t: 'Travel home'});
    var over = budget && b.cost > budget;
    return {b: b, plan: plan, over: over, me: me};
  }
  function designerHTML(res, days, budget, ppl) {
    if (res.err) return '<p class="dzMsg">' + esc(res.err) + '</p>';
    var b = res.b, cn = b.cc ? '<img class="fl" src="/flags/' + esc(b.cc.toLowerCase()) + '.png" width="20" height="15" alt=""> ' : '';
    var h = '<div class="dzRes"><h3>' + ic('sparkle') + ' Your holiday: ' + cn + esc(b.R[0].sub || b.R[0].w || b.R[0].n) + ' – ' + days + ' days</h3>';
    h += '<p class="dzWhy">' + (res.me ? 'From ' + esc(res.me.name || 'your location') + ' it is about ' + fk(b.d) + ' – ' + esc(b.t.m) + ', roughly ' + b.t.h + ' h door to door each way. ' : 'Share your location for travel times and costs from home. ') +
      'This region holds ' + b.all.length + ' of your wishes' + (b.R.length < b.all.length ? ' (' + b.R.length + ' in season in your month)' : '') + ', the most you can do in ' + days + ' days.</p>';
    h += '<ol class="dzPlan">' + res.plan.map(function (p) { return '<li><b>Day ' + p.d + '</b>' + (p.its && p.its.length ? p.its.map(function (x) { return '<span>' + (x.u ? '<a href="' + esc(x.u) + '">' + esc(x.n) + '</a>' : esc(x.n)) + '</span>'; }).join('') : '<span class="dzT">' + esc(p.t) + '</span>'); }).join('') + '</ol>';
    var tot = b.cost;
    h += '<table class="dzCost"><tr><th>Travel there and back</th><td>€' + b.t.e.toLocaleString('en') + '</td></tr><tr><th>' + days + ' days on the ground (about €' + b.per + ' a day)</th><td>€' + (b.per * days).toLocaleString('en') + '</td></tr><tr><th>Activities (' + b.fit + ', about €35 each)</th><td>€' + (b.fit * 35).toLocaleString('en') + '</td></tr><tr class="t"><th>Per person</th><td>€' + tot.toLocaleString('en') + '</td></tr>' + (ppl > 1 ? '<tr><th>For ' + ppl + ' people</th><td>€' + (tot * ppl).toLocaleString('en') + '</td></tr>' : '') + '</table>';
    h += res.over ? '<p class="dzWarn">' + ic('alert') + ' About €' + (tot - budget).toLocaleString('en') + ' over your budget of €' + budget.toLocaleString('en') + ' per person – with ' + Math.max(1, b.afford) + ' days it fits, or pick a cheaper month.</p>' : (budget ? '<p class="dzOk">' + ic('check') + ' Fits your budget of €' + budget.toLocaleString('en') + ' per person, with about €' + (budget - tot).toLocaleString('en') + ' to spare.</p>' : '');
    h += '<p class="dzNote">Rough estimates per person for planning – a shared double room in a mid-range hotel, meals and local transport, typical prices for the country; flights and seasons vary a lot.</p>';
    h += '<p class="tpShare"><button type="button" class="dzSave">' + ic('plus') + ' Make it my trip</button><button type="button" class="dzWa">' + ic('whatsapp') + ' Send the plan</button></p></div>';
    return h;
  }
  /* ---------- the trips page ---------- */
  function b64e(o) { var s = unescape(encodeURIComponent(JSON.stringify(o))); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
  function b64d(s) { try { s = s.replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '='; return JSON.parse(decodeURIComponent(escape(atob(s)))); } catch (e) { return null; } }
  function shareLink(t) { return 'https://dipmapper.com/trips#s=' + b64e({n: t.name, id: t.id || '', f: t.from || '', k: +t.days || 0, m: +t.month || 0, i: t.items.map(function (x) { return [x.n, x.u, x.la, x.lo, x.a, x.d || 0, (x.note || '').slice(0, 160)]; })}); }
  function dayLabel(t, d) { if (!d) return 'Any day'; var s = 'Day ' + d; if (t.from) { var dt = new Date(t.from + 'T12:00:00'); if (!isNaN(dt)) { dt.setDate(dt.getDate() + d - 1); s += ' · ' + dt.toLocaleDateString('en-GB', {weekday: 'short', day: 'numeric', month: 'short'}); } } return s; }
  var IDX = null;
  function index() {
    if (IDX) return IDX;
    IDX = fetch('/home-index.json').then(function (r) { return r.ok ? r.json() : {p: []}; }).catch(function () { return {p: []}; }).then(function (j) {
      var byU = {}, byN = {}; (j.p || []).forEach(function (p) { if (p.u) byU[p.u] = p; byN[String(p.n).toLowerCase()] = p; }); return {u: byU, n: byN, p: (j.p || []).filter(function (p) { return p.cc && isFinite(p.la); })};
    });
    return IDX;
  }
  function enrich(it, ix) {
    var p = (it.u && ix.u[it.u.split('#')[0]]) || ix.n[it.n.toLowerCase()];
    var o = {}; for (var k in it) o[k] = it[k];
    if (p) { if (o.la == null) { o.la = p.la; o.lo = p.lo; } o.a = o.a || p.a; o.m = p.m; o.sub = p.sub; o.cc = p.cc; o.desc = p.w; if (!o.u) o.u = p.u || ''; }
    if (!o.cc && o.la != null && ix.p) { var bd = 400, bc = ''; ix.p.forEach(function (q) { if (Math.abs(q.la - o.la) > 4 || Math.abs(q.lo - o.lo) > 5) return; var d = km(o.la, o.lo, q.la, q.lo); if (d < bd) { bd = d; bc = q.cc; } }); if (bc) o.cc = bc; }   // country from the nearest known place
    return o;
  }
  function order(items) {
    var pts = items.filter(function (x) { return x.la != null; }); if (pts.length < 3) return {items: items, km: pts.length === 2 ? km(pts[0].la, pts[0].lo, pts[1].la, pts[1].lo) : 0};
    var left = pts.slice(1), out = [pts[0]], tot = 0;
    while (left.length) { var l = out[out.length - 1], bi = 0, bd = 1e9; left.forEach(function (x, i) { var d = km(l.la, l.lo, x.la, x.lo); if (d < bd) { bd = d; bi = i; } }); tot += bd; out.push(left.splice(bi, 1)[0]); }
    return {items: out.concat(items.filter(function (x) { return x.la == null; })), km: tot};
  }
  function months(items) {
    var ms = items.filter(function (x) { return x.m; }); if (!ms.length) return null;
    var cnt = MN.map(function (_, i) { return ms.filter(function (x) { return x.m >> i & 1; }).length; }), top = Math.max.apply(null, cnt);
    return {cnt: cnt, n: ms.length, all: cnt.map(function (c, i) { return c === ms.length ? i : -1; }).filter(function (i) { return i >= 0; }), best: cnt.map(function (c, i) { return c === top ? i : -1; }).filter(function (i) { return i >= 0; })};
  }
  function waText(t, its, mo, tot) {
    var L = ['🌊 ' + t.name + ' – ' + its.length + ' water ' + (its.length === 1 ? 'experience' : 'experiences') + ' I want to do', ''];
    if (t.from) L.splice(1, 0, '🗓️ ' + dayLabel(t, 1).replace('Day 1 · ', 'From ') + (t.days ? ' · ' + t.days + ' days' : ''));
    var byD = its.some(function (x) { return x.d; });
    if (byD) { var lastD = -1; its.slice().sort(function (a, b) { return (a.d || 99) - (b.d || 99); }).slice(0, 14).forEach(function (x) { if ((x.d || 0) !== lastD) { lastD = x.d || 0; L.push('', '— ' + dayLabel(t, x.d) + ' —'); } L.push('• ' + x.n + (x.a ? ' – ' + x.a : '') + (x.note ? ' (' + x.note.slice(0, 80) + ')' : '')); }); }
    else its.slice(0, 12).forEach(function (x, i) { L.push((i + 1) + '. ' + x.n + (x.a ? ' – ' + x.a : '') + (x.sub ? ', ' + x.sub : '')); });
    if (its.length > 12) L.push('… and ' + (its.length - 12) + ' more');
    if (mo && mo.best.length) L.push('', '📅 Best time for all of it: ' + mo.best.map(function (i) { return MN[i]; }).join(', '));
    if (tot > 0) L.push('🧭 Route: about ' + fk(tot) + ' from first to last stop');
    L.push('', 'Photos, map and all the details: ' + shareLink(t));
    return L.join('\n');
  }
  function collage(t, its, mo) {
    var c = D.createElement('canvas'), W0 = 1080, H0 = 1350; c.width = W0; c.height = H0; var g = c.getContext('2d');
    var grd = g.createLinearGradient(0, 0, 0, H0); grd.addColorStop(0, '#053b46'); grd.addColorStop(1, '#0b6e7f'); g.fillStyle = grd; g.fillRect(0, 0, W0, H0);
    g.fillStyle = '#fff'; g.font = '800 60px Manrope, system-ui, sans-serif'; g.fillText(t.name.slice(0, 26), 60, 120);
    g.font = '600 32px Manrope, system-ui, sans-serif'; g.fillStyle = '#cdeff0';
    g.fillText(its.length + ' water experiences' + (mo && mo.best.length ? ' · best in ' + mo.best.slice(0, 3).map(function (i) { return MN[i]; }).join(', ') : ''), 60, 175);
    var cells = its.slice(0, 6), cw = 460, ch = 300, gap = 40;
    var jobs = cells.map(function (x, i) {
      var cx = 60 + (i % 2) * (cw + gap), cy = 230 + Math.floor(i / 2) * (ch + 70);
      g.fillStyle = (W.dmKindCol && W.dmKindCol(x.a)) || '#0891b2'; g.fillRect(cx, cy, cw, ch);
      g.fillStyle = '#fff'; g.font = '700 30px Manrope, system-ui, sans-serif'; g.fillText(x.n.slice(0, 28), cx, cy + ch + 42);
      var img = x.img; if (!img) return Promise.resolve();
      return new Promise(function (res) { var im = new Image(); im.crossOrigin = 'anonymous'; im.onload = function () { var r = Math.max(cw / im.width, ch / im.height), w = im.width * r, h = im.height * r; g.save(); g.beginPath(); g.rect(cx, cy, cw, ch); g.clip(); g.drawImage(im, cx + (cw - w) / 2, cy + (ch - h) / 2, w, h); g.restore(); res(); }; im.onerror = function () { res(); }; im.src = img; setTimeout(res, 6000); });
    });
    return Promise.all(jobs).then(function () {
      return new Promise(function (res) { var lg = new Image(); lg.onload = function () { g.drawImage(lg, 60, H0 - 110, 240, 59); res(); }; lg.onerror = res; lg.src = '/img/logo25-a5bb62b7bc.webp'; });
    }).then(function () {
      g.fillStyle = '#cdeff0'; g.font = '600 28px Manrope, system-ui, sans-serif'; g.fillText('dipmapper.com/trips', W0 - 340, H0 - 70);
      return new Promise(function (res) { try { c.toBlob(function (b) { res(b); }, 'image/jpeg', 0.86); } catch (e) { res(null); } });
    });
  }
  function page() {
    var root = D.getElementById('dmTrips'); if (!root) return;
    var shared = null, m = /#s=([A-Za-z0-9_-]+)/.exec(location.hash);
    if (m) { var o = b64d(m[1]); if (o && Array.isArray(o.i)) shared = {name: String(o.n || 'Shared trip').slice(0, 60), id: String(o.id || '').slice(0, 20), from: /^\d{4}-\d\d-\d\d$/.test(o.f || '') ? o.f : '', days: Math.max(0, Math.min(30, +o.k || 0)), month: Math.max(0, Math.min(12, +o.m || 0)), items: o.i.map(function (a) { return clean({n: a[0], u: a[1], la: a[2], lo: a[3], a: a[4], d: a[5], note: a[6]}); }).filter(Boolean).slice(0, MAX)}; }
    function render() {
      var s = load(), t = shared || cur(s);
      index().then(function (ix) {
        var its = t.items.map(function (x) { return enrich(x, ix); }), o = order(its), mo = months(its), saved = [];
        try { saved = JSON.parse(localStorage.getItem('dm_saved') || '[]'); } catch (e) {}
        var h = '';
        var mine = shared && shared.id ? s.t.filter(function (x) { return x.id === shared.id; })[0] : null, fresh = mine ? shared.items.filter(function (y) { return !mine.items.some(function (z) { return same(z, y); }); }) : [];
        if (shared) h += '<div class="tpShared">' + ic('share') + (mine ? '<p><b>This is your trip “' + esc(mine.name) + '”, sent back by a friend.</b> ' + (fresh.length ? fresh.length + ' new ' + (fresh.length === 1 ? 'place was' : 'places were') + ' added: ' + esc(fresh.slice(0, 4).map(function (y) { return y.n; }).join(', ')) + (fresh.length > 4 ? ' …' : '') + '.' : 'Nothing new was added.') + '</p>' + (fresh.length ? '<button type="button" class="tpMerge">' + ic('plus') + ' Add their places to my trip</button>' : '') : '<p><b>Someone shared a trip with you.</b> Save it, add your own places, then send it back – the person who planned it can add your ideas to their trip with one tap.</p><button type="button" class="tpKeep">' + ic('plus') + ' Save this trip</button>') + '</div>';
        else h += '<div class="tpTabs" role="tablist">' + s.t.map(function (x) { return '<button type="button" role="tab" class="tpTab" aria-selected="' + (x.id === s.cur) + '" data-id="' + esc(x.id) + '"><b>' + esc(x.name) + '</b><small>' + x.items.length + (x.items.length === 1 ? ' place' : ' places') + '</small></button>'; }).join('') + '<button type="button" class="tpTab tpNew">' + ic('plus') + '<b>New trip</b><small>for another holiday</small></button></div>';
        h += '<section class="tpHead"><div><h2>' + (shared ? esc(t.name) : '<input class="tpName" value="' + esc(t.name) + '" aria-label="Name of this trip" maxlength="60">') + '</h2>';
        if (its.length) {
          var ccs = {}; its.forEach(function (x) { if (x.cc) ccs[x.cc] = 1; });
          h += '<p class="tpK"><span><b>' + its.length + '</b> ' + (its.length === 1 ? 'place' : 'places') + '</span>' + (Object.keys(ccs).length ? '<span><b>' + Object.keys(ccs).length + '</b> ' + (Object.keys(ccs).length === 1 ? 'country' : 'countries') + ' ' + Object.keys(ccs).slice(0, 8).map(function (c) { return '<img class="fl" src="/flags/' + esc(c.toLowerCase()) + '.png" width="20" height="15" alt="' + esc(c) + '" loading="lazy">'; }).join('') + '</span>' : '') + (o.km ? '<span><b>' + fk(o.km) + '</b> route, nearest-first</span>' : '') + '</p>';
          var tm = +(t.month || 0);
          h += '<label class="tpPick">' + ic('calendar') + '<span>Travel month</span><select class="tpMonth"><option value="0">Not decided</option>' + MN.map(function (m, i) { return '<option value="' + (i + 1) + '"' + (tm === i + 1 ? ' selected' : '') + '>' + ['January','February','March','April','May','June','July','August','September','October','November','December'][i] + '</option>'; }).join('') + '</select></label>';
          if (!shared) h += '<label class="tpPick">' + ic('calendar') + '<span>First day</span><input type="date" class="tpFrom" value="' + esc(t.from || '') + '"></label><label class="tpPick">' + ic('clock') + '<span>Days</span><select class="tpDays"><option value="0">–</option>' + Array.apply(null, Array(21)).map(function (_, k) { return '<option value="' + (k + 1) + '"' + (+t.days === k + 1 ? ' selected' : '') + '>' + (k + 1) + '</option>'; }).join('') + '</select></label>';
          else if (t.from || t.days) h += '<p class="tpFit">' + ic('calendar') + ' ' + (t.from ? 'Starts ' + dayLabel(t, 1).replace('Day 1 · ', '') : '') + (t.days ? ' · ' + t.days + ' days' : '') + '</p>';
          if (tm && mo) { var inS = its.filter(function (x) { return x.m && (x.m >> (tm - 1) & 1); }).length; h += '<p class="tpFit"><b>' + inS + ' of ' + mo.n + '</b> places with a season are in season in ' + ['January','February','March','April','May','June','July','August','September','October','November','December'][tm - 1] + (inS < mo.n ? ' – the cards say which are not, and when they are best.' : ' – a good month for all of it.') + '</p>'; }
          if (mo) h += '<div class="tpMo"><p>' + (mo.all.length ? 'All ' + mo.n + ' with a season are in season in <b>' + mo.all.map(function (i) { return MN[i]; }).join(', ') + '</b>.' : 'No single month suits all of them; <b>' + mo.best.map(function (i) { return MN[i]; }).join(', ') + '</b> ' + (mo.best.length === 1 ? 'fits' : 'fit') + ' the most (' + Math.max.apply(null, mo.cnt) + ' of ' + mo.n + ').') + '</p><span class="tpBars" aria-hidden="true">' + mo.cnt.map(function (c, i) { return '<i style="--h:' + Math.round(100 * c / mo.n) + '%" class="' + (mo.best.indexOf(i) >= 0 ? 'b' : '') + '"><em>' + MN[i][0] + '</em></i>'; }).join('') + '</span></div>';
          h += '<p class="tpShare"><button type="button" class="tpWa">' + ic('whatsapp') + ' Send via WhatsApp</button><button type="button" class="tpMail">' + ic('mail') + ' Email</button><button type="button" class="tpPic">' + ic('camera') + ' Share with photos</button><button type="button" class="tpCopy">' + ic('link') + ' Copy link</button>' + (shared ? '' : '<button type="button" class="tpDel">' + ic('trash') + ' Delete trip</button>') + '</p>';
        }
        h += '</div></section>';
        if (!shared) h += '<section class="dzBox" aria-label="Design my holiday"><h2>' + ic('sparkle') + ' Design my holiday from the wish list</h2><p>Everything you have saved or added to any trip is your wish list. Say how long and how much – DipMapper picks the region where most of your wishes fit, plans the days and estimates the cost from where you live.</p><div class="dzF"><label>Days<input type="number" class="dzDays" min="2" max="30" value="' + (+t.days || 7) + '"></label><label>Budget per person (€)<input type="number" class="dzBud" min="200" step="50" value="1500"></label><label>People<input type="number" class="dzPpl" min="1" max="12" value="2"></label><button type="button" class="dzGo">' + ic('sparkle') + ' Design it</button></div><div class="dzOut"></div></section>';
        if (!its.length) h += '<div class="tpEmpty">' + ic('suitcase') + '<h3>This trip is still empty</h3><p>Tap <b>Add to trip</b> on any place, beach, dive site, restaurant, event or highlight. Combine a whale trip with a thermal bath and a harbour dinner – the trip shows them on one map, in a sensible order, with the months that suit all of them.</p><p class="tpGo"><a href="/highlights">' + ic('star') + ' Highlights of the world</a><a href="/top-water-experiences">' + ic('sparkle') + ' Top 200 experiences</a><a href="/events">' + ic('calendar') + ' Water events</a><a href="/night-sky">' + ic('moon') + ' Night sky</a></p></div>';
        if (!shared && saved.length) h += '<p class="tpSaved">' + ic('heart') + ' You also have ' + saved.length + ' saved ' + (saved.length === 1 ? 'place' : 'places') + '. <button type="button" class="tpImp">Add them to this trip</button> <a href="/saved">See saved places</a></p>';
        if (its.length) {
          h += '<section class="dmTabMap tpMap" aria-label="Map of this trip"><div class="tmHd"><h2>' + ic('map') + ' The trip on the map</h2><p>Numbered in route order.</p></div><div class="tmMap" role="region" aria-label="Map of this trip"><p class="tmLoad">Loading the map …</p></div><div class="tmBar"></div></section>';
          h += '<div class="tpG">' + o.items.map(function (x, i) {
            var nx = o.items[i + 1], leg = nx && x.la != null && nx.la != null ? km(x.la, x.lo, nx.la, nx.lo) : null, col = (W.dmKindCol && W.dmKindCol(x.a)) || '#0891b2';
            var ms = x.m ? '<span class="hlM" aria-label="Good months">' + MN.map(function (mm, k) { return '<i class="' + (x.m >> k & 1 ? 'on' : '') + '">' + mm[0] + '</i>'; }).join('') + '</span>' : '';
            var tm2 = +(t.month || 0), st = '';
            if (tm2 && x.m) { var on = x.m >> (tm2 - 1) & 1, edge = (x.m >> (tm2 % 12) & 1) || (x.m >> ((tm2 + 10) % 12) & 1); st = '<p class="tpSt tpSt-' + (on ? 'on' : edge ? 'near' : 'off') + '">' + (on ? 'In season in your month' : edge ? 'Edge of the season in your month' : 'Out of season in your month') + '</p>'; }
            return '<article class="tpC" style="--c:' + col + '" data-i="' + i + '"><div class="dmRot" hidden data-name="' + esc(x.n) + '"' + (x.la != null ? ' data-la="' + x.la + '" data-lo="' + x.lo + '"' : '') + '></div><div class="tpB"><span class="tpN">' + (i + 1) + '</span><div><h3>' + (x.u ? '<a href="' + esc(x.u) + '">' + esc(x.n) + '</a>' : esc(x.n)) + '</h3><small>' + esc([x.a, x.sub || x.w].filter(Boolean).join(' · ')) + '</small></div></div>' + ms + st + (x.desc ? '<p>' + esc(x.desc) + '</p>' : '') +
              (shared ? (x.d ? '<p class="tpDay">' + ic('calendar') + ' ' + esc(dayLabel(t, x.d)) + '</p>' : '') + (x.note ? '<p class="tpNoteR">“' + esc(x.note) + '”</p>' : '') : (+t.days ? '<label class="tpDayS">' + ic('calendar') + '<select aria-label="Day of the trip"><option value="0">Any day</option>' + Array.apply(null, Array(+t.days)).map(function (_, k) { return '<option value="' + (k + 1) + '"' + (x.d === k + 1 ? ' selected' : '') + '>' + esc(dayLabel(t, k + 1)) + '</option>'; }).join('') + '</select></label>' : '') + '<label class="tpNote"><span>Your note</span><textarea maxlength="400" rows="2" placeholder="Dates, who comes, what to book …">' + esc(x.note || '') + '</textarea></label><p class="tpAct"><button type="button" class="tpUp" aria-label="Move up">↑</button><button type="button" class="tpDn" aria-label="Move down">↓</button><button type="button" class="tpRm">' + ic('x') + ' Remove</button>' + (x.la != null ? '<a href="https://www.google.com/maps/dir/?api=1&amp;destination=' + x.la + ',' + x.lo + '" target="_blank" rel="noopener">' + ic('compass') + ' Route</a>' : '') + '</p>') +
              (leg != null ? '<p class="tpLeg">' + ic('route') + ' ' + fk(leg) + ' to the next stop</p>' : '') + '</article>';
          }).join('') + '</div>';
        }
        root.innerHTML = h;
        var dz = root.querySelector('.dzGo'); if (dz) dz.onclick = function () {
          var s3 = load(), wish = [], seen = {};
          s3.t.forEach(function (tr) { tr.items.forEach(function (x) { var k = x.n.toLowerCase(); if (!seen[k]) { seen[k] = 1; wish.push(x); } }); });
          saved.forEach(function (x) { var k = String(x.t || '').toLowerCase(); if (k && !seen[k]) { seen[k] = 1; wish.push({n: x.t, u: x.u}); } });
          var days = Math.max(2, Math.min(30, +root.querySelector('.dzDays').value || 7)), bud = +root.querySelector('.dzBud').value || 0, ppl = Math.max(1, +root.querySelector('.dzPpl').value || 1);
          var out = root.querySelector('.dzOut'); out.innerHTML = '<p class="dzMsg">Designing …</p>';
          index().then(function (ix2) {
            var W2 = wish.map(function (x) { return enrich(x, ix2); }), res = design(W2, days, bud, +t.month || 0);
            out.innerHTML = designerHTML(res, days, bud, ppl);
            var sv = out.querySelector('.dzSave'); if (sv) sv.onclick = function () { var s4 = load(), id = 't' + Date.now().toString(36); var items = []; res.plan.forEach(function (p) { (p.its || []).forEach(function (x) { var c = clean(x); if (c) { c.d = p.d; items.push(c); } }); }); s4.t.push({id: id, name: 'Holiday: ' + (res.b.R[0].sub || res.b.R[0].n).slice(0, 40), items: items, days: days, month: +t.month || 0, from: ''}); s4.cur = id; save(s4); sync(); toast(ic('check') + ' Saved as a trip – set the first day and share it'); };
            var wa2 = out.querySelector('.dzWa'); if (wa2) wa2.onclick = function () { var L = ['🌊 Holiday idea – ' + days + ' days', '']; res.plan.forEach(function (p) { L.push('Day ' + p.d + ': ' + ((p.its && p.its.length) ? p.its.map(function (x) { return x.n; }).join(', ') : p.t)); }); L.push('', 'About €' + res.b.cost.toLocaleString('en') + ' per person (estimate)', 'Planned with https://dipmapper.com/trips'); W.open('https://wa.me/?text=' + encodeURIComponent(L.join('\n')), '_blank', 'noopener'); };
          });
        };
        var mapBox = root.querySelector('.tpMap');
        if (mapBox) { mapBox._j = {cats: [['t', 'Trip stop', '#0b6e7f', 'suitcase']], ic: 'suitcase', col: '#0b6e7f', pts: o.items.filter(function (x) { return x.la != null; }).map(function (x, i) { return [(i + 1) + '. ' + x.n, x.la, x.lo, x.u || '#', 't', 'Trip stop', []]; })}; if (W.dmTabMapNow) W.dmTabMapNow(mapBox); }
        if (W.dmPhotosInit) W.dmPhotosInit();
        function upd(f) { var s2 = load(), t2 = cur(s2); f(t2, s2); save(s2); sync(); }
        root.querySelectorAll('.tpTab[data-id]').forEach(function (b) { b.onclick = function () { var s2 = load(); s2.cur = b.getAttribute('data-id'); save(s2); sync(); }; });
        var nb = root.querySelector('.tpNew'); if (nb) nb.onclick = function () { var s2 = load(); if (s2.t.length >= 20) return; var id = 't' + Date.now().toString(36); s2.t.push({id: id, name: 'Trip ' + (s2.t.length + 1), items: []}); s2.cur = id; save(s2); sync(); setTimeout(function () { var i = root.querySelector('.tpName'); if (i) { i.focus(); i.select(); } }, 50); };
        var mp = root.querySelector('.tpMonth'); if (mp) mp.onchange = function () { var v = +mp.value; upd(function (t2) { t2.month = v; }); };
        var nm = root.querySelector('.tpName'); if (nm) nm.onchange = function () { var v = nm.value.trim().slice(0, 60) || 'My trip'; upd(function (t2) { t2.name = v; }); };
        var dl = root.querySelector('.tpDel'); if (dl) dl.onclick = function () { if (dl.dataset.sure !== '1') { dl.dataset.sure = '1'; dl.innerHTML = ic('trash') + ' Tap again to delete'; return; } var s2 = load(); s2.t = s2.t.filter(function (x) { return x.id !== s2.cur; }); if (!s2.t.length) s2.t = [{id: 't1', name: 'My next trip', items: []}]; s2.cur = s2.t[0].id; save(s2); sync(); };
        var imp = root.querySelector('.tpImp'); if (imp) imp.onclick = function () { add(saved.map(function (x) { return {n: x.t, u: x.u}; })); };
        var fr = root.querySelector('.tpFrom'); if (fr) fr.onchange = function () { var v = /^\d{4}-\d\d-\d\d$/.test(fr.value) ? fr.value : ''; upd(function (t2) { t2.from = v; if (v && !t2.month) t2.month = +v.slice(5, 7); if (v && !t2.days) t2.days = 7; }); };
        var dy = root.querySelector('.tpDays'); if (dy) dy.onchange = function () { var v = +dy.value; upd(function (t2) { t2.days = v; t2.items.forEach(function (y) { if (y.d > v) y.d = 0; }); }); };
        var mg = root.querySelector('.tpMerge'); if (mg) mg.onclick = function () { var s2 = load(), t2 = s2.t.filter(function (x) { return x.id === shared.id; })[0]; if (!t2) return; shared.items.forEach(function (y) { var k = -1; t2.items.forEach(function (z, j) { if (same(z, y)) k = j; }); if (k < 0) { if (t2.items.length < MAX) t2.items.push(y); } else if (y.note && t2.items[k].note.indexOf(y.note) < 0) t2.items[k].note = (t2.items[k].note ? t2.items[k].note + ' / ' : '') + y.note; }); s2.cur = t2.id; save(s2); shared = null; history.replaceState(null, '', '/trips'); sync(); toast(ic('check') + ' Their places are in your trip'); };
        var kp = root.querySelector('.tpKeep'); if (kp) kp.onclick = function () { var s2 = load(), id = shared.id && !s2.t.some(function (x) { return x.id === shared.id; }) ? shared.id : 't' + Date.now().toString(36); s2.t.push({id: id, name: shared.name, items: shared.items, from: shared.from, days: shared.days, month: shared.month}); s2.cur = id; save(s2); shared = null; history.replaceState(null, '', '/trips'); sync(); toast(ic('check') + ' Saved as one of your trips'); };
        root.querySelectorAll('.tpC').forEach(function (c) {
          var x = o.items[+c.getAttribute('data-i')];
          function idx(t2) { for (var k = 0; k < t2.items.length; k++) if (same(t2.items[k], x)) return k; return -1; }
          var rm = c.querySelector('.tpRm'); if (rm) rm.onclick = function () { remove(x); };
          var up = c.querySelector('.tpUp'), dn = c.querySelector('.tpDn');
          if (up) up.onclick = function () { upd(function (t2) { var k = idx(t2); if (k > 0) { var y = t2.items.splice(k, 1)[0]; t2.items.splice(k - 1, 0, y); } }); };
          if (dn) dn.onclick = function () { upd(function (t2) { var k = idx(t2); if (k >= 0 && k < t2.items.length - 1) { var y = t2.items.splice(k, 1)[0]; t2.items.splice(k + 1, 0, y); } }); };
          var ds = c.querySelector('.tpDayS select'); if (ds) ds.onchange = function () { var v = +ds.value; upd(function (t2) { var k = idx(t2); if (k >= 0) t2.items[k].d = v; }); };
          var ta = c.querySelector('textarea'); if (ta) ta.onchange = function () { var v = ta.value.slice(0, 400); var s2 = load(), t2 = cur(s2), k = idx(t2); if (k >= 0) { t2.items[k].note = v; save(s2); } };
        });
        var tt = shared || t;
        function imgs() { return o.items.map(function (x, i) { var im = root.querySelector('.tpC[data-i="' + i + '"] .dmRot img'); var y = {}; for (var k in x) y[k] = x[k]; y.img = im && /^https:\/\/upload\.wikimedia\.org\//.test(im.src) ? im.src : null; return y; }); }
        var wa = root.querySelector('.tpWa'); if (wa) wa.onclick = function () { W.open('https://wa.me/?text=' + encodeURIComponent(waText(tt, o.items, mo, o.km)), '_blank', 'noopener'); };
        var ml = root.querySelector('.tpMail'); if (ml) ml.onclick = function () { location.href = 'mailto:?subject=' + encodeURIComponent(tt.name + ' – holiday ideas from DipMapper') + '&body=' + encodeURIComponent(waText(tt, o.items, mo, o.km).replace(/^🌊 /, '').replace(/📅 |🧭 /g, '')); };
        var cp = root.querySelector('.tpCopy'); if (cp) cp.onclick = function () { var l = shareLink(tt); (navigator.clipboard ? navigator.clipboard.writeText(l) : Promise.reject()).then(function () { cp.innerHTML = ic('check') + ' Link copied'; }).catch(function () { prompt('Copy this link', l); }); };
        var pc = root.querySelector('.tpPic'); if (pc) pc.onclick = function () {
          pc.disabled = true; pc.innerHTML = ic('camera') + ' Making the photo card …';
          collage(tt, imgs(), mo).then(function (blob) {
            pc.disabled = false; pc.innerHTML = ic('camera') + ' Share with photos';
            var text = waText(tt, o.items, mo, o.km), f = blob ? new File([blob], 'dipmapper-trip.jpg', {type: 'image/jpeg'}) : null;
            if (f && navigator.canShare && navigator.canShare({files: [f]})) return navigator.share({files: [f], text: text, title: tt.name}).catch(function () {});
            if (blob) { var a = D.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'dipmapper-trip.jpg'; D.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1500); toast('Photo card saved – attach it in WhatsApp. The text is ready too.'); }
            W.open('https://wa.me/?text=' + encodeURIComponent(text), '_blank', 'noopener');
          });
        };
      });
    }
    W.__dmTripsRender = render; render();
    W.addEventListener('hashchange', function () { var m2 = /#s=([A-Za-z0-9_-]+)/.exec(location.hash); if (m2) location.reload(); });
  }
  function migrate() {
    try {
      if (localStorage.getItem('dm_trips_mig')) return;
      var old = JSON.parse(localStorage.getItem('dm_saved') || '[]'); localStorage.setItem('dm_trips_mig', '1');
      if (!Array.isArray(old) || !old.length) return;
      var s = load(); if (s.t.some(function (t) { return t.name === 'Saved places'; })) return;
      s.t.push({id: 'saved', name: 'Saved places', items: old.map(function (x) { return clean({n: x.t, u: x.u}); }).filter(Boolean)}); save(s);
    } catch (e) {}
  }
  function go() { D.documentElement.classList.add('dmTripsOn'); migrate(); inject(); dock(); page(); }
  W.dmTrips = {add: add, load: load};
  W.addEventListener('storage', function (e) { if (e.key === KEY) sync(); });
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', go); else go();
  if (W.MutationObserver) { var mt; new MutationObserver(function () { clearTimeout(mt); mt = setTimeout(inject, 400); }).observe(D.documentElement, {childList: true, subtree: true}); }
})(window, document);
