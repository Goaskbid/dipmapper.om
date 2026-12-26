/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/*! DipMapper 23.87 – source-labelled photo galleries (3–5 photos), full credit and licence links, Previous/Next, gentle rotation with Pause. No image is approved by this code. */
(function(W,D){
'use strict';
var API='https://commons.wikimedia.org/w/api.php?action=query&format=json&origin=*&prop=imageinfo&iiprop=url|extmetadata|mime|size&iiurlwidth=1280&iiextmetadatafilter=Artist|LicenseShortName|LicenseUrl|Attribution|ImageDescription';
var TTL=1800000, BAD=/(ISS0\d\d|landsat|modis|sentinel|satellite|astronaut|locator|map|karte|logo|flag|diagram|plan\b|stamp|coat of arms|chart|sign\b|poster|svg|drawing|illustration|museum specimen|skeleton|scan|text|document|grave|tomb|portrait|selfie|wedding|nude|naked|bikini|crowd|protest|accident|people)/i;
function plain(v){var t=D.createElement('template');t.innerHTML=typeof v==='string'?v:'';return (t.content.textContent||'').replace(/\s+/g,' ').trim();}
function url(v,host){try{var u=new URL(v);return u.protocol==='https:'&&!u.username&&!u.password&&host.test(u.hostname)?u.href:null}catch(e){return null}}
function licence(label,link){
 var text=plain(label),m=text.match(/^CC\s+BY(-SA)?\s+(1\.0|2\.0|2\.5|3\.0|4\.0)$/i),canonical=null;
 if(m)canonical='https://creativecommons.org/licenses/by'+(m[1]?'-sa':'')+'/'+m[2]+'/';
 else if(/^CC0(?:\s+1\.0)?$/i.test(text))canonical='https://creativecommons.org/publicdomain/zero/1.0/';
 else if(/^(Public domain|Public domain mark|PDM(?:\s+1\.0)?)$/i.test(text))canonical='https://creativecommons.org/publicdomain/mark/1.0/';
 if(!canonical)return null;
 if(link){var clean=url(link,/^creativecommons\.org$/i);if(!clean||clean.replace(/deed\.[a-z-]+$/i,'').replace(/\/$/,'')!==canonical.replace(/\/$/,''))return null;}
 return {label:text,url:canonical};
}
/* 24.1: lookup of the photos checked in advance – one small file per 10° area */
if(!W.dmPre){var PRE={};W.dmPreKey=function(n,la,lo){n=String(n||'').trim().toLowerCase();if(!n)return null;return n+'|'+(la==null?'-':(+la).toFixed(2))+'|'+(lo==null?'-':(+lo).toFixed(2))};W.dmPre=function(k){var p=k.split('|'),la=parseFloat(p[p.length-2]),lo=parseFloat(p[p.length-1]),f=isFinite(la)&&isFinite(lo)?Math.floor(la/10)*10+'_'+Math.floor(lo/10)*10:(function(h){for(var i=0;i<k.length;i++)h=(h*31+k.charCodeAt(i))>>>0;return'nogeo-'+(h%128)})(0);if(!W.dmPreIx)W.dmPreIx=fetch('/water/index.json').then(function(r){return r.ok?r.json():{}}).then(function(j){return Array.isArray(j.photos)?j.photos:[]}).catch(function(){return[]});if(!PRE[f])PRE[f]=W.dmPreIx.then(function(ix){return ix.indexOf(f)<0?{}:fetch('/water/photos/'+f+'.json').then(function(r){return r.ok?r.json():{}})}).catch(function(){return{}});return PRE[f].then(function(d){var e=d&&d[k];if(e&&e.v===2&&Array.isArray(e.r)&&!e.r.length)return null;return e&&Array.isArray(e.r)?e.r:[]})}}
function row(p,approved){
 if(!p||typeof p!=='object')return null;
 var src=url(p.src,/^upload\.wikimedia\.org$/i),page=url(p.page,/^commons\.wikimedia\.org$/i),l=licence(p.licence,p.licence_url),author=plain(p.author),alt=plain(p.alt),title=plain(p.title);
 if(!src||!page||!/^\/wiki\/File:/i.test(new URL(page).pathname)||!l||!author||author.length>6000)return null;
 if(approved&&(p.subject_verified!==true||p.rights_reviewed!==true||!alt))return null;
 return {src:src,page:page,author:author,licence:l.label,licence_url:l.url,alt:approved?alt:(p.pre&&alt?alt:'Unverified reference image: '+(title||'Wikimedia Commons file')),title:title,subject_verified:!!approved,pre:!!p.pre,attribution:plain(p.attribution)};
}
function rows(list,approved){var seen=new Set();return (Array.isArray(list)?list:[]).map(function(p){return row(p,approved)}).filter(function(p){if(!p||seen.has(p.src))return false;seen.add(p.src);return true}).slice(0,5)}
function pick(pages){var out=[];Object.keys(pages||{}).forEach(function(key){var p=pages[key],i=p&&p.imageinfo&&p.imageinfo[0];if(!i||i.mime!=='image/jpeg'||!(i.width>=900)||i.height>i.width*1.2||BAD.test(p.title||''))return;var m=i.extmetadata||{},value=function(k){return m[k]&&m[k].value||''};out.push({src:i.thumburl,page:i.descriptionurl,author:value('Artist'),licence:value('LicenseShortName'),licence_url:value('LicenseUrl'),title:p.title,attribution:value('Attribution')})});return rows(out,false)}
function element(tag,text){var e=D.createElement(tag);if(text!==undefined)e.textContent=text;return e}
function link(text,href){var a=element('a',text);a.href=href;a.target='_blank';a.rel='noopener';return a}
function show(box,photos){
 if(!photos.length){box.hidden=true;box.replaceChildren();return;} /* 24.9.39: no photo – no empty placeholder */
 box.classList.remove('dmPh0');
 box.hidden=false;box.classList.add('on');box.replaceChildren();box.setAttribute('role','region');box.setAttribute('aria-label','Reference photographs');
 var verified=photos.every(function(p){return p.subject_verified}),pre=photos.every(function(p){return p.pre}),note=element('p',verified?'Reviewed photographs of this subject':pre?'Free photos from Wikimedia Commons – checked for licence, size and place':box.dataset.q?'Free photos from Wikimedia Commons, found by name':'Free photos from Wikimedia Commons, of and around this place');note.className='dmPhotoSource';box.appendChild(note);
 var slides=element('div');slides.className='dmRotS';var figures=[];
 photos.forEach(function(p,i){var f=element('figure');f.className='dmRotF'+(i?'':' cur');f.hidden=!!i;var im=element('img');im.src=p.src;im.alt=p.alt;im.loading=i?'lazy':'eager';im.decoding='async';im.referrerPolicy='no-referrer';f.appendChild(im);var cap=element('figcaption');cap.append(D.createTextNode(p.author+' | '),link(p.licence,p.licence_url),D.createTextNode(' | '),link('Source file',p.page));if(p.attribution)cap.appendChild(element('span',' | '+p.attribution));f.appendChild(cap);slides.appendChild(f);figures.push(f);im.addEventListener('error',function(){im.hidden=true;f.classList.add('bad');cap.prepend(D.createTextNode('Image unavailable. '));if(figures.every(function(x){return x.classList.contains('bad')}))ph(box,'none');});});box.appendChild(slides);
 var controls=element('div');controls.className='dmPhotoControls';var previous=element('button','Previous'),next=element('button','Next'),status=element('span');previous.type=next.type='button';status.className='dmPhotoStatus';status.setAttribute('role','status');status.setAttribute('aria-live','polite');controls.append(previous,status,next);box.appendChild(controls);var current=0;
 function go(i){figures[current].hidden=true;figures[current].classList.remove('cur');current=(i+figures.length)%figures.length;figures[current].hidden=false;figures[current].classList.add('cur');status.textContent=(current+1)+' of '+figures.length;}
 var hold=false,paused=false,RM=W.matchMedia&&W.matchMedia('(prefers-reduced-motion: reduce)').matches,pause=element('button','Pause');pause.type='button';pause.className='dmRotP';pause.setAttribute('aria-pressed','false');
 previous.onclick=function(){go(current-1);paused=true;sync()};next.onclick=function(){go(current+1);paused=true;sync()};
 function sync(){pause.textContent=paused?'Play':'Pause';pause.setAttribute('aria-pressed',paused?'true':'false')}
 pause.onclick=function(){paused=!paused;sync()};
 if(photos.length===1){previous.hidden=next.hidden=true;}else if(!RM){controls.appendChild(pause);setInterval(function(){if(!hold&&!paused&&!D.hidden&&box.isConnected)go(current+1)},6000);}
 box.addEventListener('mouseenter',function(){hold=true});box.addEventListener('mouseleave',function(){hold=false});box.addEventListener('focusin',function(){hold=true});box.addEventListener('focusout',function(){hold=false});
 var x0=null;box.addEventListener('touchstart',function(e){x0=e.touches[0].clientX},{passive:true});box.addEventListener('touchend',function(e){if(x0==null)return;var dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>40){go(current+(dx<0?1:-1));paused=true;sync()}x0=null},{passive:true});
 go(0);
 if(verified&&box.dataset.hero){var hero=D.querySelector('.dmSpHero');if(hero)hero.hidden=true;}
}
function ph(box,state){if(state!=='load'){box.hidden=true;box.replaceChildren();return;}var ic=box.dataset.q?'fish':'wave';box.hidden=false;box.classList.remove('on');box.classList.add('dmPh0');box.innerHTML='<div class="dmPhB"><span class="dmPhI"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-'+ic+'"/></svg></span><img class="dmPhL" src="/img/logo25-a5bb62b7bc.webp" alt="DipMapper" width="150" height="37"><span class="dmPhT">'+(state==='load'?'Loading photos…':'No free photo of '+(box.dataset.name?esc(box.dataset.name):'this place')+' yet')+'</span></div>';}

/* 24.9.43: a photo must belong to the place – its file name has to carry a distinctive word of the place name (or of the topic for topic pages). Generic words such as "water park", "beach" or "lake" never count on their own. */
var GEN=/^(the|and|with|from|near|over|under|park|parks|water|waters|beach|beaches|lake|lakes|river|rivers|sea|bay|island|islands|indoor|outdoor|national|nature|natural|reserve|spring|springs|thermal|bath|baths|baden|pool|pools|falls|fall|waterfall|cave|caves|coast|harbour|harbor|port|marina|boat|boats|trip|tour|tours|cruise|cruises|ferry|ferries|centre|center|aquarium|museum|world|sealife|life|resort|hotel|club|grand|great|little|small|blue|green|white|black|north|south|east|west|upper|lower|saint|santa|playa|plage|praia|strand|spiaggia|lago|laguna|lagoon|see|lac|tour|swim|swimming|diving|snorkelling|snorkeling|kayak|kayaking|rafting|whale|watching|dolphin|beach|bar|restaurant|lido|place|area|town|city|old|new|spot|site|view|point)$/;
function fold(s){return String(s||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/ß/g,'ss').replace(/[^a-z0-9]+/g,' ')}
function toks(s){return fold(s).split(' ').filter(function(w){return w.length>=4&&!GEN.test(w)})}
function relOk(p,box){var nm=box.dataset.q||box.dataset.name||'';var t=toks(nm.split('|')[0]);var ti=fold((p.title||'')+' '+(p.alt||''));if(!t.length){var all=fold(nm.split('|')[0]).split(' ').filter(function(w){return w.length>=4});return all.length>0&&all.every(function(w){return ti.indexOf(w)>=0||(w.length>5&&ti.indexOf(w.slice(0,5))>=0)})}for(var i=0;i<t.length;i++){if(ti.indexOf(t[i])>=0||(t[i].length>6&&ti.indexOf(t[i].slice(0,6))>=0))return true}return false}
W.dmPhotoRel=relOk;
function esc(s){return String(s||'').replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function path(){return location.pathname.replace(/\.html$/,'').replace(/\/$/,'')||'/'}
function load(box){
 var manifest=W.DM_APPROVED_PHOTOS;
 if(manifest&&manifest.schema===1&&manifest.records&&Object.prototype.hasOwnProperty.call(manifest.records,path())){show(box,rows(manifest.records[path()],true));return;}
 var rawA=box.dataset.la,rawB=box.dataset.lo,a=Number(rawA),b=Number(rawB),q=box.dataset.q,request;
 /* 24.0: several searches in turn – exact name, then photos taken at the place, then the plain name – until there are three photos */
 var S=function(x){return API+'&generator=search&gsrnamespace=6&gsrlimit=20&gsrsearch='+encodeURIComponent('filetype:bitmap '+x)},nm=(box.dataset.name||'').trim(),geo=rawA&&rawB&&Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a)<=90&&Math.abs(b)<=180,reqs=[];
 var wpEl=box.dataset.hero&&D.querySelector('[data-wp]'),wp=wpEl&&wpEl.getAttribute('data-wp');if(wp&&!q)reqs.push({wk:1,u:'https://en.wikipedia.org/w/api.php?action=query&format=json&origin=*&redirects=1&titles='+encodeURIComponent(wp)+'&generator=images&gimlimit=30&prop=imageinfo&iiprop=url|size|mime|extmetadata&iiurlwidth=1280'});
 if(q){reqs.push(S('"'+q+'"'),S(q));}
 else{if(nm)reqs.push(S('"'+nm+'"'));if(geo)reqs.push(API+'&generator=geosearch&ggsnamespace=6&ggslimit=30&ggsradius=3000&ggscoord='+a+'|'+b);if(nm)reqs.push(S(nm));}
 if(!reqs.length){box.hidden=true;return;}
 request=reqs[0];
 var key='dm_refphotos_v3_'+(q||a.toFixed(3)+','+b.toFixed(3));
 try{var c=JSON.parse(sessionStorage.getItem(key)||'null');if(c&&typeof c.at==='number'&&c.at<=Date.now()&&Date.now()-c.at<TTL){var cached=rows(c.rows,false);if(cached.length){show(box,cached);return;}}}catch(e){}
 ph(box,'load');
 var got=[];
 /* 24.1: photos checked in advance by the weekly job (licence, size, distance to the place, name) come first */
 var pk=W.dmPreKey&&W.dmPreKey(q||nm,geo?a:null,geo?b:null);
 if(pk){W.dmPre(pk).then(function(list){var pr=rows((list||[]).map(function(x){return {src:x.s,page:x.p,author:x.a,licence:x.l,licence_url:x.u,title:x.t,alt:x.t?x.t.replace(/^File:|\.jpe?g$/gi,'').replace(/_/g,' '):'',pre:true}}),false);pr=pr.filter(function(x){return !x.title||relOk(x,box)});if(pr.length>=2){show(box,pr);return}got=pr;one(0)});return;}
 function one(i){
  if(i>=reqs.length||got.length>=3){var photos=rows(got,false);if(photos.length){try{sessionStorage.setItem(key,JSON.stringify({at:Date.now(),rows:photos}))}catch(e){}}show(box,photos);return;}
  var controller=new AbortController(),timer=setTimeout(function(){controller.abort()},8000);
  var rq=reqs[i],wk=rq&&rq.wk;fetch(wk?rq.u:rq,{signal:controller.signal,credentials:'omit'}).then(function(r){if(!r.ok)throw Error('Photo service unavailable');return r.json()}).then(function(j){if(j.error)throw Error('Photo query rejected');var bad=W.dmBadPhoto;pick(j.query&&j.query.pages).forEach(function(p){if(!(bad&&bad(p.src))&&(wk||relOk(p,box))&&!got.some(function(g){return g.src===p.src}))got.push(p)})}).catch(function(){}).then(function(){clearTimeout(timer);one(i+1)});
 }
 one(0);
}
W.dmPhotosInit=function(){init()};
function init(){D.querySelectorAll('.dmRot:not(.done)').forEach(function(b){b.classList.add('done');load(b)})}
if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',init);else init();
})(window,document);
