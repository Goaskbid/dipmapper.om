/*! © 2026 DipMapper.com. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/* 25.2.1 – crowded pins: a tap where several pins sit on top of each other opens a short list of all of them to choose from,
   instead of opening whichever pin happens to be on top. One tap on a lone pin works exactly as before. */
(function (W, D) {
  'use strict';
  var SEL = 'button.marker, button.eaPin, button.dmStar, button.dmWQd', R = 22, box = null, pass = false;
  function label(b) {
    var t = b.getAttribute('aria-label') || b.getAttribute('title') || b.textContent || '';
    return t.replace(/^Open /, '').replace(/^DipMapper pick: /, '★ ').trim();
  }
  var K = {fish: 'Fish restaurant', restaurant: 'Restaurant', boathire: 'Boat hire', paddleclub: 'Paddle club', surfschool: 'Surf school', divecentre: 'Dive centre', ferry: 'Ferry', marina: 'Marina', slipway: 'Slipway', sailing: 'Sailing', pool: 'Pool', beach: 'Beach', bath: 'Bathing place', thermal: 'Thermal bath', wild: 'Open water'};
  function kind(b) {
    if (b.classList.contains('dmStar')) return 'DipMapper pick'; if (b.classList.contains('dmWQd')) return 'Official bathing water';
    if (b.classList.contains('dmActPin')) return 'Special';
    var m = /\bk-([a-z]+)/.exec(b.className) || /\bmarker ([a-z]+)/.exec(b.className); return (m && K[m[1]]) || 'Place';
  }
  function vis(b) { var r = b.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(b).display !== 'none' && getComputedStyle(b).visibility !== 'hidden'; }
  function close() { if (box) { box.remove(); box = null; } }
  function open(x, y, list, host) {
    close();
    box = D.createElement('div'); box.className = 'dmPickL'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', list.length + ' places here');
    box.innerHTML = '<p class="dmPickH"><b>' + list.length + ' places here</b><button type="button" class="dmPickX" aria-label="Close">×</button></p><ul></ul>';
    var ul = box.querySelector('ul');
    list.forEach(function (b, i) {
      var li = D.createElement('li'), a = D.createElement('button'); a.type = 'button';
      var c = b.style.background || getComputedStyle(b).backgroundColor || '#087a74';
      a.innerHTML = '<i style="background:' + c + '"></i><span><b></b><small></small></span>';
      a.querySelector('b').textContent = label(b) || 'Place ' + (i + 1); a.querySelector('small').textContent = kind(b);
      a.onclick = function (ev) { ev.stopPropagation(); close(); pass = true; try { b.click(); } finally { pass = false; } };
      li.appendChild(a); ul.appendChild(li);
    });
    box.querySelector('.dmPickX').onclick = function (ev) { ev.stopPropagation(); close(); };
    var hr = host.getBoundingClientRect(); host.appendChild(box);
    var w = box.offsetWidth, h = box.offsetHeight, lx = Math.min(Math.max(8, x - hr.left + 12), hr.width - w - 8), ly = Math.min(Math.max(8, y - hr.top - 20), hr.height - h - 8);
    box.style.left = Math.max(8, lx) + 'px'; box.style.top = Math.max(8, ly) + 'px';
    var f = box.querySelector('ul button'); if (f) f.focus({ preventScroll: true });
  }
  D.addEventListener('click', function (ev) {
    if (pass) return;
    if (box && !box.contains(ev.target)) close();
    var b = ev.target.closest && ev.target.closest(SEL); if (!b || !vis(b)) return;
    var r = b.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2, host = b.offsetParent || b.parentNode;
    var near = [].filter.call(D.querySelectorAll(SEL), function (o) {
      if (!vis(o)) return false; var q = o.getBoundingClientRect(); return Math.hypot(q.left + q.width / 2 - cx, q.top + q.height / 2 - cy) <= R;
    });
    var seen = {}; near = near.filter(function (o) { var k = label(o); if (seen[k]) return false; seen[k] = 1; return true; });
    if (near.length < 2) return;
    ev.preventDefault(); ev.stopPropagation(); ev.stopImmediatePropagation();
    var mapHost = b.closest('#map, .map, .dmOverlay, .eaMap') || host; while (mapHost && getComputedStyle(mapHost).position === 'static') mapHost = mapHost.parentNode;
    open(ev.clientX || cx, ev.clientY || cy, near.slice(0, 12), mapHost || D.body);
  }, true);
  D.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
  D.addEventListener('wheel', close, { passive: true });
  var css = D.createElement('style');
  css.textContent = '.dmPickL{position:absolute;z-index:60;min-width:220px;max-width:min(320px,80vw);max-height:60vh;overflow:auto;background:#fff;border:1px solid #d8e7e4;border-radius:14px;box-shadow:0 12px 32px rgba(6,52,60,.22);padding:6px;animation:dmPickIn .16s ease-out}'
    + '@keyframes dmPickIn{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}'
    + '.dmPickH{display:flex;align-items:center;justify-content:space-between;margin:2px 6px 4px;font:700 13px/1.3 Manrope,system-ui,sans-serif;color:#06343c}'
    + '.dmPickX{width:32px;height:32px;border:0;border-radius:50%;background:#f1f5f4;font-size:20px;line-height:1;cursor:pointer;color:#06343c}'
    + '.dmPickL ul{list-style:none;margin:0;padding:0}.dmPickL li button{display:flex;align-items:center;gap:10px;width:100%;min-height:44px;padding:6px 8px;border:0;border-radius:10px;background:none;text-align:left;cursor:pointer;font:500 14px/1.3 Manrope,system-ui,sans-serif;color:#0b2a33}'
    + '.dmPickL li button:hover,.dmPickL li button:focus{background:#eef7f5;outline:none}.dmPickL li i{flex:0 0 14px;height:14px;border-radius:50%;border:2px solid #fff;box-shadow:0 0 0 1px #c9dcd8}'
    + '.dmPickL li span{display:flex;flex-direction:column}.dmPickL li small{font-size:12px;color:#4a575b}';
  D.head.appendChild(css);
})(window, document);
