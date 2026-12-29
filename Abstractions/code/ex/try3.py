"""EX3, before any scored run: how two split scores behave on flat data as n grows, and on made-up many-group data."""
import numpy as np, sys, mass as S, lumber as U
from judges import dist
def both(X):
    """per edge: excess mass; and per side the mean of (c/w)^d with its size"""
    D=dist(X);E=U.tree(D);c=S.core(D);d=X.shape[1];n=len(c);boss=np.arange(n);size=np.ones(n);T=c**d;out=np.zeros((n-1,4))
    def f(i):
        while boss[i]!=i: boss[i]=boss[boss[i]];i=boss[i]
        return i
    for e in np.argsort(E[:,2],kind='stable'):
        a,b=f(int(E[e,0])),f(int(E[e,1]));w=max(E[e,2],1e-300)**d;out[e]=size[a],T[a]/w/size[a],size[b],T[b]/w/size[b];boss[b]=a;size[a]+=size[b];T[a]+=T[b]
    return E,out
d=int(sys.argv[1]);r=np.random.default_rng(6)
def z(o,r0): return np.minimum((r0-o[:,1])*np.sqrt(o[:,0]),(r0-o[:,3])*np.sqrt(o[:,2]))
def em(o): return np.minimum(o[:,0]*(1-o[:,1]),o[:,2]*(1-o[:,3]))
N={}
for n in (250,500,1000,2000):
    L=[both(r.uniform(size=(n,d)))[1] for _ in range(40)]
    q=np.concatenate([np.r_[o[np.minimum(o[:,0],o[:,2])>=20][:,1],o[np.minimum(o[:,0],o[:,2])>=20][:,3]] for o in L]);r0=np.median(q);v=[z(o,r0).max() for o in L];N[n]=(r0,np.quantile(v,.95),np.quantile([em(o).max() for o in L],.95))
    print('flat d',d,'n',n,'rho0',round(r0,3),'z95',round(N[n][1],2),'em95',round(N[n][2],1),'em95/n',round(N[n][2]/n,3),flush=True)
for name,k,m,sd in (('4 far',4,500,.08),('25 groups',25,80,.15),('25 closer',25,80,.2),('2 unequal',2,1000,.12)):
    g=int(np.ceil(k**.5));y=np.repeat(range(k),m)
    if k==2:y=np.r_[np.zeros(1850,int),np.ones(150,int)]
    X=np.c_[y%g,y//g,np.zeros((len(y),d-2))]+r.normal(size=(len(y),d))*sd;_,o=both(X);r0,a,b=N[2000];print(name,'true',k,'found by em',int((em(o)>b).sum())+1,'by z',int((z(o,r0)>a).sum())+1)
for name,X in (('gauss',r.normal(size=(2000,d))),('skew',r.exponential(size=(2000,d))),('long',r.normal(size=(2000,d))*([6]+[1]*(d-1)))): _,o=both(X);print('one group',name,'em',int((em(o)>b).sum())+1,'z',int((z(o,r0)>a).sum())+1)
