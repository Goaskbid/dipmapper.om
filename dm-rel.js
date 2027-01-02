/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/* 24.9.46 – in Google's translation view (dipmapper-com.translate.goog) data files load straight from dipmapper.com (GitHub Pages allows it) */
(function(W){try{if(!/\.translate\.goog$/i.test(location.hostname)||!W.fetch||W.__dmProxyFetch)return;W.__dmProxyFetch=1;var F=W.fetch.bind(W),HOME='https://dipmapper.com';W.fetch=function(u,o){try{var s=typeof u==='string'?u:(u&&u.url)||'';if(s&&!/^(data|blob):/i.test(s)){var a=new URL(s,location.href);if(/\.translate\.goog$/i.test(a.hostname)&&/\.(json|geojson|js|svg|txt|csv|webp|png|jpg)$/i.test(a.pathname)){var q=a.search.replace(/[?&]_x_tr_[a-z]+=[^&]*/g,'').replace(/^&/,'?');return F(HOME+a.pathname+(q&&q!=='?'?q:''),Object.assign({},o||{},{mode:'cors',credentials:'omit'}))}}}catch(e){}return F(u,o)}}catch(e){}})(window);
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
  function stored() { try { var c = JSON.parse(localStorage.getItem('dm_loc') || 'null'); if (c && typeof c.la === 'number' && typeof c.lo === 'number' && isFinite(c.la) && isFinite(c.lo) && typeof c.t === 'number' && Math.abs(c.la) <= 90 && Math.abs(c.lo) <= 180 && c.t && c.t <= Date.now() + 6e4 && c.t > Date.now() - 2592e6) return c; } catch (e) {} return null; }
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
(function(D){if(D.getElementById('dmTripsJs'))return;var s=D.createElement('script');s.id='dmTripsJs';s.defer=true;s.src='/dm-trips.js?v=4a67d2053d0d';(D.head||D.documentElement).appendChild(s);})(document);
/* 24.9.43 – menu: trips, night sky and danger zones in every page's menu */
(function(D){function m(){var s=D.querySelector('.dmMenuIn a[href="/saved"]');if(s&&!D.querySelector('.dmMenuIn a[href="/trips"]')){s.insertAdjacentHTML('afterend','<a href="/trips"><span><b>Your trips</b><small>Collect, combine and share water experiences</small></span></a>');}
var k=D.querySelector('.dmMenuIn a[href="/water-know-how"]');if(k&&!D.querySelector('.dmMenuIn a[href="/danger-zones"]')){k.insertAdjacentHTML('afterend','<a href="/danger-zones"><span><b>Danger zones</b><small>Storms, tsunamis, sharks, algae – when and where</small></span></a><a href="/night-sky"><span><b>Night sky</b><small>Dark-sky places, Milky Way months, new moons</small></span></a>');}}
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',m);else m();new MutationObserver(function(){if(D.querySelector('.dmMenuIn')&&!D.querySelector('.dmMenuIn a[href="/trips"]'))m();}).observe(D.documentElement,{childList:true,subtree:true});})(document);
/* 24.9.44 – map preview card (loaded on the first marker tap) */
(function(W,D){var q=null;W.dmPreviewOpen=function(o){if(W.dmPreview)return W.dmPreview.open(o);if(q){q.o=o;return;}q={o:o};var s=D.createElement('script');s.src='/dm-preview.js?v=d87c0aefad7d';s.onload=function(){if(W.dmPreview&&q)W.dmPreview.open(q.o);q=null;};s.onerror=function(){q=null;};(D.head||D.documentElement).appendChild(s);};})(window,document);
/* 24.9.45 – section switchers stay in view while scrolling (just under the site header); on phones only when they fit in two rows */
(function(W,D){function fit(){var h=D.querySelector('header.bar,header.site,header.top,.dmHead,body>header');var hh=h?Math.round(h.getBoundingClientRect().height):60;if(h&&getComputedStyle(h).position!=='sticky'&&getComputedStyle(h).position!=='fixed')hh=0;D.documentElement.style.setProperty('--dmHeadH',hh+'px');var st=null;[].forEach.call(D.querySelectorAll('.dmPlSw'),function(n){n.classList.remove('dmStick','dmStickM');if(!st&&(W.innerWidth<700||n.getBoundingClientRect().height<=150)){n.classList.add('dmStick');if(W.innerWidth<700)n.classList.add('dmStickM');st=n}});var sh=st?st.getBoundingClientRect().height:0;[].forEach.call(D.querySelectorAll('.dmTabs,.dmTabRow'),function(t){t.style.top=st?(hh+sh)+'px':''})}
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',fit);else fit();W.addEventListener('resize',function(){clearTimeout(W._dmSt);W._dmSt=setTimeout(fit,200)})})(window,document);
/* 24.9.45 – “Today” score on place cards (season, weather now, daylight, hazard seasons) */
(function(W,D){W.DM_SCORE_V='03196a4f2d79';if(D.getElementById('dmScoreJs'))return;var s=D.createElement('script');s.id='dmScoreJs';s.defer=true;s.src='/dm-score.js?v=f3c5d4604b49';(D.head||D.documentElement).appendChild(s);})(window,document);
/* 24.9.45 – one clear season verdict for every card with a month strip: "In season now" or "Not now · best Nov–Jan" */
(function(W){var MN=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
function ranges(ms){var on=[];for(var i=0;i<12;i++)on[i]=ms.indexOf(i)>=0;if(on.every(Boolean))return'all year';var st=0;while(on[st])st=(st+1)%12;var out=[],i2=0,k=st;for(var c=0;c<12;c++){var j=(st+c)%12;if(on[j]&&!on[(j+11)%12])k=j;if(on[j]&&!on[(j+1)%12])out.push(k===j?MN[k]:MN[k]+'–'+MN[j])}return out.join(', ')}
W.dmSeasonVerdict=function(ms,now){if(!ms||!ms.length)return'';if(now==null)now=new Date().getMonth();var r=ranges(ms);if(ms.indexOf(now)>=0){var last=ms.indexOf((now+1)%12)<0;return'<span class="dmSv on"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-check"/></svg>'+(r==='all year'?'In season – all year':last?'In season – last month':'In season now')+'</span>'}var n=1;while(n<12&&ms.indexOf((now+n)%12)<0)n++;return'<span class="dmSv off"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-calendar"/></svg>Not in '+MN[now]+' · '+(n===1?'starts next month':'best '+r)+'</span>'};})(window);
/* 24.9.45 – season verdict on cards that carry data-svm (0-based months) */
(function(W,D){function go(){[].forEach.call(D.querySelectorAll('[data-svm]'),function(el){if(el.__sv)return;el.__sv=1;var ms=(el.getAttribute('data-svm')||'').split(',').filter(function(x){return x!==''}).map(Number),t=el.querySelector('.wsV');if(t&&W.dmSeasonVerdict)t.innerHTML=W.dmSeasonVerdict(ms)})}if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',go);else go()})(window,document);
/* 24.9.45 – every photo header rotates its photos, also on pages without the water script */
(function(W,D){function go(){if(!D.querySelector('[data-heroph]')||D.querySelector('script[src*="/dm-water.js"]'))return;var s=D.createElement('script');s.src='/dm-water.js?v=d0a760f90818';s.defer=true;D.head.appendChild(s)}if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',go);else go()})(window,document);
/* 24.9.46 – three photos on every card */
window.DM_TOUR_V='dee8bd66c26b';
(function(W,D){function go(){if(D.getElementById('dmGal3Js'))return;var s=D.createElement('script');s.id='dmGal3Js';s.defer=true;s.src='/dm-gal3.js?v=9a6d1fe33721';(D.head||D.documentElement).appendChild(s)}if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',go);else go()})(window,document);
/* 24.9.46 – languages like nestlyzer.com: globe in the header */
(function(W,D){function go(){if(D.getElementById('dmLangJs'))return;var s=D.createElement('script');s.id='dmLangJs';s.defer=true;s.src='/dm-lang.js?v=e889aa50c99d';(D.head||D.documentElement).appendChild(s)}if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',go);else go()})(window,document);
/* 24.9.48 – discovery shell: map and results as one system on every page with a map of its places */
(function(W,D){function go(){if(!D.querySelector('section.dmTabMap')||D.getElementById('dmDiscoJs'))return;var s=D.createElement('script');s.id='dmDiscoJs';s.src='/dm-disco.js?v=0c2c9db3fd33';(D.head||D.documentElement).appendChild(s)}if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',go);else go()})(window,document);
/* 24.9.48 – long card grids show the first six on phones, the rest one tap away (nothing removed) */
(function(W,D){function go(){if(W.innerWidth>700)return;[].forEach.call(D.querySelectorAll('.rgDest,.gdHub,.hxG'),function(g){var k=[].slice.call(g.children);if(k.length<=7||g.__cl)return;g.__cl=1;k.slice(6).forEach(function(c){c.classList.add('dmClampH')});var b=D.createElement('button');b.type='button';b.className='dmClampB';b.textContent='Show all '+k.length;b.onclick=function(){k.forEach(function(c){c.classList.remove('dmClampH')});b.remove()};g.insertAdjacentElement('afterend',b)})}if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',go);else go()})(window,document);

/* 24.9.53 explainer video: click to play, nothing loads before */
(function(){document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.vdP');if(!b)return;e.preventDefault();
var v=document.createElement('video');v.controls=true;v.autoplay=true;v.playsInline=true;v.setAttribute('playsinline','');v.preload='auto';v.poster=b.querySelector('img').src;v.className='vdV';
v.innerHTML='<source src="'+b.dataset.src+'" type="video/mp4"><track kind="captions" srclang="en" label="English" src="'+b.dataset.vtt+'" default>';
b.replaceWith(v);var p=v.play&&v.play();if(p&&p.catch)p.catch(function(){});});})();

/* 24.9.53: the live map always fits the screen – its bottom edge never falls below the window; on phones it stays clear of the bottom menu */
(function(){var D=document,m=D.getElementById('map');if(!m||!D.getElementById('mapPanel'))return;var t=0;window.__dmMapFit=1;
/* 24.9.57 PC: weather line and golden-hour note join the map's title row, so the room above the map is one row of title and one row of switches */
(function(){if(innerWidth<1100)return;var h=D.querySelector('#mapPanel>.mapHead'),act=h&&h.querySelector('.mapActions');if(!h||!act)return;function mv(){['dmCoast','rkBox'].forEach(function(c){var e=D.querySelector('.dmMapBar>.'+c);if(!e)return;var old=h.querySelector(':scope>.'+c);if(old&&old!==e)old.remove();h.insertBefore(e,act)})}var k=0;(function hook(){var bar=D.querySelector('.dmMapBar');if(bar){mv();try{new MutationObserver(mv).observe(bar,{childList:true})}catch(e){}return}if(++k<60)setTimeout(hook,100)})()})();
/* filters, search status and legend sit right under the map (24.9.55) */
(function(){var a=m;['dmSel','dmMP'].forEach(function(id){var e=D.getElementById(id);if(e&&a.parentNode===e.parentNode){a.parentNode.insertBefore(e,a.nextSibling);a=e}});var lg=D.querySelector('#mapPanel>.dmActLegend');if(lg&&innerWidth>=1100)a.parentNode.insertBefore(lg,a.nextSibling)})();
/* 24.9.58 phones and tablets: the search box and the activity switch move right under the map, so they are always seen with it; they go back on wide screens */
(function(){var box=null,home=[];function pl(e){var p=D.createElement('i');p.hidden=true;e.parentNode.insertBefore(p,e);home.push([e,p])}
function go(){var narrow=innerWidth<1100;if(narrow){var sr=D.querySelector('#resultsPanel .searchRow'),ab=D.getElementById('dmActBar');if(!box){box=D.createElement('div');box.id='dmMobFind';m.parentNode.insertBefore(box,m.nextSibling)}
if(sr&&sr.parentNode!==box){pl(sr);box.appendChild(sr)}if(ab&&ab.parentNode!==box){pl(ab);box.appendChild(ab)}if(box.previousSibling!==m)m.parentNode.insertBefore(box,m.nextSibling)}
else if(box){home.forEach(function(x){if(x[1].parentNode)x[1].parentNode.replaceChild(x[0],x[1])});home=[];box.remove();box=null}}
var k=0;(function w(){go();if(!D.getElementById('dmActBar')&&++k<80)setTimeout(w,100)})();addEventListener('resize',function(){go()})})();
function below(){var n=0,e=D.getElementById('dmSel');if(e&&e.offsetHeight)n+=e.offsetHeight+8;var mf=D.getElementById('dmMobFind');if(mf&&mf.offsetHeight)n+=mf.offsetHeight;if(innerWidth>=1100){n+=64;var lg=D.querySelector('#mapPanel>.dmActLegend');if(lg)n+=lg.offsetHeight+4}return n}   /* 24.9.57: the status line has a fixed slot, so a changing status never moves the map */
function fit(){if(m.classList.contains('dmPinMap'))return;var top=m.getBoundingClientRect().top+scrollY,mob=innerWidth<900,h=Math.round(Math.max(mob?240:200,Math.min(mob?innerHeight*0.72:1200,innerHeight-top-below()-(mob?70:12))));
if(Math.abs(m.offsetHeight-h)>24||!m.style.height){m.style.setProperty('height',h+'px','important');m.style.setProperty('max-height','none','important');m.style.setProperty('min-height','0','important');m.style.setProperty('flex','0 0 auto','important');dispatchEvent(new Event('resize'))}}
function later(){clearTimeout(t);t=setTimeout(fit,120)}
addEventListener('resize',function(e){if(e.isTrusted)later()});addEventListener('load',fit);[200,1500].concat(innerWidth<1100?[3500,6000]:[]).forEach(function(x){setTimeout(fit,x)});
try{var ro=new ResizeObserver(later);ro.observe(D.querySelector('.mapHead')||m.parentElement);(function w2(n){var f=D.getElementById('dmMobFind');if(f){ro.observe(f);return}if(n<80)setTimeout(function(){w2(n+1)},100)})(0);var kk=0;(function w(){var se=D.getElementById('dmSel');if(se){ro.observe(se);return}if(++kk<80)setTimeout(w,100)})()}catch(e){}})();

/* 24.9.54: a map that is the core of a page never runs past the bottom of the screen on PC and tablet – it takes the room that is left */
(function(){var D=document,t=0;function fit(){var mob=innerWidth<861;var L=[].slice.call(D.querySelectorAll('main .dmTabMap .tmMap,#xMap'));L.forEach(function(m){if(m.closest('[hidden]'))return;
var top=Math.max(mob?57:71,m.getBoundingClientRect().top),h=Math.round(mob?Math.max(200,Math.min(innerHeight*0.45,innerHeight-top-72)):Math.max(240,Math.min(innerHeight-80,innerHeight-top-14)));if(Math.abs(m.offsetHeight-h)>16){m.style.setProperty('height',h+'px','important');m.style.setProperty('min-height','0','important');m.style.setProperty('max-height','none','important');
try{var g=m.querySelector('.maplibregl-map')||m;g.dispatchEvent(new Event('resize'))}catch(e){}dispatchEvent(new Event('resize'))}})}
function later(){clearTimeout(t);t=setTimeout(fit,150)}addEventListener('load',fit);[400,1500,4000].forEach(function(x){setTimeout(fit,x)});addEventListener('resize',function(e){if(e.isTrusted)later()});
var q=0;addEventListener('scroll',function(){if(q)return;q=requestAnimationFrame(function(){q=0;fit()})},{passive:true})})();   /* as the page scrolls the map grows into the room it gets, and shrinks back on the way up */

/* 24.9.54: on pages built around a map, the extra paragraphs of the page header move just below the map on PC and tablet –
   the text stays on the page, the map comes up onto the first screen */
(function(){var D=document;var core=D.querySelector('main .dmTabMap .tmMap,#xMap');if(!core)return;var tm=core.closest('.dmTabMap');if(tm){var pr=tm.previousElementSibling;if(pr&&pr.classList.contains('wgLink'))tm.parentNode.insertBefore(pr,tm.nextSibling)}var h=D.querySelector('section.thero.dmPHx .wrap');if(!h)return;
var sec=core.closest('section')||core;var first=h.querySelector('.lede');var mv=[].slice.call(h.children).filter(function(e){return e.tagName==='P'&&e!==first&&!e.classList.contains('eyebrow')&&!e.classList.contains('dmCrumb')&&!/credit|Cred|phC/i.test(e.className)&&!e.querySelector('.dmCred,.tCred')});
if(!mv.length)return;var box=D.createElement('div');box.className='heroMore';mv.forEach(function(e){box.appendChild(e)});sec.parentNode.insertBefore(box,sec.nextSibling);if(window.dispatchEvent)setTimeout(function(){dispatchEvent(new Event('resize'))},50)})();

/* 24.9.54 phones: on Things to do the map comes first and its filters sit right under it */
(function(){if(innerWidth>860)return;var D=document,w=D.querySelector('.xgrid>.xmapw'),t=D.querySelector('.xtools');if(!w||!t)return;w.parentNode.insertBefore(t,w.nextSibling);setTimeout(function(){dispatchEvent(new Event('resize'))},60)})();

/* 24.9.57 live map: reveal the page once nothing has moved for half a second (at most 2.6 s after the start) */
(function(){var D=document;if(!D.getElementById('mapPanel')){D.documentElement.classList.add('dmSettled');return}var t0=performance.now(),last=t0,done=false;
function go(){if(done)return;done=true;D.documentElement.classList.add('dmSettled')}
try{new PerformanceObserver(function(l){l.getEntries().forEach(function(){last=performance.now()})}).observe({type:'layout-shift',buffered:true})}catch(e){}
(function tick(){if(done)return;var n=performance.now();if((n-t0>600&&n-last>400&&(D.getElementById('dmMapBar')||n-t0>1400))||n-t0>1800)return go();setTimeout(tick,100)})()})();

/* 24.9.58: while the list scrolls, the place in focus flares up on the map (and on PC the one under the mouse) */
(function(){var D=document;if(!D.getElementById('map'))return;var cur=null,curC=null,q=0,used=false;
var CARDS='article.result[data-card-id],article.dmAcard[data-aid]';
function key(c){return c.getAttribute('data-card-id')||c.getAttribute('data-aid')}
function pin(k){if(!k)return null;var s=(window.CSS&&CSS.escape)?CSS.escape(k):k;return D.querySelector('#map .marker[data-mid="'+s+'"],#map .marker[data-aid="'+s+'"]')}
function set(c){var k=c&&key(c),p=pin(k);if(cur&&cur!==p)cur.classList.remove('dmFlare');if(curC&&curC!==c)curC.classList.remove('dmFlareCard');cur=p;curC=c;if(p)p.classList.add('dmFlare');if(c)c.classList.add('dmFlareCard')}
function pick(){q=0;var L=D.querySelectorAll(CARDS),H=innerHeight,f=window.__dmFocusLine?window.__dmFocusLine():H*0.5,best=null,bd=1e9;
var mp=D.getElementById('map'),mr=mp.getBoundingClientRect();if(mr.bottom<60||mr.top>H-60){set(null);return}   /* the map is off screen: nothing to flare */
for(var i=0;i<L.length;i++){var c=L[i];if(!c.offsetHeight)continue;var r=c.getBoundingClientRect();if(r.bottom<0||r.top>H)continue;var d=Math.abs((r.top+r.bottom)/2-f);if(d<bd){bd=d;best=c}}set(best)}
D.addEventListener('scroll',function(){used=true;if(!q)q=requestAnimationFrame(pick)},{passive:true,capture:true});
if(matchMedia('(pointer:fine)').matches){D.addEventListener('mouseover',function(e){var c=e.target.closest&&e.target.closest(CARDS);if(c){used=true;set(c)}},{passive:true})}
setInterval(function(){if(!used||!curC)return;var p=pin(key(curC));if(p&&!p.classList.contains('dmFlare')){if(cur)cur.classList.remove('dmFlare');cur=p;p.classList.add('dmFlare')}},700)   /* pins are redrawn when the map moves: keep the flare on the new pin */
})();

/* 24.9.58 the live map holds while the list scrolls: on PC the list scrolls inside its own panel beside the map; on phones and tablets the map pins under the top bar as soon as the list comes up */
(function(){var D=document,m=D.getElementById('map'),rp=D.getElementById('resultsPanel');if(!m||!rp||!D.getElementById('mapPanel'))return;
var ph=null,pinned=false,q=0;
function wide(){return innerWidth>=1100}
function pc(){if(!wide()){rp.style.removeProperty('max-height');rp.style.removeProperty('overflow-y');rp.classList.remove('dmHoldList');return}
var top=rp.getBoundingClientRect().top+scrollY,h=Math.round(innerHeight-top-12);
rp.style.setProperty('max-height',Math.max(360,h)+'px','important');rp.style.setProperty('overflow-y','auto','important');rp.classList.add('dmHoldList')}
function hb(){var h=D.querySelector('header');var b=h?h.getBoundingClientRect().bottom:0;return Math.max(0,Math.min(90,b))}
function pin(on){if(on===pinned)return;pinned=on;if(on){var r=m.getBoundingClientRect();ph=D.createElement('div');ph.id='dmMapPh';ph.style.height=r.height+'px';m.parentNode.insertBefore(ph,m);
m.dataset.h=m.style.height;m.classList.add('dmPinMap');m.style.setProperty('top',hb()+'px','important');m.style.setProperty('height',Math.round(innerHeight*0.36)+'px','important')}
else{m.classList.remove('dmPinMap');m.style.removeProperty('top');if(m.dataset.h)m.style.setProperty('height',m.dataset.h,'important');if(ph){ph.remove();ph=null}}
dispatchEvent(new Event('resize'))}
function mob(){q=0;if(wide()){pin(false);return}var ref=ph||m,rt=ref.getBoundingClientRect(),list=D.getElementById('dmBelow')||D.getElementById('results');
var lt=list?list.getBoundingClientRect():null,inList=lt&&lt.top<innerHeight*0.7&&lt.bottom>innerHeight*0.45;
pin(!!(inList&&rt.bottom<hb()+40))}
addEventListener('scroll',function(){if(!q)q=requestAnimationFrame(mob)},{passive:true});
addEventListener('resize',function(e){if(e.isTrusted){pc();mob()}});addEventListener('load',pc);[1600,4000,7000].forEach(function(t){setTimeout(pc,t)});
window.__dmFocusLine=function(){if(pinned){var b=m.getBoundingClientRect().bottom;return b+(innerHeight-b)/2}if(wide()&&rp.classList.contains('dmHoldList')){var r=rp.getBoundingClientRect();return (r.top+r.bottom)/2}return innerHeight*0.5}
})();

/* 24.9.62 live map: one card at a time – opening any card closes the others; Escape or a tap on empty map closes them all; bathing-water lights open a card too */
(function(){var D=document;if(!D.getElementById('map'))return;var CARDS='.eaSheet,.dmStarPop,.dmPoiPop';
function vis(e){return e&&!e.hidden&&e.offsetParent!==null&&getComputedStyle(e).display!=='none'}
function close(e){if(e.classList.contains('eaSheet')){e.hidden=true;return}var x=e.querySelector('.x,.eaX');if(x)x.click();else e.hidden=true}
function others(keep){D.querySelectorAll(CARDS).forEach(function(e){if(e!==keep&&vis(e))close(e)})}
var seen=new Set();new MutationObserver(function(){D.querySelectorAll(CARDS).forEach(function(e){var v=vis(e);if(v&&!seen.has(e)){seen.add(e);others(e)}else if(!v)seen.delete(e)})}).observe(D.getElementById('mapPanel')||D.body,{subtree:true,childList:true,attributes:true,attributeFilter:['hidden','class']});
D.addEventListener('keydown',function(e){if(e.key==='Escape')D.querySelectorAll(CARDS).forEach(function(c){if(vis(c))close(c)})});
D.addEventListener('click',function(e){var m=D.getElementById('map');if(!m||!m.contains(e.target))return;if(e.target.closest('button,a,input,select,'+CARDS))return;D.querySelectorAll(CARDS).forEach(function(c){if(vis(c))close(c)})},true);
var MEAN={g:['#2b9348','Excellent or good water quality','Over the last four bathing seasons the official samples (E. coli and intestinal enterococci) met the strictest EU standard or the good one. It describes the water\'s record, not today\'s conditions – check flags, weather and local notices on the day.'],a:['#ffb703','Sufficient water quality','The samples met the EU minimum, with occasional higher bacteria readings – often after heavy rain. Swimming is allowed; prefer a dry spell and follow any local notice.'],r:['#d62828','Poor water quality','The official samples failed the EU minimum. Authorities usually advise against bathing or close the site; look for the sign on the beach before going in.']};
D.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('#map .dmWQd');if(!b)return;e.preventDefault();e.stopPropagation();
var m=D.getElementById('map'),c=m.querySelector('.dmWQPop');if(!c){c=D.createElement('div');c.className='eaSheet dmWQPop';m.appendChild(c)}
var t=(b.getAttribute('title')||'').replace(/^Bathing water:\s*/,''),p=t.split(' – '),name=p[0]||'Bathing water',cls=p[1]||'',k=MEAN[b.getAttribute('data-l')]||MEAN.g;
var E=function(s){return String(s).replace(/[&<>"]/g,function(ch){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[ch]})};
c.innerHTML='<button type="button" class="eaX" aria-label="Close">×</button><p class="eaK"><span class="wqL" style="background:'+k[0]+'"></span>Official bathing water</p><h3>'+E(name===name.toUpperCase()?name.toLowerCase().split(' ').map(function(w){return w.charAt(0).toUpperCase()+w.slice(1)}).join(' '):name)+'</h3><p><b>'+E(cls?cls+' – latest official classification':k[1])+'</b></p><p>'+E(k[2])+'</p><p class="eaC">Source: EU Bathing Water Directive, classification reported to the European Environment Agency</p>';
c.hidden=false;c.querySelector('.eaX').onclick=function(){c.hidden=true}},true);
})();

/* 24.9.63: rules for public water places (no operator), told on the card instead of "check the rules on site".
   Switzerland: Binnenschifffahrtsverordnung (BSV) as summarised by the cantonal lake police and the vks fact sheet no. 6 (2022). */
window.dmIsCH=function(la,lo){if(!(la>45.8&&la<47.82&&lo>5.95&&lo<10.5))return false;if(la<46.18&&lo<7)return false;if(la<46&&lo>9.04)return false;if(la>47.5&&lo>9.0)return false;if(la>47.6&&lo<7.6)return false;return true};
window.dmIsBodensee=function(la,lo){return la>47.45&&la<47.85&&lo>8.9&&lo<9.8};
window.dmPlaceRules=function(e,t){
  var la=+(e.la!=null?e.la:e.lat),lo=+(e.lo!=null?e.lo:e.lon),ty=String(e.type||'')+' '+(Array.isArray(e.acts)?e.acts:Object.keys(e.acts||{})).join(' '),txt=(ty+' '+(e.name||'')).toLowerCase();
  var ad=String((e.addr||'')+' '+(e.cc||'')+' '+(e.city||'')),ch=/(zürichsee|bodensee|genfersee|léman|leman|vierwaldstätter|thunersee|brienzersee|neuenburgersee|lac de neuchâtel|maggiore|lugano|walensee|zugersee|bielersee|murtensee|hallwilersee|sempachersee|greifensee|pfäffikersee|sihlsee|ägerisee|lauerzersee|sarnersee|baldeggersee|obersee)/i.test(String(t&&t.water||''))||window.dmIsCH(la,lo)||/(^|\W)(CH|Switzerland|Schweiz|Suisse|Svizzera|Zürich|Zurich|Bern|Luzern|Lucerne|Zug|Genève|Geneva|Lausanne|Basel|Lugano|Thun|Biel|Meilen|Männedorf|Rapperswil)(\W|$)/.test(ad);
  var paddle=/sup|paddle|kayak|canoe|kanu|row|boat|put|slip|launch|raft/.test(txt), dive=/dive|tauch|snorkel/.test(txt);
  if(String(e.type)==='marina')return window.dmMarinaInfo(e,ch);
  var L=['Public place – no operator and nothing to book.'];
  if(ch){
    if(paddle)L.push('On Swiss lakes a SUP, kayak or canoe counts as a rowing boat: beyond 300 m from shore (and on rivers) a buoyancy aid of at least 50 N must be on board; the owner\'s name and address must be written on the board or boat; at dusk or at night a white all-round light is required.','Keep 25 m from reeds and water lilies, do not paddle in front of bathing beaches, cross the 150 m inner shore zone by the shortest way, and give way to passenger ships, cargo ships, professional fishers and sailing boats – in that order. When the storm-warning lights flash, leave the water at once.');
    if(dive)L.push('Divers fly the diver flag (alpha flag); boats keep at least 50 m away from it. Diving in harbour entrances and shipping lanes is not allowed.');
    if(!paddle&&!dive)L.push('Swimming in Swiss lakes and rivers is free almost everywhere. Keep out of harbours and their entrances, away from ship landing stages and the courses of passenger ships; where a bathing area is buoyed, stay inside it. Far from shore, tow a bright swim buoy – boats may cross the 150 m inner shore zone only by the shortest way to land, so beyond it they do not expect swimmers. In rivers, know your exit points before you get in. When the storm-warning lights flash, leave the water.');
    L.push('Source: Swiss inland navigation ordinance (BSV) as summarised by the cantonal lake police.');
  }else{
    if(paddle)L.push('Wear a buoyancy aid, keep clear of buoyed swimming zones and harbour mouths, launch and land at right angles to the shore, and give way to ferries and larger vessels – the usual rule on public waters. Local by-laws can add licences or closed zones.');
    if(dive)L.push('Fly a diver-down flag and dive with a buddy; boats must keep their distance from the flag.');
    if(!paddle&&!dive)L.push('Swim inside marked bathing zones where they exist, keep out of harbour entrances and boat lanes, and follow local flags.');
  }
  return L.join(' ');
};

/* 24.9.63: on PC, rest the mouse on a place for half a second and the map zooms to it – on every map (as in Things to do) */
(function(){var W=window,D=document;
function wrap(g){if(!g||!g.Map||g.Map.__dm)return g;var O=g.Map,N=function(o){var m=new O(o);(W.__dmGL=W.__dmGL||[]).push(m);return m};N.prototype=O.prototype;for(var k in O)try{N[k]=O[k]}catch(e){}N.__dm=1;g.Map=N;return g}
if(W.maplibregl)wrap(W.maplibregl);else try{var _g;Object.defineProperty(W,'maplibregl',{configurable:true,get:function(){return _g},set:function(v){_g=wrap(v)}})}catch(e){}
if(!W.matchMedia||!matchMedia('(hover:hover) and (pointer:fine)').matches)return;
var tm=0,hv=null,mk=[];
function vis(el){var r=el.getBoundingClientRect();return r.width>40&&r.height>40&&r.bottom>30&&r.top<innerHeight-30}
function where(el){
 if(el.closest('.xc,.dxR,.marker,.maplibregl-map,.tmMap,#map,.dmMini,.dmTabMap,input,select,textarea'))return null;
 var c=el.closest('article.result[data-card-id]');
 if(c&&typeof state!=='undefined'&&state.results){var id=c.getAttribute('data-card-id'),r=state.results.find(function(x){return String(x.id)===id});if(r&&isFinite(+r.lat))return{la:+r.lat,lo:+r.lon,el:c,main:1}}
 var a=el.closest('[data-la][data-lo]');
 if(!a){var k=el.closest('article,.tpC,.hlC,.enC,li.dmPl');if(k)a=k.querySelector('[data-la][data-lo]');if(a)a={dataset:a.dataset,el:k}}
 if(!a)return null;var la=+a.dataset.la,lo=+a.dataset.lo;if(!isFinite(la)||!isFinite(lo)||(!la&&!lo))return null;
 return{la:la,lo:lo,el:a.el||a}}
function go(p){
 mk.forEach(function(m){try{m.remove()}catch(e){}});mk=[];
 if(p.main&&typeof drawMap==='function'&&D.getElementById('map')&&vis(D.getElementById('map'))){state.mapCenter=[p.la,p.lo];state.zoom=Math.min(16,Math.max(state.zoom||3,13));try{drawMap()}catch(e){}}
 var L=(W.__dmGL||[]).filter(function(m){try{var c=m.getContainer();return D.body.contains(c)&&vis(c)}catch(e){return false}});
 [].forEach.call(D.querySelectorAll('.dmTabMap'),function(b){if(b._map&&L.indexOf(b._map)<0&&vis(b._map.getContainer()))L.push(b._map)});
 var sec=p.el.closest&&p.el.closest('section,[role=tabpanel],main');
 L.sort(function(a,b){return(sec&&sec.contains(b.getContainer())?1:0)-(sec&&sec.contains(a.getContainer())?1:0)});
 L.slice(0,2).forEach(function(m){try{var cc=m.getCenter(),dk=Math.sqrt(Math.pow((cc.lat-p.la)*111,2)+Math.pow((cc.lng-p.lo)*111*Math.cos(p.la*Math.PI/180),2));if(dk>1500&&!(sec&&sec.contains(m.getContainer())))return;   /* 24.9.70: a card far away from what this map shows does not drag the map there */
if(!m.__dmHome){m.__dmHome={c:m.getCenter(),z:m.getZoom()};m.once('dragstart',function(){m.__dmHome=null});m.once('wheel',function(){m.__dmHome=null});if(!m.__dmHomeW){m.__dmHomeW=1;m.on('moveend',function(){if(m.__dmHov){m.__dmHov=0;return}if(!m.__dmBack)m.__dmHome=null;m.__dmBack=0})}}m.__dmHov=1;m.flyTo({center:[p.lo,p.la],zoom:Math.min(15,Math.max(m.getZoom(),12)),duration:800,essential:true});var e=D.createElement('div');e.className='dmHovRing';mk.push(new maplibregl.Marker({element:e}).setLngLat([p.lo,p.la]).addTo(m))}catch(e){}})}
var idle=0;function back(){(W.__dmGL||[]).forEach(function(m){if(m.__dmHome){try{m.__dmBack=1;m.flyTo({center:m.__dmHome.c,zoom:m.__dmHome.z,duration:900,essential:true})}catch(e){}m.__dmHome=null}});mk.forEach(function(x){try{x.remove()}catch(e){}});mk=[]}
var go0=go;go=function(p){go0(p);clearTimeout(idle);idle=setTimeout(back,5000)};   /* 24.9.66: maps zoom out again after 5 s of inactivity */
D.addEventListener('pointerdown',function(e){if(e.target.closest&&e.target.closest('.maplibregl-map'))clearTimeout(idle)},true);
W.dmHoverZoom={where:where,go:go};
D.addEventListener('mouseover',function(e){var p=where(e.target);var el=p&&p.el;if(el===hv)return;clearTimeout(tm);hv=el;if(!p)return;tm=setTimeout(function(){go(p)},500)},{passive:true});
})();

/* 24.9.63: marinas, known well – what the OSM record says (berths, guest berths, depth, fuel, power, water, VHF, harbour master)
   plus the rules that apply to the boats using it. */
window.dmMarinaInfo=function(e,ch){
  var o=e.osm||{},L=[],F=[],y=function(k){var v=o[k];return v&&v!=='no'?v:''};
  var cap=y('capacity')||y('seamark:harbour:berths')||y('berths'),gst=y('capacity:visitors')||y('mooring:visitor')||y('seamark:harbour:berths:visitor');
  if(cap)L.push('About '+cap+' berths'+(gst&&/^\d+$/.test(gst)?', '+gst+' of them for visiting boats':'')+'.');
  else if(gst)L.push('Guest berths for visiting boats.');
  var dp=y('maxdepth')||y('depth')||y('seamark:harbour:depth');if(dp)L.push('Depth in the harbour about '+String(dp).replace(/\s*m$/,'')+' m.');
  var vhf=y('vhf')||y('communication:vhf')||y('seamark:radio_station:channel');if(vhf)L.push('Harbour master on VHF channel '+vhf+'.');
  if(y('fuel')||y('fuel:diesel')||y('fuel:octane_95')||y('seamark:small_craft_facility:category')&&/fuel/.test(o['seamark:small_craft_facility:category']))F.push('fuel');
  [['electricity','shore power'],['power_supply','shore power'],['drinking_water','fresh water'],['water','fresh water'],['toilets','toilets'],['shower','showers'],['showers','showers'],['sanitary_dump_station','pump-out'],['waste_disposal','waste disposal'],['slipway','slipway'],['crane','crane'],['boat_repair','repairs'],['wifi','Wi-Fi'],['internet_access','Wi-Fi'],['laundry','laundry'],['restaurant','restaurant']].forEach(function(p){if(y(p[0])&&F.indexOf(p[1])<0)F.push(p[1])});
  if(F.length)L.push('On site: '+F.join(', ')+'.');
  if(y('operator'))L.push('Run by '+o.operator+'.');
  if(y('seamark:harbour:category'))L.push('Harbour type: '+String(o['seamark:harbour:category']).replace(/_/g,' ')+'.');
  if(!L.length)L.push('A marina or boat harbour: permanent berths are usually let by the year (often with waiting lists), visiting boats ask the harbour master for a free guest berth on arrival.');
  if(window.dmIsBodensee(+(e.la!=null?e.la:e.lat),+(e.lo!=null?e.lo:e.lon)))L.push('Lake Constance has its own navigation rules (Bodensee-Schifffahrtsordnung): a Lake Constance boat licence is needed for motor boats over 4.4 kW and for sailing boats with more than 12 m² of sail. Do not swim in harbours or their entrances; watch the storm-warning lights – 40 flashes a minute is a caution, 90 is a storm.');
  else if(ch)L.push('On Swiss lakes a licence is required for sailing boats with more than 15 m² of sail (category D) and for motor boats over 6 kW (category A). Inside harbours keep to walking pace and do not swim in the harbour or its entrance; outside, the 150 m inner shore zone is for the shortest way out only. Storm-warning lights: 40 flashes a minute is a caution, 90 is a storm – head for harbour.');
  else L.push('Contact the harbour master before arriving, keep to the harbour speed limit, and do not swim in the harbour or its entrance.');
  return L.join(' ');
};

/* 24.9.63: first-visit help on every page (not only home) – a slim card in the page under the title, never over anything;
   three steps for this kind of page that tick themselves off; small "Skip" closes it for good on every page; closed for good
   on the first search or when all steps are done; first visits only (three pages at most). */
(function(){var W=window,D=document,K='dm_pg_guide',LS;try{LS=W.localStorage}catch(e){}
function g(k){try{return LS&&LS.getItem(k)}catch(e){return null}}function s(k,v){try{LS&&LS.setItem(k,v)}catch(e){}}
if(g(K)==='done'||D.getElementById('hForm'))return;   /* home has its own guide */
var n=+(g(K+'_n')||0);if(n>=3){s(K,'done');return}
function ic(i){return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-'+i+'"/></svg>'}
function start(){
 if(/^\/trips/.test(location.pathname))return;
 var hub=D.querySelector('.dmTabMap'),tabs=D.querySelector('.dmTabs,.dmTabP')||(!hub&&D.querySelector('[role=tablist],[data-dm-section]')),trip=D.querySelector('.dsrTrip,.dmTrip,[data-trip-items]');
 var st=tabs?[['tab','Pick a tab','Overview, Things to do, Food, Conditions'],['map','Rest on a place','the map zooms to it (tap on a phone)'],['trip','Add to my trip','plan days and share with friends']]
  :hub?[['filter','Filter or search the list','by kind, season or name'],['map','Rest on a card','the map zooms to it (tap on a phone)'],['trip','Add to my trip','plan days and share with friends']]
  :[['search','Search any place or activity','the magnifier at the top'],['map','Open the live map','see what is around you'],['trip','Add to my trip','plan days and share with friends']];
 if(!trip)st[2]=['more','Scroll for the details','every section has its sources'];
 var host=D.querySelector('.thero .wrap')?D.querySelector('.thero'):D.querySelector('main h1')||D.querySelector('main');if(!host)return;if(host.tagName==='H1'){var hz=host.closest('section,header,[class*=hero],[class*=Hero]');if(hz&&!hz.matches('main'))host=hz}   /* 24.9.70: after the hero, never inside it */
 var c=D.createElement('aside');c.className='dmPgG';c.setAttribute('aria-label','How this page works');
 c.innerHTML='<p class="dmPgGt">'+ic('sparkle')+'<b>New here?</b> Three things this page does</p><ol>'+st.map(function(x,i){return '<li data-k="'+x[0]+'"><span>'+(i+1)+'</span><b>'+x[1]+'</b><small>'+x[2]+'</small></li>'}).join('')+'</ol><button type="button" class="dmPgGx">Skip</button>';
 if(host.classList&&host.classList.contains('thero'))host.parentNode.insertBefore(c,host.nextSibling);else host.parentNode.insertBefore(c,host.nextSibling);
 s(K+'_n',String(n+1));
 function close(){s(K,'done');c.remove()}
 c.querySelector('.dmPgGx').onclick=close;
 function tick(k){var li=c.querySelector('li[data-k="'+k+'"]');if(!li||li.classList.contains('ok'))return;li.classList.add('ok');li.querySelector('span').innerHTML=ic('check');if(c.querySelectorAll('li.ok').length===c.querySelectorAll('li').length)setTimeout(close,1600)}
 D.addEventListener('click',function(e){var t=e.target;if(!t.closest)return;
  if(t.closest('[role=tab],.dmTabs button,.dmTabs a'))tick('tab');
  if(t.closest('.dsrTrip,.dmTrip,[data-trip-items],.tpAdd'))tick('trip');
  if(t.closest('.maplibregl-map,.tmMap,#map,.dmMini,a[href^="/spots"]'))tick('map');
  if(t.closest('.dxSort,.enBar button,.tmBar button,.dxS input'))tick('filter');
  if(t.closest('[aria-label*="Search"],.hdrSearch,.dmSearch'))tick('search')},true);
 D.addEventListener('input',function(e){if(e.target.closest&&e.target.closest('.dxS,.enBar'))tick('filter')},true);
 D.addEventListener('submit',function(){close()},true);   /* first search: closed for good */
 W.addEventListener('scroll',function sc(){if(scrollY>1400){tick('more')}},{passive:true});
 var mo=new MutationObserver(function(){if(D.querySelector('.dmHovRing'))tick('map')});mo.observe(D.body,{childList:true,subtree:true});
}
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',start);else start();
})();

/* 24.9.64: the ontology on every page – explore by what you want to do, by animal, by sky, by place and by season */
(function(){var D=document;if(D.getElementById('hForm'))return;
function go(){var m=D.querySelector('main');if(!m||D.querySelector('.dmOnt'))return;
function ic(i){return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-'+i+'"/></svg>'}
var A=[['swim','Where to swim','/swim/','#0891b2'],['wave','Swim map','/spots?act=swim','#0e7490'],['kayak','Paddle','/spots?act=paddle','#ea580c'],['mask','Dive & snorkel','/spots?act=dive','#4338ca'],['boat','Sail','/sailing-explorer','#1e40af'],['ship','Boat trips','/spots?act=boat','#0f766e'],['spa','Warm water','/spots?act=special','#a35a14'],
 ['binoculars','Swim with wildlife','/wildlife-encounters','#6741d9'],['moon','Night sky','/night-sky','#1c2a5e'],['calendar','In season now','/explore','#2b8a3e'],['city','Destinations','/waterfront-towns','#0b6e7f'],['map','Countries','/curated/','#475569'],['suitcase','Your trips','/trips','#c2410c']];
var here=location.pathname.replace(/\.html$/,'');
var s=D.createElement('nav');s.className='dmOnt';s.setAttribute('aria-label','Explore DipMapper');
s.innerHTML='<p class="dmOntQ">Explore by what you want to do</p><div class="dmOntG">'+A.filter(function(a){return a[2].split('?')[0]!==here}).map(function(a){return '<a href="'+a[2]+'" style="--c:'+a[3]+'"><i>'+ic(a[0])+'</i><b>'+a[1]+'</b></a>'}).join('')+'</div>';
m.appendChild(s)}
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',go);else go()})();

/* 24.9.66: start page – every water place DipMapper knows shows on the map from zoom 6, while it zooms in, not only at the end
   (world layer: water/world, OpenStreetMap ODbL). Practical points (toilets, parking) stay off; tap a dot for its card. */
(function(){var W=window,D=document,box=D.getElementById('hMapC');if(!box)return;
var IX=null,TC={},M=null,last='',busy=0,t=0;
function ix(){return IX||(IX=fetch('/water/world/index.json').then(function(r){return r.json()}).then(function(j){var G={},C={},L={},have={};(j.groups||[]).forEach(function(g){G[g[0]]=g[3]});(j.classes||[]).forEach(function(c){C[c[0]]=c[1];L[c[0]]=c[2]});(j.tiles||[]).forEach(function(k){have[k]=1});return{G:G,C:C,L:L,have:have}}).catch(function(){return null}))}
function tile(k){return TC[k]||(TC[k]=fetch('/water/world/'+k.split('_')[0]+'/'+k+'.json').then(function(r){return r.ok?r.json():null}).catch(function(){return null}))}
/* 24.9.70: swim layer – bathing places live in the preload, so badis, lidos and bathing spots show on the start map from zoom 7 */var PX=null,PT={};
function pix(){return PX||(PX=fetch('/water/pre/index.json').then(function(r){return r.json()}).then(function(j){var h={};(j.tiles||[]).forEach(function(k){h[k]=1});return h}).catch(function(){return null}))}
function ptile(k){return PT[k]||(PT[k]=fetch('/water/pre/'+k.split('_')[0]+'/'+k+'.json').then(function(r){return r.ok?r.json():null}).catch(function(){return null}))}
function swimKind(t){if(!t)return'';if(t.leisure==='bathing_place'||t.leisure==='swimming_area')return'Bathing place';if(t.leisure==='beach_resort')return'Lido';if(t.amenity==='public_bath')return'Public bath';if(t.leisure==='water_park')return'Water park';if(t.natural==='beach'&&t.name)return'Beach';return''}
var lastS='';
function swim(){if(!M)return;var z=M.getZoom();if(z<7){if(M.getSource('hs'))M.getSource('hs').setData({type:'FeatureCollection',features:[]});lastS='';return}
 var b=M.getBounds(),s5=Math.floor(b.getSouth()/5)*5,n5=Math.floor(b.getNorth()/5)*5,w5=Math.floor(b.getWest()/5)*5,e5=Math.floor(b.getEast()/5)*5,key=[s5,w5,n5,e5].join(',');if(key===lastS)return;lastS=key;
 pix().then(function(H){if(!H)return;var ks=[];for(var a=s5;a<=n5;a+=5)for(var o=w5;o<=e5;o+=5){var k=a+'_'+o;if(H[k])ks.push(k)}if(ks.length>6)return;
  return Promise.all(ks.map(ptile)).then(function(ts){var f=[],seen={};ts.forEach(function(d){((d&&d.e)||[]).forEach(function(r){var t=r[4]||{},k=swimKind(t);if(!k)return;var nm=t.name||'';var id=(nm||k)+'|'+r[2].toFixed(3)+'|'+r[3].toFixed(3);if(seen[id])return;seen[id]=1;f.push({type:'Feature',geometry:{type:'Point',coordinates:[r[3],r[2]]},properties:{n:nm||k,l:k}})})});
   var fc={type:'FeatureCollection',features:f};if(M.getSource('hs')){M.getSource('hs').setData(fc);return}
   M.addSource('hs',{type:'geojson',data:fc});
   M.addLayer({id:'hs',type:'circle',source:'hs',paint:{'circle-radius':['interpolate',['linear'],['zoom'],7,3.2,10,6,14,9],'circle-color':'#0891b2','circle-stroke-color':'#fff','circle-stroke-width':['interpolate',['linear'],['zoom'],7,1,12,2]}});
   M.addLayer({id:'hsl',type:'symbol',source:'hs',minzoom:10.5,layout:{'text-field':['get','n'],'text-font':['Noto Sans Regular'],'text-size':11,'text-offset':[0,1.1],'text-anchor':'top','text-optional':true},paint:{'text-color':'#06343c','text-halo-color':'rgba(255,255,255,.95)','text-halo-width':1.4}});
   M.on('click','hs',function(ev){var p=ev.features&&ev.features[0];if(!p)return;ev.originalEvent._dm=1;var q=p.properties,c=p.geometry.coordinates;if(W.dmPreviewOpen)W.dmPreviewOpen({n:q.n,a:q.l,la:c[1],lo:c[0]})});
   M.on('mouseenter','hs',function(){M.getCanvas().style.cursor='pointer'});M.on('mouseleave','hs',function(){M.getCanvas().style.cursor=''})})})}
function upd(){if(!M||busy)return;var z=M.getZoom();var src=M.getSource('hw');if(z<6){if(src)src.setData({type:'FeatureCollection',features:[]});last='';return}
 var b=M.getBounds(),s=Math.floor(b.getSouth()),n=Math.floor(b.getNorth()),w=Math.floor(b.getWest()),e=Math.floor(b.getEast());var key=[s,w,n,e].join(',');if(key===last)return;
 busy=1;ix().then(function(I){if(!I){busy=0;return}var ks=[];for(var a=s;a<=n;a++)for(var o=w;o<=e;o++){var k=a+'_'+o;if(I.have[k])ks.push(k)}
  if(ks.length>48){busy=0;return}last=key;
  return Promise.all(ks.map(tile)).then(function(ts){var f=[];ts.forEach(function(d){((d&&d.e)||[]).forEach(function(r){var g=I.C[r[0]];if(!g||g==='help'||!r[1])return;f.push({type:'Feature',geometry:{type:'Point',coordinates:[r[3],r[2]]},properties:{n:r[1],c:r[0],g:g,l:I.L[r[0]]||'',col:I.G[g]||'#0b7285'}})})});
   var fc={type:'FeatureCollection',features:f};
   if(M.getSource('hw'))M.getSource('hw').setData(fc);else{M.addSource('hw',{type:'geojson',data:fc});var first=(M.getStyle().layers||[]).filter(function(l){return /^dm/.test(l.id)})[0];
    M.addLayer({id:'hw',type:'circle',source:'hw',paint:{'circle-radius':['interpolate',['linear'],['zoom'],6,2.4,10,4.5,14,7],'circle-color':['get','col'],'circle-opacity':.85,'circle-stroke-color':'#fff','circle-stroke-width':['interpolate',['linear'],['zoom'],6,.4,12,1.2]}},first?first.id:undefined);
    M.on('click','hw',function(ev){var p=ev.features&&ev.features[0];if(!p)return;ev.originalEvent._dm=1;var q=p.properties,c=p.geometry.coordinates;if(W.dmPreviewOpen)W.dmPreviewOpen({n:q.n,a:q.l,la:c[1],lo:c[0]});else new maplibregl.Popup({offset:6}).setLngLat(c).setHTML('<b>'+String(q.n).replace(/</g,'&lt;')+'</b><br><small>'+String(q.l).replace(/</g,'&lt;')+'</small><br><a href="/spots?lat='+c[1].toFixed(4)+'&lon='+c[0].toFixed(4)+'">Open on the live map →</a>').addTo(M)});
    /* 24.9.70: the dots say what they are – names from zoom 10, a name card on hover at any zoom */
    try{M.addLayer({id:'hwl',type:'symbol',source:'hw',minzoom:10,layout:{'text-field':['get','n'],'text-font':['Noto Sans Regular'],'text-size':11,'text-offset':[0,1],'text-anchor':'top','text-optional':true,'text-max-width':9},paint:{'text-color':'#06343c','text-halo-color':'rgba(255,255,255,.95)','text-halo-width':1.4}})}catch(e){}
    if(!M.__dmTip){M.__dmTip=new maplibregl.Popup({closeButton:false,closeOnClick:false,offset:10,className:'dmTip'});['hw','hs'].forEach(function(L){M.on('mousemove',L,function(ev){var f=ev.features&&ev.features[0];if(!f)return;var q=f.properties;M.__dmTip.setLngLat(f.geometry.coordinates).setHTML('<b>'+String(q.n).replace(/</g,'&lt;')+'</b>'+(q.l?'<small>'+String(q.l).replace(/</g,'&lt;')+'</small>':'')).addTo(M)});M.on('mouseleave',L,function(){M.__dmTip.remove()})})}
    M.on('mouseenter','hw',function(){M.getCanvas().style.cursor='pointer'});M.on('mouseleave','hw',function(){M.getCanvas().style.cursor=''})}
   busy=0})}).catch(function(){busy=0})}
function bind(m){if(M===m)return;M=m;var go=function(){var n=Date.now();if(n-t<300)return;t=n;upd();swim()};m.on('move',go);m.on('moveend',function(){t=0;upd();swim()});if(m.loaded()){upd();swim()}else m.once('load',function(){upd();swim()})}
var tries=0,iv=setInterval(function(){var m=(W.__dmGL||[]).filter(function(x){try{return box.contains(x.getContainer())}catch(e){return false}})[0];if(m){clearInterval(iv);bind(m)}else if(++tries>80)clearInterval(iv)},250);
})();

/* 24.9.66: "Month by month" – tap a season, Milky Way or event cell and its story opens under the table, with an audited photo */
(function(){var W=window,D=document;var tb=D.querySelector('.dsr-year table');if(!tb)return;
var MF=['January','February','March','April','May','June','July','August','September','October','November','December'];
var box=tb.closest('.dsr-year'),pt=D.querySelector('[data-la][data-lo]'),la=pt?+pt.dataset.la:null,lo=pt?+pt.dataset.lo:null;
var name=((D.querySelector('main h1')||D.querySelector('h1')||{}).textContent||'').trim();
var EV=null;function evs(){return EV||(EV=fetch('/water/events.json').then(function(r){return r.json()}).then(function(j){return j.e||[]}).catch(function(){return[]}))}
function E(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function photo(el,q,pla,plo){var go=function(){if(!W.dmTourPhoto)return;W.dmTourPhoto(q,700,(pla!=null?(+pla).toFixed(4)+'|'+(+plo).toFixed(4):'')).then(function(v){if(v&&v.src){el.style.backgroundImage='url("'+v.src.replace(/"/g,'')+'")';el.classList.add('ph');el.querySelector('.dsrYc').textContent=v.by?('Photo: '+v.by+(v.lic?' · '+v.lic:'')):''}}).catch(function(){})};
 if(W.dmTourPhoto)return go();var s=D.getElementById('dmTourJs');if(!s){s=D.createElement('script');s.id='dmTourJs';s.src='/dm-tour.js?v='+(W.DM_TOUR_V||'0');D.head.appendChild(s)}s.addEventListener('load',go)}
var pane=D.createElement('div');pane.className='dsrYD';pane.hidden=true;tb.parentNode.after(pane);
var when=(D.querySelector('.dsr-when p')||{}).textContent||'';
var cap=(box.textContent.match(/Events within \d+ km:([^.]*)/)||[])[1]||'';
function show(kind,mi,td){[].forEach.call(tb.querySelectorAll('td.sel'),function(x){x.classList.remove('sel')});td.classList.add('sel');pane.hidden=false;
 var m=MF[mi],h='',q=name,pla=la,plo=lo;
 if(kind==='y'){h='<h4>'+E(m)+': in season</h4><p>'+E(when||('This is one of the best months for '+name+'.'))+'</p>'}
 else if(kind==='mw'){h='<h4>'+E(m)+': the Milky Way</h4><p>In '+E(m)+' the bright core of the Milky Way rises high enough here to see with the naked eye on a clear, moonless night – best two hours after sunset, away from lights. Check the new-moon dates on the night-sky page and give your eyes 20 minutes to adapt.</p><p><a href="/night-sky">Night sky by the water →</a></p>';q='milky way night sky '+name.split(' ')[0]}
 else{var names=cap.split(';').map(function(x){var mm=x.match(/\s*(.+?)\s*\((\w+)\)/);return mm&&mm[2]===m?mm[1]:null}).filter(Boolean);
  h='<h4>'+E(m)+': events nearby</h4><div class="dsrYE">Loading …</div>';
  evs().then(function(L){var out=names.map(function(n){var e=L.filter(function(x){return x.n===n})[0];return e?'<p><b>'+E(e.n)+'</b> – '+E(e.town||'')+(e.usual?', '+E(e.usual):'')+(e.from?' ('+E(e.from)+(e.to&&e.to!==e.from?' to '+E(e.to):'')+')':'')+'. '+E(e.w||'')+(e.url?' <a href="'+E(e.url)+'" target="_blank" rel="noopener">Official site</a>':'')+' <a href="/events#ev-'+E(e.id)+'">All water events</a></p>':'<p><b>'+E(n)+'</b></p>'}).join('');
   var d=pane.querySelector('.dsrYE');if(d)d.innerHTML=out||'<p>No event listed for this month.</p>';
   var e0=L.filter(function(x){return x.n===names[0]})[0];if(e0)photo(pane.querySelector('.dsrYP'),e0.n,e0.la,e0.lo)});q=null}
 pane.innerHTML='<div class="dsrYP"><span class="dsrYc"></span></div><div class="dsrYT">'+h+'</div><button type="button" class="dsrYX" aria-label="Close">×</button>';
 pane.querySelector('.dsrYX').onclick=function(){pane.hidden=true;td.classList.remove('sel')};
 if(q)photo(pane.querySelector('.dsrYP'),q,pla,plo)}
[].forEach.call(tb.querySelectorAll('tbody tr'),function(tr,mi){[].forEach.call(tr.querySelectorAll('td'),function(td){var k=td.classList.contains('y')?'y':td.classList.contains('mw')?'mw':td.classList.contains('ev')?'ev':null;if(!k)return;
 td.setAttribute('role','button');td.tabIndex=0;td.title='Tap for the details';td.addEventListener('click',function(){show(k,mi,td)});td.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();show(k,mi,td)}})})});
})();

/* 24.9.66: share anything – every card and every page gets a share button: a picture card (photo, title, teaser, DipMapper)
   goes straight into WhatsApp or any app on phones (Web Share with the image), with the link and a short teaser; on PC
   WhatsApp Web, e-mail, copy link or download the picture. */
(function(){var W=window,D=document;
function E(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function ic(i){return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-'+i+'"/></svg>'}
function teaser(el){var ps=[].slice.call(el.querySelectorAll('p')).map(function(p){return p.textContent.trim()}).filter(function(t){return t.length>50&&!/Photo:|©|ODbL|licen/i.test(t)});var t=ps[0]||((D.querySelector('meta[name="description"]')||{}).content||'');return t.length>220?t.slice(0,217).replace(/\s+\S*$/,'')+' …':t}
function img(el){var i=el.querySelector('img[src^="https://upload.wikimedia.org"],img[src*="commons.wikimedia.org"]');if(i)return i.currentSrc||i.src;var b=el.querySelector('.ph,[style*="background-image"]');if(b){var m=/url\("?([^")]+)"?\)/.exec(b.style.backgroundImage||'');if(m)return m[1]}return null}
function wrap(g,t,x,y,w,lh,max){var ws=t.split(' '),l='',n=0;for(var i=0;i<ws.length;i++){var tt=l?l+' '+ws[i]:ws[i];if(g.measureText(tt).width>w&&l){g.fillText(l,x,y+n*lh);n++;l=ws[i];if(n>=max-1){var rest=ws.slice(i).join(' ');while(g.measureText(rest+' …').width>w&&rest.length)rest=rest.slice(0,-1);g.fillText(rest+(i<ws.length-1?' …':''),x,y+n*lh);return n+1}}else l=tt}if(l){g.fillText(l,x,y+n*lh);n++}return n}
function card(title,kind,text,src){return new Promise(function(res){var c=D.createElement('canvas'),Wd=1080,H=1350;c.width=Wd;c.height=H;var g=c.getContext('2d');
 var grd=g.createLinearGradient(0,0,0,H);grd.addColorStop(0,'#053b46');grd.addColorStop(1,'#0b6e7f');g.fillStyle=grd;g.fillRect(0,0,Wd,H);
 function rest(){g.fillStyle='rgba(5,59,70,.0)';var y=830;g.fillStyle='#7fe0d3';g.font='800 30px Manrope, system-ui, sans-serif';g.fillText((kind||'DipMapper').toUpperCase().slice(0,40),60,y);
  g.fillStyle='#fff';g.font='800 64px Manrope, system-ui, sans-serif';var n=wrap(g,title,60,y+80,960,74,3);g.font='500 34px Manrope, system-ui, sans-serif';g.fillStyle='#e3f4f1';wrap(g,text||'',60,y+80+n*74+24,960,46,4);
  g.fillStyle='#fff';g.font='800 36px Manrope, system-ui, sans-serif';g.fillText('dipmapper.com',60,H-60);c.toBlob(function(b){res(b)},'image/jpeg',.88)}
 if(!src){rest();return}var im=new Image();im.crossOrigin='anonymous';im.onload=function(){var r=Math.max(Wd/im.width,780/im.height),w=im.width*r,h=im.height*r;try{g.drawImage(im,(Wd-w)/2,(780-h)/2,w,h)}catch(e){}var sh=g.createLinearGradient(0,600,0,800);sh.addColorStop(0,'rgba(5,59,70,0)');sh.addColorStop(1,'rgba(5,59,70,1)');g.fillStyle=sh;g.fillRect(0,600,Wd,200);rest()};im.onerror=rest;im.src=src.replace(/\/(\d+)px-/,'/1080px-')})}
function share(el,url){var title=((el.querySelector('h1,h2,h3')||{}).textContent||D.title).replace(/\s+/g,' ').trim().replace(/ \| DipMapper$/,''),kind=((el.querySelector('small.kind,.kind,.eyebrow,.hlK')||{}).textContent||'').trim(),text=teaser(el),src=img(el)||(D.querySelector('.thero img,.dmPH img')||{}).src;
 var msg='🌊 '+title+(text?'\n'+text:'')+'\n'+url;
 card(title,kind,text,src).then(function(blob){var f=blob&&W.File?new File([blob],'dipmapper-'+title.toLowerCase().replace(/[^a-z0-9]+/g,'-').slice(0,40)+'.jpg',{type:'image/jpeg'}):null;
  if(f&&navigator.canShare&&navigator.canShare({files:[f]})){navigator.share({files:[f],text:msg,title:title}).catch(function(){});return}
  if(navigator.share&&/Mobi|Android|iPhone/i.test(navigator.userAgent)){navigator.share({text:msg,url:url,title:title}).catch(function(){});return}
  menu(el,msg,url,title,blob)})}
/* 25.2.1: more places to share – each opens the network's own share page with the text and link filled in; Instagram and TikTok take the picture card via the phone's share sheet */
function SOC(msg,url,title){var u=encodeURIComponent(url),t=encodeURIComponent(title),m=encodeURIComponent(msg),og=(D.querySelector('meta[property="og:image"]')||{}).content||'';
 var L=[['Telegram','#229ED9','https://t.me/share/url?url='+u+'&text='+t],['Facebook','#1877F2','https://www.facebook.com/sharer/sharer.php?u='+u],['X','#111','https://x.com/intent/post?text='+t+'&url='+u],['LinkedIn','#0A66C2','https://www.linkedin.com/sharing/share-offsite/?url='+u],['Pinterest','#E60023','https://www.pinterest.com/pin/create/button/?url='+u+'&description='+t+(og?'&media='+encodeURIComponent(og):'')],['Reddit','#FF4500','https://www.reddit.com/submit?url='+u+'&title='+t],['Threads','#111','https://www.threads.net/intent/post?text='+m]];
 return L.map(function(x){return '<a class="soc" target="_blank" rel="noopener" style="--b:'+x[1]+'" href="'+x[2]+'"><i aria-hidden="true">'+x[0].charAt(0)+'</i> '+x[0]+'</a>'}).join('')}
function menu(el,msg,url,title,blob){var m=D.getElementById('dmShM');if(m)m.remove();m=D.createElement('div');m.id='dmShM';m.className='dmShM';m.setAttribute('role','dialog');m.setAttribute('aria-label','Share');
 var bu=blob?URL.createObjectURL(blob):null;
 m.innerHTML='<p><b>Share “'+E(title.slice(0,60))+'”</b></p>'+(bu?'<img src="'+bu+'" alt="Picture card for sharing">':'')+'<div><a target="_blank" rel="noopener" href="https://wa.me/?text='+encodeURIComponent(msg)+'">'+ic('whatsapp')+' WhatsApp</a>'+SOC(msg,url,title)+'<a href="mailto:?subject='+encodeURIComponent(title+' – DipMapper')+'&body='+encodeURIComponent(msg)+'">'+ic('mail')+' E-mail</a><button type="button" class="c">'+ic('link')+' Copy link</button>'+(bu?'<a download="dipmapper-share.jpg" href="'+bu+'">'+ic('camera')+' Picture</a>':'')+'</div><button type="button" class="x" aria-label="Close">×</button>';
 D.body.appendChild(m);m.querySelector('.x').onclick=function(){m.remove()};m.querySelector('.c').onclick=function(){(navigator.clipboard?navigator.clipboard.writeText(url):Promise.reject()).then(function(){m.querySelector('.c').innerHTML=ic('check')+' Copied'}).catch(function(){prompt('Copy the link',url)})}}
function add(el,url){if(el.querySelector('.dmShB'))return;var b=D.createElement('button');b.type='button';b.className='dmShB';b.setAttribute('aria-label','Share');b.innerHTML=ic('share')+'<span>Share</span>';b.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();share(el,url)});var at=el.querySelector('.dsrTrip,.dmTrip,.links,.mrL,.enL,.tpAct')||null;if(at&&at.parentNode===el)at.after(b);else el.appendChild(b)}
function scan(){var base=location.origin+location.pathname;
 [].forEach.call(D.querySelectorAll('article.hlC,article.enC,article.mrC,article.cuS,article.evC,article.atC,.xc'),function(el){var id=el.id||(el.querySelector('[id]')||{}).id;var a=el.querySelector('h3 a,h2 a');add(el,a&&a.getAttribute('href')&&a.getAttribute('href').charAt(0)==='/'?location.origin+a.getAttribute('href'):base+(id?'#'+id:''))});
 var h=D.querySelector('.thero .wrap,main h1');if(h&&!D.querySelector('.dmShPage')){var host=h.closest('.wrap')||h.parentNode;var b=D.createElement('button');b.type='button';b.className='dmShB dmShPage';b.innerHTML=ic('share')+'<span>Share this page</span>';b.onclick=function(){share(D.querySelector('main')||D.body,base)};host.appendChild(b)}}
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',scan);else scan();setTimeout(scan,2500);W.dmShareEl=share;
})();

/* 24.9.67: any place card on any page opens as a map card (photo, map, details, route, save, share) – tap the card itself */
(function(){var W=window,D=document;
var SEL='ul.hrL>li,article.hlC,article.mrC,article.enC,article.cuS,article.evC,article.atC,article.tpC,li.enMini,.dmChR p';
D.addEventListener('click',function(e){var t=e.target;if(!t.closest||t.closest('a,button,input,select,textarea,label,summary,.dmShM,.maplibregl-map'))return;
 var c=t.closest(SEL);if(!c||!W.dmPreviewOpen)return;
 var g=c.matches('[data-la]')?c:c.querySelector('[data-la][data-lo]');var la=g?+g.dataset.la:NaN,lo=g?+g.dataset.lo:NaN;if(!isFinite(la)||!isFinite(lo))return;
 var n=((c.querySelector('h2,h3,b')||{}).textContent||'').replace(/\s+/g,' ').trim();if(!n)return;
 var k=((c.querySelector('small.kind,.kind,.hlK,.enFlag')||{}).textContent||'').replace(/\s+/g,' ').trim();
 var a=c.querySelector('h2 a[href^="/"],h3 a[href^="/"]'),u=a?a.getAttribute('href'):(c.id?location.pathname+'#'+c.id:'');
 var w=[].slice.call(c.querySelectorAll('p,li')).map(function(x){return x.textContent.replace(/\s+/g,' ').trim()}).filter(function(x){return x.length>50&&!/Photo:|©|ODbL/.test(x)})[0]||'';
 e.preventDefault();W.dmPreviewOpen({n:n,a:k,la:la,lo:lo,u:u,w:w,d:w})},false);
var st=D.createElement('style');st.textContent=SEL.split(',').map(function(s){return s+'[data-la],'+s+':has([data-la])'}).join(',')+'{cursor:pointer}';D.head.appendChild(st);
})();

/* 24.9.70: the live-map panel stays simple – search, activity and location first; radius and sort open on demand */
(function(){var D=document;function go(){var pad=D.querySelector('aside.panel>.pad'),r=D.getElementById('dmRadius'),c=pad&&pad.querySelector(':scope>.controls'),ab=D.getElementById('dmActBar');if(!pad||!r||!ab||pad.querySelector('.dmOpt'))return;
var d=D.createElement('details');d.className='dmOpt';var s=D.createElement('summary');d.appendChild(s);
function lab(){var b=r.querySelector('[aria-pressed="true"],.on,.active,[aria-checked="true"]'),sels=c?c.querySelectorAll('select'):[],sel=sels[sels.length-1];s.innerHTML='<b>Options</b><span>'+(b?b.textContent.replace(/\s+/g,' ').trim():'Radius')+(sel&&sel.selectedIndex>=0?' · '+sel.options[sel.selectedIndex].text:'')+'</span>'}
ab.after(d);d.appendChild(r);if(c)d.appendChild(c);lab();d.addEventListener('click',function(){setTimeout(lab,60)});d.addEventListener('change',function(){setTimeout(lab,60)});setInterval(lab,2000)}
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',function(){setTimeout(go,300)});else setTimeout(go,300)})();

/* 24.9.70: Things to do opens with the map; the filters sit right under it, locked to it */
(function(){var D=document;function go(){var t=D.querySelector('.xtools'),m=D.querySelector('.xmapw'),c=m&&m.nextElementSibling;if(!t||!c||c.contains(t))return;t.classList.add('xtoolsM');c.insertBefore(t,c.firstChild)}
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',go);else go()})();
/* 24.9.70: on phones the activity filter folds into one line ("Activity: All") and opens on tap */
(function(){var D=document;function go(){var c=D.querySelector('.xtools .xchips');if(!c||c.parentNode.tagName==='DETAILS')return;var d=D.createElement('details');d.className='xchD';var s=D.createElement('summary');d.appendChild(s);c.parentNode.insertBefore(d,c);d.appendChild(c);
function lab(){var on=c.querySelector('.on,[aria-pressed="true"]');s.innerHTML='<b>Activity</b><span>'+(on?on.textContent.trim():'All')+'</span>'}lab();c.addEventListener('click',function(){setTimeout(function(){lab();if(innerWidth<761)d.open=false},50)});if(innerWidth>760)d.open=true;addEventListener('resize',function(){if(innerWidth>760)d.open=true})}
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',go);else go()})();
/* 24.9.70: the place-type switch sits right beside the map it filters (wide screens), not at the window edge */
(function(){var D=document,W=window;function go(){var s=D.querySelector('.dmPlSw'),g=D.querySelector('.dmTabMap .dxGrid');if(!s||!g)return;
 if(W.innerWidth>=1280){if(s.parentNode!==g){s.__home=s.__home||{p:s.parentNode,n:s.nextSibling};g.insertBefore(s,g.firstChild);g.classList.add('dxGridSw')}}
 else if(s.__home&&s.parentNode===g){s.__home.p.insertBefore(s,s.__home.n);g.classList.remove('dxGridSw')}}
 if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',go);else go();W.addEventListener('load',function(){setTimeout(go,300)});W.addEventListener('resize',go);D.addEventListener('dm:tm-ready',function(){setTimeout(go,0)});function poll(){var n=0,iv=setInterval(function(){go();if(++n>40||D.querySelector('.dxGridSw'))clearInterval(iv)},300)}poll();D.addEventListener('dm:swap',poll)})();
/* 24.9.70: a live section that found nothing does not keep its space – after 15 s, a box that still only says "Loading …" folds away */
(function(){var D=document;setTimeout(function(){[].forEach.call(D.querySelectorAll('main section.dmKG,main section.dmBio,main section.dmDip,main section.dmSee,main .btl'),function(s){var t=s.textContent.replace(/\s+/g,' ');if(/Loading[^.]*…|Loading[^.]*\.\.\./.test(t)&&t.length<260)s.style.display='none'})},15000)})();

/* 24.9.76 rich lists – any list of links to our place pages becomes a list worth reading: a map of all its places
   (tap a pin or hover a card), a photo of each place (or the place from space), flag and country, what it is,
   the twelve-month season with the current month marked, the distance from this page's place and a teaser.
   The original links stay in the page for search engines; visitors see the rich version. */
(function(){var W=window,D=document,IDX=null,MO=new Date().getMonth();
function idx(){return IDX||(IDX=fetch('/sx/links.json').then(function(r){return r.json()}).catch(function(){return{}}))}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function norm(h){try{var u=new URL(h,location.href);if(u.origin!==location.origin)return'';return u.pathname.replace(/\.html$/,'').replace(/\/$/,'')}catch(e){return''}}
function km(a,b,c,d){var R=6371,x=(c-a)*Math.PI/180,y=(d-b)*Math.PI/180,s=Math.sin(x/2)*Math.sin(x/2)+Math.cos(a*Math.PI/180)*Math.cos(c*Math.PI/180)*Math.sin(y/2)*Math.sin(y/2);return 2*R*Math.asin(Math.sqrt(s))}
var CN=null;try{CN=new Intl.DisplayNames(['en'],{type:'region'})}catch(e){}
function cname(cc){try{return cc&&CN?CN.of(cc):cc}catch(e){return cc}}
function here(){var e=D.querySelector('main [data-la][data-lo]');if(!e||e.closest('li,ol,ul,.mini'))return null;/* 25.1.2: a list item is not the page's own place – list pages show no distance instead of 0.0 km */var a=+e.getAttribute('data-la'),b=+e.getAttribute('data-lo');return isFinite(a)&&isFinite(b)&&(a||b)?[a,b]:null}
function rico(k,n){var t=(String(k||'')+' '+String(n||'')).toLowerCase();return /whale|orca|dolphin/.test(t)?'whale':/shark/.test(t)?'shark':/manta|ray|fish|sardine|cichlid|salmon|trout/.test(t)?'fish':/div|snorkel|reef|coral/.test(t)?'mask':'wave'}
function sat(la,lo){var z=11,n=Math.pow(2,z),x=Math.floor((lo+180)/360*n),r=la*Math.PI/180,y=Math.floor((1-Math.log(Math.tan(r)+1/Math.cos(r))/Math.PI)/2*n);return'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/'+z+'/'+y+'/'+x+'.jpg'}
function strip(m){if(!m)return'';var h='';for(var i=0;i<12;i++)h+='<i class="'+((m>>i)&1?'on':'')+(i===MO?' now':'')+'">'+'JFMAMJJASOND'[i]+'</i>';return'<span class="dmRLs" title="Season">'+h+'</span>'}
var ML='/vendor/maplibre-gl@4.7.1/maplibre-gl',mlq=null;
function loadML(cb){if(W.maplibregl)return cb();if(mlq){mlq.push(cb);return}mlq=[cb];var l=D.createElement('link');l.rel='stylesheet';l.href=ML+'.css';D.head.appendChild(l);var s=D.createElement('script');s.src=ML+'.js';s.onload=function(){var q=mlq;mlq=null;q.forEach(function(f){f()})};s.onerror=function(){var q=mlq;mlq=null;q.forEach(function(f){f(1)})};D.head.appendChild(s)}
function photos(box,items){function go(P){items.slice(0,24).forEach(function(it,i){var im=box.querySelector('[data-i="'+i+'"] .dmRLp img');if(!im||!P)return;P(it.n,640,it.la.toFixed(4)+'|'+it.lo.toFixed(4)).then(function(v){if(v&&v.src){im.onload=function(){im.hidden=false};im.src=v.src;im.classList.add('ph');var c=im.parentNode.querySelector('small');if(c&&v.by){c.textContent=v.by+' · '+(v.lic||'');c.hidden=false}}}).catch(function(){})})}
 if(W.dmTourPhoto)return go(W.dmTourPhoto);var s=D.getElementById('dmTourJs');if(!s){s=D.createElement('script');s.id='dmTourJs';s.src='/dm-tour.js?v='+(W.DM_TOUR_V||'0');D.head.appendChild(s)}var t0=Date.now(),iv=setInterval(function(){if(W.dmTourPhoto||Date.now()-t0>9000){clearInterval(iv);if(W.dmTourPhoto)go(W.dmTourPhoto)}},200)}
function build(list,links,I){var me=here(),items=[];var self=location.pathname.replace(/\.html$/,'').replace(/\/$/,'');links.forEach(function(a){var u=norm(a.getAttribute('href')),r=I[u];if(!r||u===self)return;if(items.some(function(x){return x.k2===u}))return;items.push({k2:u,u:a.getAttribute('href'),n:r[0],la:r[1],lo:r[2],cc:r[3],k:r[4],m:r[5],w:r[6],d:me?km(me[0],me[1],r[1],r[2]):null})});
 if(items.length<3)return;var narrow=(list.parentNode.getBoundingClientRect().width||0)<600;var box=D.createElement('div');box.className='dmRL'+(narrow?' dmRLn1':'');
 box.innerHTML='<div class="dmRLmap" aria-hidden="true"></div><ol class="dmRLl">'+items.map(function(it,i){var c=it.cc;return'<li data-i="'+i+'"><a href="'+esc(it.u)+'"><span class="dmRLp"><svg class="ic dmRLi" aria-hidden="true"><use href="/icons.svg#i-'+rico(it.k,it.n)+'"/></svg><img alt="" loading="lazy" decoding="async" hidden><b class="dmRLn">'+(i+1)+'</b><small hidden></small></span><span class="dmRLb"><b>'+esc(it.n)+'</b><span class="dmRLm2">'+(c?'<img class="fl" src="/flags/'+c.toLowerCase()+'.png" width="18" height="13" alt=""> '+esc(cname(c))+' · ':'')+esc(it.k)+(it.d!=null?' · '+(it.d<10?it.d.toFixed(1):Math.round(it.d))+' km':'')+'</span>'+strip(it.m)+(it.w?'<span class="dmRLw">'+esc(it.w)+'</span>':'')+'</span></a></li>'}).join('')+'</ol>';
 list.parentNode.insertBefore(box,list);box.__src=list;list.classList.add('dmRLsrc');if(items.length>24){var lis=box.querySelectorAll('.dmRLl>li');for(var q=24;q<lis.length;q++)lis[q].hidden=true;var mb=D.createElement('button');mb.type='button';mb.className='dmRLmore';mb.textContent='Show all '+items.length;mb.onclick=function(){[].forEach.call(lis,function(x){x.hidden=false});mb.remove()};box.querySelector('.dmRLl').after(mb)}
 var mapEl=box.querySelector('.dmRLmap');if(narrow){mapEl.remove();photos(box,items);return}var io=new IntersectionObserver(function(es){if(!es.some(function(e){return e.isIntersecting}))return;io.disconnect();
  loadML(function(err){if(err||!W.maplibregl){mapEl.remove();return}try{var m=new maplibregl.Map({container:mapEl,style:'https://tiles.openfreemap.org/styles/liberty',center:[items[0].lo,items[0].la],zoom:3,attributionControl:{compact:true},cooperativeGestures:true,dragRotate:false});var b=new maplibregl.LngLatBounds();
   items.forEach(function(it,i){b.extend([it.lo,it.la]);var e=D.createElement('a');e.className='dmRLpin';e.href=it.u;e.textContent=i+1;e.title=it.n;new maplibregl.Marker({element:e}).setLngLat([it.lo,it.la]).addTo(m)});
   if(me)b.extend([me[1],me[0]]);m.fitBounds(b,{padding:40,maxZoom:11,duration:0});
   box.querySelectorAll('.dmRLl li').forEach(function(li){li.addEventListener('mouseenter',function(){var it=items[+li.dataset.i];try{m.easeTo({center:[it.lo,it.la],zoom:Math.max(m.getZoom(),9),duration:600})}catch(e){}});});
   box.addEventListener('mouseleave',function(){try{m.fitBounds(b,{padding:40,maxZoom:11,duration:700})}catch(e){}})}catch(e){mapEl.remove()}})},{rootMargin:'300px'});io.observe(mapEl);
 photos(box,items)}
function scan(){idx().then(function(I){if(!I)return;[].forEach.call(D.querySelectorAll('.dmRL'),function(b){if(b.__src&&!b.__src.isConnected)b.remove()});[].forEach.call(D.querySelectorAll('main ul,main ol'),function(l){if(l.__rl||!l.offsetParent||l.closest('nav,header,footer,.dmMenu,.dxList,.dmTabMap,.dmRL,.tmBar,aside,.dmPv,.dsr,.dmOnt,.dmBtl,.dmStart,.xc,.t63Toc'))return;l.__rl=1;var a=[].slice.call(l.querySelectorAll(':scope>li>a[href],:scope>li>span a[href],:scope>li>.dmLCt>a[href]'));if(a.length<3)return;var hit=a.filter(function(x){return I[norm(x.getAttribute('href'))]}).length;if(hit>=3&&hit>=a.length*.6&&l.getBoundingClientRect().width>=280)build(l,a,I)})})}
var st=0;function later(){clearTimeout(st);st=setTimeout(scan,350)}D.addEventListener('click',later,true);[2000,4500,8000,13000].forEach(function(t){setTimeout(scan,t)});if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',function(){setTimeout(scan,600)});else setTimeout(scan,600)})();

/* 24.9.76: a live check that cannot answer (offline source, blocked request) never leaves "Checking …" or "Loading …" on screen */
(function(){var D=document;setTimeout(function(){[].forEach.call(D.querySelectorAll('main span,main small,main p,main i,main em,main div'),function(e){if(e.children.length>2)return;var t=(e.textContent||'').trim();if(/^(…\s*)?(Checking today|Loading the forecast|Loading the 7-day sea forecast|Loading the map|Loading|Checking wind, water, daylight and opening hours)\s*(…|\.\.\.)?$/.test(t))e.style.display='none'})},10000)})();

/* 24.9.78 "Combine it with" everywhere: every pairing gets a picture (satellite view first, a photo when one is found) and
   the list gets a mini map with numbered pins – this place in orange, the pairings numbered as in the list. */
(function(W,D){function E(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function sat(la,lo){var z=13,n=Math.pow(2,z),x=Math.floor((+lo+180)/360*n),r=la*Math.PI/180,y=Math.floor((1-Math.log(Math.tan(r)+1/Math.cos(r))/Math.PI)/2*n);return'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/'+z+'/'+y+'/'+x+'.jpg'}
var MLQ=null;function loadML(cb){if(W.maplibregl)return cb();if(!MLQ){MLQ=[];var l=D.createElement('link');l.rel='stylesheet';l.href='/vendor/maplibre-gl@4.7.1/maplibre-gl.css';D.head.appendChild(l);var s=D.createElement('script');s.src='/vendor/maplibre-gl@4.7.1/maplibre-gl.js';s.onload=function(){MLQ.forEach(function(f){f()});MLQ=[]};s.onerror=function(){MLQ.forEach(function(f){f(1)});MLQ=[]};D.head.appendChild(s)}MLQ.push(cb)}
function photo(el,q,la,lo){var go=function(){if(W.dmTourPhoto)W.dmTourPhoto(q,300,(+la).toFixed(4)+'|'+(+lo).toFixed(4)).then(function(v){if(v&&v.src)el.style.backgroundImage='url("'+v.src.replace(/"/g,'')+'")'}).catch(function(){})};if(W.dmTourPhoto)return go();var s=D.getElementById('dmTourJs');if(!s){s=D.createElement('script');s.id='dmTourJs';s.src='/dm-tour.js';D.head.appendChild(s)}s.addEventListener('load',go)}
function up(ul){if(ul.__dsr)return;ul.__dsr=1;var bt=ul.parentNode&&ul.parentNode.querySelector('.dsrTrip'),it=[];try{it=JSON.parse(bt.getAttribute('data-trip-items'))}catch(e){return}if(!it||it.length<2)return;var me=it[0],L=it.slice(1);
var lis=[].slice.call(ul.children);lis.forEach(function(li,i){var p=L[i];if(!p||li.querySelector('.dsrPh'))return;var ph=D.createElement('span');ph.className='dsrPh';ph.style.backgroundImage='url("'+sat(p[2],p[3])+'")';ph.innerHTML='<b>'+(i+1)+'</b>';li.insertBefore(ph,li.firstChild);li.classList.add('dsrLi');photo(ph,p[0],p[2],p[3])});
var mp=D.createElement('div');mp.className='dsrMap';mp.setAttribute('aria-label','Map: '+me[0]+' and what to combine it with');ul.parentNode.insertBefore(mp,ul);ul.parentNode.classList.add('dsrCmb');
var io=new IntersectionObserver(function(es){if(!es.some(function(e){return e.isIntersecting}))return;io.disconnect();loadML(function(err){if(err||!W.maplibregl){mp.remove();return}try{var m=new maplibregl.Map({container:mp,style:'https://tiles.openfreemap.org/styles/liberty',center:[me[3],me[2]],zoom:9,attributionControl:{compact:true},cooperativeGestures:true,dragRotate:false}),b=new maplibregl.LngLatBounds();
var h=D.createElement('span');h.className='dsrPin dsrMe';h.title=me[0];new maplibregl.Marker({element:h}).setLngLat([me[3],me[2]]).addTo(m);b.extend([me[3],me[2]]);
L.forEach(function(p,i){var e=D.createElement('a');e.className='dsrPin';e.textContent=i+1;e.title=p[0];if(p[1])e.href=p[1];new maplibregl.Marker({element:e}).setLngLat([p[3],p[2]]).addTo(m);b.extend([p[3],p[2]])});
m.fitBounds(b,{padding:44,maxZoom:12,duration:0});lis.forEach(function(li,i){var p=L[i];if(!p)return;li.addEventListener('mouseenter',function(){try{m.easeTo({center:[p[3],p[2]],zoom:Math.max(m.getZoom(),11),duration:600})}catch(e){}})});ul.addEventListener('mouseleave',function(){try{m.fitBounds(b,{padding:44,maxZoom:12,duration:700})}catch(e){}})}catch(e){mp.remove()}})},{rootMargin:'300px'});io.observe(mp)}
function scan(){[].forEach.call(D.querySelectorAll('ul.dsrL'),up)}
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',scan);else scan();setTimeout(scan,2500)})(window,document);

/* 24.9.78 directory cards use their full width: the text on the left, the place itself on the right – the satellite view
   centred on it at once, replaced by a photo of the place when one is found. No empty half-card any more. */
(function(W,D){function tile(la,lo,z){var n=Math.pow(2,z),x=(lo+180)/360*n,r=la*Math.PI/180,y=(1-Math.log(Math.tan(r)+1/Math.cos(r))/Math.PI)/2*n;return{x:x,y:y,n:n}}
function satHtml(la,lo){var z=15,t=tile(la,lo,z),tx=Math.floor(t.x),ty=Math.floor(t.y),fx=(t.x-tx)*256,fy=(t.y-ty)*256,h='';for(var dy=-1;dy<=1;dy++)for(var dx=-1;dx<=1;dx++)h+='<img src="https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/'+z+'/'+((ty+dy+t.n)%t.n)+'/'+((tx+dx+t.n)%t.n)+'.jpg" alt="" loading="lazy" decoding="async" style="position:absolute;width:256px;height:256px;left:'+((dx+1)*256)+'px;top:'+((dy+1)*256)+'px">';
return'<div class="g3Sat"><div class="g3SatT" style="transform:translate(calc(-'+Math.round(256+fx)+'px + 50%),calc(-'+Math.round(256+fy)+'px + 50%))">'+h+'</div><i class="g3SatP"></i><a class="g3SatC" href="https://s2maps.eu" target="_blank" rel="noopener">Sentinel-2 cloudless 2016 by EOX (Copernicus Sentinel data 2016 &amp; 2017) · CC BY 4.0</a></div>'}
function photo(el,q,la,lo){var go=function(){if(W.dmTourPhoto)W.dmTourPhoto(q,700,la.toFixed(4)+'|'+lo.toFixed(4)).then(function(v){if(!v||!v.src)return;var f=D.createElement('div');f.className='cuPh';f.style.backgroundImage='url("'+v.src.replace(/"/g,'')+'")';if(v.by){var c=D.createElement('small');c.textContent='Photo: '+v.by+(v.lic?' · '+v.lic:'');f.appendChild(c)}el.insertBefore(f,el.firstChild);el.classList.add('hasPh')}).catch(function(){})};if(W.dmTourPhoto)return go();var s=D.getElementById('dmTourJs');if(!s){s=D.createElement('script');s.id='dmTourJs';s.src='/dm-tour.js';D.head.appendChild(s)}s.addEventListener('load',go)}
function up(a){if(a.__cu)return;var la=+a.dataset.la,lo=+a.dataset.lo;if(!isFinite(la)||!isFinite(lo)||(!la&&!lo))return;a.__cu=1;var s=D.createElement('aside');s.className='cuSide';s.innerHTML=satHtml(la,lo);a.appendChild(s);a.classList.add('cuWide');
var io=new IntersectionObserver(function(es){if(!es.some(function(e){return e.isIntersecting}))return;io.disconnect();var h=a.querySelector('h2');photo(s,(h?h.textContent.replace(/^#\d+/,''):'').trim(),la,lo)},{rootMargin:'400px'});io.observe(s)}
function scan(){[].forEach.call(D.querySelectorAll('article.cuS[data-la]'),up)}
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',scan);else scan();setTimeout(scan,2000)})(window,document);

/* 24.9.78 fish pages: where the fish lives (GBIF occurrence records, CC BY 4.0), the countries of our fishing guides with
   their rules, and whether it is in season right now – beside the story, not below it. */
(function(W,D){var MN=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];function E(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function span(a){if(!a.length)return'';if(a.length>=12)return'all year';var s=a.slice().sort(function(x,y){return x-y}),run=[],best=null;for(var i=0;i<s.length;i++){if(s.indexOf(((s[i]+10)%12)+1)<0){var j=s[i],k=0;while(s.indexOf(((j+k-1)%12)+1)>=0&&k<12)k++;run.push([j,k])}}run.sort(function(x,y){return y[1]-x[1]});var r=run[0]||[s[0],s.length];return MN[r[0]-1]+'–'+MN[(r[0]+r[1]-2)%12]}
var MLQ=null;function loadML(cb){if(W.maplibregl)return cb();if(!MLQ){MLQ=[];var l=D.createElement('link');l.rel='stylesheet';l.href='/vendor/maplibre-gl@4.7.1/maplibre-gl.css';D.head.appendChild(l);var s=D.createElement('script');s.src='/vendor/maplibre-gl@4.7.1/maplibre-gl.js';s.onload=function(){MLQ.forEach(function(f){f()});MLQ=[]};s.onerror=function(){MLQ.forEach(function(f){f(1)});MLQ=[]};D.head.appendChild(s)}MLQ.push(cb)}
function up(a){if(a.__fi)return;a.__fi=1;var sm=(a.dataset.s||'').split(',').filter(Boolean).map(Number),bm=(a.dataset.b||'').split(',').filter(Boolean).map(Number),pins=[];try{pins=JSON.parse(a.dataset.pins||'[]')}catch(e){}
var mo=new Date().getMonth()+1,on=sm.indexOf(mo)>=0,best=bm.indexOf(mo)>=0,next=null;if(!on&&sm.length){for(var k=1;k<=12;k++){var m=((mo+k-1)%12)+1;if(sm.indexOf(m)>=0){next=m;break}}}
var chip=sm.length?(on?'<p class="fiS on"><b>'+(best?'Best month now':'In season now')+'</b><span>Season '+E(span(sm))+(bm.length?' · best '+E(span(bm)):'')+'</span></p>':'<p class="fiS off"><b>Out of season now</b><span>The season opens in '+E(MN[next-1])+' ('+E(span(sm))+')</span></p>'):'';
var strip=sm.length?'<p class="fiMo" aria-label="Season by month">'+MN.map(function(m,i){var c=sm.indexOf(i+1)>=0?(bm.indexOf(i+1)>=0?'b':'s'):'';return'<i class="'+c+(i+1===mo?' now':'')+'">'+m[0]+'</i>'}).join('')+'</p>':'';
a.innerHTML=chip+strip+'<div class="fiM" role="img" aria-label="Where '+E(a.dataset.n)+' has been recorded"></div><p class="fiL"><i class="g"></i>Where it has been recorded (GBIF) <i class="p"></i>Our fishing guides – licences, closed seasons, size limits</p>'+(pins.length?'<p class="fiC">'+pins.map(function(p){return'<a href="'+E(p[3])+'">'+E(p[0].replace(/^the /,'').replace(/^./,function(c){return c.toUpperCase()}))+' – the rules</a>'}).join('')+'</p>':'');
var el=a.querySelector('.fiM'),io=new IntersectionObserver(function(es){if(!es.some(function(e){return e.isIntersecting}))return;io.disconnect();loadML(function(err){if(err||!W.maplibregl){el.remove();return}
var m;try{m=new maplibregl.Map({container:el,style:'https://tiles.openfreemap.org/styles/positron',center:[pins[0]?pins[0][2]:0,pins[0]?pins[0][1]:20],zoom:1,attributionControl:{compact:true},cooperativeGestures:true,dragRotate:false,renderWorldCopies:false})}catch(e){el.remove();return}
m.on('load',function(){fetch('https://api.gbif.org/v1/species/match?name='+encodeURIComponent(a.dataset.sci||a.dataset.n)).then(function(r){return r.json()}).then(function(j){var k=j&&(j.usageKey||j.speciesKey);if(!k)return;m.addSource('gbif',{type:'raster',tileSize:512,tiles:['https://api.gbif.org/v2/map/occurrence/density/{z}/{x}/{y}@2x.png?taxonKey='+k+'&bin=hex&hexPerTile=60&style=purpleYellow.poly&srs=EPSG:3857'],attribution:'Occurrences: <a href="https://www.gbif.org/species/'+k+'" target="_blank" rel="noopener">GBIF</a> (CC BY 4.0)'});m.addLayer({id:'gbif',type:'raster',source:'gbif',paint:{'raster-opacity':.75}})}).catch(function(){});
var b=new maplibregl.LngLatBounds();pins.forEach(function(p){var e=D.createElement('a');e.className='fiPin';e.href=p[3];e.title=p[0];new maplibregl.Marker({element:e}).setLngLat([p[2],p[1]]).addTo(m);b.extend([p[2],p[1]])});if(pins.length>1)m.fitBounds(b,{padding:50,maxZoom:4,duration:0});else if(pins.length)m.jumpTo({center:[pins[0][2],pins[0][1]],zoom:2.2})})})},{rootMargin:'300px'});io.observe(el)}
function scan(){[].forEach.call(D.querySelectorAll('aside.fiMap'),up)}if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',scan);else scan()})(window,document);

/* 24.9.78 (1) the Places switch (Beach towns · Fish & bars · Reef hotels · Islands) changes the page in place – same map
   frame, new places – instead of a full reload; back and forward work, and the address stays the real page.
   (2) a link to one place (#o-…, #id) always lands on that place: its tab opens, a collapsed list shows it, it is
   scrolled to the middle of the screen and lights up. */
(function(W,D){
function land(id){if(!id)return;var el=D.getElementById(decodeURIComponent(id));if(!el)return;
 var p=el.closest('[role=tabpanel]');if(p&&p.hidden){var b=D.querySelector('[role=tab][aria-controls="'+p.id+'"]');if(b)b.click()}
 for(var a=el;a&&a!==D.body;a=a.parentElement){if(a.hidden&&!a.matches('[role=tabpanel]'))a.hidden=false;if(a.tagName==='DETAILS')a.open=true}
 if(el.hidden)el.hidden=false;
 setTimeout(function(){el.scrollIntoView({block:'center',behavior:'smooth'});el.classList.add('dmHit');setTimeout(function(){el.classList.remove('dmHit')},2600)},350)}
function fromHash(){var h=location.hash.slice(1);if(h&&h.length<120&&!/^tab-/.test(h)){land(h);setTimeout(function(){land(h)},1800)}}
if(D.readyState==='complete')fromHash();else W.addEventListener('load',fromHash);W.addEventListener('hashchange',fromHash);
D.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href*="#"]');if(!a||e.defaultPrevented)return;var u=new URL(a.href,location.href);if(u.pathname===location.pathname&&u.hash){var t=D.getElementById(decodeURIComponent(u.hash.slice(1)));if(t){e.preventDefault();history.pushState(null,'',u.hash);land(u.hash.slice(1))}}});
var BUSY=0;function swap(url,push){if(BUSY)return;BUSY=1;var main=D.querySelector('main');if(!main){location.href=url;return}main.classList.add('dmSwapping');
 fetch(url).then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(t){var doc=new DOMParser().parseFromString(t,'text/html'),nm=doc.querySelector('main');if(!nm)throw 0;
  var keep=window.scrollY,ob=main.querySelector('.dmTabMap'),ot=ob?ob.getBoundingClientRect().top:null,om=ob&&ob._map,oh=om&&om.getContainer();D.documentElement.style.overflowAnchor='none';if(oh&&oh.parentNode)oh.parentNode.removeChild(oh);main.className=nm.className;main.innerHTML=nm.innerHTML;var nb=main.querySelector('.dmTabMap');if(nb&&om){nb._reuse=om;nb.__dmtm=1;try{W.dmTabMapNow&&W.dmTabMapNow(nb)}catch(e){}}D.title=doc.title;var oth=D.querySelector('section.thero'),nth=doc.querySelector('section.thero');if(oth&&nth&&!oth.contains(main)){var hh=oth.offsetHeight;var imp=D.importNode(nth,true);oth.parentNode.replaceChild(imp,oth);if(imp.offsetHeight<hh)imp.style.minHeight=hh+'px';try{W.dmHeroPhotos&&W.dmHeroPhotos()}catch(e){}}else{var hero=D.querySelector('section.thero h1'),nh=doc.querySelector('section.thero h1');if(hero&&nh)hero.textContent=nh.textContent}
  if(push)history.pushState({dmSwap:1},'',url);window.scrollTo(0,keep);var moved=0,mv=function(){moved=1};['wheel','touchstart','keydown'].forEach(function(ev){W.addEventListener(ev,mv,{once:true,passive:true})});var pin=function(){var x=main.querySelector('.dmTabMap');if(x&&ot!=null&&!moved){var d=x.getBoundingClientRect().top-ot;if(Math.abs(d)>2)window.scrollTo(0,window.scrollY+d)}};requestAnimationFrame(pin);[250,700,1500].forEach(function(t){setTimeout(pin,t)});setTimeout(function(){D.documentElement.style.overflowAnchor=''},1600);
  try{W.dmPlaceRun&&W.dmPlaceRun()}catch(e){}try{W.dmDiscoRun&&W.dmDiscoRun()}catch(e){}try{D.dispatchEvent(new Event('dm:swap'))}catch(e){}
  main.classList.remove('dmSwapping');BUSY=0}).catch(function(){BUSY=0;location.href=url})}
D.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('nav.dmPlSw a[href]');if(!a||e.metaKey||e.ctrlKey||e.shiftKey||a.target)return;var u=new URL(a.href,location.href);if(u.origin!==location.origin)return;e.preventDefault();
 [].forEach.call(a.parentNode.querySelectorAll('a'),function(x){x.classList.toggle('on',x===a);if(x===a)x.setAttribute('aria-current','page');else x.removeAttribute('aria-current')});swap(u.pathname,true)});
W.addEventListener('popstate',function(e){if(D.querySelector('nav.dmPlSw'))swap(location.pathname,false)});
})(window,document);

/* 25.0 – no standard pills anywhere: any rounded-end control (badge, chip, button) gets DipMapper's leaf shape, the same
   one the cards use – asymmetric corners, never a capsule. Round icon buttons stay round. */
(function(W,D){function un(root){[].forEach.call((root||D).querySelectorAll('main a,main button,main span,main label,main small,main b,main em,main i'),function(e){if(e.__lf)return;var r=e.getBoundingClientRect();if(r.height<14||r.height>56||r.width<r.height*1.5)return;var c=getComputedStyle(e),rd=parseFloat(c.borderTopLeftRadius);if(rd<r.height/2-1||parseFloat(c.borderBottomRightRadius)<r.height/2-1)return;if(c.backgroundColor==='rgba(0, 0, 0, 0)'&&c.borderTopStyle==='none'&&c.backgroundImage==='none')return;e.__lf=1;var k=Math.min(14,Math.round(r.height*.42));e.style.setProperty('border-radius',k+'px '+Math.max(3,Math.round(k/3.5))+'px','important')})}
function go(){un();setTimeout(un,1500);setTimeout(un,4000);setTimeout(un,9000)}if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',go);else go();D.addEventListener('dm:swap',go);D.addEventListener('click',function(){setTimeout(un,600)})})(window,document);

/* 25.0 a place page without a photo shows the place itself from space, not an empty icon box */
(function(W,D){function go(){var h=D.querySelector('main>.dmSpHero');if(!h||h.__sat)return;var bg=getComputedStyle(h).backgroundImage;if((bg&&bg!=='none'&&/url\(/.test(bg))||h.querySelector('img:not(.fl)'))return;var s=D.querySelector('[data-la][data-lo]');if(!s)return;var la=+s.dataset.la,lo=+s.dataset.lo;if(!isFinite(la)||!isFinite(lo)||(!la&&!lo))return;h.__sat=1;
var z=14,n=Math.pow(2,z),x=(lo+180)/360*n,r=la*Math.PI/180,y=(1-Math.log(Math.tan(r)+1/Math.cos(r))/Math.PI)/2*n,tx=Math.floor(x),ty=Math.floor(y),fx=(x-tx)*256,fy=(y-ty)*256,im='';for(var dy=-1;dy<=1;dy++)for(var dx=-2;dx<=2;dx++)im+='<img src="https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/'+z+'/'+((ty+dy+n)%n)+'/'+((tx+dx+n)%n)+'.jpg" alt="" loading="lazy" style="left:'+((dx+2)*256)+'px;top:'+((dy+1)*256)+'px">';
var w=D.createElement('div');w.className='g3Sat';w.innerHTML='<div class="g3SatT" style="width:1280px;transform:translate(calc(-'+Math.round(512+fx)+'px + 50%),calc(-'+Math.round(256+fy)+'px + 50%))">'+im+'</div><i class="g3SatP"></i><a class="g3SatC" href="https://s2maps.eu" target="_blank" rel="noopener">Sentinel-2 cloudless 2016 by EOX (Copernicus Sentinel data 2016 &amp; 2017) · CC BY 4.0</a>';[].forEach.call(h.children,function(c){c.style.display='none'});h.appendChild(w)}
W.addEventListener('load',function(){setTimeout(go,5000)})})(window,document);

/* 25.0.3 – chapter contents rail: open beside the text on wide screens, folded on phones; the section in view is marked */
(function(W,D){function go(){var T=[].slice.call(D.querySelectorAll('details.chToc'));if(!T.length)return;
 T.forEach(function(t){if(W.innerWidth>=1100)t.open=true;t.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#ch-"]');if(a&&W.innerWidth<1100)setTimeout(function(){t.open=false},50)})});
 if(!('IntersectionObserver' in W))return;var io=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;var id=e.target.id;T.forEach(function(t){[].forEach.call(t.querySelectorAll('a'),function(a){a.classList.toggle('on',a.getAttribute('href')==='#'+id)})})})},{rootMargin:'-20% 0px -70% 0px'});
 [].forEach.call(D.querySelectorAll('.chBody h3[id^="ch-"]'),function(h){io.observe(h)})}
 if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',go);else go()})(window,document);

/* 25.2.1: "Next 7 days at the water" on the How's-the-water card – live MET Norway forecast, best beach day marked */
(function(W,D){function go(){[].forEach.call(D.querySelectorAll('.twWk[data-la]:not([data-done])'),function(el){el.setAttribute('data-done','1');var la=+el.dataset.la,lo=+el.dataset.lo,R=el.querySelector('.twWkR');if(!isFinite(la)||!isFinite(lo)||!R)return;var off=Math.round(lo/15)*36e5;
function sym(c){c=String(c||'').replace(/_(day|night|polartwilight)$/,'');return/thunder/.test(c)?'⛈️':/snow|sleet/.test(c)?'🌨️':/heavyrain/.test(c)?'🌧️':/rain/.test(c)?'🌦️':/fog/.test(c)?'🌫️':/^cloudy/.test(c)?'☁️':/partly/.test(c)?'⛅':/fair/.test(c)?'🌤️':'☀️'}
fetch('https://api.met.no/weatherapi/locationforecast/2.0/compact?lat='+la.toFixed(3)+'&lon='+lo.toFixed(3)).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){var ts=(j.properties||{}).timeseries||[],D2={},order=[];ts.forEach(function(t){var ms=Date.parse(t.time)+off,k=new Date(ms).toISOString().slice(0,10),h=new Date(ms).getUTCHours(),d=D2[k];if(!d){d=D2[k]={k:k,tx:-99,rain:0,w:0,s:'',sh:99};order.push(k)}var i=(t.data.instant||{}).details||{};if(i.air_temperature!=null&&h>=8&&h<=20)d.tx=Math.max(d.tx,i.air_temperature);if(i.wind_speed!=null&&h>=8&&h<=20)d.w=Math.max(d.w,i.wind_speed*3.6);var n1=t.data.next_1_hours,n6=t.data.next_6_hours;if(n1&&n1.details)d.rain+=n1.details.precipitation_amount||0;else if(n6&&n6.details&&h%6===0&&!d['r'+h])d['r'+h]=1,d.rain+=n6.details.precipitation_amount||0;var sc=(n1||n6||{}).summary;if(sc&&Math.abs(h-13)<d.sh){d.sh=Math.abs(h-13);d.s=sc.symbol_code}});
var days=order.map(function(k){return D2[k]}).filter(function(d){return d.tx>-99}).slice(0,7);if(days.length<3)throw 0;var best=-1,bs=-1e9;days.forEach(function(d,i){d.q=d.tx>=22&&d.w<20&&d.rain<1?'g':d.tx>=17&&d.w<30&&d.rain<4?'a':'r';var v=d.tx-d.w/3-d.rain*2;if(v>bs){bs=v;best=i}});var today=new Date(Date.now()+off).toISOString().slice(0,10);
R.innerHTML=days.map(function(d,i){var nm=d.k===today?'Today':new Date(d.k+'T12:00:00Z').toLocaleDateString('en-GB',{weekday:'short',timeZone:'UTC'});return'<div class="twD '+d.q+(i===best&&d.q!=='r'?' best':'')+'" style="animation-delay:'+(i*60)+'ms" title="'+(d.q==='g'?'Warm, calm and dry':d.q==='a'?'Mixed: check wind and rain':'Cool, windy or wet')+'">'+(i===best&&d.q!=='r'?'<em>Best</em>':'')+'<span>'+nm+'</span><i>'+sym(d.s)+'</i><b>'+Math.round(d.tx)+'°</b><small>'+Math.round(d.w)+' km/h</small><small>'+(d.rain>=0.5?d.rain.toFixed(d.rain<10?1:0)+' mm':'dry')+'</small></div>'}).join('')+'<p class="twWkS">Air temperature by day, wind, rain · green = warm, calm and dry · forecast: MET Norway (CC BY 4.0), live</p>'}).catch(function(){var l=R.querySelector('.twWkL');if(l)l.textContent='The forecast is not reachable right now – no figures rather than guesses.'})})}
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',go);else go()})(window,document);
