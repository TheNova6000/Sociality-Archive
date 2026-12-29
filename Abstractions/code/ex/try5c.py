"""How well does the nearest-neighbour estimate of local dimension tell lines from filled groups? Made-up data; middle 80% of single-point and of 50-point averages."""
import numpy as np, zoom, sys
from judges import dist
sys.path.insert(0,'code/a09'); import data as A9
r=np.random.default_rng(5)
def inv(D,k): S=np.sort(D,1)[:,1:k+1]; return np.log(np.maximum(S[:,-1:],1e-300)/np.maximum(S[:,:-1],1e-300)).sum(1)/(k-2)
a=lambda n:r.uniform(0,2*np.pi,n)
def ring(n,s): t=a(n); return np.c_[np.cos(t),np.sin(t)]*(1+r.normal(0,s,(n,1)))
F={'flat 600':r.uniform(size=(600,2)),'gauss 600':r.normal(size=(600,2)),'gauss 60':r.normal(size=(60,2)),'line 600':np.c_[r.uniform(size=600),np.zeros(600)],'ring sd .02':ring(600,.02),'ring sd .05':ring(600,.05),'ring sd .1':ring(600,.1),'ring sd .1, 3000':ring(3000,.1),'rings 2':zoom.shapes(r,'rings',2)[0],'bars 1':zoom.shapes(r,'bars',1)[0],'flat 3d':r.uniform(size=(600,3)),'sheet in 3d':np.c_[r.uniform(size=(600,2)),np.zeros(600)]}
for k in (10,20):
    for n,X in F.items():
        t=inv(dist(X),k); print(f'k{k} {n:18s} all {1/t.mean():.2f}  averages of 50 points {np.round(1/np.quantile([r.choice(t,min(50,len(t)),replace=False).mean() for _ in range(300)],[.9,.5,.1]),2)}')
