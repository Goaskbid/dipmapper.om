/*! DipMapper (c) 2026 Torsten Sauter. All rights reserved. dipmapper.com/terms */
/* Rotating photos (3–5 per place or fish) from Wikimedia Commons – free licences, author and licence shown on each photo.
   Places: photos taken near the coordinates. Fish: photos found by the scientific name. Nothing shows if fewer than 2 good photos exist. */
(function (W, D) {
  'use strict';
  var API = 'https://commons.wikimedia.org/w/api.php?action=query&format=json&origin=*&prop=imageinfo&iiprop=url|extmetadata|mime|size&iiurlwidth=1280&iiextmetadatafilter=Artist|LicenseShortName';
  var BAD = /(map|karte|logo|flag|diagram|plan\b|stamp|coat of arms|chart|sign\b|schild|poster|svg|drawing|illustration|museum specimen|skeleton|scan|text|document|grave|tomb|panorama.*\d{4}x)/i;
  var RM = W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function txt(h) { var d = D.createElement('div'); d.innerHTML = h || ''; return (d.textContent || '').replace(/\s+/g, ' ').trim(); }
  function pick(pages, max) {
    var out = [];
    Object.keys(pages || {}).map(function (k) { return pages[k]; }).forEach(function (p) {
      var ii = p.imageinfo && p.imageinfo[0]; if (!ii || !ii.thumburl) return;
      if (ii.mime !== 'image/jpeg' || ii.width < 900 || ii.width < ii.height * 0.9) return;
      if (BAD.test(p.title || '')) return;
      var m = ii.extmetadata || {}, lic = txt(m.LicenseShortName && m.LicenseShortName.value);
      if (!lic) return;
      out.push({ src: ii.thumburl, page: ii.descriptionurl, by: txt(m.Artist && m.Artist.value).slice(0, 160) || 'Unknown author', lic: lic, w: ii.width });
    });
    out.sort(function (a, b) { return b.w - a.w; });
    return out.slice(0, max || 5);
  }
  function load(box) {
    var la = +box.dataset.la, lo = +box.dataset.lo, q = box.dataset.q, url;
    if (q) url = API + '&generator=search&gsrnamespace=6&gsrlimit=40&gsrsearch=' + encodeURIComponent('filetype:bitmap "' + q + '"');
    else if (isFinite(la) && isFinite(lo) && Math.abs(la) <= 90 && Math.abs(lo) <= 180) url = API + '&generator=geosearch&ggsnamespace=6&ggslimit=50&ggsradius=' + (box.dataset.r || 8000) + '&ggscoord=' + la + '|' + lo;
    else return;
    var key = 'dm_rot_' + (q || la.toFixed(3) + ',' + lo.toFixed(3)), cached = null;
    try { cached = JSON.parse(sessionStorage.getItem(key) || 'null'); } catch (e) {}
    if (cached) return show(box, cached);
    fetch(url).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) {
      var ph = pick(j.query && j.query.pages, 5);
      try { sessionStorage.setItem(key, JSON.stringify(ph)); } catch (e) {}
      show(box, ph);
    }).catch(function () { box.hidden = true; });
  }
  function show(box, ph) {
    if (!ph || ph.length < 2) { box.hidden = true; return; }
    box.hidden = false; box.classList.add('on');
    var name = box.dataset.name || '';
    box.innerHTML = '<div class="dmRotS">' + ph.map(function (p, i) {
      return '<figure class="dmRotF' + (i ? '' : ' cur') + '"><img src="' + esc(p.src) + '" alt="' + esc(name ? name + ' – photo ' + (i + 1) : 'Photo ' + (i + 1)) + '" loading="' + (i ? 'lazy' : 'eager') + '" decoding="async"><figcaption>' + esc(p.by) + ' · ' + esc(p.lic) + ' · <a href="' + esc(p.page) + '" target="_blank" rel="noopener">Wikimedia Commons</a></figcaption></figure>';
    }).join('') + '</div><div class="dmRotN" role="group" aria-label="Photos">' + ph.map(function (p, i) { return '<button type="button" aria-label="Photo ' + (i + 1) + ' of ' + ph.length + '"' + (i ? '' : ' aria-current="true"') + '></button>'; }).join('') + '</div><button type="button" class="dmRotP" aria-pressed="false">Pause</button>';
    var fs = box.querySelectorAll('.dmRotF'), bs = box.querySelectorAll('.dmRotN button'), n = 0, t = 0, hold = false;
    function go(k) { fs[n].classList.remove('cur'); bs[n].removeAttribute('aria-current'); n = (k + fs.length) % fs.length; fs[n].classList.add('cur'); bs[n].setAttribute('aria-current', 'true'); }
    [].forEach.call(bs, function (b, i) { b.addEventListener('click', function () { go(i); hold = true; }); });
    var x0 = null;
    box.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    box.addEventListener('touchend', function (e) { if (x0 == null) return; var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) { go(n + (dx < 0 ? 1 : -1)); hold = true; } x0 = null; }, { passive: true });
    var pz = false, pb = box.querySelector('.dmRotP');
    if (pb) { if (RM) pb.hidden = true; pb.addEventListener('click', function () { pz = !pz; pb.setAttribute('aria-pressed', pz ? 'true' : 'false'); pb.textContent = pz ? 'Play' : 'Pause'; }); }
    box.addEventListener('mouseenter', function () { hold = true; }); box.addEventListener('mouseleave', function () { hold = false; });
    box.addEventListener('focusin', function () { hold = true; }); box.addEventListener('focusout', function () { hold = false; });
    if (!RM) t = setInterval(function () { if (!hold && !pz && !D.hidden) go(n + 1); }, 5000);
    var hero = D.querySelector('.dmSpHero'); if (hero && box.dataset.hero) hero.style.display = 'none';
  }
  function init() {
    var bs = D.querySelectorAll('.dmRot:not(.done)'); if (!bs.length) return;
    [].forEach.call(bs, function (b) { b.classList.add('done'); load(b); });
  }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', init); else init();
})(window, document);
