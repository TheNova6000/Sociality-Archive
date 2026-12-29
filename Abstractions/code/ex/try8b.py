"""EX8 design, made-up data only (seed 8401): as try8.py, and also what each answer leaves unsplit (left.py).   try8b.py <out.json>"""
import os; os.environ['OMP_NUM_THREADS']='1'
import sys,time,warnings,json; import numpy as np; warnings.filterwarnings('ignore')
from multiprocessing import Pool
from scipy.cluster.hierarchy import linkage
import left as L, battery as A, judges as J, ex4, newkinds as N, pairs as P, ground as G, lumber as U, mass as S
from bars5 import BARS
def odd(kind,r,n):
    if kind=='touch': k=int(r.integers(3,6)); y=r.integers(k,size=n); X=r.normal(size=(n,2))+4.2/(2*np.sin(np.pi/k))*np.c_[np.cos(2*np.pi*y/k),np.sin(2*np.pi*y/k)]
    if kind=='sizes': y=r.choice(4,n,p=[.55,.25,.12,.08]); X=r.normal(size=(n,2))+7*np.c_[y%2,y//2]
    if kind=='density': y=r.choice(3,n); X=r.normal(size=(n,2))*np.array([.4,1,2.2])[y][:,None]+np.array([[0,0],[5,0],[2,11]])[y]
    return X,[y+1]
KINDS=['touch','sizes','density']+[k for k in ex4.KINDS if k[:4]!='none']+[k for k in N.NEW if k[:4]!='none']
def one(j):
    kind,i,n=j; r=np.random.default_rng([8401,i,sum(map(ord,kind))])
    X,labs=odd(kind,r,n) if kind in KINDS[:3] else (ex4.make(kind,8401,i,n)[:2] if kind in ex4.KINDS else N.make(kind,r,n)); labs=[np.unique(y,return_inverse=True)[1]+1 for y in labs]; X=(X-X.mean(0))/X.std()
    D=J.dist(X); B=A.baselines(X,labs,linkage(X,'ward')); a={m:np.unique(B[m],return_inverse=True)[1] for m in ('hdbscan-1pc','gmm-bic','kmeans-sil','ward-ch')}
    E=U.tree(D); o=G.both(E,S.core(D),G.inverse_dimension(D),2,max(5,n//100)); a['own-ground']=S.split_at(E,G.keep(o,BARS[n,2])); t=time.time(); q=P.Ask(X,P.pieces(X,r),r); a['uniforce']=P.uniforce(q)
    f={m:P.fault(y,q) for m,y in a.items()}; t=time.time()-t; nb=J.near(D); sp={h: L.sides(E,G.keep(o,BARS[n,2],h)) for h in (False,True)}
    return dict(kind=kind,n=n,left={str(h):{m:L.left(y,v) for m,y in a.items()} for h,v in sp.items()},ar={m:A.best(labs,y) for m,y in a.items()},k={m:int(y.max())+1 for m,y in a.items()},fault=f,dunn={m:J.dunn(D,y,nb=nb) if y.max() else -1 for m,y in a.items()},pieces=int(q.k),t=t)
if __name__=='__main__':
    t=time.time()
    with Pool(2) as p: R=p.map(one,[(k,i,n) for n in (1000,600) for k in KINDS for i in range(3 if n==1000 else 2)],chunksize=1)
    json.dump(R,open(sys.argv[1],'w')); print('s',round(time.time()-t),'judge s per set',np.mean([r['t'] for r in R]).round(2),'pieces',{n:np.mean([r['pieces'] for r in R if r['n']==n]) for n in (600,1000)})
