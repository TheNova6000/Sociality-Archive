"""EX30, review after the verdict (exploratory; the set is used from here on)."""
import json, sys, numpy as np, collections
sys.path[:0]=['Abstractor/code/ex30']
J=json.load(open('results/ex30/kaggle-ex30.json')); U=json.load(open('results/news-clean3/order.json')); lab={r['url']:r['event'] for r in json.load(open('results/news-clean3/labels.json'))}; R={r['url']:r for r in json.load(open('results/news-clean3/pool.json',encoding='utf-8'))}; y=np.unique([lab[u] for u in U],return_inverse=True)[1]; t=lambda i:' '.join(R[U[i]]['title'].split())[:62]; c2=lambda n:n*(n-1)//2; z=np.bincount(y); big=z.argmax()
G={a:np.array(g) for a,g in J['groups'].items()}
for a,g in G.items():
    C=collections.defaultdict(list)
    for e in range(len(z)):
        if z[e]>1: k='match' if e==big else '2' if z[e]==2 else '3-5' if z[e]<6 else '6+'; C[k].append((sum(c2(v) for v in collections.Counter(g[y==e].tolist()).values()),c2(z[e])))
    print(a,'recall',{k:'%.2f of %d pairs'%(sum(x for x,_ in v)/sum(x for _,x in v),sum(x for _,x in v)) for k,v in sorted(C.items())},'| pieces of the match',sorted(collections.Counter(g[y==big].tolist()).values(),reverse=True)[:8])
g=G['EQUAL']; W=[]
for q in range(g.max()+1):
    m=np.flatnonzero(g==q); c=collections.Counter(y[m].tolist()); b=c2(len(m))-sum(c2(v) for v in c.values())
    if b: W.append((b,m))
W.sort(key=lambda x:-x[0]); print('EQUAL: wrong pairs',sum(b for b,_ in W),'in',len(W),'groups')
for b,m in W[:12]: print(' ',b,'|',' / '.join(f'[{n}] {t(m[y[m]==e][0])}' for e,n in collections.Counter(y[m].tolist()).most_common(5)))
print('small wrong groups, sample:'); r=np.random.default_rng(1)
for k in r.choice(np.arange(12,len(W)),14,False): m=W[k][1]; print('  ',' / '.join(t(i) for i in m[:3]))
print('events with most missed pairs:'); M=sorted(((c2(z[e])-sum(c2(v) for v in collections.Counter(g[y==e].tolist()).values()),e) for e in range(len(z)) if z[e]>1),reverse=True)
for b,e in M[:12]: m=np.flatnonzero(y==e); print(' ',b,'of',c2(len(m)),'|',' / '.join(t(m[g[m]==q][0]) for q in dict.fromkeys(g[m].tolist()))[:230])
Z=np.load('results/groups/clean3.npz'); b=Z['C'][:,7]>0; import look102 as K, look103 as A; N=dict(Z); N['y']=y; K.load({'c':N}); one=lambda v,c:K.f1(K.count('c',K.cut(K.tree('c',v),c))); print('text known for',len(set(Z['i'][b].tolist())|set(Z['j'][b].tolist())),'articles of',len(y)); C,f=K.S['c']['C'],K.S['c']['t']
for n,v in (('RECIPE',C['letters']*f),('EQUAL',A.like('c',A.EQUAL)),('LEAD',A.like('c',(1,0,1,1,0,0,0,48)))): print(n,'by cut',{float(c):round(float(one(v,c)),3) for c in (.18,.2,.22,.24,.26,.28,.3,.34,.38)})
