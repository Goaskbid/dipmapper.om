/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. dipmapper.com/terms */
/*! DipMapper 24.9.1 – first-time guide that helps without nagging: a small card in the page (never over anything),
   three steps that tick themselves off as the visitor does them, a Skip link in its corner, closed for good on the first
   search or when every step is done, first visits only. Plus the "Try" examples under the search box. */
(function (W, D) {
  'use strict';
  var KEY = 'dm_guide_2', LS; try { LS = W.localStorage; } catch (e) {}
  function seen() { try { return LS && LS.getItem(KEY); } catch (e) { return false; } }
  function done() { try { LS && LS.setItem(KEY, '1'); } catch (e) {} var g = D.getElementById('dmGuide'); if (g) { g.classList.add('bye'); setTimeout(function () { g.remove(); }, 260); } }
  function tries() {
    [].forEach.call(D.querySelectorAll('.hTry button'), function (b) {
      b.onclick = function () {
        var q = b.getAttribute('data-q'), f = D.getElementById('hForm'), i = D.getElementById('hQ');
        b.classList.add('on'); done();
        if (q === '__me__') { try { sessionStorage.setItem('dm_want_loc', '1'); } catch (e) {} location.href = '/spots'; return; }
        if (i) i.value = q;
        if (f) { if (f.requestSubmit) f.requestSubmit(); else f.submit(); }
      };
    });
  }
  var I = function (n) { return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + n + '"/></svg>'; };
  var STEPS = [['type', 'Type a place or an idea', 'Lake Garda, snorkelling, whale watching …'],
               ['loc', 'Share your location', 'and the map jumps to what is near you'],
               ['pin', 'Tap a pin on the map', 'for photos, today’s water and the way there']];
  function tick(k) {
    var g = D.getElementById('dmGuide'); if (!g) return;
    var li = g.querySelector('[data-k="' + k + '"]'); if (!li || li.classList.contains('ok')) return;
    li.classList.add('ok'); li.setAttribute('aria-checked', 'true');
    if (g.querySelectorAll('li.ok').length === STEPS.length) setTimeout(done, 1200);
  }
  function build() {
    var host = D.querySelector('.hFind'); if (!host) return;
    var g = D.createElement('aside'); g.id = 'dmGuide'; g.className = 'dmGuideC'; g.setAttribute('aria-label', 'Getting started');
    g.innerHTML = '<p class="gH">' + I('sparkle') + '<b>New here? Three taps, that’s it.</b></p><button type="button" class="gSkip">Skip</button><ol>' +
      STEPS.map(function (s, i) { return '<li data-k="' + s[0] + '" role="checkbox" aria-checked="false" tabindex="0"><span class="gN"><i>' + (i + 1) + '</i>' + I('check') + '</span><span class="gT"><b>' + s[1] + '</b><small>' + s[2] + '</small></span></li>'; }).join('') + '</ol>';
    host.appendChild(g);
    g.querySelector('.gSkip').onclick = done;
    g.querySelector('[data-k="type"]').onclick = function () { var i = D.getElementById('hQ'); if (i) i.focus(); };
    g.querySelector('[data-k="loc"]').onclick = function () { var b = D.getElementById('hLocB') || D.getElementById('hMapLoc'); if (b) b.click(); };
    g.querySelector('[data-k="pin"]').onclick = function () { var m = D.getElementById('hLive'); if (m) m.scrollIntoView({ behavior: 'smooth', block: 'start' }); };
  }
  function watch() {
    var q = D.getElementById('hQ'), f = D.getElementById('hForm');
    if (q) q.addEventListener('input', function () { if (q.value.trim().length >= 2) tick('type'); });
    if (f) f.addEventListener('submit', done, true);                 /* the first search closes it for good */
    var sug = D.getElementById('hSug'); if (sug) sug.addEventListener('click', done, true);
    [].forEach.call(D.querySelectorAll('#hLocB,#hMapLoc'), function (b) { b.addEventListener('click', function () { var n = 0, t = setInterval(function () { var c = null; try { c = JSON.parse(LS.getItem('dm_loc') || 'null'); } catch (e) {} if ((c && Date.now() - (c.t || 0) < 6e4) || ++n > 40) { clearInterval(t); if (c) tick('loc'); } }, 500); }); });
    var map = D.getElementById('hMapC'); if (map) map.addEventListener('click', function (e) { if (e.target.closest('.maplibregl-marker, button, a, canvas')) tick('pin'); }, true);
    try { var c = JSON.parse(LS.getItem('dm_loc') || 'null'); if (c && typeof c.la === 'number') tick('loc'); } catch (e) {}
  }
  function start() {
    tries();
    var h = D.getElementById('hHelp'); if (h) h.onclick = function () { if (W.dmTour) W.dmTour(); else { var a = D.querySelector('[data-tour]'); if (a) a.click(); } };
    if (seen()) return;
    build(); watch();
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start); else start();
})(window, document);
