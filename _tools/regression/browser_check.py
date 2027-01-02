import asyncio,json,sys
from playwright.async_api import async_playwright
P=['index.html','spots.html','swim.html','town-chaweng.html','town-ko-phangan.html','town-pattaya.html','wildlife-calendar.html','wildlife-calendar-legacy.html','facts.html','privacy.html','cookies.html','fish/amberjack.html','curated/ferry/germany.html','swim/warnemuende.html','seas/red-sea.html','water-bodies.html','marine-biodiversity-hotspots.html','fishing-austria.html','pick-dive-koh-tao.html','shipwrecks.html']
async def one(b,port,p,W):
    ctx=await b.new_context(viewport={'width':W,'height':844}); pg=await ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)[:120]))
    async def rt(r): return await (r.continue_() if 'localhost' in r.request.url else r.abort())
    await pg.route('**/*',rt)
    try:
        r=await pg.goto('http://localhost:%d/%s'%(port,p),wait_until='domcontentloaded',timeout=30000); await pg.wait_for_timeout(3500)
        d=await pg.evaluate("({st:0,ov:document.documentElement.scrollWidth>innerWidth+1,h1:!!document.querySelector('h1'),menu:!!document.querySelector('.dmMenu,[class*=dmMenu]'),top:!!document.querySelector('[class*=top i][class*=back i],#dmTop,.dmTop,[aria-label*=top i]'),y:scrollY,n:document.querySelectorAll('main *').length})")
        d['status']=r.status if r else 0
    except Exception as e: d={'err':str(e)[:80]}
    d['errs']=errs; await ctx.close(); return d
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); out={}
        for pth in P:
            for W in (390,1280):
                a=await one(b,8812,pth,W); n=await one(b,8811,pth,W); out['%s@%d'%(pth,W)]=(a,n)
        await b.close()
    bad=0
    for k,(a,n) in out.items():
        flags=[]
        for f in ('h1','menu','top'):
            if a.get(f) and not n.get(f): flags.append('lost '+f)
        if n.get('ov') and not a.get('ov'): flags.append('NEW horizontal scroll')
        if len(n.get('errs',[]))>len(a.get('errs',[])): flags.append('new JS errors %s'%n['errs'][:2])
        if n.get('n',0)<a.get('n',0)*0.9: flags.append('DOM shrank %s→%s'%(a.get('n'),n.get('n')))
        if n.get('y',0)>5: flags.append('not at top')
        if flags: bad+=1
        print(('FAIL ' if flags else 'ok   ')+k, flags or '', 'errs base/new %d/%d'%(len(a.get('errs',[])),len(n.get('errs',[]))))
    print('regressions:',bad)
asyncio.run(main())
