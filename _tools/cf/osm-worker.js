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
export function accepted(q){
 if(typeof q!=='string'||q.length>4000)return false;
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
export default {async fetch(req,env,ctx){
 const url=new URL(req.url);
 if(url.pathname==='/api/osm/ping')return new Response(null,{status:204,headers:{'Cache-Control':'no-store'}});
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
