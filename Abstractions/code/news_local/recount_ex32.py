"""Recount EX32 from the saved 10 best values per subject, own code."""
import numpy as np
z=np.load('results/real-data/ex32/kaggle-ex32-queries.npz'); y=z['subject'].astype(int); K=len(z['subjects']); g=np.random.default_rng(3); H={}
for a in ('NONE','ATTENTION','STEP.5','ALIKE','WRONG','RARE','PLAIN'):
    T=z[a].astype(float); ok=np.zeros(len(y))
    for q in range(len(y)):
        v=T[q].ravel(); o=np.argsort(-v,kind='stable')[:10]; o=o[v[o]>0]; s=o//10
        c={k:(int((s==k).sum()),v[o[s==k]].sum()) for k in set(s.tolist())}; ok[q]=bool(c) and max(c,key=c.get)==y[q]
    H[a]=ok; print(f'{a:10}{np.mean([ok[y==k].mean() for k in range(K)]):.4f}')
def d(a,b):
    e=H[a]-H[b]; B=np.mean([[e[y==k][g.integers(0,(y==k).sum(),(y==k).sum())].mean() for k in range(K)] for _ in range(1000)],1); print(f'{a} minus {b}: {np.mean([e[y==k].mean() for k in range(K)]):+.4f} ({np.quantile(B,.025):+.4f} to {np.quantile(B,.975):+.4f})')
for a,b in (('ATTENTION','NONE'),('ATTENTION','WRONG'),('ATTENTION','ALIKE'),('ATTENTION','RARE'),('ATTENTION','PLAIN')): d(a,b)
