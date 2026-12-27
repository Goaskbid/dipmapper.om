/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/*! DipMapper 23.95 (tab row: tabs and 'show all' share one sticky strip) 23.85 audit candidate: template-aware sections; original nodes and URLs retained. */
(function (W, D) {
  'use strict';
  var path = location.pathname.replace(/\.html$/, ''), kind = /^\/waters\/.+/.test(path) ? 'water' : /^\/fish\/.+/.test(path) ? 'fish' : /^\/(p\/)?pick-/.test(path) ? 'pick' : /^\/town-/.test(path) ? 'town' : path === '/fishing' ? 'fishing' : /^\/fishing-/.test(path) ? 'fcountry' : /^\/wildlife-species-/.test(path) ? 'species' : path === '/wildlife-calendar' ? 'wildcal' : path === '/diving' ? 'diving' : '';
  var main = D.getElementById('main');
  if (!kind || !main || main.dataset.dmTabsReady) return;
  var box = main.children.length === 1 && main.firstElementChild.tagName === 'ARTICLE' ? main.firstElementChild : main;
  var art = box.querySelectorAll(':scope > article.gdArt'); if (box === main && art.length === 1) box = art[0];
  var orderByKind = {
    pick: ['Overview', 'Conditions', 'Nearby', 'Sources'],
    town: ['Overview', 'Things to do', 'Food & services', 'Conditions', 'More'],
    fish: ['Overview', 'Fishing', 'Rules', 'Where', 'Sources'],
    water: ['Overview', 'Rules', 'Fish & methods', 'Conditions', 'Nearby & sources'],
    fishing: ['Overview', 'Waters & rules', 'Map & conditions', 'Fish guides', 'Sources'],
    fcountry: ['Overview', 'Rules', 'Waters', 'Fish', 'Sources'],
    species: ['Overview', 'Where & when', 'Watching well', 'More'],
    wildcal: ['Calendar', 'Species guides', 'More'],
    diving: ['When & what', 'Spots & hotels', 'Safety', 'Sources']
  };
  var TIC = {'Overview': 'compass', 'Things to do': 'star', 'Food & services': 'bowl', 'Conditions': 'wind', 'More': 'menu', 'Nearby': 'pin', 'Sources': 'book', 'Fishing': 'fish', 'Rules': 'shield', 'Where': 'pin', 'Fish & methods': 'fish', 'Nearby & sources': 'pin', 'Waters & rules': 'river', 'Map & conditions': 'map', 'Fish guides': 'fish', 'Waters': 'river', 'Fish': 'fish', 'Where & when': 'calendar', 'Watching well': 'binoculars'};
  function title(el) { var h = el.tagName === 'H2' ? el : el.querySelector('h2'); return h ? h.textContent.trim().toLowerCase() : ''; }
  function classify(el) {
    var h = title(el), id = el.id || '', cls = el.className || '';
    if (el.dataset.dmSection) return el.dataset.dmSection;
    // Match actual component semantics before headings, including headingless components.
    var weather = /(^|\s)(dmToday|btl|btPick|dmWind|dmClimate|tdBox|btlBox|gl)(\s|$)/.test(cls) || id === 'cnow';
    var services = /(^|\s)(dmOsm|osmBox|osmbars)(\s|$)/.test(cls);
    if (weather) return kind === 'fishing' ? 'Map & conditions' : kind === 'fcountry' ? 'Overview' : 'Conditions';
    if (services) return kind === 'town' ? 'Food & services' : kind === 'water' ? 'Nearby & sources' : kind === 'pick' ? 'Nearby' : null;
    if (kind === 'pick') {
      if (/^(what it is|when to go|getting there|plan around|before you go|access|emergency|know before)/.test(h)) return 'Overview';
      if (/weather|butler|today|golden|tide|wind/.test(h)) return 'Conditions';
      if (/related|nearby|restaurant|eat|drink/.test(h)) return 'Nearby';
      if (/source|visa|entry|question|quick answers|faq|insider/.test(h)) return 'Sources';
    } else if (kind === 'town') {
      if (id === 'know' || id === 'kbyg' || id === 'safety' || /at a glance|emergency|know before|getting there|before you go/.test(h)) return 'Overview';
      if (/beach|water experience|swim|don't miss/.test(h)) return 'Things to do';
      if (/eat|drink|night|shopping|festival/.test(h)) return 'Food & services';
      if (/weather|today|butler|golden|tide/.test(h)) return 'Conditions';
      if (id === 'gal' || /question|quick answers|insider|nearby|source|visa|entry|more/.test(h) || /(^|\s)(srcs|dmReviewed)(\s|$)/.test(cls)) return 'More';
    } else if (kind === 'fish') {
      if (/recognis|biology|fact file|drawing/.test(h)) return 'Overview';
      if (/closed|size|limit|rules|protected/.test(h)) return 'Rules';
      if (/when to fish|season|method|bait|lure/.test(h)) return 'Fishing';
      if (/where|waters with|countries/.test(h)) return 'Where';
      if (/question|source|similar|more fish|same places|new:/.test(h)) return 'Sources';
    } else if (kind === 'water') {
      if (/rule|licen|closed|scope|restriction|checked against|plan by river|boundar/.test(h)) return 'Rules';
      if (/fish here|all \d+ fish|species|method/.test(h)) return 'Fish & methods';
      if (/today|wind|weather/.test(h)) return 'Conditions';
      if (/restaurant|harbour|marina|eat|question|source|nearby|other waters/.test(h)) return 'Nearby & sources';
    } else if (kind === 'fishing') {
      if (/today|^map|wind/.test(h)) return 'Map & conditions';
      if (/waters and|rules by|^waters|minimum sizes|famous|spots|world|countr|destination/.test(h)) return 'Waters & rules';
      if (/fish guide|fish:|method|float|bait|fly/.test(h)) return 'Fish guides';
      if (/switzerland|source|more/.test(h)) return 'Sources';
    } else if (kind === 'species') {
      if (/what it.s like|fact file|ecology|what to look/.test(h)) return 'Overview';
      if (/where|planning records|:/.test(h)) return 'Where & when';
      if (/watch without|disturb|responsib/.test(h)) return 'Watching well';
      if (/related|source|evidence|more/.test(h)) return 'More';
    } else if (kind === 'wildcal') {
      if (/choose a month|what you can see/.test(h)) return 'Calendar';
      if (/species guide|wildlife details/.test(h)) return 'Species guides';
      if (/more seasons|wildlife watching|more for|seals, puffins/.test(h)) return 'More';
    } else if (kind === 'diving') {
      if (/when to go|what you will see|conditions/.test(h)) return 'When & what';
      if (/spots|hotels|house reef|lakes/.test(h)) return 'Spots & hotels';
      if (/dos and|venomous|safety|first aid/.test(h)) return 'Safety';
      if (/source/.test(h)) return 'Sources';
    } else {
      if (/licen|rules|permit|registration|closed|size/.test(h)) return 'Rules';
      if (/where to fish|water|spot|where/.test(h)) return 'Waters';
      if (/fish|species/.test(h)) return 'Fish';
      if (/town|eat|restaurant|question|faq|source/.test(h)) return 'Sources';
    }
    return null;
  }
  var blocks = [], current = orderByKind[kind][0], pinned = [], lead = [];
  function add(el, grid) {
    if (/^(SCRIPT|STYLE|TEMPLATE|FOOTER)$/.test(el.tagName) || el.matches('.dmTocD,nav.fgToc,nav.t63Toc,nav.dmIdToc')) { pinned.push(el); return; }
    if (!blocks.length && el.matches('.hero,.dmTripBar,.dmSpHero,.dmSpGal,.dmRot,.dmPHw,.dmTabMap')) { lead.push(el); return; }
    var heads = el.querySelectorAll('h2');
    // Unknown mixed containers are never hidden under the label of their first heading.
    var label = heads.length > 1 && !el.matches('.fGuide,.fWaterG2') ? orderByKind[kind][0] : classify(el);
    if (label) current = label;
    blocks.push({node: el, group: current, grid: grid || null});
  }
  var grids = [];
  Array.from(box.children).forEach(function (el) {
    if (kind === 'town' && el.classList.contains('tgrid')) {
      grids.push(el); Array.from(el.children).forEach(function (child) { add(child, el); });
    } else add(el);
  });
  var counts = {}; blocks.forEach(function (b) { counts[b.group] = (counts[b.group] || 0) + 1; });
  /* 24.9.78: one tab vocabulary on every page – Overview · What to do · Conditions · Around · Rules · Sources – in that order;
     the sections keep their own names inside, only the tab labels and their order are shared */
  var SHOW = {'Things to do': 'What to do', 'Fishing': 'What to do', 'Fish & methods': 'What to do', 'Fish guides': 'What to do', 'Fish': 'What to do', 'Watching well': 'What to do', 'Spots & hotels': 'What to do', 'Species guides': 'What to do',
    'When & what': 'Overview', 'Calendar': 'Overview', 'Map & conditions': 'Conditions', 'Nearby': 'Around', 'Where': 'Around', 'Waters': 'Around', 'Where & when': 'Around', 'Food & services': 'Around', 'Nearby & sources': 'Around',
    'Waters & rules': 'Rules', 'Safety': 'Rules', 'More': 'Sources'};
  var RANK = ['Overview', 'What to do', 'Conditions', 'Around', 'Rules', 'Sources'];
  function shown(g) { return SHOW[g] || g; }
  var order = orderByKind[kind].filter(function (g) { return counts[g]; });
  var _seen = {}; order.forEach(function (g) { _seen[shown(g)] = (_seen[shown(g)] || 0) + 1; });
  if (!Object.keys(_seen).some(function (k) { return _seen[k] > 1; })) order.sort(function (a, b) { return RANK.indexOf(shown(a)) - RANK.indexOf(shown(b)); }); else shown = function (g) { return g; };
  if (order.length < 2) return;
  main.dataset.dmTabsReady = '1';
  var bar = D.createElement('div'); bar.className = 'dmTabs'; bar.setAttribute('role', 'tablist'); bar.setAttribute('aria-label', 'Page sections');
  var controls = D.createElement('div'); controls.className = 'dmSectionControls';
  var all = D.createElement('button'); all.type = 'button'; all.className = 'dmShowAll'; all.textContent = 'Show all sections'; all.setAttribute('aria-pressed', 'false'); controls.appendChild(all);
  var panels = {}, buttons = {}, selected = order[0], expanded = false, printState = null;
  function availableId(id) { var n = id, i = 1; while (D.getElementById(n)) n = id + '-' + (++i); return n; }
  order.forEach(function (g) {
    var id = availableId('tab-' + g.toLowerCase().replace(/[^a-z]+/g, '-'));
    var p = D.createElement('section'); p.id = id; p.className = 'dmTabP'; p.setAttribute('role', 'tabpanel'); p.tabIndex = 0;
    var b = D.createElement('button'); b.type = 'button'; b.id = id + '-b'; b.innerHTML = '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + ({'Overview': 'compass', 'What to do': 'star', 'Conditions': 'wind', 'Around': 'pin', 'Rules': 'shield', 'Sources': 'book'}[shown(g)] || TIC[g] || 'compass') + '"/></svg><span>' + shown(g).replace(/&/g, '&amp;') + '</span>'; b.setAttribute('role', 'tab'); b.setAttribute('aria-controls', id); p.setAttribute('aria-labelledby', b.id);
    panels[g] = p; buttons[g] = b; bar.appendChild(b);
    var wrappers = new Map();
    blocks.filter(function (x) { return x.group === g; }).forEach(function (x) {
      if (!x.grid) p.appendChild(x.node);
      else {
        var wrap = wrappers.get(x.grid);
        if (!wrap) { wrap = x.grid.cloneNode(false); wrap.removeAttribute('id'); wrappers.set(x.grid, wrap); p.appendChild(wrap); }
        wrap.appendChild(x.node);
      }
    });
  });
  grids.forEach(function (g) { if (!g.children.length) g.remove(); });
  var anchor = lead.length ? lead[lead.length - 1].nextSibling : box.firstChild; var row = D.createElement('div'); row.className = 'dmTabRow'; row.appendChild(bar); row.appendChild(controls); box.insertBefore(row, anchor);
  var footer = pinned.find(function (p) { return p.tagName === 'FOOTER'; });
  order.forEach(function (g) { box.insertBefore(panels[g], footer || null); });
  pinned.filter(function (p) { return p.matches('.dmTocD,nav.fgToc,nav.t63Toc,nav.dmIdToc'); }).forEach(function (p) { p.hidden = true; });
  function show(g, move) {
    if (!panels[g]) return;
    selected = g;
    order.forEach(function (x) { panels[x].hidden = !expanded && x !== g; buttons[x].setAttribute('aria-selected', String(x === g)); buttons[x].tabIndex = x === g ? 0 : -1; });
    all.setAttribute('aria-pressed', String(expanded)); all.textContent = expanded ? 'Show one section' : 'Show all sections';
    W.dispatchEvent(new Event('resize')); D.dispatchEvent(new CustomEvent('dm:section-shown', {detail: {section: g, all: expanded}}));
    if (move && bar.getBoundingClientRect().top < 0) bar.scrollIntoView({block: 'start', behavior: 'auto'});
  }
  order.forEach(function (g, i) {
    buttons[g].addEventListener('click', function () { expanded = false; show(g, true); try { history.replaceState(null, '', '#' + panels[g].id); } catch (e) {} });
    buttons[g].addEventListener('keydown', function (e) {
      var j = e.key === 'ArrowRight' ? (i + 1) % order.length : e.key === 'ArrowLeft' ? (i - 1 + order.length) % order.length : e.key === 'Home' ? 0 : e.key === 'End' ? order.length - 1 : null;
      if (j === null) return; e.preventDefault(); expanded = false; show(order[j], false); buttons[order[j]].focus(); try { history.replaceState(null, '', '#' + panels[order[j]].id); } catch (er) {}
    });
  });
  all.addEventListener('click', function () { expanded = !expanded; show(selected, false); });
  function target(hash) { try { return D.getElementById(decodeURIComponent((hash || '').replace(/^#/, ''))); } catch (e) { return null; } }
  function reveal(t) {
    if (!t) return false;
    for (var i = 0; i < order.length; i++) { var g = order[i]; if (panels[g] === t || panels[g].contains(t)) { show(g, false); for (var p = t; p; p = p.parentElement) if (p.tagName === 'DETAILS') p.open = true; return true; } }
    return false;
  }
  show(selected, false); reveal(target(location.hash));
  W.addEventListener('hashchange', function () { reveal(target(location.hash)); }); W.addEventListener('popstate', function () { reveal(target(location.hash)); });
  D.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('a[href^="#"]'); if (a) reveal(target(a.getAttribute('href'))); }, true);
  W.addEventListener('beforeprint', function () { if (printState) return; printState = {selected: selected, expanded: expanded}; expanded = true; show(selected, false); });
  W.addEventListener('afterprint', function () { if (!printState) return; selected = printState.selected; expanded = printState.expanded; printState = null; show(selected, false); });
  D.addEventListener('beforematch', function (e) { reveal(e.target); });
})(window, document);
