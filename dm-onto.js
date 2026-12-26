/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/* DipMapper ontology panel (24.9.51): the "How it connects" graph becomes an explorer instead of a list.
   Tap a node or a class in the legend: the node lights up, its relation is told in a detail card with a photo, and
   the classes can be switched on and off. The full relation list stays in the page (crawlable) behind "All connections". */
(function (W, D) {
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function photo(el, q, la, lo) {
    var go = function () { if (!W.dmTourPhoto) return; W.dmTourPhoto(q, 600, (+la).toFixed(4) + '|' + (+lo).toFixed(4)).then(function (v) { if (v && v.src && el.dataset.q === q) { el.style.backgroundImage = 'url("' + v.src.replace(/"/g, '') + '")'; el.classList.add('ph'); el.querySelector('.onCr').textContent = (v.by ? 'Photo: ' + v.by : '') + (v.lic ? ' · ' + v.lic : ''); } }).catch(function () {}); };
    if (W.dmTourPhoto) return go();
    var s = D.getElementById('dmTourJs'); if (!s) { s = D.createElement('script'); s.id = 'dmTourJs'; s.src = '/dm-tour.js?v=' + (W.DM_TOUR_V || '0'); D.head.appendChild(s); }
    s.addEventListener('load', go);
  }
  /* 24.9.66: every connection tells what the place is – the first real paragraph of its own entry (or its page description) */
  var DC = {};
  function desc(u) {
    if (!u || u.charAt(0) !== '/') return Promise.resolve('');
    var base = u.split('#')[0], h = u.split('#')[1];
    if (!DC[base]) DC[base] = fetch(base).then(function (r) { return r.ok ? r.text() : ''; }).then(function (t) { return new DOMParser().parseFromString(t, 'text/html'); }).catch(function () { return null; });
    return DC[base].then(function (doc) {
      if (!doc) return '';
      var el = h && doc.getElementById(h), ps = [].slice.call((el || doc.querySelector('main') || doc).querySelectorAll('p'));
      var p = ps.filter(function (x) { var t = x.textContent.trim(); return t.length > 70 && !/cookie|©|licen[cs]e|ODbL|Photo:/i.test(t); })[0];
      var t = p ? p.textContent.trim() : ((doc.querySelector('meta[name="description"]') || {}).content || '');
      return t.length > 320 ? t.slice(0, 317).replace(/\s+\S*$/, '') + ' …' : t;
    });
  }
  function init(box) {
    if (box.__on) return; box.__on = 1;
    var rs = box.querySelector('.onRs'), svg = box.querySelector('.onG'); if (!rs || !svg) return;
    var cards = [].slice.call(rs.querySelectorAll('.onR')); if (!cards.length) return;
    box.classList.add('onX');
    var pane = D.createElement('div'); pane.className = 'onD'; pane.setAttribute('aria-live', 'polite');
    pane.innerHTML = '<div class="onPh"><span class="onCr"></span></div><div class="onTx"><span class="onCl"></span><h3></h3><p></p><div class="onNv"><button type="button" class="onPv" aria-label="Previous connection">‹</button><span class="onNo"></span><button type="button" class="onNx" aria-label="Next connection">›</button><a class="onGo" href="#">Open <svg class="ic" aria-hidden="true"><use href="/icons.svg#i-arrow"/></svg></a></div></div>';
    rs.parentNode.insertBefore(pane, rs);
    var det = D.createElement('details'); det.className = 'onAll'; det.innerHTML = '<summary>All ' + cards.length + ' connections</summary>';
    rs.parentNode.insertBefore(det, rs); det.appendChild(rs);
    var cur = 0, off = {};
    function vis() { return cards.filter(function (c) { return !off[c.dataset.t]; }); }
    function pick(i) {
      var c = cards[i]; if (!c) return; cur = i;
      [].forEach.call(svg.querySelectorAll('a[data-i]'), function (a) { a.classList.toggle('on', a.dataset.i === c.dataset.i); });
      pane.style.setProperty('--c', c.style.getPropertyValue('--c'));
      pane.querySelector('.onCl').innerHTML = '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + esc(c.dataset.ic) + '"/></svg>' + esc(c.dataset.k);
      pane.querySelector('h3').textContent = c.querySelector('b').textContent;
      pane.querySelector('p').textContent = c.querySelector('small').textContent;
      var dp = pane.querySelector('.onDs'); if (!dp) { dp = D.createElement('p'); dp.className = 'onDs'; pane.querySelector('p').after(dp); }
      dp.textContent = ''; var u = c.getAttribute('href'); dp.dataset.u = u;
      desc(u).then(function (t) { if (dp.dataset.u === u) dp.textContent = t || ''; });
      pane.querySelector('.onGo').href = c.getAttribute('href');
      var v = vis(); pane.querySelector('.onNo').textContent = (v.indexOf(c) + 1) + ' of ' + v.length;
      var ph = pane.querySelector('.onPh'); ph.dataset.q = c.querySelector('b').textContent; ph.style.backgroundImage = ''; ph.classList.remove('ph'); ph.querySelector('.onCr').textContent = '';
      photo(ph, ph.dataset.q, c.dataset.la, c.dataset.lo);
    }
    function step(d) { var v = vis(); if (!v.length) return; var k = v.indexOf(cards[cur]); k = (k + d + v.length) % v.length; pick(cards.indexOf(v[k])); }
    svg.addEventListener('click', function (e) {
      var a = e.target.closest('a[data-i]'); if (!a) return;
      var c = cards.filter(function (x) { return x.dataset.i === a.dataset.i; })[0];
      if (!c) return;
      if (a.classList.contains('on')) return;   // second tap on the lit node opens it
      e.preventDefault(); pick(cards.indexOf(c));
    });
    pane.querySelector('.onPv').addEventListener('click', function () { step(-1); });
    pane.querySelector('.onNx').addEventListener('click', function () { step(1); });
    [].forEach.call(box.querySelectorAll('.onK[data-t]'), function (b) {
      b.setAttribute('aria-pressed', 'true');
      b.addEventListener('click', function () {
        var t = b.dataset.t; off[t] = !off[t]; b.setAttribute('aria-pressed', off[t] ? 'false' : 'true'); b.classList.toggle('off', !!off[t]);
        [].forEach.call(svg.querySelectorAll('a[data-t="' + t + '"]'), function (a) { a.classList.toggle('dim', !!off[t]); });
        [].forEach.call(svg.querySelectorAll('line[data-t="' + t + '"],path[data-t="' + t + '"]'), function (l) { l.classList.toggle('dim', !!off[t]); });
        if (off[cards[cur].dataset.t]) step(1);
      });
    });
    pick(0);
  }
  function run() { [].forEach.call(D.querySelectorAll('.dmOnto'), init); }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', run); else run();
})(window, document);
