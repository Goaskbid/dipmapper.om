/*! DipMapper (c) 2026 Torsten Sauter. All rights reserved. dipmapper.com/terms */
/* Tabs for long pages: the sections are grouped under a few clear tabs (Overview, Today, Rules, Eat & drink …).
   Everything stays in the page for search engines and without JavaScript; links to a section open its tab. */
(function (W, D) {
  'use strict';
  var P = location.pathname, KIND = /^\/waters\/./.test(P) ? 'water' : /^\/fish\/./.test(P) ? 'fish' : /^\/(p\/)?pick-/.test(P) ? 'pick' : /^\/town-/.test(P) ? 'town' : /^\/fishing$|^\/fishing\.html$/.test(P) ? 'fishing' : /^\/fishing-/.test(P) ? 'fcountry' : '';
  if (!KIND) return;
  // keyword → tab; first match wins. Overview collects everything before the first heading and anything unmatched.
  var R = {
    water: [[/today|wind|weather/i, 'Weather'], [/rule|licen|closed|scope|restriction|checked against|plan by river|boundar/i, 'Rules'], [/fish here|all \d+ fish|species/i, 'Fish'], [/restaurant|harbour|marina|eat/i, 'Eat & harbours'], [/question|sources/i, 'Questions'], [/nearby|other waters/i, 'Nearby']],
    fish: [[/recognis|biology|fact file|drawing/i, 'Overview'], [/closed season|sizes|limits|rules/i, 'Rules'], [/when to fish|season/i, 'When'], [/method|bait|lure/i, 'How to fish'], [/where|waters with|countries/i, 'Where'], [/question|sources/i, 'Questions'], [/similar|more fish|same places|new:/i, 'More fish']],
    pick: [[/today|butler|golden|tide|weather|wind|sea, tide|local conditions/i, 'Today'], [/when to go|season/i, 'When'], [/getting there|plan around|before you go|visa|entry|emergency|know before/i, 'Before you go'], [/eat|drink|restaurant|bar|night/i, 'Eat & drink'], [/question|quick answers|insider|faq/i, 'Questions'], [/related|nearby|more|sources/i, 'More']],
    town: [[/today|butler|golden|tide|weather|sea, tide/i, 'Today'], [/beach|water experience|swim/i, 'Beaches & water'], [/eat|drink|night|shopping|festival/i, 'Eat & go out'], [/emergency|know before|visa|entry|getting/i, 'Before you go'], [/question|quick answers|insider/i, 'Questions'], [/nearby|sources|more/i, 'More']],
    fishing: [[/today|near you|where can i fish|wind/i, 'Today'], [/^map/i, 'Map'], [/waters and|rules by|^waters|size|famous|spots|world|countr|destination/i, 'Waters & rules'], [/fish guide|fish:|method|float|bait|fly/i, 'Fish'], [/switzerland|sources|more/i, 'More']],
    fcountry: [[/licen|rules|permit|registration|closed|size/i, 'Rules'], [/fish|species/i, 'Fish'], [/water|spot|where/i, 'Where to fish'], [/town|eat|restaurant/i, 'Towns'], [/question|faq|sources/i, 'Questions']]
  };
  var main = D.getElementById('main'); if (!main) return;
  var box = main.children.length === 1 && main.firstElementChild.tagName === 'ARTICLE' ? main.firstElementChild : main;
  var arts = box.querySelectorAll(':scope > article.gdArt'); if (box === main && arts.length === 1) box = arts[0];
  var kids = [].slice.call(box.children), groups = [], cur = null, order = [];
  function label(h) {
    var s = (h.textContent || '').trim(), rs = R[KIND];
    for (var i = 0; i < rs.length; i++) if (rs[i][0].test(s)) return rs[i][1];
    return null;
  }
  kids.forEach(function (el) {
    if (/^(SCRIPT|STYLE|TEMPLATE)$/.test(el.tagName) || el.classList.contains('dmTocD') || el.classList.contains('fgToc')) return;
    var h = el.tagName === 'H2' ? el : el.querySelector('h2');
    var g = cur ? cur : 'Overview';
    if (h && !el.closest('.dmRot')) { var l = label(h); g = l || (cur || 'Overview'); }
    if (g !== cur) { cur = g; }
    if (order.indexOf(g) < 0) { order.push(g); groups[g] = []; }
    groups[g].push(el);
  });
  if (order.length < 3) return;
  if (order[0] !== 'Overview' && groups.Overview) { order.splice(order.indexOf('Overview'), 1); order.unshift('Overview'); }
  var bar = D.createElement('div'); bar.className = 'dmTabs'; bar.setAttribute('role', 'tablist'); bar.setAttribute('aria-label', 'Sections of this page');
  var panels = {};
  order.forEach(function (g, i) {
    var id = 'tab-' + g.toLowerCase().replace(/[^a-z]+/g, '-'), b = D.createElement('button');
    b.type = 'button'; b.setAttribute('role', 'tab'); b.id = id + '-b'; b.setAttribute('aria-controls', id); b.textContent = g; bar.appendChild(b);
    var p = D.createElement('div'); p.className = 'dmTabP'; p.id = id; p.setAttribute('role', 'tabpanel'); p.setAttribute('aria-labelledby', id + '-b');
    groups[g].forEach(function (el) { p.appendChild(el); });
    panels[g] = p;
  });
  var first = groups[order[0]] ? panels[order[0]] : null;
  box.insertBefore(bar, box.firstChild);
  order.forEach(function (g) { box.appendChild(panels[g]); });
  [].forEach.call(box.querySelectorAll(':scope > .dmTocD, :scope > nav.fgToc'), function (n) { n.hidden = true; });
  [].forEach.call(D.querySelectorAll('#main details.dmTocD'), function (n) { if (n.querySelector('.dmIdToc')) n.hidden = true; });
  function show(g, scroll) {
    order.forEach(function (x) { var on = x === g; panels[x].hidden = !on; var b = D.getElementById(panels[x].id + '-b'); b.setAttribute('aria-selected', on ? 'true' : 'false'); b.tabIndex = on ? 0 : -1; });
    try { W.dispatchEvent(new Event('resize')); } catch (e) {}
    if (scroll) bar.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  [].forEach.call(bar.children, function (b, i) {
    b.addEventListener('click', function () { show(order[i], true); try { history.replaceState(null, '', '#' + panels[order[i]].id); } catch (e) {} });
    b.addEventListener('keydown', function (e) { var k = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0; if (!k) return; var j = (i + k + order.length) % order.length; show(order[j], false); bar.children[j].focus(); });
  });
  function fromHash() {
    var h = decodeURIComponent(location.hash.slice(1)); if (!h) return false;
    var t = D.getElementById(h); if (!t) return false;
    for (var g in panels) if (panels[g] === t || panels[g].contains(t)) { show(g, false); if (panels[g] !== t) setTimeout(function () { t.scrollIntoView(); }, 30); return true; }
    return false;
  }
  if (!fromHash()) show(order[0], false);
  W.addEventListener('hashchange', fromHash);
  D.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]'); if (!a) return;
    var t = D.getElementById(decodeURIComponent(a.getAttribute('href').slice(1))); if (!t) return;
    for (var g in panels) if (panels[g].contains(t) && panels[g].hidden) { show(g, false); }
  }, true);
  D.addEventListener('dm:water', function (e) { var c = D.getElementById('water-' + e.detail); if (c) for (var g in panels) if (panels[g].contains(c) && panels[g].hidden && g !== 'Today') { /* keep the user's tab */ } });
})(window, document);
