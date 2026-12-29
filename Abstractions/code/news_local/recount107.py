import numpy as np
from scipy.cluster.hierarchy import linkage,fcluster
from scipy.spatial.distance import squareform
S=['old','mid','fresh','learn1','clean3']; cuts=np.round(np.arange(.10,.42,.02),2)
def full(z,k,n):
    a=z[k].astype('f4')
    if a.ndim==2: return a
    M=np.zeros((n,n),'f4')
    if len(a)==n*(n-1)//2: return squareform(a,checks=False)
    i,j=z['i'],z['j']; M[i,j]=M[j,i]=a; return M
def run(names):
    C={}
    for s in S:
        z=np.load(f'results/base2/{s}.npz'); y=z['y']; n=len(y); both=full(z,'both_text',n)>0
        num=sum(full(z,k,n) for k in names if k!='text'); d=np.full((n,n),sum(k!='text' for k in names),'f4')
        if 'text' in names: num=num+np.where(both,full(z,'text',n),0); d+=both
        h=z['hours'].astype('f4'); h=np.abs(h[:,None]-h[None]) if h.ndim==1 and len(h)==n else full(z,'hours',n)
        L=num/d*np.exp(-h/48); D=1-np.clip(L,0,1); np.fill_diagonal(D,0); T=linkage(squareform(D,checks=False),'average')
        iu=np.triu_indices(n,1); t=(y[iu[0]]==y[iu[1]])&(y[iu[0]]>=0); R=[]
        for c in cuts:
            g=fcluster(T,1-c,'distance'); q=g[iu[0]]==g[iu[1]]; R.append(((q&t).sum(),(q&~t).sum(),(~q&t).sum()))
        C[s]=np.array(R,float)
    f=lambda a:2*a[...,0]/(2*a[...,0]+a[...,1]+a[...,2]); tot=0; out=[]
    for s in S:
        m=np.mean([f(C[x]) for x in S if x!=s],0); m=np.convolve(np.r_[m[0],m,m[-1]],np.ones(3)/3,'valid'); r=C[s][m.argmax()]; tot=tot+r; out.append(round(f(r),3))
    return round(f(tot),3),out,int(tot[0]+tot[2])
for n in (['letters','words','lead','text'],['words','lead','text'],['lead','text'],['letters','words','text']): print(n,*run(n),flush=True)
