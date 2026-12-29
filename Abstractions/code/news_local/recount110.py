"""Recount look110 part 2 from the saved nearest articles, own code: vote of the 10 nearest, share right per subject, mean over the 7 subjects."""
import numpy as np
g=np.random.default_rng(5); H={}
for a in ('ATT0','ATT','ALIKE','ATT-X','ATT.5','TFIDF'):
    z=np.load(f'results/look110/near-{a}.npz'); y=z['field'].astype(int)
    for t in ('top','capped'):
        T=np.nan_to_num(z[t],neginf=0); ok=[]
        for q in range(len(y)):
            c=[(float(v),s) for s in range(1,8) for v in T[q,s] if v>0]; c.sort(reverse=True); c=c[:10]
            sc={s:(sum(1 for _,k in c if k==s),sum(v for v,k in c if k==s)) for s in range(1,8)}; ok.append(max(sc,key=sc.get)==y[q])
        H[a,t]=np.array(ok,float)
bal=lambda v,i=None:np.mean([v[y==s].mean() for s in range(1,8)])
for t in ('top','capped'): print(t,{a:round(bal(H[a,t]),3) for a in ('ATT0','ATT','ALIKE','ATT-X','ATT.5','TFIDF')})
def diff(a,b,t='top'):
    d=H[a,t]-H[b,t]; B=[np.mean([g.choice(d[y==s],(y==s).sum()).mean() for s in range(1,8)]) for _ in range(2000)]; print(f'{t} {a} minus {b}: {bal(d):+.4f} ({np.quantile(B,.025):+.4f} to {np.quantile(B,.975):+.4f})')
for a,b in (('ATT','ATT0'),('ATT','ATT-X'),('ATT','ALIKE'),('ATT','TFIDF'),('ALIKE','ATT-X')): diff(a,b)
diff('ATT','ATT0','capped'); diff('ATT','ATT-X','capped')
