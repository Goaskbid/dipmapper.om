/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. dipmapper.com/terms */
/*! DipMapper 24.9 – first-time guide on the home page: three short steps (search, tiles, map), shown once after the film,
   any time again from "How it works". Plus the "Try" examples under the search box. */
(function (W, D) {
  'use strict';
  var KEY = 'dm_guide_1', LS; try { LS = W.localStorage; } catch (e) {}
  var STEPS = [
    { t: '.hFind form', k: 'Step 1 of 3', h: 'Just type', p: 'A place (Lake Garda, Koh Tao) or an idea (snorkelling, whale watching, pike) – or tap “Swim spots near me”. That’s all you need.' },
    { t: '.hGl', k: 'Step 2 of 3', h: 'Or pick what you love', p: 'Swim, things to do, beach towns, sea life, diving or fishing – each opens its own guide with maps, seasons and the best places.' },
    { t: '#hLive', k: 'Step 3 of 3', h: 'The map shows what is close', p: 'Every pin is a place worth the trip. Tap one for photos, today’s water and weather, and the way there. A green ring means in season now.' }
  ];
  function tries() {
    [].forEach.call(D.querySelectorAll('.hTry button'), function (b) {
      b.onclick = function () {
        var q = b.getAttribute('data-q'), f = D.getElementById('hForm'), i = D.getElementById('hQ');
        b.classList.add('on');
        if (q === '__me__') { try { sessionStorage.setItem('dm_want_loc', '1'); } catch (e) {} location.href = '/spots'; return; }
        if (i) i.value = q;
        if (f) { if (f.requestSubmit) f.requestSubmit(); else f.submit(); }
      };
    });
  }
  var box, ring, n = 0;
  function close() { if (box) box.remove(); if (ring) ring.remove(); box = ring = null; D.removeEventListener('keydown', key); W.removeEventListener('resize', place); try { LS && LS.setItem(KEY, '1'); } catch (e) {} }
  function key(e) { if (e.key === 'Escape') close(); else if (e.key === 'ArrowRight' || e.key === 'Enter') step(n + 1); else if (e.key === 'ArrowLeft') step(n - 1); }
  function place() {
    var s = STEPS[n], el = D.querySelector(s.t); if (!el || !box) return;
    var r = el.getBoundingClientRect(), y = W.scrollY || 0, pad = 8;
    ring.style.cssText = 'top:' + (r.top + y - pad) + 'px;left:' + Math.max(4, r.left - pad) + 'px;width:' + Math.min(D.documentElement.clientWidth - 8, r.width + 2 * pad) + 'px;height:' + (r.height + 2 * pad) + 'px';
    var bw = Math.min(360, D.documentElement.clientWidth - 24), below = r.bottom + 16 + 190 < W.innerHeight || r.top < 220;
    box.style.width = bw + 'px';
    box.style.left = Math.max(12, Math.min(r.left, D.documentElement.clientWidth - bw - 12)) + 'px';
    var tall = r.height > W.innerHeight * 0.45;   /* a big map: the note sits on top of it, near its upper edge */
    box.style.top = (tall ? r.top + y + 24 : below ? r.bottom + y + 14 : r.top + y - box.offsetHeight - 14) + 'px';
    if (tall) box.style.left = Math.max(12, Math.min(r.left + 16, D.documentElement.clientWidth - bw - 12)) + 'px';
    box.classList.toggle('up', !below && !tall); box.classList.toggle('in', tall);
  }
  function step(i) {
    if (i < 0) i = 0; if (i >= STEPS.length) return close(); n = i;
    var s = STEPS[n], el = D.querySelector(s.t); if (!el) return step(n + 1);
    box.innerHTML = '<p class="gK">' + s.k + '</p><h3>' + s.h + '</h3><p>' + s.p + '</p><div class="gA"><button type="button" class="gSkip">Skip</button><span class="gDots">' + STEPS.map(function (_, k) { return '<i' + (k === n ? ' class="on"' : '') + '></i>'; }).join('') + '</span><button type="button" class="gNext">' + (n === STEPS.length - 1 ? 'Start exploring' : 'Next') + '</button></div>';
    box.querySelector('.gSkip').onclick = close; box.querySelector('.gNext').onclick = function () { step(n + 1); };
    var r = el.getBoundingClientRect();
    if (r.top < 70 || (r.bottom > W.innerHeight - 40 && r.height < W.innerHeight * 0.45) || r.top > W.innerHeight * 0.5) W.scrollTo({ top: Math.max(0, r.top + (W.scrollY || 0) - 90), behavior: 'auto' });
    place(); box.querySelector('.gNext').focus({ preventScroll: true });
  }
  function open() {
    if (box) return;
    ring = D.createElement('div'); ring.className = 'dmGuideRing'; ring.setAttribute('aria-hidden', 'true');
    box = D.createElement('div'); box.className = 'dmGuide'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', 'How DipMapper works');
    D.body.appendChild(ring); D.body.appendChild(box); D.addEventListener('keydown', key); W.addEventListener('resize', place);
    step(0);
  }
  W.dmGuide = open;
  function start() {
    tries();
    var h = D.getElementById('hHelp'); if (h) h.onclick = open;
    if (LS && LS.getItem(KEY)) return;
    var waited = 0, t = setInterval(function () {      /* after the film, never on top of it */
      waited += 500; if (D.getElementById('dmTour') || D.documentElement.classList.contains('dmIntroOn')) return;
      if (waited < 1500) return; clearInterval(t); open();
    }, 500);
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', start); else start();
})(window, document);
