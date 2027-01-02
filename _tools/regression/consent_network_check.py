import asyncio,re,json
from playwright.async_api import async_playwright
B='http://localhost:8811'
AD=re.compile(r'googlesyndication|doubleclick|adservice|googleadservices|adtrafficquality')
async def run(page_path,state):
    async with async_playwright() as p:
        br=await p.chromium.launch(); ctx=await br.new_context(timezone_id='America/New_York' if state=='accept-us' else 'Europe/Zurich')
        hits=[]
        async def route(r):
            u=r.request.url
            if AD.search(u): hits.append(u.split('?')[0]); return await r.abort()
            if u.startswith(B):
                if state=='cmp-fail' and 'dm-compliance.js' in u: return await r.abort()
                return await r.continue_()
            return await r.abort()
        await ctx.route('**/*',route)
        pg=await ctx.new_page()
        if state in('reject',): await ctx.add_init_script("localStorage.setItem('dm_ad_consent','no');localStorage.setItem('dm_ad_consent_at',new Date().toISOString()+';v=2027-02')")
        if state=='legacy-yes': await ctx.add_init_script("localStorage.setItem('dm_ad_consent','yes')")
        if state=='expired': await ctx.add_init_script("localStorage.setItem('dm_ad_consent','yes');localStorage.setItem('dm_ad_consent_at',new Date(Date.now()-400*864e5).toISOString()+';v=2027-02')")
        if state in('accept','accept-us','withdraw'): await ctx.add_init_script("if(!sessionStorage.getItem('w')){localStorage.setItem('dm_ad_consent','yes');localStorage.setItem('dm_ad_consent_at',new Date().toISOString()+';v=2027-02')}")
        await pg.goto(B+page_path,wait_until='domcontentloaded'); await pg.wait_for_timeout(2500)
        npa=await pg.evaluate("window.adsbygoogle&&window.adsbygoogle.requestNonPersonalizedAds")
        before=len(hits)
        if state=='withdraw':
            await pg.evaluate("sessionStorage.setItem('w','1')")
            await pg.evaluate("window.dmConsentOpen&&window.dmConsentOpen()")
            await pg.wait_for_timeout(500)
            btn=pg.locator('#dmConsent [data-v="no"]')
            n=await btn.count()
            hits.clear()
            if n:
                async with pg.expect_navigation(timeout=8000): await btn.first.click()
                await pg.wait_for_timeout(2500)
            stored=await pg.evaluate("localStorage.getItem('dm_ad_consent')")
            script=await pg.evaluate("!!document.querySelector('script[src*=adsbygoogle]')")
            await br.close(); return dict(state=state,page=page_path,before_withdraw=before,after_reload_ad_requests=len(hits),stored=stored,ad_script_after=script,button=n)
        banner=await pg.evaluate("!!document.getElementById('dmConsent')")
        await br.close(); return dict(state=state,page=page_path,ad_requests=len(hits),npa=npa,banner=banner)
async def main():
    out=[]
    for pth in ['/spots.html','/swim.html','/privacy.html','/index.html']:
        for s in ['no-decision','reject','accept','accept-us','withdraw','cmp-fail','legacy-yes','expired']:
            if pth in('/privacy.html','/index.html') and s not in('accept',): continue
            out.append(await run(pth,s))
    print(json.dumps(out,indent=0))
asyncio.run(main())
