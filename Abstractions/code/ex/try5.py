"""EX5, before any scored run: a split measured by its edge against the edges INSIDE each side. Flat, Gaussian, tailed and curved made-up data, no benchmark.
c = min over the two sides of log(edge / q-quantile of the side's own edges). Printed: the largest c among splits whose smaller side has >= m points."""
import sys, numpy as np, lumber as U
from judges import dist
def contrast(X,q):
    E=U.tree(dist(X));n=len(X);boss=list(range(n));L=[[] for _ in range(n)];size=[1]*n;out=[]
    def f(i):
        while boss[i]!=i: boss[i]=boss[boss[i]];i=boss[i]
        return i
    for e in np.argsort(E[:,2],kind='stable'):
        a,b=f(int(E[e,0])),f(int(E[e,1]));w=E[e,2];m=min(size[a],size[b])
        c=min(np.log(w/np.quantile(L[a],q)),np.log(w/np.quantile(L[b],q))) if m>=5 else -9
        out.append((m,c));boss[b]=a;size[a]+=size[b];L[a]+=L[b]+[w]
    return np.array(out)
def make(k,r,n):
    a=r.uniform(0,2*np.pi,n)
    return {'flat':lambda:r.uniform(size=(n,2)),'gauss':lambda:r.normal(size=(n,2)),'skew':lambda:r.exponential(size=(n,2)),'heavy':lambda:r.normal(size=(n,2))/np.sqrt(r.chisquare(4,(n,1))/4),'thin ring':lambda:np.c_[np.cos(a),np.sin(a)]*(1+r.normal(0,.02,(n,1))),'ring':lambda:np.c_[np.cos(a),np.sin(a)]*(1+r.normal(0,.1,(n,1)))}[k]()
r=np.random.default_rng(7);q=float(sys.argv[1]);M=(5,10,20,40,80,160)
for n in (500,1500):
    for k in ('flat','gauss','skew','heavy','ring','thin ring'):
        T=[[max([c for m,c in contrast(make(k,s,n),q) if m>=x],default=-9) for x in M] for s in r.spawn(25)]
        print(f'q{q} n{n} {k:9s}','95% of largest c, by smallest side',dict(zip(M,np.quantile(T,.95,axis=0).round(2))),flush=True)
