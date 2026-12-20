/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/*! DipMapper journey refinement, 23.84 review candidate. No third-party requests or new persistent storage. */
(function(){
'use strict';
const D=document, $=s=>D.querySelector(s), $$=s=>Array.from(D.querySelectorAll(s));
const normal=s=>String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/snorkeling/g,'snorkelling').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
function route(s){if(typeof s!=='string'||!/^\/(?![\/\\])/.test(s)||/[<>\s\\]/.test(s))return null;try{const u=new URL(s,location.protocol==='http:'||location.protocol==='https:'?location.origin:'https://dipmapper.com');return u.origin===(location.protocol==='http:'||location.protocol==='https:'?location.origin:'https://dipmapper.com')?u.pathname+u.search+u.hash:null}catch(e){return null}}
function node(tag,text,attrs){const e=D.createElement(tag);if(text!==undefined)e.textContent=text;Object.entries(attrs||{}).forEach(([k,v])=>e.setAttribute(k,v));return e}
function reveal(target,focus){if(!target)return;if(target.tagName==='DETAILS')target.open=true;for(let p=target.parentElement;p;p=p.parentElement){if(p.tagName==='DETAILS')p.open=true;}if(focus){if(!target.matches('a,button,input,select,textarea,summary,[tabindex]'))target.setAttribute('tabindex','-1');requestAnimationFrame(()=>{target.focus({preventScroll:true});target.scrollIntoView({block:'start',behavior:'auto'})})}}
function hashTarget(){try{return D.getElementById(decodeURIComponent(location.hash.slice(1)))}catch(e){return null}}
D.addEventListener('click',e=>{const a=e.target.closest('a[href]');if(a&&a.getAttribute('href').startsWith('#')){let t;try{t=D.getElementById(decodeURIComponent(a.hash.slice(1)))}catch(err){}if(t){e.preventDefault();try{history.pushState(null,'',a.getAttribute('href'))}catch(err){}reveal(t,true);}}
 const more=e.target.closest('.dmj-more');if(more){const btn=$('.dmMenuBtn');if(btn)btn.click();}
});
addEventListener('hashchange',()=>reveal(hashTarget(),true));addEventListener('popstate',()=>reveal(hashTarget(),false));
$$('.dmj-fold').forEach(d=>{d.addEventListener('toggle',()=>{if(!d.open&&d.contains(D.activeElement)&&D.activeElement!==d.querySelector('summary'))d.querySelector('summary').focus();});});
let printState=[];addEventListener('beforeprint',()=>{printState=$$('details').map(d=>[d,d.open]);printState.forEach(([d])=>{d.open=true})});addEventListener('afterprint',()=>{printState.forEach(([d,on])=>{d.open=on});printState=[];});
const mapFold=$('.dmj-map');if(mapFold&&matchMedia('(max-width:700px)').matches&&!location.hash.includes('Map'))mapFold.open=false;
if(mapFold)mapFold.addEventListener('toggle',()=>{if(mapFold.open){dispatchEvent(new Event('resize'));D.dispatchEvent(new Event('dm:map-resize'));}});
reveal(hashTarget(),false);
// Turn the seven browse filters into honest toggle buttons, not incomplete ARIA tabs.
const tabs=$('.hTabs');if(tabs){tabs.setAttribute('role','group');tabs.querySelectorAll('button').forEach(b=>{b.removeAttribute('role');b.setAttribute('aria-pressed',b.getAttribute('aria-selected')==='true'?'true':'false');b.removeAttribute('aria-selected');});const out=$('#hTabOut');if(out){out.removeAttribute('role');out.setAttribute('aria-live','polite');}new MutationObserver(ms=>{for(const m of ms){const b=m.target;if(b.hasAttribute('aria-selected')){b.setAttribute('aria-pressed',b.getAttribute('aria-selected'));b.removeAttribute('aria-selected');}}}).observe(tabs,{subtree:true,attributes:true,attributeFilter:['aria-selected']});tabs.addEventListener('click',e=>{const b=e.target.closest('button');if(b)tabs.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));});}

// Unified search is a projection of existing records. It does not infer seasons or permissions.
const form=$('#hForm'), input=$('#hQ'), results=$('#journey-results');
let indexPromise=null, indexData=null;
const kinds={'experience':'Things to do','town':'Town guide','water':'Fishing water','fish':'Fish guide','sea-life':'Sea life','fishing-guide':'Country fishing guide','guide':'Guide'};
function loadIndex(){if(indexData)return Promise.resolve(indexData);if(indexPromise)return indexPromise;const ctl=new AbortController();const timer=setTimeout(()=>ctl.abort(),10000);
 const embedded=D.getElementById('dmj-preview-data');
 const response=embedded?Promise.resolve({ok:true,json:()=>Promise.resolve(JSON.parse(embedded.textContent))}):fetch('/journey-index.json?v=c7ad1a0d05',{signal:ctl.signal,credentials:'same-origin'});
 indexPromise=response.then(r=>{if(!r.ok)throw Error('Catalogue unavailable');return r.json()}).then(j=>{
 if(!j||j.schema!==1||!Array.isArray(j.records))throw Error('Invalid catalogue');const seen=new Set();indexData=j.records.filter(r=>r&&typeof r.title==='string'&&r.title.length&&kinds[r.type]&&route(r.url)&&!seen.has(r.url)&&seen.add(r.url)).map(r=>Object.assign({},r,{_title:normal(r.title),_key:normal([r.title,r.country,r.activity,r.summary].join(' '))}));if(!indexData.length)throw Error('Empty catalogue');return indexData;
 }).catch(e=>{indexPromise=null;throw e}).finally(()=>clearTimeout(timer));return indexPromise;
}
if(form&&input&&results){
 const list=$('#dmj-search-list'),status=$('#dmj-search-status'),type=$('#dmj-type'),more=$('#dmj-search-more'),heading=$('#dmj-results-title');let matches=[],shown=0,seq=0;
 form.onsubmit=null;form.setAttribute('role','search');input.removeAttribute('role');input.removeAttribute('aria-controls');input.removeAttribute('aria-expanded');input.removeAttribute('aria-autocomplete');const sug=$('#hSug');if(sug){sug.hidden=true;sug.replaceChildren();}
 function urlState(q,k){const u=new URL(location.href);if(q)u.searchParams.set('find',q);else u.searchParams.delete('find');if(k)u.searchParams.set('kind',k);else u.searchParams.delete('kind');u.hash=q||k?'journey-results':'';try{history.replaceState(null,'',u.pathname+u.search+u.hash)}catch(e){/* Offline review keeps query state in the controls. */}}
 function showMore(focusNew){const firstNew=list.children.length;const batch=matches.slice(shown,shown+12);for(const r of batch){const li=node('li',undefined,{'class':'dmj-result'});const meta=node('p',kinds[r.type]+(r.country?' · '+r.country:''),{'class':'dmj-result-meta'});li.append(meta);const h=node('h3'),a=node('a',r.title,{href:route(r.url)});h.append(a);li.append(h);if(r.summary)li.append(node('p',r.summary));li.append(node('a','View details',{href:route(r.url),'class':'dmj-detail-link','aria-label':'View '+r.title}));list.append(li);}shown+=batch.length;more.hidden=shown>=matches.length;more.textContent='Show '+Math.min(12,matches.length-shown)+' more ('+(matches.length-shown)+' remaining)';if(focusNew&&list.children[firstNew]){const a=list.children[firstNew].querySelector('a');if(a)a.focus();}}
 async function search(moveFocus){const q=input.value.trim().slice(0,160),k=type.value;const request=++seq;if(!q&&!k){results.hidden=true;list.replaceChildren();results.removeAttribute('aria-busy');urlState('','');return;}results.hidden=false;list.replaceChildren();more.hidden=true;status.textContent='Searching the catalogue…';results.setAttribute('aria-busy','true');urlState(q,k);$('#dmj-map-search').href=q?'/spots?q='+encodeURIComponent(q):'/spots';heading.textContent=q?'Results for “'+q+'”':'Browse '+(kinds[k]||'the catalogue');if(moveFocus)reveal(heading,true);
 try{const data=await loadIndex();if(request!==seq)return;const terms=normal(q).split(' ').filter(Boolean);if(q&&!terms.length){matches=[];shown=0;status.textContent='Enter a place, activity or species name.';return;}matches=data.filter(r=>(!k||r.type===k)&&terms.every(t=>r._key.includes(t))).map(r=>[r,(!q?0:r._title===normal(q)?100:r._title.startsWith(normal(q))?50:0)+terms.reduce((n,t)=>n+(r._title.includes(t)?10:0),0)]).sort((a,b)=>b[1]-a[1]||a[0].title.localeCompare(b[0].title)).map(x=>x[0]);shown=0;status.textContent=matches.length?matches.length+' '+(matches.length===1?'place matches':'places match')+'.':'Nothing found. Try a broader place name, another activity, or clear the type filter.';showMore(false);
 }catch(e){if(request!==seq)return;status.replaceChildren(node('span','Search is unavailable. Your query has been kept. '));const retry=node('button','Retry search',{type:'button'});retry.onclick=()=>search(false);status.append(retry);const fallback=node('a','Browse the existing experience directory',{href:'/explore'});status.append(node('span',' '),fallback);
 }finally{if(request===seq)results.removeAttribute('aria-busy');}}
 form.addEventListener('submit',e=>{e.preventDefault();search(true)});
 type.addEventListener('change',()=>search(false));more.addEventListener('click',()=>showMore(true));
 $('#dmj-clear').addEventListener('click',()=>{seq++;input.value='';type.value='';results.hidden=true;list.replaceChildren();results.removeAttribute('aria-busy');urlState('','');input.focus();});
 input.addEventListener('focus',()=>{loadIndex().catch(()=>{});},{once:true});
 function restore(){const u=new URL(location.href);input.value=u.searchParams.get('find')||'';const k=u.searchParams.get('kind')||'';type.value=kinds[k]?k:'';if(input.value||type.value)search(false);else{seq++;results.hidden=true;list.replaceChildren();results.removeAttribute('aria-busy');}}
 addEventListener('popstate',restore);restore();
}
// Search the real options in the existing town planner. No new town IDs or inferred itinerary.
const planFind=$('#dmj-plan-find'), town=$('#plT');if(planFind&&town){const options=Array.from(town.options).map(o=>({value:o.value,text:o.textContent}));function filter(){const q=normal(planFind.value),selected=town.value;const rows=options.filter(o=>!o.value||o.value==='near'||normal(o.text).includes(q)||o.value===selected);town.replaceChildren(...rows.map(o=>node('option',o.text,{value:o.value})));town.value=selected;$('#dmj-plan-count').textContent=rows.filter(o=>o.value&&o.value!=='near').length+' towns available in the selector';}planFind.addEventListener('input',filter);planFind.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();town.focus();}});filter();}
const ruleInput=$('#dmj-water-filter');if(ruleInput){const groups=$$('[data-dmj-rule-country]'),counter=$('#dmj-water-count');let previous=null;function filterRules(){const q=normal(ruleInput.value);if(q&&previous===null)previous=new Map(groups.map(d=>[d,d.open]));let n=0;for(const d of groups){const hit=!q||normal(d.textContent).includes(q);d.hidden=!hit;if(hit)n++;if(q)d.open=hit;else if(previous)d.open=previous.get(d)||false;}if(!q)previous=null;counter.textContent=q?(n?n+' matching country sections. Select the exact water and shore.':'No matching water or country. Clear the search to browse all sections.'):groups.length+' country sections. Choose a section to see its waters.';}ruleInput.addEventListener('input',filterRules);filterRules();}

// Do not obscure mobile actions or claim that a saved page exists without cache evidence.
function offlineStatus(){const e=D.getElementById('dmOffline');if(!e||e.dataset.dmjReady)return;e.dataset.dmjReady='1';e.replaceChildren(node('span','You are offline. Live maps and conditions are unavailable; some pages may still open from your device.'));const close=node('button','Dismiss',{type:'button','aria-label':'Dismiss offline status'});close.onclick=()=>{e.hidden=true};e.append(close);const header=$('header.bar');if(header)header.insertAdjacentElement('afterend',e);}
const offlineObserver=new MutationObserver(offlineStatus);offlineObserver.observe(D.body,{childList:true});offlineStatus();


// Bridge only exact saved-town identities into the existing planner. No inferred nearest town.
const savedPanel=$('#dmj-saved-plans'),townRoutes=$('#dmj-town-routes');if(savedPanel&&townRoutes){let known=[];try{known=JSON.parse(townRoutes.textContent)}catch(e){}const byRoute=new Map(known.filter(x=>x&&route(x.url)&&typeof x.id==='string').map(x=>[x.url,x]));const month=$('#dmj-saved-month'),list=$('#dmj-saved-town-links');const names=['January','February','March','April','May','June','July','August','September','October','November','December'];names.forEach((n,i)=>month.append(node('option',n,{value:String(i+1)})));month.value=String(new Date().getMonth()+1);function savedPlans(){let raw=[];try{raw=JSON.parse(localStorage.getItem('dm_saved')||'[]')}catch(e){}if(!Array.isArray(raw))raw=[];const found=new Map();for(const r of raw){if(!r||typeof r.u!=='string')continue;let path=null;try{const u=new URL(r.u,location.origin);if(u.origin===location.origin)path=route(u.pathname.replace(/\.html$/,''));}catch(e){}const t=byRoute.get(path);if(t)found.set(t.id,t);}list.replaceChildren();for(const t of found.values()){const li=node('li');li.append(node('a','Plan '+t.name,{href:'/plan?t='+encodeURIComponent(t.id)+'&m='+month.value}));list.append(li);}savedPanel.hidden=!found.size;}month.addEventListener('change',savedPlans);addEventListener('storage',savedPlans);const sl=$('#dmSavedList');if(sl)new MutationObserver(savedPlans).observe(sl,{childList:true});savedPlans();}

// Browse the supplied town links without requesting location or an external venue provider.
if (/^\/fish-restaurants(?:\.html)?$/.test(location.pathname)) {
 const article=$('main article'), headings=article?Array.from(article.querySelectorAll('h3[id^="c-"]')):[];
 if(headings.length){
  const groups=headings.map(h=>({h,grid:h.nextElementSibling,links:Array.from((h.nextElementSibling||D.createElement('div')).querySelectorAll('a'))}));
  let names=null;try{names=new Intl.DisplayNames(['en'],{type:'region'});}catch(e){}
  groups.forEach(g=>{const code=g.h.textContent.trim();if(names&&/^[A-Z]{2}$/.test(code)){const label=names.of(code);if(label){g.h.textContent=label;article.querySelectorAll('a[href="#'+g.h.id+'"]').forEach(a=>a.textContent=label);}}});
  const wrap=node('div',undefined,{class:'dmj-search-tools'}),label=node('label','Find a town or country',{for:'dmj-eat-find'}),find=node('input',undefined,{id:'dmj-eat-find',type:'search',placeholder:'Try Koh Tao or Thailand'}),count=node('p','',{id:'dmj-eat-count',role:'status'});
  const clear=node('button','Clear',{type:'button'});clear.addEventListener('click',()=>{find.value='';filter();find.focus();});wrap.append(label,find,clear,count);const first=article.querySelector('details.dmTocD')||headings[0];first.before(wrap);
  function filter(){const q=normal(find.value);let n=0;groups.forEach(g=>{let hits=0;g.links.forEach(a=>{const ok=!q||normal(g.h.textContent+' '+a.textContent).includes(q);a.hidden=!ok;a.setAttribute('data-dmj-filtered','');if(ok){hits++;n++;}});g.h.hidden=!hits;g.h.setAttribute('data-dmj-filtered','');if(g.grid){g.grid.hidden=!hits;g.grid.setAttribute('data-dmj-filtered','');}});count.textContent=n?n+' town '+(n===1?'link':'links')+'. Choose a town to see its food and drink information.':'No matching towns. Clear the search or try a country name.';}
  find.addEventListener('input',filter);filter();
 }
}
window.DMJ={normal:normal,safeRoute:route,reveal:reveal,version:'23.85-audit-1'};
})();
(function(){var f=document.getElementById('hForm'),s=document.getElementById('hSug');if(f&&s)f.addEventListener('submit',function(){s.hidden=true;s.innerHTML=''})})();

/* 24.9.29 water sports in the bottom quick bar (sail, kite, wind, surf hub) */
(function(D){function go(){var n=D.querySelector('nav.dmTab');if(!n||n.querySelector('[data-p="xsport"]'))return;var a=D.createElement('a');a.href='/water-sports-explorer';a.setAttribute('data-p','xsport');a.innerHTML='<span class="i" aria-hidden="true"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-surf"/></svg></span>Sports';var f=n.querySelector('[data-p="fish"]');n.insertBefore(a,f||null);n.classList.add('dmTab7');if(/^\/(water-sports-explorer|sailing-explorer|kitesurfing-explorer|windsurfing-explorer|surfing-explorer|spot\/)/.test(location.pathname.replace(/\.html$/,''))){Array.prototype.forEach.call(n.querySelectorAll('a.on,a[aria-current]'),function(x){x.classList.remove('on');x.removeAttribute('aria-current')});a.classList.add('on');a.setAttribute('aria-current','page')}}
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',go);else go()})(document);
/* 24.9.37: "Read this page in …" – a menu row that opens the current page through Google's free page translation
   (translate.goog). No script from Google runs on DipMapper, no new URLs, nothing for search engines to mix up;
   the original stays English. Browsers that translate on their own (Chrome, Safari, Edge) keep doing so. */
(function (D, W) {
  var L = [['de', 'Deutsch'], ['fr', 'Français'], ['es', 'Español'], ['pt', 'Português'], ['ru', 'Русский'], ['ja', '日本語'], ['zh-CN', '中文']];
  function url(tl) {
    var h = location.hostname, onProxy = /\.translate\.goog$/.test(h), p = location.pathname + location.search;
    if (onProxy) { var u = new URL(location.href); u.searchParams.set('_x_tr_tl', tl); u.searchParams.set('_x_tr_hl', tl); return u.toString(); }
    var sep = p.indexOf('?') >= 0 ? '&' : '?';
    return 'https://dipmapper-com.translate.goog' + p + sep + '_x_tr_sl=en&_x_tr_tl=' + tl + '&_x_tr_hl=' + tl + '&_x_tr_pto=wapp' + location.hash;
  }
  function add() {
    var m = D.querySelector('#dmMenu .dmMenuIn'); if (!m || m.querySelector('.dmLang')) return;
    var s = D.createElement('div'); s.className = 'dmLang'; s.setAttribute('translate', 'no');
    s.innerHTML = '<b><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-globe"/></svg> Read this page in</b><div>' +
      L.map(function (l) { return '<a href="' + url(l[0]) + '" rel="nofollow noopener" lang="' + l[0] + '">' + l[1] + '</a>'; }).join('') +
      (/\.translate\.goog$/.test(location.hostname) ? '<a href="https://dipmapper.com' + location.pathname.replace(/^\/$/, '/') + '" lang="en">English (original)</a>' : '') +
      '</div><small>Translated by Google on the fly. Maps and live data work best on the English original.</small>';
    m.appendChild(s);
  }
  D.readyState === 'loading' ? D.addEventListener('DOMContentLoaded', add) : add();
})(document, window);

/* 24.9.38: every page knows its section colour, also pages that were built without one */
(function (D) { var b = D.body; if (!b) return; var p = location.pathname.replace(/\.html$/, ''), m;
  var map = [[/^\/spot\/kite-/, 'xkite'], [/^\/spot\/wind-/, 'xwind'], [/^\/spot\/surf-/, 'xsurf'], [/^\/spot\/sail-/, 'xsail'], [/^\/curated\//, 'xdir'], [/^\/(graph|destinations|water-ontology)$/, 'xgraph'],
    [/^\/atlas\//, 'xatlas'], [/^\/(kitesurfing|surfing|sailing|windsurfing|sup|boat-rental|water-sports)-/, 'xsport'], [/^\/fish\//, 'fish'], [/^\/town-/, 'towns'], [/^\/pick\//, 'todo']];
  for (var i = 0; i < map.length; i++) if (map[i][0].test(p)) { if (!b.getAttribute('data-p') || /^\/(spot|atlas)\//.test(p)) b.setAttribute('data-p', map[i][1]); break; } })(document);
