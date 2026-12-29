import sys, numpy as np, lumber as U, sides as S, mass as Z, zoom
from judges import dist
sys.path.insert(0,'code/a09'); import data as A9
from sklearn.metrics import adjusted_rand_score as ar
part=sys.argv[1]; r=np.random.default_rng(17)
def bars(n,d,B=60): return S.luck(n,d,max(5,n//100),B,np.random.default_rng([1,n,d]))
def blobs(k,m,sd): y=np.repeat(range(k),m); g=int(np.ceil(k**.5)); return np.c_[y%g,y//g]+r.normal(size=(k*m,2))*sd,[y]
if part=='bars':
    for n in (120,300,600,1000,2000): print('n',n,{d:{k:round(v,2) for k,v in bars(n,d,40).items()} for d in (2,3)},flush=True)
else:
    b=bars(600,2); z=Z.luck(600,2,60,np.random.default_rng(2)); print({k:round(v,2) for k,v in b.items()})
    C={**{f'9 blobs sd {s}':(lambda s=s:blobs(9,67,s)) for s in (.1,.15,.2,.25)},'25 blobs sd .15':lambda:blobs(25,24,.15),**{f'{k} {l}':(lambda k=k,l=l:zoom.shapes(r,k,l)) for k in ('rings','bars') for l in (1,2)},**{f'round {l}':(lambda l=l:A9.planted(r,600,2,l)) for l in (1,2,3)},**{'none '+k:(lambda k=k:(A9.empty(r,k,600,2),[])) for k in ('round','stretched','flat','skewed','heavy','curve','ring')}}
    for name,f in C.items():
        A={'c-flat':[],'c-line':[],'z':[]}
        for _ in range(10):
            X,labs=f();E=U.tree(dist(X));c=S.contrast(E,6)[:,0];keep={'c-flat':c>b['flat'],'c-line':c>b['line'],'z':Z.zscore(Z.sides(E,Z.core(dist(X)),2),z['r0'])>z['z']}
            for h,k in keep.items(): y=Z.split_at(E,k);A[h].append(ar(labs[-1],y)>=.9 if labs else y.max()==0)
        print(f'{name:18s} finest level right (or none said), of 10:',{h:int(sum(v)) for h,v in A.items()},flush=True)
