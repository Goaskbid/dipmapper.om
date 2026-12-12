/*! © 2026 DipMapper.com, Torsten Sauter. All rights reserved. Reuse only as allowed at https://dipmapper.com/terms#rights */
/* DipMapper conditions pack (23.77): sea temperature and waves, validated clear-sky UV references, lunar timing references,
   and a personal water log. No account, nothing leaves the device except the public data requests below.
   Sea: MET Norway Oceanforecast 2.0 (CC BY 4.0, north-west Europe), NOAA WaveWatch III global waves and
   NASA JPL MUR sea-surface temperature via NOAA CoastWatch ERDDAP (free to use and redistribute). Moon: calculated here. */
(function (W) {
  var D = document, H = 36e5, DAY = 864e5, RAD = Math.PI / 180;
  function E(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function ic(n) { return '<svg class="ic" aria-hidden="true"><use href="/icons.svg#i-' + n + '"/></svg>'; }
  function tm(t, tz) { try { return new Date(t).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: tz || undefined }); } catch (e) { return new Date(t).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' }); } }
  function num(v) { return typeof v === 'number' && isFinite(v) ? v : null; }
  function ss(k,v){try{if(v===undefined){var c=JSON.parse(sessionStorage.getItem(k)||'null');return c&&typeof c.t==='number'&&c.t<=Date.now()&&Date.now()-c.t<3*H?c:null}sessionStorage.setItem(k,JSON.stringify({t:Date.now(),v:v}))}catch(e){return null}}
  function validPoint(la,lo){return num(la)!==null&&num(lo)!==null&&Math.abs(la)<=90&&Math.abs(lo)<=180}
  function distance(la,lo,a,b){var r=Math.PI/180,x=Math.sin((a-la)*r/2),y=Math.sin((b-lo)*r/2);return 12742*Math.asin(Math.sqrt(Math.min(1,x*x+Math.cos(la*r)*Math.cos(a*r)*y*y)))}
  function validTime(x,past,future){var t=Date.parse(x);return isFinite(t)&&t>=Date.now()-past&&t<=Date.now()+future?t:null}
  function when(t,tz){try{return new Date(t).toLocaleString('en-GB',{timeZone:tz||'UTC',day:'numeric',month:'short',year:'numeric',hour:'2-digit',minute:'2-digit'})+' '+(tz||'UTC')}catch(e){return new Date(t).toISOString()}}

  function compass(d) { return d == null ? '' : ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'][Math.round(((d % 360) + 360) % 360 / 45) % 8]; }

  /* ---------- moon: position (low-precision ephemeris), phase and solunar periods ---------- */
  function jd(t) { return t / DAY - 0.5 + 2440588 - 2451545; }
  function moonAlt(t, la, lo) {
    var d = jd(t), L = RAD * (218.316 + 13.176396 * d), M = RAD * (134.963 + 13.064993 * d), F = RAD * (93.272 + 13.22935 * d);
    var l = L + RAD * 6.289 * Math.sin(M), b = RAD * 5.128 * Math.sin(F), e = RAD * 23.4397;
    var ra = Math.atan2(Math.sin(l) * Math.cos(e) - Math.tan(b) * Math.sin(e), Math.cos(l)), dec = Math.asin(Math.sin(b) * Math.cos(e) + Math.cos(b) * Math.sin(e) * Math.sin(l));
    var th = RAD * (280.16 + 360.9856235 * d) + RAD * lo, ha = th - ra, phi = RAD * la;
    return Math.asin(Math.sin(phi) * Math.sin(dec) + Math.cos(phi) * Math.cos(dec) * Math.cos(ha)) / RAD;
  }
  var SYN = 29.530588853, NEW0 = Date.UTC(2000, 0, 6, 18, 14);
  function phase(t) {
    var age = (((t - NEW0) / DAY) % SYN + SYN) % SYN, lit = (1 - Math.cos(2 * Math.PI * age / SYN)) / 2;
    var nm = age < 1.85 ? 'New moon' : age < 5.54 ? 'Waxing crescent' : age < 9.23 ? 'First quarter' : age < 12.92 ? 'Waxing gibbous' : age < 16.61 ? 'Full moon' : age < 20.3 ? 'Waning gibbous' : age < 23.99 ? 'Last quarter' : age < 27.68 ? 'Waning crescent' : 'New moon';
    var dn = Math.min(age, SYN - age), df = Math.abs(age - SYN / 2);
    return { age: age, lit: lit, name: nm, strong: Math.min(dn, df) <= 2, good: Math.min(dn, df) <= 4 };
  }
  function solunar(la, lo, now) {
    now = now || Date.now();
    var st = 5 * 6e4, t0 = now - 3 * H, n = Math.round(30 * H / st), a = [], out = [];
    for (var i = 0; i <= n; i++) a.push(moonAlt(t0 + i * st, la, lo));
    for (i = 1; i < n; i++) {
      var t = t0 + i * st;
      if (a[i] > a[i - 1] && a[i] >= a[i + 1]) out.push({ k: 'major', c: t, w: H, why: a[i] > 0 ? 'moon overhead' : 'moon at its highest, below the horizon' });
      else if (a[i] < a[i - 1] && a[i] <= a[i + 1]) out.push({ k: 'major', c: t, w: H, why: 'moon underfoot' });
      if ((a[i - 1] < 0.125) !== (a[i] < 0.125)) out.push({ k: 'minor', c: t, w: H / 2, why: a[i] >= 0.125 ? 'moonrise' : 'moonset' });
    }
    return out.map(function (p) { return { k: p.k, s: p.c - p.w, e: p.c + p.w, why: p.why }; })
      .filter(function (p) { return p.e > now && p.s < now + 24 * H; }).sort(function (x, y) { return x.s - y.s; });
  }
  function solCard(la,lo,tz,where){
    if(!validPoint(la,lo))return '';
    var now=Date.now(),ps=solunar(la,lo,now),ph=phase(now);
    var nx=ps.filter(function(p){return p.k==='major'})[0],on=ps.filter(function(p){return p.s<=now})[0];
    var rng=function(p){return tm(p.s,tz)+'–'+tm(p.e,tz)};
    return '<h3>'+ic('fish')+' Fishing times'+(where?' at '+E(where):'')+'</h3>'+
      (on?'<p class="btW">Right now: <b>'+(on.k==='major'?'major':'minor')+' period</b> until '+tm(on.e,tz)+'</p>':nx?'<p class="btW">Next major period <b>'+rng(nx)+'</b></p>':'')+
      '<ul class="btL">'+ps.slice(0,4).map(function(p){return '<li><b>'+(p.k==='major'?'Major':'Minor')+'</b> '+rng(p)+' <small>('+E(p.why)+')</small></li>'}).join('')+'</ul>'+
      '<p class="btDet">'+ic('moon')+' '+E(ph.name)+', about '+Math.round(ph.lit*100)+'% lit.</p>'+
      '<p class="btSrc">Solunar periods – moon overhead, underfoot, rising and setting – calculated on your device. Many anglers plan around them, but this is not a fishing forecast and there is no guarantee of a better catch, and light, tide, weather and local rules matter more.</p>';
  }

  /* ---------- sea: temperature and waves ---------- */
  function j(u){var c=typeof AbortController!=='undefined'?new AbortController():null,t;return Promise.race([fetch(u,{credentials:'omit',signal:c?c.signal:undefined}).then(function(r){if(!r.ok)throw Error(r.status);return r.json()}),new Promise(function(_,reject){t=setTimeout(function(){if(c)c.abort();reject(Error('Provider timeout'))},8000)})]).finally(function(){clearTimeout(t)})}
  function metSea(la,lo){
    if(!validPoint(la,lo)||la<48||la>82||lo< -25||lo>45)return Promise.resolve(null);
    var off=[[0,0],[0.06,0],[-0.06,0],[0,0.1],[0,-0.1]],i=0;
    function next(){if(i>=off.length)return Promise.resolve(null);var o=off[i++],a=la+o[0],b=lo+o[1];if(!validPoint(a,b))return next();
      return j('https://api.met.no/weatherapi/oceanforecast/2.0/complete?lat='+a.toFixed(3)+'&lon='+b.toFixed(3)).then(function(r){
        var pr=r&&r.properties,m=pr&&pr.meta,u=m&&m.units,issued=m&&validTime(m.updated_at,24*H,5*60000),g=r&&r.geometry||pr&&pr.geometry,co=g&&g.coordinates;
        if(!pr||!Array.isArray(pr.timeseries)||!u||issued===null||!Array.isArray(co)||!validPoint(co[1],co[0])||distance(la,lo,co[1],co[0])>25)return next();
        var ts=pr.timeseries.filter(function(x){return x&&validTime(x.time,H,3*H)!==null}).sort(function(x,y){return Math.abs(Date.parse(x.time)-Date.now())-Math.abs(Date.parse(y.time)-Date.now())}),p=ts[0],d=p&&p.data&&p.data.instant&&p.data.instant.details;
        if(!d)return next();var T=u.sea_water_temperature==='celsius'?num(d.sea_water_temperature):null,wh=u.sea_surface_wave_height==='m'?num(d.sea_surface_wave_height):null;
        if(T!==null&&(T< -3||T>40))T=null;if(wh!==null&&(wh<0||wh>25))wh=null;if(T===null&&wh===null)return next();
        return {T:T,wh:wh,wd:/degree/.test(u.sea_surface_wave_from_direction||'')?num(d.sea_surface_wave_from_direction):null,cs:u.sea_water_speed==='m/s'?num(d.sea_water_speed):null,src:'met',time:Date.parse(p.time),issued:issued,lat:co[1],lon:co[0],distance_km:distance(la,lo,co[1],co[0])};
      },function(){return next()});}
    return next();
  }

  var ERD = 'https://coastwatch.pfeg.noaa.gov/erddap/griddap/', WW3 = 'https://pae-paha.pacioos.hawaii.edu/erddap/griddap/', jn = 0;
  /* ERDDAP servers answer browsers through JSONP (no CORS headers), the same way the live map already reads WaveWatch III */
  function jp(u) { return new Promise(function (ok, no) { var cb = '__dmc' + (++jn), s = D.createElement('script'), to = setTimeout(function () { end(); no(0); }, 9000);
    function end() { clearTimeout(to); try { delete W[cb]; } catch (e) { W[cb] = undefined; } s.remove(); }
    W[cb] = function (r) { end(); ok(r); }; s.onerror = function () { end(); no(0); }; s.src = u + '&.jsonp=' + cb; D.head.appendChild(s); }); }
  function tableRows(r,name,unit,la,lo,maxKm,past,future){
    var t=r&&r.table;if(!t||!Array.isArray(t.columnNames)||!Array.isArray(t.columnUnits)||!Array.isArray(t.rows))return [];
    var names=t.columnNames,iv=names.indexOf(name),it=names.indexOf('time'),iy=names.indexOf('latitude'),ix=names.indexOf('longitude');
    if([iv,it,iy,ix].some(function(x){return x<0})||!unit.test(String(t.columnUnits[iv]))||t.columnUnits[it]!=='UTC'||t.columnUnits[iy]!=='degrees_north'||t.columnUnits[ix]!=='degrees_east')return [];
    return t.rows.map(function(a){if(!Array.isArray(a))return null;var lat=num(a[iy]),lon=num(a[ix]),v=num(a[iv]),time=validTime(a[it],past,future);if(lon!==null)lon=((lon+180)%360+360)%360-180;if(!validPoint(lat,lon)||v===null||time===null)return null;var d=distance(la,lo,lat,lon);return d<=maxKm?{value:v,time:time,distance_km:d,row:a,names:names,units:t.columnUnits,lat:lat,lon:lon}:null}).filter(Boolean).sort(function(a,b){return Math.abs(a.time-Date.now())-Math.abs(b.time-Date.now())||a.distance_km-b.distance_km});
  }
  function noaaSst(la,lo){
    var q='[(last)][('+Math.max(-90,la-0.06).toFixed(2)+'):('+Math.min(90,la+0.06).toFixed(2)+')][('+Math.max(-180,lo-0.06).toFixed(2)+'):('+Math.min(180,lo+0.06).toFixed(2)+')]';
    return jp(ERD+'jplMURSST41.json?analysed_sst'+encodeURIComponent(q)).then(function(r){var b=tableRows(r,'analysed_sst',/^(degree_C|degrees_C|degree_Celsius|degrees_Celsius|celsius)$/i,la,lo,15,7*DAY,0)[0];return b&&b.value>=-3&&b.value<=40?{T:b.value,time:b.time,day:new Date(b.time).toISOString().slice(0,10),distance_km:b.distance_km}:null},function(){return null});
  }
  function noaaWave(la,lo){
 if(!validPoint(la,lo)||Math.abs(la)>77.5)return Promise.resolve(null);
 var x=(lo+360)%360,a=Math.max(-77.5,la-0.5),z=Math.min(77.5,la+0.5),hr=new Date();hr.setUTCMinutes(0,0,0);
 var ranges=x<0.5?[[0,x+0.5],[359.5,359.5]]:x>359?[[Math.max(0,x-0.5),359.5],[0,Math.max(0,x+0.5-360)]]:[[x-0.5,Math.min(359.5,x+0.5)]];
 return Promise.all(ranges.map(function(b){
  var c='[('+hr.toISOString().replace('.000','')+')][(0.0)][('+a.toFixed(2)+'):('+z.toFixed(2)+')][('+b[0].toFixed(2)+'):('+b[1].toFixed(2)+')]';
  return jp(WW3+'ww3_global.json?'+encodeURIComponent('Thgt'+c+',Tper'+c+',Tdir'+c)).then(function(r){return tableRows(r,'Thgt',/^(m|meters|metres)$/i,la,lo,100,3*H,3*H)},function(){return []});
 })).then(function(rows){
  var all=[].concat.apply([],rows).sort(function(a,b){return Math.abs(a.time-Date.now())-Math.abs(b.time-Date.now())||a.distance_km-b.distance_km}),b=all[0];
  if(!b||b.value<0||b.value>25)return null;
  var ip=b.names.indexOf('Tper'),id=b.names.indexOf('Tdir'),period=ip>=0&&/^(s|second|seconds)$/.test(b.units[ip])?num(b.row[ip]):null,dir=id>=0&&/^degrees?$/.test(b.units[id])?num(b.row[id]):null;
  return {wh:b.value,wp:period!==null&&period>0&&period<=60?period:null,wd:dir!==null&&dir>=0&&dir<=360?dir:null,time:b.time,distance_km:b.distance_km};
 });
}


  function sea(la,lo){
    if(!validPoint(la,lo))return Promise.reject(Error('Invalid coordinates'));
    var k='dm_sea_2379audit_'+la.toFixed(2)+'_'+lo.toFixed(2),c=ss(k);if(c&&c.v&&((c.v.T===null)||(num(c.v.Ttime)!==null&&c.v.Ttime<=Date.now()+(c.v.Tsrc==='met'?3*H:0)&&Date.now()-c.v.Ttime<=(c.v.Tsrc==='mur'?7*DAY:H)))&&((c.v.wh===null)||(num(c.v.Wtime)!==null&&c.v.Wtime<=Date.now()+3*H&&Date.now()-c.v.Wtime<=3*H)))return Promise.resolve(c.v);
    return metSea(la,lo).then(function(m){return Promise.all([m&&m.T!==null?null:noaaSst(la,lo),m&&m.wh!==null?null:noaaWave(la,lo)]).then(function(r){
      var v={T:m&&m.T!==null?m.T:r[0]?r[0].T:null,wh:m&&m.wh!==null?m.wh:r[1]?r[1].wh:null,wd:m&&m.wh!==null?m.wd:r[1]?r[1].wd:null,wp:r[1]&&!(m&&m.wh!==null)?r[1].wp:null,cs:m?m.cs:null,Tsrc:m&&m.T!==null?'met':r[0]?'mur':'',Wsrc:m&&m.wh!==null?'met':r[1]?'ww3':'',Ttime:m&&m.T!==null?m.time:r[0]?r[0].time:null,Wtime:m&&m.wh!==null?m.time:r[1]?r[1].time:null,Tdistance_km:m&&m.T!==null?m.distance_km:r[0]?r[0].distance_km:null,Wdistance_km:m&&m.wh!==null?m.distance_km:r[1]?r[1].distance_km:null,issued:m?m.issued:null};
      if(v.T!==null||v.wh!==null)ss(k,v);return v;
    })});
  }
  function seaHtml(v){
    if(!v)return '';
    var T=num(v.T),wh=num(v.wh),L=[],names={met:'MET Norway ocean model',mur:'NASA JPL MUR daily satellite analysis via NOAA CoastWatch',ww3:'PacIOOS WaveWatch III model'};
    if(T===null&&wh===null)return '<h3>'+ic('wave')+' The sea nearby</h3><p>Sea temperature and wave data are not available right now.</p>';
    var head=T!==null?'Sea about <b>'+Math.round(T)+'°C</b>':'Waves about <b>'+wh.toFixed(1)+' m</b>';
    if(T!==null)L.push(T<12?'Cold water – most people want a full wetsuit; cold shock is real below 15°C.':T<16?'Fresh – a full wetsuit for anything longer than a dip.':T<20?'Cool – a shorty or wetsuit helps on long swims.':T<24?'Mild – many swimmers go without a wetsuit.':'Warm water.');
    if(wh!==null)L.push((T!==null?'Waves about '+wh.toFixed(1)+' m':'Offshore')+(num(v.wd)!==null?' from the '+compass(v.wd):'')+(num(v.wp)!==null?', '+Math.round(v.wp)+' s apart':'')+' – '+(wh<0.5?'a calm sea offshore.':wh<1?'small waves offshore.':wh<2?'surf-sized waves – rip currents are more likely.':'a rough sea.'));
    if(num(v.cs)!==null&&v.cs>=0.5)L.push('Current about '+v.cs.toFixed(1)+' m/s offshore – noticeable for swimmers and paddlers.');
    function src(k,t,d){return E(names[k]||'Source unavailable')+(num(t)!==null?', valid '+E(when(t,'UTC')):'; sample time unavailable')+(num(d)!==null?', '+d.toFixed(1)+' km from the selected reference point':'');}
    var refs=[];if(T!==null)refs.push('Temperature: '+src(v.Tsrc,v.Ttime,v.Tdistance_km));if(wh!==null)refs.push('Waves: '+src(v.Wsrc,v.Wtime,v.Wdistance_km));
    return '<h3>'+ic('wave')+' The sea nearby</h3><p class="btW">'+head+'</p><ul class="btL">'+L.map(function(x){return '<li>'+x+'</li>'}).join('')+'</ul><p class="btSrc">'+refs.join(' · ')+'. Model and satellite values for the open water nearby, not a measurement at the beach – always check flags, lifeguards and local signs before you swim.</p>';
  }

  /* ---------- UV and "good for" ---------- */
  function uvOf(jf,tz){
    var pr=jf&&jf.properties,ts=pr&&pr.timeseries,m=pr&&pr.meta;if(!Array.isArray(ts)||!m||!m.units||m.units.ultraviolet_index_clear_sky!=='1'||validTime(m.updated_at,24*H,5*60000)===null)return null;
    var now=Date.now(),z=tz||'UTC',day;try{day=new Date(now).toLocaleDateString('en-CA',{timeZone:z})}catch(e){return null}
    var rows=ts.map(function(p){var t=validTime(p&&p.time,0,24*H),d=p&&p.data&&p.data.instant&&p.data.instant.details,u=d?num(d.ultraviolet_index_clear_sky):null;return t!==null&&u!==null&&u>=0&&u<=30?{u:u,t:t,day:new Date(t).toLocaleDateString('en-CA',{timeZone:z})}:null}).filter(Boolean);
    var todayRows=rows.filter(function(r){return r.day===day});if(todayRows.length)rows=todayRows;return rows.sort(function(a,b){return b.u-a.u})[0]||null;
  }
  function goodHtml(p,uv,s,tz,dry){
    var b=p&&p.best&&p.best.a,ws=b?num(b.ws):null,wmax=p?num(p.wsMax):null,wh=s?num(s.wh):null,L=[];
    function chip(ok,txt){return '<span class="btV '+(ok===2?'btG':ok===1?'btF':'btP')+'">'+txt+'</span>'}
    if(ws!==null&&!dry){
      var calm=Math.max(ws,wmax||0),wk=wh===null;
      L.push(['Stand-up paddling',ws>6||(!wk&&wh>=1)?0:ws<=4&&!wk&&wh<0.6?2:1,ws>6?'too windy':!wk&&wh>=1?'waves too big for a board':wk?'light wind – no wave data, so check the water':ws<=4&&wh<0.6?'light wind, small waves':'breezy – stay close to shore']);
      if(!wk)L.push(['Snorkelling',wh<0.5&&ws<=5?2:wh<0.9?1:0,wh<0.5?'flat water offshore, clearer view likely':wh<0.9?'some chop':'too rough']);
      L.push(['Kitesurfing',calm>=7&&calm<=14?2:calm>=5.5&&calm<=16?1:0,calm<5.5?'not enough wind':calm>16?'too strong for most riders':'about '+Math.round(calm)+' m/s at its windiest']);
      L.push(['Sailing',ws>=3&&ws<=9?2:ws<=12?1:0,ws<3?'light airs':ws<=9?'a good breeze':ws<=12?'fresh – for experienced crews':'strong wind']);
      if(!wk)L.push(['Surfing',wh>=0.8&&wh<=2.5&&ws<=8?2:wh>=0.5&&wh<=3.5?1:0,wh<0.5?'flat':wh>3.5?'big and heavy':'about '+wh.toFixed(1)+' m waves'+(ws>8?', blown out':'')]);
    }
    var u=uv&&num(uv.u)!==null&&uv.u>=0&&uv.u<=30?uv.u:null,ul=u===null?'':u<3?'low':u<6?'moderate':u<8?'high':u<11?'very high':'extreme';
    if(u===null&&!L.length)return '';
    return '<h3>'+ic(dry?'sunrise':'wind')+(dry?' Sun and UV, ':' Wind and waves for water sports, ')+(p&&p.dayLbl?E(p.dayLbl.toLowerCase()):'today')+'</h3>'+
      (u!==null?'<p class="btW">UV up to <b>'+Math.round(u)+'</b> <span class="btV '+(u<3?'btG':u<6?'btF':'btP')+'">'+ul+'</span>'+(u>=3?' <small>around '+tm(uv.t,tz)+'</small>':'')+'</p><p class="btDet">'+(u<3?'Little sun protection needed.':u<6?'Sunscreen and a hat around midday.':u<8?'Sunscreen SPF 30+, hat and shade between 11:00 and 15:00 – reapply after every swim.':'Burns come fast: SPF 50, a UV shirt and shade at midday; reapply after every swim.')+' <small>(clear-sky forecast)</small></p>':'')+
      (L.length?'<ul class="btL btSports">'+L.map(function(x){return '<li>'+chip(x[1],x[1]===2?'suits':x[1]===1?'maybe':'no')+' <b>'+x[0]+'</b> – '+x[2]+'</li>'}).join('')+'</ul>':'')+
      '<p class="btSrc">'+(L.length?'Forecast wind at your best hours'+(wh!==null?' and the offshore wave model':'')+' only – not a safety check. Gusts, offshore wind, currents and your own skill matter: ask the rental, school or lifeguards on the spot.':'UV: MET Norway clear-sky forecast – clouds lower it, water and sand reflect it.')+'</p>';
  }

  /* ---------- attach to the water butler ---------- */

  /* ---------- 24.3 official river and lake gauges nearby (UK Environment Agency, German WSV PEGELONLINE, USGS) ---------- */
  function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
  function gj(u){return fetch(u,{headers:{Accept:'application/json'}}).then(function(r){if(!r.ok)throw Error('gauge '+r.status);return r.json()})}
  function km(a,b,c,d){var R=6371,x=(c-a)*Math.PI/180,y=(d-b)*Math.PI/180,s=Math.sin(x/2)*Math.sin(x/2)+Math.cos(a*Math.PI/180)*Math.cos(c*Math.PI/180)*Math.sin(y/2)*Math.sin(y/2);return 2*R*Math.asin(Math.sqrt(s))}
  function inUK(la,lo){return la>49.8&&la<55.9&&lo>-6.5&&lo<2&&!(la<51&&lo>0.9)}
  function inDE(la,lo){return la>47.2&&la<55.1&&lo>5.8&&lo<15.1}
  function inUS(la,lo){return la>24.4&&la<49.5&&lo>-125&&lo<-66.8}
  function gaugeEA(la,lo){return gj('https://environment.data.gov.uk/flood-monitoring/id/stations?parameter=level&lat='+la.toFixed(4)+'&long='+lo.toFixed(4)+'&dist=10').then(function(j){
    var s=(j.items||[]).filter(function(x){return num(x.lat)!==null&&num(x.long)!==null&&x.stationReference}).map(function(x){x._d=km(la,lo,x.lat,x.long);return x}).sort(function(a,b){return a._d-b._d})[0];if(!s)return null;
    return gj('https://environment.data.gov.uk/flood-monitoring/id/stations/'+encodeURIComponent(s.stationReference)+'/readings?latest').then(function(r){var v=(r.items||[]).filter(function(x){return num(x.value)!==null&&/level/i.test(String(x.measure||''))})[0]||(r.items||[])[0];if(!v||num(v.value)===null)return null;
      return {src:'ea',name:String(s.label||'Gauge').slice(0,80),river:String(s.riverName||'').slice(0,60),d:s._d,val:+v.value,unit:'m',t:Date.parse(v.dateTime),state:null,link:'https://check-for-flooding.service.gov.uk/station/'+encodeURIComponent(s.notation||s.stationReference)}})})}
  function gaugePO(la,lo){return gj('https://www.pegelonline.wsv.de/webservices/rest-api/v2/stations.json?latitude='+la.toFixed(4)+'&longitude='+lo.toFixed(4)+'&radius=10&timeseries=W&includeTimeseries=true&includeCurrentMeasurement=true').then(function(a){
    var s=(a||[]).filter(function(x){return num(x.latitude)!==null&&x.timeseries&&x.timeseries.some(function(t){return t.shortname==='W'&&t.currentMeasurement&&num(t.currentMeasurement.value)!==null})}).map(function(x){x._d=km(la,lo,x.latitude,x.longitude);return x}).sort(function(a,b){return a._d-b._d})[0];if(!s)return null;
    var w=s.timeseries.filter(function(t){return t.shortname==='W'})[0],m=w.currentMeasurement,st={low:'low',normal:'normal',high:'high'}[m.stateMnwMhw]||null;
    return {src:'po',name:String(s.longname||s.shortname||'Gauge').slice(0,80),river:String(s.water&&s.water.longname||'').slice(0,60),d:s._d,val:+m.value,unit:String(w.unit||'cm').slice(0,6),t:Date.parse(m.timestamp),state:st,link:'https://www.pegelonline.wsv.de/gast/stammdaten?pegelnr='+encodeURIComponent(s.number||'')}})}
  function gaugeUS(la,lo){var b=[lo-0.09,la-0.09,lo+0.09,la+0.09].map(function(x){return x.toFixed(4)}).join(',');return gj('https://waterservices.usgs.gov/nwis/iv/?format=json&siteStatus=active&parameterCd=00065&bBox='+b).then(function(j){
    var s=((j.value||{}).timeSeries||[]).map(function(x){var g=((x.sourceInfo||{}).geoLocation||{}).geogLocation||{},v=(((x.values||[])[0]||{}).value||[]).slice(-1)[0];return v&&num(+v.value)!==null&&+v.value>-999?{src:'us',name:String((x.sourceInfo||{}).siteName||'Gauge').slice(0,80),river:'',d:km(la,lo,+g.latitude,+g.longitude),val:+v.value*0.3048,unit:'m',t:Date.parse(v.dateTime),state:null,link:'https://waterdata.usgs.gov/monitoring-location/'+encodeURIComponent((((x.sourceInfo||{}).siteCode||[])[0]||{}).value||'')+'/'}:null}).filter(Boolean).sort(function(a,b){return a.d-b.d})[0];return s||null})}
  function gauge(la,lo){
    if(!validPoint(la,lo))return Promise.resolve(null);
    var f=inUK(la,lo)?gaugeEA:inDE(la,lo)?gaugePO:inUS(la,lo)?gaugeUS:null;if(!f)return Promise.resolve(null);
    var k='dm_gauge_243_'+la.toFixed(2)+'_'+lo.toFixed(2),c=null;try{c=JSON.parse(sessionStorage.getItem(k)||'null')}catch(e){}if(c&&c.v!==undefined&&typeof c.at==='number'&&Date.now()-c.at<30*60*1000&&Date.now()>=c.at)return Promise.resolve(c.v&&typeof c.v.name==='string'&&num(c.v.val)!==null?c.v:null);
    return f(la,lo).then(function(v){if(v&&(!isFinite(v.t)||Date.now()-v.t>3*DAY))v=null;try{sessionStorage.setItem(k,JSON.stringify({v:v,at:Date.now()}))}catch(e){}return v},function(){return null})}
  function gaugeHtml(v){
    var A={ea:'Environment Agency real-time flood and river level data (Open Government Licence). This uses Environment Agency flood and river level data from the real-time data API (Beta).',po:'Federal Waterways and Shipping Administration (WSV), PEGELONLINE – data licence Germany Zero 2.0.',us:'U.S. Geological Survey water data (public domain).'};
    var ago=Math.max(0,Math.round((Date.now()-v.t)/60000)),when=ago<90?ago+' min ago':Math.round(ago/60)+' h ago';
    var val=v.unit==='cm'?Math.round(v.val)+' cm':v.val.toFixed(2)+' m';
    var st=v.state?' · <b>'+(v.state==='high'?'above the usual range':v.state==='low'?'below the usual range':'within the usual range')+'</b>':'';
    return '<h3>'+ic('wave')+' River level nearby</h3><p><b>'+esc(v.name)+'</b>'+(v.river?' ('+esc(v.river)+')':'')+', '+v.d.toFixed(1)+' km away: '+val+st+', measured '+when+'.</p><p class="btNote">The gauge height is a local reference level, not water depth. High or fast-rising water means strong currents – do not swim in floodwater. <a href="'+esc(v.link)+'" target="_blank" rel="noopener">Official gauge page</a></p><p class="btSrc"><small>'+A[v.src]+'</small></p>';
  }
  function slot(el, cls) { var g = el.querySelector('.btG2'); if (!g) return null; var c = g.querySelector('.' + cls); if (!c) { c = D.createElement('div'); c.className = 'btC ' + cls; c.hidden = true; g.appendChild(c); } return c; }
  function attach(el, pt, tz, mode, tok) {
    var la = pt.la, lo = pt.lo, st = el._cond = { tok: tok, sea: null, p: null, j: null };
    var sc = slot(el, 'btSea'), sl = slot(el, 'btSol');
    if (sl && (!el.classList.contains('btPick') || el.dataset.fish === '1')) { sl.innerHTML = solCard(la, lo, tz, ''); sl.hidden = false; } else if (sl) sl.remove();
    if (sc && mode !== 'out' && el.dataset.sea !== '0') sea(la, lo).then(function (v) { if (el._tok !== tok) return; st.sea = v || { T: null, wh: null }; if (v && (v.T !== null || v.wh !== null)) { sc.innerHTML = seaHtml(v); sc.hidden = false; } else sc.remove(); good(el); }, function () { sc.remove(); });
    else if (sc) sc.remove();
    var gc = (inUK(la, lo) || inDE(la, lo) || inUS(la, lo)) ? slot(el, 'btGauge') : null;
    if (gc) gauge(la, lo).then(function (v) { if (el._tok !== tok || !gc.isConnected) return; if (v) { gc.innerHTML = gaugeHtml(v); gc.hidden = false; } else gc.remove(); });
  }
  function wx(el, p, jf, tz) { var st = el._cond; if (!st) return; st.p = p; st.j = jf; st.tz = tz; good(el); }
  function good(el) {
    var st = el._cond; if (!st || !st.p) return;
    var c = slot(el, 'btGd'); if (!c) return;
    var h = goodHtml(st.p, uvOf(st.j, st.tz), st.sea, st.tz, el.dataset.sea === '0'); if (h) { c.innerHTML = h; c.hidden = false; } else c.remove();
  }

  /* ---------- my water log ---------- */
  var LK = 'dm_log', ACT = ['Swim', 'Snorkel', 'Dive', 'Fishing', 'Boat trip', 'Wildlife', 'Surf or paddle', 'Spa or pool'];
  function logDate(d){if(typeof d!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(d))return false;var t=Date.parse(d+'T12:00:00Z');return isFinite(t)&&new Date(t).toISOString().slice(0,10)===d&&d<=today()}
  function logs(){try{var a=JSON.parse(localStorage.getItem(LK)||'[]');return Array.isArray(a)?a.filter(function(x){return x&&typeof x.id==='string'&&typeof x.u==='string'&&/^\/(?!\/)[A-Za-z0-9._#\/-]*$/.test(x.u)&&!x.u.includes('..')&&typeof x.t==='string'&&typeof x.a==='string'&&ACT.indexOf(x.a)>=0&&logDate(x.d)&&(!x.n||typeof x.n==='string')}):[]}catch(e){return []}}
  function putLogs(a){try{if(!localStorage.getItem('dm_log_before_2377'))localStorage.setItem('dm_log_before_2377',localStorage.getItem(LK)||'[]');localStorage.setItem(LK,JSON.stringify(a));return true}catch(e){return false}}

  function today() { return new Date().toLocaleDateString('en-CA'); }
  function logForm(b) {
    var nx = b.nextElementSibling; if (nx && nx.classList.contains('lgF')) { nx.remove(); return; }
    var f = D.createElement('form'); f.className = 'lgF';
    f.innerHTML = '<label>Date <input type="date" name="d" value="' + today() + '" max="' + today() + '" required></label><label>What <select name="a">' + ACT.map(function (a) { return '<option>' + a + '</option>'; }).join('') + '</select></label><label class="lgN">Note <input type="text" name="n" maxlength="140" placeholder="Water temperature, what you saw or caught…"></label><button type="submit" class="btB">' + ic('star') + '<span>Save to my log</span></button>';
    b.parentNode.insertBefore(f, b.nextSibling);
    f.onsubmit = function (e) {
      e.preventDefault();
      var d = f.d.value || today(); if (!logDate(d)) { f.querySelector('[name=d]').setCustomValidity('Choose a valid date no later than today.'); f.reportValidity(); return; }
      var a = logs(); if(a.length>=500){f.innerHTML='<p role="status">The 500-entry limit is reached. Export or remove entries before adding another. Existing entries are preserved.</p>';return;} a.push({ id: 'l' + Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,8), u: b.dataset.u, t: b.dataset.n.slice(0, 200), d: d, a: ACT.indexOf(f.a.value) >= 0 ? f.a.value : 'Swim', n: String(f.n.value || '').slice(0, 140) });
      var ok = putLogs(a); f.innerHTML = ok ? '<p class="tdS">' + ic('star') + ' Saved. <a href="/saved#log">See your log</a> · ' + a.length + (a.length === 1 ? ' entry' : ' entries') + '</p>' : '<p class="tdS">Your browser did not allow saving here (private mode?).</p>';
      setTimeout(function () { f.remove(); }, ok ? 6000 : 4000);
    };
  }
  function csv(a){var q=function(s){s=String(s==null?'':s);if(/^[\s]*[=+@\uFF1D\uFF0B\uFF0D\uFF20-]/.test(s)||/^[\t\r\n]/.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"'};return 'Date,Activity,Place,Note,Link\r\n'+a.map(function(x){return [x.d,x.a,x.t,x.n,'https://dipmapper.com'+x.u].map(q).join(',')}).join('\r\n')}

  function logPage() {
    var m = D.querySelector('.dmSavedPg'); if (!m || D.getElementById('log')) return;
    var s = D.createElement('section'); s.id = 'log'; s.className = 'lgBox'; m.appendChild(s);
    function draw() {
      var a = logs().sort(function (x, y) { return x.d < y.d ? 1 : x.d > y.d ? -1 : 0; });
      var by = {}; a.forEach(function (x) { by[x.a] = (by[x.a] || 0) + 1; });
      s.innerHTML = '<h2><span class="dmI">' + ic('book') + '</span>My water log</h2>' + (a.length ? '<p class="lgSum">' + a.length + (a.length === 1 ? ' entry' : ' entries') + ' · ' + Object.keys(by).map(function (k) { return by[k] + ' × ' + E(k.toLowerCase()); }).join(' · ') + '</p><ul class="lgL">' + a.map(function (x) { return '<li><time>' + E(x.d) + '</time> <b>' + E(x.a) + '</b> <a href="' + E(x.u) + '">' + E(x.t) + '</a>' + (x.n ? '<br><small>' + E(x.n) + '</small>' : '') + ' <button type="button" class="lgX" data-id="' + E(x.id) + '" aria-label="Delete this entry">×</button></li>'; }).join('') + '</ul><p><button type="button" class="btB lgCsv">' + ic('arrow') + '<span>Download as a spreadsheet (CSV)</span></button></p>' : '<p>Log your swims, dives, catches and boat trips with “Log a visit” on any place page. The log stays on this device.</p>');
      var c = s.querySelector('.lgCsv'); if (c) c.onclick = function () { var u = URL.createObjectURL(new Blob(['﻿' + csv(a)], { type: 'text/csv;charset=utf-8' })), l = D.createElement('a'); l.href = u; l.download = 'dipmapper-water-log.csv'; D.body.appendChild(l); l.click(); setTimeout(function () { URL.revokeObjectURL(u); l.remove(); }, 1000); };
      [].forEach.call(s.querySelectorAll('.lgX'), function (x) { x.onclick = function () { putLogs(logs().filter(function (y) { return y.id !== x.dataset.id; })); draw(); }; });
    }
    draw(); W.addEventListener('storage', function (e) { if (e.key === LK) draw(); });
  }
  function init() {
    [].forEach.call(D.querySelectorAll('.lgB'), function (b) { b.onclick = function () { logForm(b); }; });
    [].forEach.call(D.querySelectorAll('.fgSolW[data-la]'), function (el) { var la = +el.dataset.la, lo = +el.dataset.lo; if (validPoint(la,lo)) { el.innerHTML = solCard(la, lo, el.dataset.tz || '', el.dataset.n || ''); el.hidden = false; } });
    logPage();
  }
  W.DMCond = { attach: attach, wx: wx, solunar: solunar, phase: phase, moonAlt: moonAlt, sea: sea, logs: logs };
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', init); else init();
})(window);
