/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/* DipMapper fishing rules (23.83: no closure listed is never shown as permission; destination date; invalid dates are unknown) (23.81): which closed seasons run today on each water, a "today at the water" panel for
   every country page, the country switcher on the fishing page and the today line in the closed-season charts.
   Dates come from the official rules printed on the page; nothing is fetched. */
(function (W, D) {
  'use strict';
  var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function ic(n) { return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + n + '"/></svg>'; }
  function dim(y, m) { return new Date(y, m, 0).getDate(); }
  // endpoint → Date in year y: [m,d] · ['ls',m] last Saturday · ['nth',m,wd,n,offset]
  function validDate(x) { return x instanceof Date && Number.isFinite(x.getTime()); }
  function int(x) { return Number.isInteger(x); }
  function ep(e, y) {
    if (!Array.isArray(e) || !int(y) || y < 100 || y > 9998) return null;
    if (typeof e[0] === 'number') {
      return e.length === 2 && int(e[0]) && int(e[1]) && e[0] >= 1 && e[0] <= 12 && e[1] >= 1 && e[1] <= dim(y,e[0]) ? new Date(y,e[0]-1,e[1]) : null;
    }
    if (e[0] === 'ls' && e.length === 2 && int(e[1]) && e[1] >= 1 && e[1] <= 12) {
      var last = new Date(y,e[1],0); last.setDate(last.getDate()-((last.getDay()+1)%7)); return last;
    }
    if (e[0] === 'nth' && (e.length === 4 || e.length === 5) && int(e[1]) && e[1]>=1 && e[1]<=12 && int(e[2]) && e[2]>=0 && e[2]<=6 && int(e[3]) && e[3]>=1 && e[3]<=5 && (e[4]===undefined || int(e[4]) && Math.abs(e[4])<=31)) {
      var first=new Date(y,e[1]-1,1), day=1+((e[2]-first.getDay()+7)%7)+7*(e[3]-1);
      if(day>dim(y,e[1])) return null;
      return new Date(y,e[1]-1,day+(e[4]||0));
    }
    return null;
  }
  // A missing destination timezone is missing context, never the visitor's timezone.
  function today(tz, at) {
    at=at===undefined?new Date():at;
    if(typeof tz!=='string' || !tz || !validDate(at)) return new Date(NaN);
    try {
      var out={}; new Intl.DateTimeFormat('en-GB',{timeZone:tz,year:'numeric',month:'numeric',day:'numeric'}).formatToParts(at).forEach(function(p){out[p.type]=Number(p.value);});
      return new Date(out.year,out.month-1,out.day);
    } catch(e) {return new Date(NaN);}
  }
  // This answers only whether a listed annual calendar contains a civil date.
  // It does not establish permission, jurisdiction, taxon identity or current legal validity.
  function inside(per, at) {
    if(!validDate(at)) return null;
    if(per==='all') return true;
    if(!Array.isArray(per) || !per.length) return null;
    var t=new Date(at.getFullYear(),at.getMonth(),at.getDate()), hit=false, bad=false;
    per.forEach(function(pair){
      if(!Array.isArray(pair)||pair.length!==2){bad=true;return;}
      for(var year=t.getFullYear()-1;year<=t.getFullYear();year++) {
        var from=ep(pair[0],year),to=ep(pair[1],year);
        if(!from||!to){bad=true;continue;}
        if(to<from) to=ep(pair[1],year+1);
        if(!to){bad=true;continue;}
        if(t>=from&&t<=to)hit=true;
      }
    });
    return hit?true:bad?null:false;
  }
  function rowState(per, at, wording) {
    // Day-only calendars cannot interpret time-of-day or conditional-area rules.
    if(/(?:noon|\b\d{1,2}:\d{2}\b|in \d+ areas|some areas|depending on)/i.test(String(wording||''))) return null;
    return inside(per,at);
  }
  function tzOf(el) { var c = el && el.closest && el.closest('[data-tz]'); return c ? c.getAttribute('data-tz') : ''; }
  function km(a, b, c, d) { var r = Math.PI / 180, x = Math.sin((c - a) * r / 2), y = Math.sin((d - b) * r / 2); return 12742 * Math.asin(Math.sqrt(x * x + Math.cos(a * r) * Math.cos(c * r) * y * y)); }
  var now = new Date();
  function sizeTxt(m) { return !m || m === '–' ? 'no minimum listed' : /^\d/.test(m) ? 'min. ' + esc(m) : esc(m.charAt(0).toUpperCase() + m.slice(1)); }
  function bagTxt(b) { if (!b || b === '–') return ''; var q = b.match(/^(\d+)( \(.*\))?$/); return ' · ' + (q ? esc(q[1]) + ' a day' + esc(q[2] || '') : esc(b)); }
  W.DMRules = { closed: inside, endpoint: ep, size: sizeTxt, bag: bagTxt, today: today, rowState: rowState };

  // 1. tables: mark the rows whose closed season runs today
  [].forEach.call(D.querySelectorAll('tr[data-p]'), function (tr) {
    var p; try { p = JSON.parse(tr.getAttribute('data-p')); } catch (e) { return; }
    var c = rowState(p, today(tzOf(tr)), tr.children[1] && tr.children[1].textContent); tr.classList.toggle('fRc', c === true);
    var td = tr.children[1]; if (!td || td.querySelector('.fRb')) return;
    var listed = /^\s*[–-]?\s*$/.test(td.textContent), b = D.createElement('span');
    b.className = 'fRb ' + (c === true ? 'fRbC' : c === false ? 'fRbO' : 'fRbU');
    b.textContent = c === true ? (p === 'all' ? 'protected all year' : 'closed today') : c === false ? 'not in closed season today' : listed ? 'no closed season listed' : 'check the source';
    td.appendChild(b);
  });
  // 2. today line in the charts (same rule as the Swiss charts)
  [].forEach.call(D.querySelectorAll('line.fTodayR'), function (l) { var td0 = today(tzOf(l)); if(!validDate(td0)){l.style.display='none';return;} var doy = Math.floor((Date.UTC(td0.getFullYear(),td0.getMonth(),td0.getDate())-Date.UTC(td0.getFullYear(),0,1))/864e5), x = +l.getAttribute('data-l') + Math.min(364, doy) * +l.getAttribute('data-w'); l.setAttribute('x1', x); l.setAttribute('x2', x); });

  // 3. "today at the water" panel on country pages
  var J = D.getElementById('dmRulesJ'), AR = [];
  try { AR = J ? JSON.parse(J.textContent) : []; if (!Array.isArray(AR)) AR=[]; } catch (e) { AR = []; }
  [].forEach.call(D.querySelectorAll('.fRNow'), function (box) {
    var sel = box.querySelector('select'), out = box.querySelector('.fRNowO'), btn = box.querySelector('.fRNowL');
    var list = AR.filter(function (a) { return a && Array.isArray(a.rows) && (!box.dataset.cc || a.cc === box.dataset.cc || (Array.isArray(a.also) ? a.also : []).indexOf(box.dataset.cc) >= 0); });
    if (!sel || !out || !list.length) return;
    sel.innerHTML = list.map(function (a, i) { return '<option value="' + i + '">' + esc(a.name) + '</option>'; }).join('');
    function draw() {
      var a = list[+sel.value] || list[0], cl = [], op = [], un = [], td0 = today(a.tz);
      (Array.isArray(a.rows) ? a.rows : []).forEach(function (r) {
        var c = rowState(r.p, td0, r.c), none = /^\s*[–-]?\s*$/.test(r.c || '');
        if (c === true) cl.push('<li><b>' + esc(r.f) + '</b><small>' + esc(r.c) + '</small></li>');
        else if (c === false) op.push('<li><b>' + esc(r.f) + '</b><small>' + (none ? 'no closed season listed · ' : '') + sizeTxt(r.m) + bagTxt(r.b) + '</small></li>');
        else un.push('<li><b>' + esc(r.f) + '</b><small>' + esc(r.c) + '</small></li>');
      });
      out.innerHTML = '<div class="fRNowG"><div class="fBox"><h3>' + ic('check') + ' Not in a listed closed season today</h3><ul class="fGood">' + (op.join('') || '<li>None of the listed fish.</li>') + '</ul></div>'
        + '<div class="fBox"><h3>' + ic('alert') + ' Closed or protected today</h3><ul class="fGood fRcl">' + (cl.join('') || '<li>No listed closed season runs today.</li>') + '</ul></div></div>'
        + (un.length ? '<div class="fBox fRun"><h3>' + ic('search') + ' Not known from the listed dates – check the source</h3><ul class="fGood">' + un.join('') + '</ul></div>' : '')
        + '<p class="note"><b>This is not a permission to fish.</b> You still need the licence and the permit of whoever owns the fishing rights, and local rules can be stricter. Date at the water: ' + (validDate(td0) ? td0.toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' }) : 'not known for this water') + ' · <a href="#water-' + esc(a.id) + '">full rules and the official source for ' + esc(a.name) + '</a>.</p>';
    }
    sel.addEventListener('change', draw);
    function nearest(c) { if(!c || typeof c.la!=='number'||typeof c.lo!=='number'||!Number.isFinite(c.la)||!Number.isFinite(c.lo)||Math.abs(c.la)>90||Math.abs(c.lo)>180){draw();return;} var bd=Infinity, candidate=null;list.forEach(function(a){if(typeof a.la==='number'&&typeof a.lo==='number'){var distance=km(c.la,c.lo,a.la,a.lo);if(distance<bd){bd=distance;candidate=a;}}});draw();if(candidate&&bd<50){var note=D.createElement('p');note.className='note';note.textContent='Closest listed reference: '+candidate.name+' (about '+Math.round(bd)+' km). Select the exact water and shore above. Distance does not establish jurisdiction.';out.prepend(note);} }
    var c = null; try { c = JSON.parse(localStorage.getItem('dm_loc') || 'null'); } catch (e) {}
    if (c && typeof c.t==='number' && c.t<=Date.now() && Date.now()-c.t<=600000) nearest(c); else draw();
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
