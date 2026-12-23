/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/*! DipMapper (c) 2026 Torsten Sauter. All rights reserved. dipmapper.com/terms */
/* Live OpenStreetMap samples near a point or in a map view (beach bars, fish and waterside dining, piers). Bounded samples, not complete inventories;
   a mapped feature is not a verified entrance or boarding point. Review fixes from the 23.72 audit included. Data (c) OpenStreetMap contributors, ODbL. */
(function (W) {
  'use strict';
  var D=document,R=Math.PI/180,TTL=15*60*1000,MAX_CACHE=32;
  /*osm99*/var MIR=['https://overpass-api.de/api/interpreter','https://overpass.private.coffee/api/interpreter','https://overpass.kumi.systems/api/interpreter'];
  var cache=new Map(),pending=new Map(),states=new WeakMap(),observed=new WeakSet();
  function E(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
  function ic(n){return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-'+n+'"/></svg>'}
  function number(n){return typeof n==='number'&&Number.isFinite(n)}
  function point(la,lo){return number(la)&&number(lo)&&Math.abs(la)<=90&&Math.abs(lo)<=180}
  function km(a,b,c,d){var x=Math.sin((c-a)*R/2),y=Math.sin((d-b)*R/2);return 12742*Math.asin(Math.sqrt(Math.min(1,Math.max(0,x*x+Math.cos(a*R)*Math.cos(c*R)*y*y))))}
  var F = {
    bars: function (A) { return 'nwr' + A + '[amenity~"^(bar|cafe|restaurant|pub|biergarten)$"][name~"beach|plage|strand|playa|spiaggia|praia|lido|chiringuito|plaj|paralia|seebad|badi|strandbad|beach club",i];nwr' + A + '[leisure=beach_resort][name];'; },
    piers: function (A) { return 'nwr' + A + '[amenity=ferry_terminal];nwr' + A + '[man_made=pier][name];nwr' + A + '[leisure=marina][name];'; },
    fish: function (A) { return 'nwr' + A + '[amenity~"^(restaurant|fast_food)$"][cuisine~"seafood|fish|oyster",i][name];'; },
    camp: function (A) { return 'nwr' + A + '[tourism~"^(camp_site|caravan_site)$"][name];'; },
    dive: function (A) { return 'nwr' + A + '[sport~"scuba_diving|free_diving|diving"][name];nwr' + A + '[shop=scuba_diving][name];nwr' + A + '[amenity=dive_centre][name];'; },
    all: function (A) { return 'nwr' + A + '[amenity~"^(restaurant|bar|pub|cafe|biergarten|fast_food|ice_cream)$"][name];'; },  /* 24.9.53: every named place to eat and drink in view, inland too */
    water: function (A) { return 'nwr' + A + '[amenity~"^(restaurant|bar|cafe)$"][name~"lake|lac|lago|see|sea|mare|meer|port|porto|harbour|harbor|hafen|haven|marina|quai|quay|kai|ufer|shore|beach|plage|strand|playa|spiaggia|praia|bay|baia|bahia|pier|jetty|fisch|fish|poisson|pesce|pescado|peixe|ocean|island|isla|isola|lido",i];'; }
  };
  var RAD = { dive: 25000, bars: 6000, piers: 8000, fish: 8000, water: 2500, camp: 6000 };
  function around(k, la, lo) { return '(around:' + RAD[k] + ',' + la + ',' + lo + ')'; }
  var Q = {
    bars: function (la, lo) { return '[out:json][timeout:20];(' + F.bars(around('bars', la, lo)) + ');out center 40;'; },
    fish: function (la, lo) { return '[out:json][timeout:25];(' + F.fish(around('fish', la, lo)) + ')->.a;(' + F.fish('(around:25000,' + la + ',' + lo + ')') + ')->.b;.a out center 40;.b out center 25;'; },
    piers: function (la, lo) { return '[out:json][timeout:20];(' + F.piers(around('piers', la, lo)) + ');out center 40;'; },
    dive: function (la, lo) { return '[out:json][timeout:25];(' + F.dive(around('dive', la, lo)) + ');out center 60;'; },
    food: function (la, lo) { return '[out:json][timeout:25];(' + F.fish(around('fish', la, lo)) + F.water(around('water', la, lo)) + ');out center 60;'; }
  };

  function label(t,k){
    if(k==='dive')return t.shop==='scuba_diving'?'Dive shop':t.amenity==='dive_centre'?'Dive centre':/free_diving/.test(t.sport||'')?'Freediving spot':'Dive site';
    if(t.tourism==='camp_site')return t.tents==='no'?'Campsite (no tents)':'Campsite';
    if(t.tourism==='caravan_site')return 'Caravan site';
    if(t.amenity==='ferry_terminal')return 'Ferry terminal';
    if(t.leisure==='marina')return 'Marina';
    if(t.man_made==='pier')return 'Pier';
    if(t.leisure==='beach_resort')return 'Beach club';
    if(k==='fish'||(k==='food'&&/seafood|fish|oyster/i.test(t.cuisine||'')))return /oyster/i.test(t.cuisine)?'Oyster bar':/fish_and_chips/i.test(t.cuisine)?'Fish & chips':'Seafood restaurant';
    if(k==='all')return /seafood|fish|oyster|sushi/i.test(t.cuisine||'')?'fish':({restaurant:'restaurant',bar:'bar',pub:'pub',cafe:'cafe',biergarten:'beergarden',fast_food:'snack',ice_cream:'icecream'})[t.amenity]||'restaurant';
    if(k==='water'||k==='food')return ({bar:'Bar',cafe:'Café',restaurant:'Restaurant'})[t.amenity]?({bar:'Bar',cafe:'Café',restaurant:'Restaurant'})[t.amenity]+' by the water':'By the water';
    return ({bar:'Beach bar',cafe:'Beach café',restaurant:'Beach restaurant',pub:'Pub',biergarten:'Beer garden'})[t.amenity]||'Beach bar';
  }
  function items(j,k){
    if(!j||!Array.isArray(j.elements)||j.remark||j.error)throw Error('OSM query incomplete or invalid');
    var seen=new Set(),out=[];
    j.elements.forEach(function(x){
      if(!x||!['node','way','relation'].includes(x.type)||!Number.isSafeInteger(x.id)||x.id<=0)return;
      var p=x.center||x,t=x.tags||{},id=x.type+'/'+x.id;
      if(!point(p.lat,p.lon)||typeof t.name!=='string'||!t.name.trim()||seen.has(id))return;
      var im='',wc=t.wikimedia_commons||'';if(/^File:/i.test(wc))im='https://commons.wikimedia.org/wiki/Special:FilePath/'+encodeURIComponent(wc.replace(/^File:/i,''))+'?width=480';else if(/^https:\/\/[^\s]+\.(jpe?g|png|webp)(\?|$)/i.test(t.image||''))im=t.image;
      var ad=[t['addr:street']?(t['addr:street']+(t['addr:housenumber']?' '+t['addr:housenumber']:'')):'',t['addr:city']||t['addr:place']||''].filter(Boolean).join(', ').slice(0,120);
      var wb=t.website||t['contact:website']||'';wb=safeWebsite(wb);
      var cu=(t.cuisine||'').split(';').map(function(s){return s.trim().replace(/_/g,' ')}).filter(Boolean).slice(0,3).join(', ');
      seen.add(id);out.push({n:t.name.trim().slice(0,300),t:label(t,k),la:p.lat,lo:p.lon,id:id,o:typeof t.opening_hours==='string'?t.opening_hours.slice(0,200):'',im:im.slice(0,400),ad:ad,wb:wb.slice(0,300),cu:cu.slice(0,80),ou:t.outdoor_seating==='yes'});
    });return out;
  }
  function budget(){try{var k='dm_osm_budget',n=Date.now(),b=JSON.parse(localStorage.getItem(k)||'[]').filter(function(t){return typeof t==='number'&&n-t<36e5&&t<=n});if(b.length>=150)return false;b.push(n);localStorage.setItem(k,JSON.stringify(b));return true}catch(e){return true}}
  /* shared edge cache when the site runs on Cloudflare (/api/osm); on GitHub Pages the ping is a 404 and nothing changes */
  var PX=null;
  function timed(u,o,ms){var c=W.AbortController?new AbortController():null,t;return Promise.race([fetch(u,Object.assign({},o||{},{signal:c?c.signal:undefined})),new Promise(function(_,reject){t=setTimeout(function(){if(c)c.abort();reject(Error('Provider timeout'))},ms)})]).finally(function(){clearTimeout(t)})}
  function proxy(){
    if(PX&&PX.at<=Date.now()&&Date.now()-PX.at<300000)return PX.p;
    var p=timed('/api/osm/ping',{credentials:'omit',cache:'no-store'},3000).then(function(r){if(r.status===204)return true;if(r.status===404||r.status===405)return false;throw Error('Discovery service unavailable')}).catch(function(e){PX=null;throw e});PX={at:Date.now(),p:p};return p;
  }
  function one(u,q){return timed(u,{method:'POST',body:'data='+encodeURIComponent(q),headers:{'Content-Type':'application/x-www-form-urlencoded'},credentials:'omit'},25000).then(function(r){if(!r.ok)throw Error('OSM service unavailable ('+r.status+')');return r.json()}).then(function(j){if(!j||!Array.isArray(j.elements)||j.error)throw Error('Incomplete OSM response');if(j.remark&&!j.elements.length)throw Error('OSM runtime');if(j.remark)delete j.remark;return j})}
  function hedge(q){return new Promise(function(res,rej){var done=false,started=0,failed=0;function go(k){if(done||k<started||k>=MIR.length)return;started=k+1;one(MIR[k],q).then(function(j){if(!done){done=true;res(j)}},function(e){failed++;if(failed>=MIR.length&&!done)rej(e);else go(started)})}go(0);setTimeout(function(){go(1)},3500);setTimeout(function(){go(2)},8000)})}
  async function request(q,i){
    i=i||0;if(!i&&!budget())throw Error('Hourly lookup limit reached');
    if(!i&&await proxy()){
      var pr=await timed('/api/osm',{method:'POST',body:'data='+encodeURIComponent(q),headers:{'Content-Type':'application/x-www-form-urlencoded'},credentials:'omit'},30000);
      if(!pr.ok)throw Error('Shared discovery service unavailable ('+pr.status+')');
      var pj=await pr.json();if(!pj||!Array.isArray(pj.elements)||pj.remark||pj.error)throw Error('Incomplete shared discovery response');return pj;
    }
    if(!i)return hedge(q);
    try{
      var r=await timed(MIR[i],{method:'POST',body:'data='+encodeURIComponent(q),headers:{'Content-Type':'application/x-www-form-urlencoded'},credentials:'omit'},30000);
      if(!r.ok){var e=Error('OSM service unavailable ('+r.status+')');e.retryable=r.status>=500||r.status===429;throw e}
      var j=await r.json();if(!j||!Array.isArray(j.elements)||j.error)throw Error('Incomplete OSM response');if(j.remark&&!j.elements.length){var e2=Error('OSM runtime');e2.retryable=true;throw e2}if(j.remark)delete j.remark;return j;
    }catch(e){if(i+1<MIR.length&&(e.name==='AbortError'||e instanceof TypeError||e.retryable||e.message==='Provider timeout'))return request(q,i+1);throw e}
  }
  function get(q){
    var c=cache.get(q),now=Date.now();if(c&&c.at<=now&&now-c.at<TTL)return Promise.resolve(c.value);
    if(pending.has(q))return pending.get(q);
    var p=request(q).then(function(j){cache.delete(q);cache.set(q,{at:Date.now(),value:j});while(cache.size>MAX_CACHE)cache.delete(cache.keys().next().value);return j}).finally(function(){pending.delete(q)});
    pending.set(q,p);return p;
  }
  /* opening_hours: the common simple forms only ("Mo-Su 10:00-23:00", "Mo-Fr 11:00-22:00; Sa,Su 10:00-01:00", "24/7"); anything else → no claim */
  var DAYS = ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'];
  function nowIn(tz) { try { var p = new Intl.DateTimeFormat('en-GB', { timeZone: tz || undefined, weekday: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(new Date()), o = {}; p.forEach(function (x) { o[x.type] = x.value; }); return { d: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].indexOf(o.weekday), m: (+o.hour) * 60 + (+o.minute) }; } catch (e) { var n = new Date(); return { d: (n.getDay() + 6) % 7, m: n.getHours() * 60 + n.getMinutes() }; } }
  function parseOH(s) {
    s = String(s || '').trim(); if (!s) return null; if (s === '24/7') return { all: 1 };
    var wk = [null, null, null, null, null, null, null], ok = true;
    s.split(';').forEach(function (r) {
      r = r.trim(); if (!r || !ok) return; if (/\b(?:PH|SH)\b/.test(r)) { ok=false; return; }
      var m = r.match(/^((?:(?:Mo|Tu|We|Th|Fr|Sa|Su)(?:-(?:Mo|Tu|We|Th|Fr|Sa|Su))?)(?:,(?:Mo|Tu|We|Th|Fr|Sa|Su)(?:-(?:Mo|Tu|We|Th|Fr|Sa|Su))?)*)?\s*(.*)$/);
      if (!m) { ok = false; return; }
      var ds = [], spec = m[1] || 'Mo-Su', tt = m[2].trim();
      spec.split(',').forEach(function (p) { var a = p.split('-'), i = DAYS.indexOf(a[0]), j = DAYS.indexOf(a[1] || a[0]); for (var k = i; ; k = (k + 1) % 7) { ds.push(k); if (k === j) break; } });
      var iv = [];
      if (tt === 'off' || tt === 'closed') iv = [];
      else { tt.split(',').forEach(function (x) { var q = x.trim().match(/^(\d{1,2}):(\d\d)-(\d{1,2}):(\d\d)$/); if (!q || +q[1]>23 || +q[2]>59 || +q[3]>24 || +q[4]>59 || (+q[3]===24 && +q[4]!==0)) { ok = false; return; } var a = q[1] * 60 + +q[2], b = q[3] * 60 + +q[4]; if (b <= a) b += 1440; iv.push([a, b]); }); }
      ds.forEach(function (d) { wk[d] = iv; });
    });
    return ok && wk.some(function (x) { return x !== null; }) ? { wk: wk.map(function (x) { return x || []; }) } : null;
  }
  function hm(m) { m = m % 1440; return ('0' + Math.floor(m / 60)).slice(-2) + ':' + ('0' + m % 60).slice(-2); }
  function openNow(s, tz) {
    var o = parseOH(s); if (!o) return null; if (o.all) return { open: true, txt: '<b class="oOpen">Listed hours: 24/7</b>' };
    if (!tz) return null; try { new Intl.DateTimeFormat('en', {timeZone:tz}).format(); } catch(e) { return null; }
    var n = nowIn(tz), prev = (n.d + 6) % 7, iv = o.wk[n.d], pv = o.wk[prev];
    if (iv === null && pv === null) return null;
    var k, x;
    if (pv) for (k = 0; k < pv.length; k++) { x = pv[k]; if (x[1] > 1440 && n.m < x[1] - 1440) return { open: true, txt: '<b class="oOpen">Listed hours: open</b> until ' + hm(x[1]) }; }
    if (iv) for (k = 0; k < iv.length; k++) { x = iv[k]; if (n.m >= x[0] && n.m < x[1]) return { open: true, txt: '<b class="oOpen">Listed hours: open</b> until ' + hm(x[1]) }; }
    if (iv) for (k = 0; k < iv.length; k++) { x = iv[k]; if (n.m < x[0]) return { open: false, txt: '<b class="oShut">Listed hours: closed</b> · opens ' + hm(x[0]) }; }
    return iv ? { open: false, txt: '<b class="oShut">Listed hours: closed</b>' } : null;
  }
  function list(k,la,lo){
    if(!Q[k]||!point(la,lo))return Promise.reject(Error('Invalid point'));
    return baked(k,la,lo).catch(function(){return get(Q[k](la.toFixed(4),lo.toFixed(4)))}).then(function(j){return items(j,k).map(function(x){return Object.assign({},x,{wb:safeWebsite(x.wb),im:(/^https:\/\/commons\.wikimedia\.org\/wiki\/Special:FilePath\//.test(x.im||'')?x.im:''),o:typeof x.o==='string'?x.o:'',d:km(la,lo,x.la,x.lo)})}).sort(function(a,b){return a.d-b.d})});
  }
  function bbox(k,s,w,n,e){
    if(!F[k]||k==='food'||![s,w,n,e].every(number)||s< -90||n>90||s>=n)return Promise.reject(Error('Invalid map bounds'));
    var span=e-w;if(span<0)span+=360;
    if(span<=0||span>3||n-s>3)return Promise.reject(Error('Zoom in for a bounded OSM search'));
    var west=((w+180)%360+360)%360-180,east=west+span;
    var bounds=east>180?[[s,west,n,180],[s,-180,n,east-360]]:[[s,west,n,east]];
    var lim=k==='all'?400:150,q='[out:json][timeout:25];('+bounds.map(function(b){return F[k]('('+b.map(function(v){return v.toFixed(3)}).join(',')+')')}).join('')+');out center '+lim+';';
    return get(q).then(function(j){var a=items(j,k);a.limited=j.elements.length>=lim;return a});
  }
  function safeWebsite(v){try{var u=new URL(v);return /^https?:$/.test(u.protocol)&&!u.username&&!u.password?u.href:''}catch(e){return ''}}
  function validStored(c){return c&&c.version===4&&number(c.at)&&c.at<=Date.now()&&Date.now()-c.at<TTL&&Array.isArray(c.rows)&&c.rows.every(function(x){return x&&point(x.la,x.lo)&&typeof x.n==='string'&&typeof x.t==='string'&&/^(node|way|relation)\/[1-9]\d*$/.test(x.id)&&(!x.wb||!!safeWebsite(x.wb))})}
  function baked(k,la,lo){return fetch('/water/osm/'+la.toFixed(2)+'_'+lo.toFixed(2)+'.json',{cache:'no-cache'}).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){var e=j&&j[k==='piers'?'none':k];if(!Array.isArray(e)||!e.length)throw 0;return{elements:e,osm3s:{timestamp_osm_base:j.at}}})}
  function render(el,force){
    if(!el||!Q[el.dataset.k])return;
    var a=el.dataset.la,b=el.dataset.lo,la=Number(a),lo=Number(b),k=el.dataset.k;
    if(a==null||b==null||!a.trim()||!b.trim()||!point(la,lo)){states.delete(el);el.hidden=false;el.textContent='Nearby listings need valid coordinates.';return}
    var key=k+'_'+la.toFixed(3)+'_'+lo.toFixed(3),old=states.get(el);
    if(!force&&old&&old.key===key&&Date.now()-old.at<TTL)return;
    var state={key:key,at:Date.now()};states.set(el,state);
    function active(){return states.get(el)===state}
    var title=k==='bars'?'Sundowner: beach bars nearby':k==='food'?'Fish restaurants and dining by the water':k==='fish'?'Fish and seafood restaurants nearby':'Piers, ferry terminals and marinas nearby';
    el.hidden=false;el.innerHTML=(el.dataset.cards?'':'<h3>'+ic(k==='bars'?'sunrise':(k==='food'||k==='fish')?'fish':'boat')+' '+title+'</h3>')+'<p class="osmS"></p><div class="osmB" role="status" aria-live="polite">Looking around on OpenStreetMap…</div><p class="osmC">From OpenStreetMap (© contributors, ODbL)'+(k==='food'?': fish and seafood restaurants within 8 km, and places by the water within 2.5 km':'')+'. Distances are straight lines – check opening times before you go.</p>';
    var body=el.querySelector('.osmB'),storageKey='dm_osm_'+key;
    function more(){var q=k==='bars'?'beach bar':(k==='food'||k==='fish')?'seafood restaurant':'ferry terminal',p=D.createElement('p');p.className='osmMore';p.innerHTML='<a href="https://www.google.com/maps/search/'+encodeURIComponent(q)+'/@'+la.toFixed(4)+','+lo.toFixed(4)+',14z" target="_blank" rel="noopener">'+ic('map')+' Show '+(k==='bars'?'beach bars':(k==='food'||k==='fish')?'seafood restaurants':'ferry terminals')+' around here on Google Maps</a>';return p}
    if(k==='bars'&&W.DMToday&&W.DMToday.sunForDay){try{var tz=el.dataset.tz;if(!tz)throw Error('Destination timezone missing');new Intl.DateTimeFormat('en',{timeZone:tz}).format();var ss=W.DMToday.sunForDay(Date.now(),la,lo,tz).set;if(number(ss))el.querySelector('.osmS').textContent='Sunset today: '+new Date(ss).toLocaleString('en-GB',{timeZone:tz,day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})+' local time – be there half an hour early.'}catch(e){}}
    var stored=null;try{var v=JSON.parse(sessionStorage.getItem(storageKey)||'null');if(!force&&validStored(v))stored=v;else if(v)sessionStorage.removeItem(storageKey)}catch(e){}
    var job=stored?Promise.resolve(stored):baked(k,la,lo).catch(function(){return get(Q[k](la.toFixed(4),lo.toFixed(4)))}).then(function(j){var v={version:4,at:Date.now(),rows:items(j,k),limited:j.elements.length>=(k==='food'?60:40),base:j.osm3s&&j.osm3s.timestamp_osm_base||null};try{sessionStorage.setItem(storageKey,JSON.stringify(v))}catch(e){}return v});
    job.then(function(v){if(!active())return;var seen=new Set();var o=v.rows.filter(function(x){if(seen.has(x.id))return false;seen.add(x.id);return true}).map(function(x){return Object.assign({},x,{wb:safeWebsite(x.wb),im:(/^https:\/\/commons\.wikimedia\.org\/wiki\/Special:FilePath\//.test(x.im||'')?x.im:''),o:typeof x.o==='string'?x.o:'',d:km(la,lo,x.la,x.lo)})}).sort(function(a,b){return a.d-b.d}).slice(0,el.dataset.cards?16:(k==='food'?10:8));
      var fetched=' Retrieved '+new Date(v.at).toISOString().replace('T',' ').slice(0,16)+' UTC.';
      
      if(!o.length){body.textContent=(k==='bars'?'No beach bars':(k==='food'||k==='fish')?'No fish or seafood restaurants':'No piers, ferry terminals or marinas')+' are mapped nearby on OpenStreetMap yet.';body.appendChild(more());return}
      if(el.dataset.cards){body.innerHTML='<div class="osmCards">'+o.map(function(x){var q=openNow(x.o,el.dataset.tz),dist=(x.d<1?Math.round(x.d*1000)+' m':x.d.toFixed(1)+' km');
        return '<article class="osmCard">'+(x.im?'<div class="osmPh"><img src="'+E(x.im)+'" alt="'+E(x.n)+'" loading="lazy" decoding="async" referrerpolicy="no-referrer"><a class="osmCr" href="'+E(x.im.replace('Special:FilePath/','File:').replace(/\?.*$/,''))+'" target="_blank" rel="noopener">Photo: Wikimedia Commons</a></div>':'<div class="osmPh none">'+ic(k==='bars'?'sunrise':'fish')+'</div>')
          +'<div class="osmBd"><h4>'+E(x.n)+'</h4><p class="osmT">'+E(x.t)+(x.cu?' · '+E(x.cu):'')+(x.ou?' · terrace':'')+'</p>'
          +(x.ad?'<p class="osmA">'+ic('pin')+' '+E(x.ad)+'</p>':'')+'<p class="osmM">'+ic('locate')+' '+dist+(q?' · '+q.txt:'')+'</p>'
          +'<p class="osmX"><a href="/spots?lat='+x.la.toFixed(5)+'&amp;lon='+x.lo.toFixed(5)+'&amp;name='+encodeURIComponent(x.n)+'">'+ic('map')+' Map</a>'+(safeWebsite(x.wb)?'<a href="'+E(x.wb)+'" target="_blank" rel="noopener nofollow">'+ic('globe')+' Website</a>':'')+'</p></div></article>'}).join('')+'</div>';
        [].forEach.call(body.querySelectorAll('.osmPh img'),function(im){im.addEventListener('error',function(){im.parentNode.classList.add('none');im.parentNode.innerHTML=ic(k==='bars'?'sunrise':'fish')})});return}
      body.innerHTML='<ul class="osmL">'+o.map(function(x){return '<li><a href="https://www.openstreetmap.org/'+x.id+'" target="_blank" rel="noopener"><b>'+E(x.n)+'</b><small>'+E(x.t)+' | '+(x.d<1?Math.round(x.d*1000)+' m':x.d.toFixed(1)+' km')+' straight line'+(function(){var q=openNow(x.o,el.dataset.tz);return q?' | '+q.txt:''})()+'</small></a><a class="osmGo" href="https://www.openstreetmap.org/?mlat='+x.la.toFixed(5)+'&amp;mlon='+x.lo.toFixed(5)+'#map=16/'+x.la.toFixed(5)+'/'+x.lo.toFixed(5)+'" target="_blank" rel="noopener" aria-label="View mapped location of '+E(x.n)+'">'+ic('locate')+'</a></li>'}).join('')+'</ul>';
    }).catch(function(){if(!active())return;body.innerHTML='This list could not load just now. <button type="button" class="osmR">Try again</button>';body.appendChild(more());body.querySelector('.osmR').onclick=function(){render(el,true)}});
  }
  var io='IntersectionObserver'in W?new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){io.unobserve(e.target);render(e.target)}})},{rootMargin:'300px'}):null;
  function all(){D.querySelectorAll('.dmOsm').forEach(function(el){if(!io){render(el);return}if(!observed.has(el)){observed.add(el);io.observe(el)}})}
  W.DMNear={render:render,all:all,bbox:bbox,list:list,open:openNow,parseOH:parseOH};
  if(D.readyState==='loading')D.addEventListener('DOMContentLoaded',all);else all();
})(window);
