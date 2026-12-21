/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/* DipMapper release layer – always fetched fresh */
/* Navigation is immediately usable; no forced launch interstitial. */

(function () {
  // seasons page: the current month and the next two stay open, later months fold away
  try {
    var g = document.querySelector('.monthgrid'); if (!g) return;
    var cards = [].slice.call(g.querySelectorAll('.mcard'));
    setTimeout(function () {
      cards = [].slice.call(g.querySelectorAll('.mcard'));
      cards.forEach(function (c, i) {
        if (i < 3 || c.querySelector('.dmFold')) return;
        var ol = c.querySelector('ol'); if (!ol) return;
        var n = ol.children.length; ol.hidden = true;
        var b = document.createElement('button'); b.type = 'button'; b.className = 'dmFold'; b.textContent = 'Show ' + n + ' picks';
        b.addEventListener('click', function () { ol.hidden = !ol.hidden; b.textContent = ol.hidden ? 'Show ' + n + ' picks' : 'Hide'; });
        c.appendChild(b);
      });
    }, 400);
  } catch (e) {}
})();

(function () {
  try {
    var m = new Date().getMonth();
    document.querySelectorAll('.mstrip,.dmMs,.fMs').forEach(function (s) { var i = s.children[m]; if (i) i.classList.add('now'); });
    document.querySelectorAll('.dBars rect[data-m="' + m + '"]').forEach(function (r) { r.classList.add('now'); });
    // app feel: remember scroll on back, mark standalone mode
    if (matchMedia('(display-mode: standalone)').matches || navigator.standalone) document.documentElement.classList.add('dmApp');
  } catch (e) {}
})();

(function () {
  var ICE = { operator: 'g', release: 'a', bulletin: 'a', order: 'a', trails: 'a', marked: 'a', contact: 'a', ownrisk: 'r' };
  function lamp(el, l) {
    if (el.querySelector(':scope > .tl')) return;
    var s = document.createElement('span'); s.className = 'tl tlA'; s.setAttribute('aria-hidden', 'true'); s.setAttribute('data-l', l);
    s.innerHTML = '<i class="r"></i><i class="a"></i><i class="g"></i>'; el.insertBefore(s, el.firstChild);
  }
  function scan(root) {
    (root.querySelectorAll ? root : document).querySelectorAll('.dmIceStat').forEach(function (e) {
      var c = e.className, l = '';
      if (/dmScGreat|dmScGood/.test(c)) l = 'g'; else if (/dmScOk/.test(c)) l = 'a'; else if (/dmScLow/.test(c)) l = 'r'; else if (/dmScOff/.test(c)) l = 'o';
      else if (/dmIceStat/.test(c)) { var m = /ice-([a-z]+)/.exec(c); l = m ? (ICE[m[1]] || 'a') : 'a'; }
      else if (/dmWQp/.test(c)) { var t = (e.textContent || '').trim(); l = /^(Great|Good)/.test(t) ? 'g' : /^Meh/.test(t) ? 'a' : /^Skip/.test(t) ? 'r' : ''; }
      else if (/dmPlanWarn/.test(c)) l = 'r';
      else if (/dmOpen|closed/.test(c)) l = /closed|off/.test(c) ? 'r' : /na/.test(c) ? 'o' : 'g';
      if (l) lamp(e, l);
    });
  }
  var q = 0;
  function later() { if (q) return; q = setTimeout(function () { q = 0; scan(document); }, 250); }
  try { scan(document); new MutationObserver(later).observe(document.body, { childList: true, subtree: true }); } catch (e) {}
})();

(function () {
  var D = document, M = new Date().getMonth(), path = location.pathname.replace(/\.html$/, '');
  var ML = ['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'];
  function stored() { try { var c = JSON.parse(localStorage.getItem('dm_loc') || 'null'); if (c && typeof c.la === 'number' && typeof c.lo === 'number' && isFinite(c.la) && isFinite(c.lo) && typeof c.t === 'number' && Math.abs(c.la) <= 90 && Math.abs(c.lo) <= 180 && c.t && c.t <= Date.now() + 6e4 && c.t > Date.now() - 432e5) return c; } catch (e) {} return null; }
  function withLoc(cb) {
    var c = stored(); if (c) return cb(c);
    try {
      if (!navigator.permissions || !navigator.geolocation) return;
      navigator.permissions.query({ name: 'geolocation' }).then(function (p) {
        if (p.state !== 'granted') return;
        navigator.geolocation.getCurrentPosition(function (g) {
          var v = { la: g.coords.latitude, lo: g.coords.longitude, acc: g.coords.accuracy, t: Date.now() };
          try { localStorage.setItem('dm_loc', JSON.stringify(v)); } catch (e) {}
          cb(v);
        }, function () {}, { timeout: 8000, maximumAge: 600000 });
      }).catch(function () {});
    } catch (e) {}
  }
  // answer location requests from the page's own buttons with the known position for a few seconds (no second prompt)
  function lend(c, ms) {
    var g = navigator.geolocation; if (!g) return;
    var orig = g.getCurrentPosition.bind(g);
    g.getCurrentPosition = function (ok, err, o) { if (o && o.maximumAge === 0) return orig(ok, err, o); setTimeout(function () { ok({ coords: { latitude: c.la, longitude: c.lo, accuracy: typeof c.acc === 'number' && isFinite(c.acc) ? c.acc : null }, timestamp: c.t }); }, 0); };
    setTimeout(function () { g.getCurrentPosition = orig; }, ms || 4000);
  }
  function fire(el, ev) { if (el) el.dispatchEvent(new Event(ev || 'change', { bubbles: true })); }
  function whenReady(test, cb, n) { n = n || 0; if (test()) return cb(); if (n < 40) setTimeout(function () { whenReady(test, cb, n + 1); }, 150); }
  if (path === '/wildlife-calendar') {
    // this month first
    whenReady(function () { return D.querySelector('#dmGalM button[data-m="' + (M + 1) + '"]'); }, function () { D.querySelector('#dmGalM button[data-m="' + (M + 1) + '"]').click(); });
    whenReady(function () { var s = D.getElementById('month'); return s && s.options.length > 2; }, function () {
      var s = D.getElementById('month');
      for (var i = 0; i < s.options.length; i++) { var o = s.options[i]; if (o.value == M + 1 || String(o.textContent).toLowerCase().indexOf(ML[M]) === 0) { s.value = o.value; fire(s); break; } }
    });
    // and near you
    withLoc(function (c) {
      lend(c, 5000);
      whenReady(function () { return D.querySelector('.dmLocBtn[data-dm-locate]'); }, function () {
        D.querySelectorAll('.dmLocBtn[data-dm-locate]').forEach(function (b) { b.click(); });
        var s = D.getElementById('sort'); if (s) { var n = s.querySelector('option[value="near"]'); if (n) { n.disabled = false; s.value = 'near'; fire(s); } }
      });
    });
  }
  if (path === '/fishing') withLoc(function (c) { lend(c, 4000); whenReady(function () { return D.getElementById('fHere'); }, function () { D.getElementById('fHere').click(); }); });
  if (path === '/shipwrecks') withLoc(function () { whenReady(function () { var l = D.getElementById('wList'); return l && l.children.length; }, function () { var b = D.getElementById('wNear'); if (b) b.click(); }); });
})();



/* 23.66 focus trap for open modals */
document.addEventListener('keydown', function (e) {
  if (e.key !== 'Tab') return;
  var m = [].slice.call(document.querySelectorAll('[aria-modal="true"]')).filter(function (x) { return x.offsetParent !== null || getComputedStyle(x).position === 'fixed' && getComputedStyle(x).display !== 'none' && getComputedStyle(x).visibility !== 'hidden' && x.getClientRects().length; })[0];
  if (!m) return;
  var f = [].slice.call(m.querySelectorAll('a[href],button:not([disabled]),input,select,textarea,[tabindex]:not([tabindex="-1"])')).filter(function (x) { return x.getClientRects().length; });
  if (!f.length) return;
  var a = f[0], z = f[f.length - 1];
  if (!m.contains(document.activeElement)) { e.preventDefault(); a.focus(); return; }
  if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
});

/* 23.70 credits in a smaller font */
(function () {
  var RX = /^(nearby photo|photo|photos|image|picture)\s*[:©]|^©|wikimedia commons|\bCC BY(-SA)?\b|\bCC0\b|public domain/i;
  function mark(root) {
    [].forEach.call((root || document).querySelectorAll('figcaption,.hCr,.dmCr,.dmReviewedCredit,.dmGalNote'), function (e) {
      if (e.dataset.crs) return; var t = (e.textContent || '').trim();
      if (t && t.length < 220 && RX.test(t) && !e.querySelector('h1,h2,h3,img,svg,ul,table')) { e.dataset.crs = 1; e.classList.add('dmCrTxt'); }
    });
  }
  function go() { mark(); try { new MutationObserver(function (ms) { ms.forEach(function (m) { [].forEach.call(m.addedNodes, function (n) { if (n.nodeType === 1) mark(n.parentNode || n); }); }); }).observe(document.body, { childList: true, subtree: true }); } catch (e) {} }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();
/* 24.6 instant tap feedback and intent prefetch */
(function(){if(window.__dmNav)return;window.__dmNav=1;var D=document,bar=null,pf={},n=0;
function mk(){if(bar)return bar;bar=D.createElement('div');bar.className='dmNavBar';bar.setAttribute('aria-hidden','true');(D.body||D.documentElement).appendChild(bar);return bar}
function ok(a,e){if(!a||a.target&&a.target!=='_self'||a.hasAttribute('download'))return false;var h=a.getAttribute('href')||'';if(!h||h.charAt(0)==='#'||/^(mailto|tel|javascript):/i.test(h))return false;try{var u=new URL(a.href,location.href);if(u.origin!==location.origin)return false;if(u.pathname===location.pathname&&u.search===location.search&&u.hash)return false}catch(x){return false}if(e&&(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.button>0))return false;return true}
D.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!ok(a,e))return;setTimeout(function(){if(e.defaultPrevented)return;var b=mk();b.classList.remove('go');void b.offsetWidth;b.classList.add('go');a.classList.add('dmGoing')},0)},true);
function pre(a){if(!ok(a)||n>8)return;var h=a.href.split('#')[0];if(pf[h])return;pf[h]=1;n++;var c=navigator.connection;if(c&&(c.saveData||/2g/.test(c.effectiveType||'')))return;var l=D.createElement('link');l.rel='prefetch';l.href=h;D.head.appendChild(l);
 if(/\/spots(\?|$)/.test(h)&&!pf.map){pf.map=1;var k=D.createElement('link');k.rel='prefetch';k.href='/vendor/maplibre-gl@4.7.1/maplibre-gl.js';D.head.appendChild(k)}}
['pointerenter','touchstart','focusin'].forEach(function(t){D.addEventListener(t,function(e){var a=e.target.closest&&e.target.closest('a[href]');if(a)pre(a)},{passive:true,capture:true})});
addEventListener('pageshow',function(){if(bar)bar.classList.remove('go');[].forEach.call(D.querySelectorAll('.dmGoing'),function(a){a.classList.remove('dmGoing')})});
})();

/* 24.9.13 map contrast: darker labels with white halos on the base map, white outlines on our pins – applied to every map on the site */
(function(W){var done=false,t0=Date.now();
function boost(map){if(map.__dmC)return;map.__dmC=1;try{(map.getStyle().layers||[]).forEach(function(l){if(/^dm/i.test(l.id))return;
 if(l.type==='symbol'&&l.layout&&l.layout['text-field']){try{map.setPaintProperty(l.id,'text-halo-color','#ffffff');map.setPaintProperty(l.id,'text-halo-width',1.6);var c=l.paint&&l.paint['text-color'];if(typeof c!=='string'||!/#(1|2|3)|rgb\(\s*[0-6]?\d,/.test(c))map.setPaintProperty(l.id,'text-color',/water|ocean|sea|lake|river|marine/i.test(l.id)?'#1d4f91':'#2b3437')}catch(e){}}
 if(l.type==='fill'&&/^water$|water$/i.test(l.id)){try{map.setPaintProperty(l.id,'fill-color','#8fbfe6')}catch(e){}}
});}catch(e){}}
function patch(){var M=W.maplibregl&&W.maplibregl.Map;if(!M||M.prototype.__dmP)return!!M;M.prototype.__dmP=1;var add=M.prototype.addLayer;
 M.prototype.addLayer=function(l,b){try{if(l&&l.paint){if(l.type==='circle'){var w=l.paint['circle-stroke-width'];if(w==null||(typeof w==='number'&&w<1.6))l.paint['circle-stroke-width']=1.8;if(!l.paint['circle-stroke-color'])l.paint['circle-stroke-color']='#ffffff'}}
 if(l&&l.type==='symbol'&&l.layout&&l.layout['text-field']){l.paint=l.paint||{};if(!l.paint['text-halo-width']||l.paint['text-halo-width']<1.6){l.paint['text-halo-width']=1.8;l.paint['text-halo-color']=l.paint['text-halo-color']||'#ffffff'}}}catch(e){}
 var r=add.apply(this,arguments);var self=this;if(!self.__dmC){if(self.isStyleLoaded&&self.isStyleLoaded())boost(self);else self.once('load',function(){boost(self)})}return r};return true}
var iv=setInterval(function(){if(patch()||Date.now()-t0>600000)clearInterval(iv)},250);patch();
})(window);
/* 24.9.39 – one colour per kind of place, the same on every map of the site (home map, To do, guides) */
(function(W){var C={swim:'#0891b2',warm:'#a35a14',dive:'#4338ca',sea:'#db2777',nature:'#15803d',boat:'#ea580c',other:'#475569'},
K={warm:['Thermal bath','Hot spring','Sauna & swim'],nature:['Waterfall','Lagoon','Fjord','Cave swimming','Glow-worm boat','Mountain lake','Geysers'],boat:['Kayaking','Rafting','Scenic cruise','Ferry','Boat trip','Island boat trip','Boat rental','Kayak rental','Jet ski','Wind sports','Culinary cruise'],swim:['Beach','Drive-on beach','Swimming','Pool','Water park','Surf park','River tubing','Surfing'],dive:['Diving','Snorkelling','Snorkelling trip','Wreck dive','Snorkel trail','Underwater art','Glass-bottom boat'],sea:['Whale watching','Seal watching','Dolphin watching','Seabirds','Marine wildlife','Wildlife boat trip','Turtle watching','Shore wildlife','Shark watch','Seal centre','Bioluminescence','Salmon leap','Aquarium']};
W.DM_KIND_COL=C;W.dmKind=function(a){for(var k in K)if(K[k].indexOf(a)>=0)return k;return'other'};W.dmKindCol=function(a){return C[W.dmKind(a)]};})(window);
/* 24.9.39 – tidy page heroes: the business widget offer moves out of the hero into a small card at the end of the page, with our logo */
(function(D){function go(){var b=D.querySelector('.thero .fbBand');if(!b||b.dataset.moved)return;var m=D.querySelector('main');if(!m)return;b.dataset.moved='1';
var c=D.createElement('aside');c.className='dmWidg';c.setAttribute('aria-label','Free widget for businesses');var lg=D.createElement('img');lg.src='/img/logo25s-c8f765219f.webp';lg.alt='DipMapper';lg.width=120;lg.height=30;lg.loading='lazy';c.appendChild(lg);
var t=b.querySelector('span'),a=b.querySelector('a.fbBtn'),p=D.createElement('p');if(t)p.textContent=t.textContent;c.appendChild(p);if(a)c.appendChild(a);
var w=D.createElement('div');w.className='wrap dmWidgW';w.appendChild(c);m.parentNode.insertBefore(w,m.nextSibling);b.remove();}
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',go);else go();})(document);
/* 24.9.41 – keep Google anchor ads clear of our own fixed bars */
(function(W,D){if(!W.MutationObserver)return;var t=0;function fit(){t=0;var b=0,top=0;[].forEach.call(D.querySelectorAll('ins.adsbygoogle[data-anchor-status],.adsbygoogle-noablate[data-anchor-status]'),function(a){if(a.getAttribute('data-anchor-status')!=='displayed')return;var r=a.getBoundingClientRect();if(!r.height)return;if(r.top>innerHeight/2)b=Math.max(b,Math.round(innerHeight-r.top));else top=Math.max(top,Math.round(r.bottom));});D.documentElement.style.setProperty('--dmAnchorB',b+'px');D.documentElement.style.setProperty('--dmAnchorT',top+'px');}
new MutationObserver(function(){if(!t)t=setTimeout(fit,300);}).observe(D.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:['data-anchor-status','style']});W.addEventListener('resize',function(){if(!t)t=setTimeout(fit,300);});})(window,document);

/* 24.9.43 – trip lists on every page: "Add to trip" on places, experiences, restaurants, events and highlights */
(function(D){if(D.getElementById('dmTripsJs'))return;var s=D.createElement('script');s.id='dmTripsJs';s.defer=true;s.src='/dm-trips.js?v=18aba5908750';(D.head||D.documentElement).appendChild(s);})(document);
/* 24.9.43 – menu: trips, night sky and danger zones in every page's menu */
(function(D){function m(){var s=D.querySelector('.dmMenuIn a[href="/saved"]');if(s&&!D.querySelector('.dmMenuIn a[href="/trips"]')){s.insertAdjacentHTML('afterend','<a href="/trips"><span><b>Your trips</b><small>Collect, combine and share water experiences</small></span></a>');}
var k=D.querySelector('.dmMenuIn a[href="/water-know-how"]');if(k&&!D.querySelector('.dmMenuIn a[href="/danger-zones"]')){k.insertAdjacentHTML('afterend','<a href="/danger-zones"><span><b>Danger zones</b><small>Storms, tsunamis, sharks, algae – when and where</small></span></a><a href="/night-sky"><span><b>Night sky</b><small>Dark-sky places, Milky Way months, new moons</small></span></a>');}}
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',m);else m();new MutationObserver(function(){if(D.querySelector('.dmMenuIn')&&!D.querySelector('.dmMenuIn a[href="/trips"]'))m();}).observe(D.documentElement,{childList:true,subtree:true});})(document);
/* 24.9.44 – map preview card (loaded on the first marker tap) */
(function(W,D){var q=null;W.dmPreviewOpen=function(o){if(W.dmPreview)return W.dmPreview.open(o);if(q){q.o=o;return;}q={o:o};var s=D.createElement('script');s.src='/dm-preview.js?v=88848869483f';s.onload=function(){if(W.dmPreview&&q)W.dmPreview.open(q.o);q=null;};s.onerror=function(){q=null;};(D.head||D.documentElement).appendChild(s);};})(window,document);
