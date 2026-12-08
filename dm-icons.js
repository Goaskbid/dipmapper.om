/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/* DipMapper icons (23.80): every emoji pictogram in page text is drawn with DipMapper's own icon set, also in content
   that scripts add later (map lists, sea panels, butler). Titles, form options and copied share texts are left alone. */
(function (W, D) {
  'use strict';
  var M = {"🚩":"flag","🐠":"fish","🐟":"fish","🎣":"fish","🐙":"fish","🦑":"fish","🦞":"fish","🦀":"fish","🦐":"fish","🤿":"mask","♨":"spa","🧖":"spa","🛀":"spa","🧘":"leaf","🏖":"beach","⛱":"beach","🐋":"whale","🐳":"whale","🛶":"kayak","🚣":"kayak","💦":"drop","💧":"drop","🚿":"drop","🚻":"drop","🛳":"ship","⛴":"ship","🚢":"ship","⚓":"ship","📍":"pin","🅿":"pin","🌊":"wave","🏊":"swim","🐬":"dolphin","🚤":"boat","⛵":"boat","🛥":"boat","✨":"sparkle","🌟":"sparkle","⭐":"star","★":"star","☆":"star","🏆":"trophy","🥇":"trophy","🦈":"shark","🦭":"seal","🏄":"surf","🏝":"palm","🌴":"palm","🐧":"bird","🐦":"bird","🦅":"bird","🦢":"bird","🦩":"bird","🕊":"bird","🌀":"storm","⛈":"storm","🌩":"storm","⚡":"storm","🌪":"storm","🪁":"wind","💨":"wind","🌬":"wind","🗿":"columns","🏛":"columns","🐢":"turtle","🍴":"bowl","🍽":"bowl","🍲":"bowl","🦪":"bowl","🍹":"bowl","🍸":"bowl","☕":"bowl","🍦":"bowl","♿":"shield","♀":"shield","♂":"shield","🪪":"shield","🛡":"shield","🪸":"coral","🛟":"lifebuoy","🪼":"jelly","🏞":"river","🌍":"globe","🌎":"globe","🌏":"globe","🌐":"globe","☀":"sunrise","🌞":"sunrise","🌅":"sunrise","🌄":"sunrise","🌇":"sunrise","🌡":"sunrise","🌤":"sunrise","⛅":"rain","☁":"rain","🌧":"rain","🌦":"rain","☔":"rain","☂":"rain","⛸":"snow","❄":"snow","🧊":"snow","☃":"snow","🏔":"snow","🟤":"leaf","🌿":"leaf","🍃":"leaf","🌱":"leaf","🌳":"leaf","🌲":"leaf","🏕":"leaf","🏙":"city","🏠":"city","🏘":"city","🏨":"city","🏰":"columns","🧭":"compass","🔑":"tag","🆓":"tag","🎟":"tag","🎫":"tag","💶":"tag","💰":"tag","💵":"tag","🏷":"tag","🧒":"star","👨‍👩‍👧":"star","👪":"star","🔔":"bell","🐊":"croc","📞":"phone","☎":"phone","📱":"phone","✉":"mail","📧":"mail","📷":"camera","📸":"camera","🚨":"siren","💊":"pill","🚭":"nosmoke","🏥":"hospital","👮":"police","🚓":"police","🔍":"search","🔎":"search","🗺":"map","📅":"calendar","📆":"calendar","🗓":"calendar","🕘":"calendar","⏰":"calendar","🕒":"calendar","⌚":"calendar","📖":"book","📚":"book","📘":"book","🎓":"book","ℹ":"book","⚠":"alert","❗":"alert","‼":"alert","🛑":"alert","⛔":"alert","🌙":"moon","🌛":"moon","🌕":"moon","🌑":"moon","🤫":"moon","🐕":"heart","🐶":"heart","❤":"heart","♥":"heart","♡":"heart","💙":"heart","📈":"chart","📊":"chart","📉":"chart","🔗":"share","📤":"share","👁":"eye","👀":"eye","🔭":"binoculars","📏":"ruler","⚖":"scale","🧳":"bag","🎒":"bag","🛍":"bag","🧾":"receipt","📋":"receipt","🐡":"fish","🦦":"seal","🦖":"croc","🌋":"snow","🏟":"columns","🚲":"compass","🚗":"compass","🚌":"compass","🚆":"compass","✈":"compass","🚕":"compass","🛤":"compass","🧗":"compass","🏃":"compass","🚶":"compass","⛳":"flag","🏁":"flag","✅":"check","✔":"check","✓":"check","☑":"check","❌":"alert","✖":"alert","🟥":"alert","🟩":"check","🔓":"tag","🔒":"shield","💡":"sparkle","🎉":"sparkle","🎈":"sparkle","🔥":"sparkle","🆕":"sparkle","🎯":"flag","🎁":"sparkle","🧪":"drop","🧴":"drop","🩱":"swim","👙":"swim","🩳":"swim","🥽":"mask","🐚":"beach","🌺":"leaf","🌸":"leaf","☘":"leaf","💎":"sparkle"};
  var RX = /(?:[☀-➿⭐⭕⤴⤵〰〽㊗㊙]|\uD83C[\uDC00-\uDFFF]|\uD83D[\uDC00-\uDFFF]|\uD83E[\uDC00-\uDFFF])(?:️|\uD83C[\uDFFB-\uDFFF])?(?:‍(?:[☀-➿]|\uD83C[\uDC00-\uDFFF]|\uD83D[\uDC00-\uDFFF]|\uD83E[\uDC00-\uDFFF])️?)*/g;
  var KEEP = /^[\u2190-\u21FF\u2726\u2727\u27A1\u2934\u2935\u2B05-\u2B07]$/;
  var SKIP = { SCRIPT: 1, STYLE: 1, TEXTAREA: 1, OPTION: 1, TITLE: 1, svg: 1, SVG: 1, CODE: 1, PRE: 1, INPUT: 1, SELECT: 1, NOSCRIPT: 1 };
  function name(e) { var k = e.replace(/️/g, ''); if (M[e]) return M[e]; if (M[k]) return M[k]; var b = k.replace(/‍.*$/, '').replace(/\uD83C[\uDFFB-\uDFFF]/g, ''); return M[b] || M[b + '️'] || null; }
  function icon(n) { return '<svg class="ic icE" aria-hidden="true"><use href="/icons.svg#i-' + n + '"/></svg>'; }
  function fix(tn) {
    var s = tn.nodeValue; if (!s || !RX.test(s)) return; RX.lastIndex = 0;
    var p = tn.parentNode; if (p && p.nodeName === 'OPTION') { var o = s.replace(RX, function (e) { return KEEP.test(e) ? e : ''; }).replace(/^\s+/, ''); if (o !== s) tn.nodeValue = o; RX.lastIndex = 0; return; }
    if (!p || SKIP[p.nodeName] || p.closest && p.closest('[data-noicons],svg,[contenteditable="true"]')) return;
    var f = D.createDocumentFragment(), last = 0, m, ch = false;
    while ((m = RX.exec(s))) {
      if (KEEP.test(m[0])) continue;
      var n = name(m[0]) || 'sparkle';
      if (m.index > last) f.appendChild(D.createTextNode(s.slice(last, m.index)));
      var sp = D.createElement('span'); sp.className = 'icW'; sp.innerHTML = icon(n); f.appendChild(sp);
      last = RX.lastIndex; ch = true;
      if (s.charAt(last) === ' ' && m.index === 0) { /* keep the space as text */ }
    }
    if (!ch) return;
    if (last < s.length) f.appendChild(D.createTextNode(s.slice(last)));
    p.replaceChild(f, tn);
  }
  function walk(root) {
    if (!root) return;
    if (root.nodeType === 3) { fix(root); return; }
    if (root.nodeType !== 1 || (SKIP[root.nodeName] && root.nodeName !== 'SELECT' && root.nodeName !== 'OPTION')) return;
    var tw = D.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), a = [], t;
    while ((t = tw.nextNode())) if (RX.test(t.nodeValue)) { RX.lastIndex = 0; a.push(t); } else RX.lastIndex = 0;
    a.forEach(fix);
  }
  var q = [], pend = 0;
  function flush() { pend = 0; var x = q; q = []; x.forEach(walk); }
  function go() {
    walk(D.body);
    if (!W.MutationObserver) return;
    new MutationObserver(function (ms) {
      ms.forEach(function (m) { if (m.type === 'characterData') q.push(m.target); else for (var i = 0; i < m.addedNodes.length; i++) q.push(m.addedNodes[i]); });
      if (q.length && !pend) pend = requestAnimationFrame(flush);
    }).observe(D.body, { childList: true, subtree: true, characterData: true });
  }
  W.DMIcons = { walk: walk, map: M };
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', go); else go();
})(window, document);
