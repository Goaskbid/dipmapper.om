/* 23.77 audit candidate. Cache API entries are per data centre; in-flight sharing below is per isolate.
   Not a global quota or a guarantee of one upstream request. Bind OSM_RATE_LIMITER and agree provider capacity before release. */
const TTL=1800, MAX_BODY=16000, MAX_REPLY=2000000, pending=new Map();let active=0;
const MIRRORS=['https://overpass.kumi.systems/api/interpreter','https://overpass.private.coffee/api/interpreter','https://overpass-api.de/api/interpreter'];
const json=(o,s=200,h={})=>new Response(JSON.stringify(o),{status:s,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store',...h}});
const fields={
 bars:A=>'nwr'+A+'[amenity~"^(bar|cafe|restaurant|pub|biergarten)$"][name~"beach|plage|strand|playa|spiaggia|praia|lido|chiringuito|plaj|paralia|seebad|badi|strandbad|beach club",i];nwr'+A+'[leisure=beach_resort][name];',
 piers:A=>'nwr'+A+'[amenity=ferry_terminal];nwr'+A+'[man_made=pier][name];nwr'+A+'[leisure=marina][name];',
 fish:A=>'nwr'+A+'[amenity~"^(restaurant|fast_food)$"][cuisine~"seafood|fish|oyster",i][name];',
 water:A=>'(way'+A+'[natural=coastline];way'+A+'[natural=beach];way'+A+'[natural=water];rel'+A+'[natural=water];)->.w;(way.w;way(r.w)'+A+';)->.w;nwr(around.w:60)'+A+'[amenity~"^(restaurant|bar|cafe)$"][name];'
};
function point(a,b){return Number.isFinite(+a)&&Number.isFinite(+b)&&Math.abs(+a)<=90&&Math.abs(+b)<=180}
function mainQuery(e,t,a,n){const r=Math.max(800,Math.round(e)),i="[out:json][timeout:"+Math.max(12,Math.min(28,Math.round(r/1400)))+"];(";return"all"===n?`${i}nwr["natural"~"beach|hot_spring"](around:${r},${t},${a});nwr["leisure"~"swimming_area|swimming_pool|beach_resort|water_park|bathing_place"](around:${r},${t},${a});nwr["amenity"="public_bath"](around:${r},${t},${a});nwr["sport"="swimming"](around:${r},${t},${a});nwr["swimming"~"yes|designated"](around:${r},${t},${a});nwr["bathing"~"yes|designated"](around:${r},${t},${a}););out center 300;`:"core"===n?`${i}nwr["leisure"~"bathing_place|swimming_area|swimming_pool|beach_resort|water_park"](around:${r},${t},${a});nwr["amenity"="public_bath"](around:${r},${t},${a});nwr["sport"="swimming"](around:${r},${t},${a});nwr["tourism"~"spa_resort|theme_park"](around:${r},${t},${a}););out body center qt 140;`:"nature"===n?`${i}nwr["natural"="beach"](around:${r},${t},${a});nwr["natural"="hot_spring"](around:${r},${t},${a});nwr["waterway"="waterfall"](around:${r},${t},${a});nwr["beach"~"yes|sand|gravel"](around:${r},${t},${a}););out body center qt 140;`:"names"===n?`${i}nwr["name"~"(Badi|Badestelle|Badestrand|Bad|Seebad|Strandbad|Freibad|Hallenbad|Flussbad|Schwimmhalle|Schwimmbad|Lido|Piscina|Piscine|Plage|Playa|Praia|Spiaggia|Cala|Beach|Bay|Paralia|Platja|Therme|Terme|Spa|Springs|Aquapark|Aqualand|Naturbad|Badeplatz|Baggersee|Weiher|Bagno|Stausee|Tobel|Gumpe|Ostseebad|Nordseebad|Meerbad|Seebrücke|Badebucht)",i](around:${r},${t},${a});nwr["name:en"~"(beach|swimming|pool|bath|lido|spa|thermal|water park)",i](around:${r},${t},${a}););out body center qt 180;`:`${i}nwr["swimming"~"yes|designated|official"](around:${r},${t},${a});nwr["bathing"~"yes|designated|official"](around:${r},${t},${a}););out body center qt 120;`}
function mainAccepted(q){
 const m=q.match(/\(around:(\d+),(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)\)/);
 if(!m||!point(m[2],m[3])||+m[1]<800||+m[1]>55000)return false;
 return ['all','core','nature','names','swim'].some(k=>q===mainQuery(+m[1],+m[2],+m[3],k));
}
function parkingAccepted(q){
 const m=q.match(/^\[out:json\]\[timeout:(5|6)\];\((.*)\);out body center qt (60|120);$/);
 if(!m||!((m[1]==='5'&&m[3]==='60')||(m[1]==='6'&&m[3]==='120')))return false;
 const rows=[...m[2].matchAll(/nwr\["amenity"="parking"\]\(around:950,(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)\);nwr\["parking"~"surface\|multi-storey\|underground"\]\(around:950,(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)\);/g)];
 return rows.length>0&&rows.length<=(m[1]==='5'?1:10)&&rows.map(x=>x[0]).join('')===m[2]&&rows.every(x=>point(x[1],x[2])&&x[1]===x[3]&&x[2]===x[4]);
}

export function accepted(q){
 if(typeof q!=='string'||q.length>4000)return false;if(mainAccepted(q)||parkingAccepted(q))return true;
 const m=q.match(/\(around:\d+,(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)\)/);
 if(m&&point(m[1],m[2])){
  const A=r=>'(around:'+r+','+m[1]+','+m[2]+')';
  const valid=[
   '[out:json][timeout:20];('+fields.bars(A(15000))+');out center 40;',
   '[out:json][timeout:15];('+fields.fish(A(8000))+');out center 40;',
   '[out:json][timeout:20];('+fields.piers(A(8000))+');out center 40;',
   '[out:json][timeout:25];('+fields.fish(A(8000))+')->.f;'+fields.water(A(3000)).replace(/;$/,'->.v;')+'(.f;.v;);out center 60;'
  ];if(valid.includes(q))return true;
 }
 const raw=[...q.matchAll(/\((-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)\)/g)].map(x=>x[0]);
 const bs=[...new Set(raw)];if(!bs.length||bs.length>2)return false;
 let total=0;for(const b of bs){const [s,w,n,e]=b.slice(1,-1).split(',').map(Number);if(!point(s,w)||!point(n,e)||n<=s||e<=w||n-s>3||e-w>3)return false;total+=e-w}if(total>3)return false;
 return ['bars','fish','piers','water'].some(k=>q==='[out:json][timeout:25];('+bs.map(b=>fields[k](b)).join('')+');out center 150;');
}
async function boundedText(stream,limit){
 if(!stream)return '';const rd=stream.getReader(),chunks=[];let n=0;
 try{for(;;){const x=await rd.read();if(x.done)break;n+=x.value.byteLength;if(n>limit){await rd.cancel();throw Error('oversize')}chunks.push(x.value)}}finally{rd.releaseLock()}
 const all=new Uint8Array(n);let p=0;for(const c of chunks){all.set(c,p);p+=c.byteLength}return new TextDecoder().decode(all);
}
async function sha(s){return [...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s)))].map(x=>x.toString(16).padStart(2,'0')).join('')}
async function upstream(q,env){
 const mirrors=env.OVERPASS?String(env.OVERPASS).split(',').map(s=>s.trim()).filter(s=>/^https:\/\//.test(s)):MIRRORS;
 for(const m of mirrors.slice(0,3)){
  const ctl=new AbortController(),timer=setTimeout(()=>ctl.abort(),8000);
  try{
   const r=await fetch(m,{method:'POST',body:'data='+encodeURIComponent(q),headers:{'Content-Type':'application/x-www-form-urlencoded','User-Agent':'DipMapper/23.77-audit (+https://dipmapper.com/about)'},signal:ctl.signal,cf:{cacheTtl:0}});
   if(r.status===429)return json({error:'Provider busy'},429,{'Retry-After':'60'});
   if(!r.ok){if(r.status>=500)continue;return json({error:'Provider rejected query'},r.status)}
   let text,j;try{text=await boundedText(r.body,MAX_REPLY);j=JSON.parse(text)}catch(e){return json({error:'Invalid or oversized provider response'},502)}
   if(!j||!Array.isArray(j.elements)||j.remark)return json({error:'Incomplete provider result'},502);
   return new Response(text,{status:200,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'public, max-age='+TTL,'X-DM-Cache':'miss'}});
  }catch(e){/* Transport failure only; not a rate-limit or query-rejection bypass. */}finally{clearTimeout(timer)}
 }
 return json({error:'Provider unavailable'},503,{'Retry-After':'30'});
}
/* 24.9.35: cached relay for MET Norway forecasts and Nominatim place search. Both providers ask for an identifying
   User-Agent and for caching; a browser cannot send one, so on Cloudflare the site asks this relay instead. One cached
   answer serves every visitor of the same ~1 km cell (forecast, until MET's Expires, 10–120 min) or the same query (search, 24 h). */
const RELAY={
 met:{host:'https://api.met.no/weatherapi/',ok:/^(locationforecast\/2\.0\/(compact|complete)|oceanforecast\/2\.0\/complete)$/,params:['lat','lon','altitude'],round:2,min:600,max:7200},
 nominatim:{host:'https://nominatim.openstreetmap.org/',ok:/^(search|reverse|lookup)$/,params:['q','format','limit','lat','lon','zoom','addressdetails','accept-language','countrycodes','osm_ids','extratags','namedetails','featuretype','layer'],round:4,min:86400,max:86400}};
async function relay(kind,path,url,env,ctx){
 const R=RELAY[kind];if(!R.ok.test(path))return json({error:'Not relayed'},404);
 const q=new URLSearchParams();for(const k of R.params){const v=url.searchParams.get(k);if(v==null)continue;q.set(k,(k==='lat'||k==='lon')&&isFinite(+v)?(+v).toFixed(R.round):String(v).slice(0,200))}
 if(kind==='met'&&!point(q.get('lat'),q.get('lon')))return json({error:'Bad position'},400);
 const target=R.host+path+'?'+q.toString(),cache=caches.default,key=new Request('https://relay.dipmapper/'+kind+'/'+encodeURIComponent(target));
 try{const hit=await cache.match(key);if(hit){const r=new Response(hit.body,hit);r.headers.set('X-DM-Cache','hit');return r}}catch(e){}
 let up;try{up=await fetch(target,{headers:{'User-Agent':'DipMapper/1.0 (+https://dipmapper.com/about; info@dipmapper.com)','Accept':'application/json'},cf:{cacheTtl:0}})}catch(e){return json({error:'Provider unavailable'},503,{'Retry-After':'30'})}
 if(!up.ok)return json({error:'Provider answered '+up.status},up.status===429?429:502,{'Retry-After':'60'});
 const body=await up.text();if(body.length>MAX_REPLY)return json({error:'Reply too large'},502);
 const exp=Date.parse(up.headers.get('Expires')||'')||0,ttl=Math.max(R.min,Math.min(R.max,exp?Math.round((exp-Date.now())/1000):R.min));
 const res=new Response(body,{status:200,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'public, max-age='+ttl,'X-DM-Cache':'miss'}});
 try{ctx.waitUntil(cache.put(key,res.clone()))}catch(e){}
 return res;
}
let req_ip='';
export default {async fetch(req,env,ctx){
 const url=new URL(req.url);
 if(url.pathname==='/api/osm/ping')return new Response(null,{status:204,headers:{'Cache-Control':'no-store'}});
 const rm=url.pathname.match(/^\/api\/(met|nominatim)\/(.+)$/);
 if(rm){if(req.method!=='GET')return json({error:'GET only'},405);req_ip=req.headers.get('CF-Connecting-IP')||'';return relay(rm[1],rm[2],url,env,ctx)}
 if(url.pathname!=='/api/osm')return env.ASSETS?env.ASSETS.fetch(req):new Response('Not found',{status:404});
 if(req.method!=='POST')return json({error:'POST only'},405,{Allow:'POST'});
 if(req.headers.get('Origin')&&req.headers.get('Origin')!==url.origin)return json({error:'Origin not permitted'},403);
 if(!/^application\/x-www-form-urlencoded(?:;|$)/i.test(req.headers.get('Content-Type')||''))return json({error:'Expected form data'},415);
 let body;try{body=await boundedText(req.body,MAX_BODY)}catch(e){return json({error:'Body too large'},413)}
 const params=new URLSearchParams(body);if([...params.keys()].some(x=>x!=='data')||params.getAll('data').length!==1)return json({error:'Unexpected fields'},400);
 const q=params.get('data');if(!accepted(q))return json({error:'Unsupported query or map bounds. Zoom in.'},400);
 if(env.OSM_RATE_LIMITER){const r=await env.OSM_RATE_LIMITER.limit({key:req.headers.get('CF-Connecting-IP')||'unknown'});if(!r.success)return json({error:'Request limit'},429,{'Retry-After':'60'})}
 const cache=caches.default,cacheURL=new URL('/_dm_osm_cache/'+await sha(q),url.origin),key=new Request(cacheURL,{method:'GET'});
 try{const hit=await cache.match(key);if(hit){const r=new Response(hit.body,hit);r.headers.set('X-DM-Cache','hit');return r}}catch(e){}
 if(pending.has(key.url))return (await pending.get(key.url)).clone();
 if(active>=4||pending.size>=32)return json({error:'Local request capacity reached'},429,{'Retry-After':'5'});
 active++;
 const job=(async()=>{const r=await upstream(q,env);if(r.ok)try{await cache.put(key,r.clone())}catch(e){}return r})().finally(()=>{active--;pending.delete(key.url)});
 pending.set(key.url,job);return (await job).clone();
}};
