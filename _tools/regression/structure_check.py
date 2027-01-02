import re,glob,os,sys,json,collections
A,B=sys.argv[1],sys.argv[2]
K={'h1':r'<h1\b','menu':r'dmMenu','crumb':r'"BreadcrumbList"','onto':r'<!--dmOnto-->','chapter':r'<!--dm-chapter-->','sections':r'data-dm-section=','img':r'<img\b','links':r'<a\b','map':r'data-la=','scripts':r'<script\b','faq':r'"FAQPage"','cards':r'id="o-','totop':r'totop|dmTop|backToTop','canonical':r'rel="canonical"','desc':r'name="description"'}
C={k:re.compile(v) for k,v in K.items()}
def stats(p):
    h=open(p,encoding='utf8',errors='ignore').read()
    return {k:len(c.findall(h)) for k,c in C.items()}, len(re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style)\b.*?</\1>',' ',h,flags=re.S)).split())
pages=[os.path.relpath(p,A) for p in glob.glob(A+'/**/*.html',recursive=True) if '/_tools/' not in p and '/.git/' not in p]
lost=collections.Counter(); ex={}; missing=[]; words=[]
for p in pages:
    q=os.path.join(B,p)
    if not os.path.exists(q): missing.append(p); continue
    (a,wa),(b,wb)=stats(os.path.join(A,p)),stats(q)
    for k in K:
        if b[k]<a[k] and not (k in('links','img','scripts','map') and b[k]>=a[k]*0.97):
            lost[k]+=1; ex.setdefault(k,[]).append('%s %d→%d'%(p,a[k],b[k]))
    if wb<wa*0.9 and wa>200: words.append('%s %d→%d'%(p,wa,wb))
print('pages compared',len(pages),'missing in new',len(missing),missing[:5])
print('pages with >10% less text',len(words),words[:8])
for k,v in lost.most_common(): print('LOST',k,v,ex[k][:6])
