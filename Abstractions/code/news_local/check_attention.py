"""Second, separate check of attention.py: the formula in plain loops on real articles, and a new draw of glued words with own code. Card C72."""
import sys, math, numpy as np
sys.path.insert(0,'Abstractor/code/attention'); import attention as T
Z=np.load('results/look108/words.npz'); O=np.load('results/look108/own.npz'); E=O['E'].astype('f4'); E/=np.maximum(np.linalg.norm(E,axis=1,keepdims=True),1e-9)
w,p,n,df,named,src=Z['w'],Z['p'],Z['n'],Z['df'],Z['named'],O['src']; o=np.r_[0,np.cumsum(n.astype(int))]; has=np.linalg.norm(E,axis=1)>0; C=E[w[has[w]]].mean(0); a,b,tau=.3,2,3
def slow(X,ww,pp,i):
    s={j:math.exp(b*float(X[i]@X[j])-abs(int(pp[i])-int(pp[j]))/tau) for j in range(len(ww)) if ww[j]!=ww[i] and np.abs(X[j]).sum()>0}
    if not s or np.abs(X[i]).sum()==0: return X[i]
    t=sum(s.values()); v=(1-a)*X[i]+a*sum(q/t*(X[j]-C) for j,q in s.items()); return v/np.linalg.norm(v)
g=np.random.default_rng(7); gap=0
for r in g.choice(len(n),60,False):
    q=slice(o[r],o[r+1]); X=E[w[q]]
    if len(X)<2: continue
    A=T.attend(X,w[q],p[q],np.zeros(len(X),int),a,b,tau,centre=C); gap=max(gap,max(np.abs(A[i]-slow(X,w[q],p[q],i)).max() for i in range(len(X))))
print(f'formula: 60 real articles, largest gap to plain loops {gap:.1e}')
art=np.repeat(np.arange(len(n)),n); ok=np.flatnonzero((df>=30)&(df<=1500)&(named<=.5*df)&(src==1)); g.shuffle(ok); hit=[];ctl=[];per=[]
for u,v in zip(ok[:400:2],ok[1:400:2]):
    if E[u]@E[v]>.2: continue
    for t,f in ((u,v),(v,u)):
        R=np.unique(art[w==t]); R=[r for r in g.permutation(R)[:30] if n[r]>=4][:8]; h=[]
        for r in R:
            for who,box in ((r,h),(int(g.integers(len(n))),ctl)):
                q=slice(o[who],o[who+1]); ww=w[q].copy(); X=E[ww].copy(); m=(E[t]+E[f]); m/=np.linalg.norm(m)
                pos=p[o[r]:o[r+1]][np.flatnonzero(w[o[r]:o[r+1]]==t)[0]]; keep=(ww!=t)&(ww!=f)
                XX=np.vstack([m[None],X[keep]]); W=np.r_[-1,ww[keep]]; PP=np.r_[pos,p[q][keep]]
                y=slow(XX,W,PP,0); d=float(y@E[t]-y@E[f]); box.append(.5 if abs(d)<1e-6 else float(d>0))
        if h: per.append(np.mean(h)); hit+=h
bs=[np.mean(g.choice(per,len(per))) for _ in range(1000)]
print(f'glued words, new draw: {len(per)} words, {len(hit)} places: right {np.mean(per):.3f} ({np.quantile(bs,.025):.3f} to {np.quantile(bs,.975):.3f}), another article {np.mean(ctl):.3f}')
f=Z['field']; print('subjects from the web address, articles per number:',dict(zip(*[x.tolist() for x in np.unique(f,return_counts=True)])))
