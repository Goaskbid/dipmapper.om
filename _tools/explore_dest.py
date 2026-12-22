"""DipMapper 24.9.48 – Things to do: destination search and the rule that an explicit choice beats the remembered location.
* A destination box ("Palma de Mallorca") geocodes once, sorts every experience by distance from there, frames the map on it,
  names the best three nearby and moves the "also around" list to the destination.
* Choosing a country frames the map on that country, never on the visitor's own position.
Idempotent (marker dmXDest).  Usage: python3 _tools/explore_dest.py [repo]"""
import os, sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
FORM = ('<form id="xDest" class="xdest" role="search" data-dmxdest="1"><svg class="ic" aria-hidden="true"><use href="/icons.svg#i-search"/></svg>'
        '<input type="search" name="q" placeholder="Destination, e.g. Palma de Mallorca" aria-label="Destination" autocomplete="off" enterkeyhint="search">'
        '<button type="submit">Go</button></form>')
CSS = ('.xdest{display:flex;align-items:center;gap:6px;height:40px;border:1px solid #d5e9e5;border-radius:999px;background:#fff;padding:0 4px 0 12px;flex:1 1 240px;max-width:360px;min-width:0}'
       '.xdest .ic{width:16px;height:16px;color:#0e7490;flex:none}.xdest input{border:0;outline:0;flex:1;min-width:0;font:600 14px Manrope,system-ui,sans-serif;background:transparent;color:#06343c}'
       '.xdest button{height:32px;border:0;border-radius:999px;background:#06343c;color:#fff;font:700 13px Manrope,system-ui,sans-serif;padding:0 14px;cursor:pointer}.xdest.busy button{opacity:.6}'
       '.xbest{display:block;margin-top:4px}.xbest a{font-weight:700;color:#06343c}')
REPL = [
 ("me=null,map=null", "me=null,dest=null,map=null"),
 ("if(mode==='near'&&me){view.forEach(function(p){p._d=p.la==null?null:km(me[0],me[1],p.la,p.lo)});",
  "if(mode==='near'&&O()){view.forEach(function(p){p._d=p.la==null?null:km(O()[0],O()[1],p.la,p.lo)});"),
 ("(mode==='near'&&me?' · nearest first'", "(mode==='near'&&dest?' · nearest to '+dest[2]:mode==='near'&&me?' · nearest first'"),
 ("if(!k||k==='all'||!(mode==='near'&&me)){", "if(!k||k==='all'||!(mode==='near'&&O())){"),
 ("p.la!=null&&km(me[0],me[1],p.la,p.lo)<=250)n++", "p.la!=null&&km(O()[0],O()[1],p.la,p.lo)<=250)n++"),
 ("if(fit&&mode!=='near'&&view.length){", "if(fit&&(mode!=='near'||(cc&&!dest))&&view.length){"),
 ("if(fit&&mode==='near')fitNear()}", "if(fit&&mode==='near'&&(dest||!cc))fitNear()}"),
 ("function fitNear(){if(!map||!me)return;var b=new maplibregl.LngLatBounds([me[1],me[0]],[me[1],me[0]]);",
  "function O(){return dest||me} function fitNear(){var me=O();if(!map||!me)return;var b=new maplibregl.LngLatBounds([me[1],me[0]],[me[1],me[0]]);"),
 ("d.title='You';", "d.title=dest?dest[2]:'You';"),
 ("$('#xCountry').addEventListener('change',function(){cc=this.value;compute()});",
  "$('#xCountry').addEventListener('change',function(){cc=this.value;if(cc&&dest){dest=null;var di=$('#xDest input');if(di)di.value='';$('#xLoc').textContent=''}compute();try{window.dispatchEvent(new CustomEvent('dm:xcc',{detail:{cc:cc}}))}catch(e){}});"
  "(function(){var F=$('#xDest');if(!F)return;function go(q){q=String(q||'').trim();if(q.length<2)return;F.classList.add('busy');$('#xLoc').textContent='Finding '+q+' …';"
  "fetch('https://nominatim.openstreetmap.org/search?format=json&limit=1&accept-language=en&q='+encodeURIComponent(q)).then(function(r){return r.json()}).then(function(j){F.classList.remove('busy');var h=j&&j[0];"
  "if(!h){$('#xLoc').textContent='No place called '+q+' found – try a town or island name.';return}var nm=String(h.display_name||q).split(',')[0];if(q.toLowerCase().indexOf(nm.toLowerCase())>=0)nm=q;dest=[+h.lat,+h.lon,nm];cc='';$('#xCountry').value='';"
  "try{localStorage.setItem('dm_loc',JSON.stringify({la:dest[0],lo:dest[1],name:nm,t:Date.now(),src:'search'}));localStorage.setItem('dm_order','n')}catch(e){}mode='near';compute();"
  "var b3=view.filter(function(p){return p._d!=null&&p._d<=80}).slice().sort(function(a,b){return(b.s||0)-(a.s||0)||a._d-b._d}).slice(0,3);"
  "$('#xLoc').innerHTML=b3.length?'<span class=\"xbest\">Best near '+E(nm)+': '+b3.map(function(p){return'<a href=\"#x-'+E(p.id)+'\">'+E(p.n)+'</a> ('+dist(p._d)+')'}).join(' · ')+'</span>':'Nothing within 80 km of '+E(nm)+' yet – the list shows the nearest further away.';"
  "try{window.dispatchEvent(new CustomEvent('dm:dest',{detail:{la:dest[0],lo:dest[1],name:nm}}))}catch(e){}"
  "}).catch(function(){F.classList.remove('busy');$('#xLoc').textContent='The place search is busy – please try again in a moment.'})}"
  "F.addEventListener('submit',function(e){e.preventDefault();go(F.q.value)});var u=new URLSearchParams(location.search).get('dest');if(u){F.q.value=u;var t=setInterval(function(){if(P.length){clearInterval(t);go(u)}},200)}})();"),
]
def run():
    p = os.path.join(R, 'explore.html')
    if not os.path.exists(p): return 0
    s = open(p, encoding='utf8').read()
    if 'data-dmxdest' in s: print('explore_dest: already applied'); return 0
    for a, b in REPL:
        if s.count(a) != 1: raise SystemExit('explore_dest: anchor not unique/found: ' + a[:60])
        s = s.replace(a, b)
    s = s.replace('<span id="xLoc" aria-live="polite"></span>', FORM + '<span id="xLoc" aria-live="polite"></span>', 1)
    s = s.replace('#xLoc{font-size:13px;', CSS + '#xLoc{font-size:13px;', 1)
    open(p, 'w', encoding='utf8').write(s); print('explore_dest: applied'); return 1
if __name__ == '__main__': run()
