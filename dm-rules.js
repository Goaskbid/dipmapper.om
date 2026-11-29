/* DipMapper fishing rules (23.81): which closed seasons run today on each water, a "today at the water" panel for
   every country page, the country switcher on the fishing page and the today line in the closed-season charts.
   Dates come from the official rules printed on the page; nothing is fetched. */
(function (W, D) {
  'use strict';
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function ic(n) { return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + n + '"/></svg>'; }
  function dim(y, m) { return new Date(y, m, 0).getDate(); }
  // endpoint → Date in year y: [m,d] · ['ls',m] last Saturday · ['nth',m,wd,n,offset]
  function ep(e, y) {
    if (typeof e[0] === 'number') return new Date(y, e[0] - 1, Math.min(e[1], dim(y, e[0])));
    if (e[0] === 'ls') { var l = new Date(y, e[1], 0); l.setDate(l.getDate() - ((l.getDay() + 1) % 7)); return l; }
    if (e[0] === 'nth') { var f = new Date(y, e[1] - 1, 1); f.setDate(1 + ((e[2] - f.getDay() + 7) % 7) + 7 * (e[3] - 1) + (e[4] || 0)); return f; }
    return null;
  }
  function inside(per, now) {
    if (per === 'all') return true;
    if (!per || !per.length) return false;
    var t = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    return per.some(function (p) {
      for (var k = -1; k <= 0; k++) {
        var y = t.getFullYear() + k, a = ep(p[0], y), b = ep(p[1], y);
        if (!a || !b) continue;
        if (b < a) b = ep(p[1], y + 1);
        if (t >= a && t <= b) return true;
      }
      return false;
    });
  }
  function km(a, b, c, d) { var r = Math.PI / 180, x = Math.sin((c - a) * r / 2), y = Math.sin((d - b) * r / 2); return 12742 * Math.asin(Math.sqrt(x * x + Math.cos(a * r) * Math.cos(c * r) * y * y)); }
  var now = new Date();
  function sizeTxt(m) { return !m || m === '–' ? 'no minimum listed' : /^\d/.test(m) ? 'min. ' + esc(m) : esc(m.charAt(0).toUpperCase() + m.slice(1)); }
  function bagTxt(b) { if (!b || b === '–') return ''; var q = b.match(/^(\d+)( \(.*\))?$/); return ' · ' + (q ? esc(q[1]) + ' a day' + esc(q[2] || '') : esc(b)); }
  W.DMRules = { closed: inside, endpoint: ep, size: sizeTxt, bag: bagTxt };

  // 1. tables: mark the rows whose closed season runs today
  [].forEach.call(D.querySelectorAll('tr[data-p]'), function (tr) {
    var p; try { p = JSON.parse(tr.getAttribute('data-p')); } catch (e) { return; }
    var c = inside(p, now); tr.classList.toggle('fRc', c);
    var td = tr.children[1]; if (!td || td.querySelector('.fRb')) return;
    var b = D.createElement('span'); b.className = 'fRb ' + (c ? 'fRbC' : 'fRbO'); b.textContent = c ? (p === 'all' ? 'protected' : 'closed today') : 'open today';
    if (p && (p === 'all' || p.length || c)) td.appendChild(b); else if (!p) { b.textContent = 'no closed season'; td.appendChild(b); }
  });
  // 2. today line in the charts (same rule as the Swiss charts)
  var doy = Math.floor((new Date(now.getFullYear(), now.getMonth(), now.getDate()) - new Date(now.getFullYear(), 0, 1)) / 864e5);
  [].forEach.call(D.querySelectorAll('line.fTodayR'), function (l) { var x = +l.getAttribute('data-l') + Math.min(364, doy) * +l.getAttribute('data-w'); l.setAttribute('x1', x); l.setAttribute('x2', x); });

  // 3. "today at the water" panel on country pages
  var J = D.getElementById('dmRulesJ'), AR = [];
  try { AR = J ? JSON.parse(J.textContent) : []; } catch (e) { AR = []; }
  [].forEach.call(D.querySelectorAll('.fRNow'), function (box) {
    var sel = box.querySelector('select'), out = box.querySelector('.fRNowO'), btn = box.querySelector('.fRNowL');
    var list = AR.filter(function (a) { return !box.dataset.cc || a.cc === box.dataset.cc || (a.also || []).indexOf(box.dataset.cc) >= 0; });
    if (!sel || !out || !list.length) return;
    sel.innerHTML = list.map(function (a, i) { return '<option value="' + i + '">' + esc(a.name) + '</option>'; }).join('');
    function draw() {
      var a = list[+sel.value] || list[0], cl = [], op = [];
      a.rows.forEach(function (r) {
        var c = inside(r.p, now), line = '<li><b>' + esc(r.f) + '</b><small>' + (c ? esc(r.c) : sizeTxt(r.m) + bagTxt(r.b)) + '</small></li>';
        (c ? cl : op).push(line);
      });
      out.innerHTML = '<div class="fRNowG"><div class="fBox"><h3>' + ic('check') + ' Open today</h3><ul class="fGood">' + (op.join('') || '<li>Nothing in the list is open today.</li>') + '</ul></div>'
        + '<div class="fBox"><h3>' + ic('alert') + ' Closed or protected today</h3><ul class="fGood fRcl">' + (cl.join('') || '<li>No closed season runs today for the listed fish.</li>') + '</ul></div></div>'
        + '<p class="note">' + now.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }) + ' · <a href="#water-' + esc(a.id) + '">full rules and the official source for ' + esc(a.name) + '</a>. Local rules and the permit for your water can be stricter.</p>';
    }
    sel.addEventListener('change', draw);
    function nearest(c) { var b = 0, bd = 1e9; list.forEach(function (a, i) { var d = km(c.la, c.lo, a.la, a.lo); if (d < bd) { bd = d; b = i; } }); if (bd < 1500) sel.value = b; draw(); }
    var c = null; try { c = JSON.parse(localStorage.getItem('dm_loc') || 'null'); } catch (e) {}
    if (c && isFinite(c.la) && isFinite(c.lo)) nearest(c); else draw();
    if (btn) btn.addEventListener('click', function () {
      if (!navigator.geolocation) return; btn.disabled = true;
      navigator.geolocation.getCurrentPosition(function (g) { var v = { la: g.coords.latitude, lo: g.coords.longitude, t: g.timestamp || Date.now(), acc: Math.round(g.coords.accuracy || 0) }; try { localStorage.setItem('dm_loc', JSON.stringify(v)); } catch (e) {} btn.disabled = false; nearest(v); },
        function () { btn.disabled = false; btn.lastChild.textContent = ' Location not shared'; }, { timeout: 10000, maximumAge: 600000 });
    });
  });

  // 4. fishing page: country switcher for "Waters and their rules"
  var chips = D.querySelector('.fwChips');
  if (chips) {
    var groups = [].slice.call(D.querySelectorAll('.fwGroup')), bs = [].slice.call(chips.querySelectorAll('button'));
    function show(cc, scroll) {
      if (!groups.some(function (g) { return g.dataset.cc === cc; })) cc = 'switzerland';
      groups.forEach(function (g) { g.hidden = g.dataset.cc !== cc; });
      bs.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.cc === cc ? 'true' : 'false'); });
      [].forEach.call(D.querySelectorAll('.fBarsC'), function (g) { g.hidden = g.dataset.cc !== cc && g.dataset.cc !== 'all'; });
      if (scroll) { var t = D.getElementById('waters'); if (t) t.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
    }
    bs.forEach(function (b) { b.addEventListener('click', function () { show(b.dataset.cc, false); }); });
    var start = 'switzerland', CCN = W.DM_RULES_CC || {};
    try { var k = JSON.parse(localStorage.getItem('dm_cc') || 'null'); if (k && CCN[k.cc]) start = CCN[k.cc]; } catch (e) {} if (start === 'switzerland') { try { var z = (W.DM_TZ_CC || {})[Intl.DateTimeFormat().resolvedOptions().timeZone]; if (z && CCN[z] && !localStorage.getItem('dm_cc')) start = CCN[z]; } catch (e) {} }
    var hm = location.hash.match(/^#water-(.+)$/);
    if (hm) { var card = D.getElementById('water-' + hm[1]), g0 = card && card.closest('.fwGroup'); if (g0) start = g0.dataset.cc; }
    show(start, false);
    D.addEventListener('dm:water', function (e) { var card = D.getElementById('water-' + e.detail), g = card && card.closest('.fwGroup'); if (g) show(g.dataset.cc, false); });
    // the "near you" box: point to the rules for the visitor's country
    var here = D.getElementById('here');
    if (here && W.MutationObserver) new MutationObserver(function () {
      if (here.hidden || here.querySelector('.fhR')) return;
      var cc = ''; try { cc = (JSON.parse(localStorage.getItem('dm_cc') || 'null') || {}).cc || ''; } catch (e) {}
      var slug = CCN[cc]; if (!slug || slug === 'switzerland') return;
      var g = D.querySelector('.fwGroup[data-cc="' + slug + '"]'); if (!g) return;
      var n = g.querySelectorAll('.fWater').length, nm = (g.querySelector('h3.fwH') || {}).textContent || '';
      var p = D.createElement('p'); p.className = 'fhR';
      p.innerHTML = ic('ruler') + ' <a href="#waters">Closed seasons, minimum sizes and daily limits for ' + n + ' ' + (n === 1 ? 'water' : 'waters') + ' in ' + esc(nm) + '</a> – and <a href="/fishing-' + slug + '">the full ' + esc(nm) + ' guide</a>.';
      here.querySelector('.fhL').after(p); show(slug, false);
      var T = here.querySelector('.fhT'); if (T && /Fishing near you/.test(T.textContent)) T.textContent = 'Fishing in ' + nm + ' – near you';
    }).observe(here, { attributes: true, attributeFilter: ['hidden'] });
  }
})(window, document);
