"""EX7, design only (EX4's made-up data, seed 8201; Ward's levels are read from EX4's file). Which rule places levels best?   try7.py <part 0..1>"""
import json, sys, numpy as np, ground as G, judges as J, lumber as U, mass as S
from bars5 import BARS
from ex4 import make, KINDS
from sklearn.metrics import adjusted_rand_score as ar
A={(r['kind'],r['i']):r for r in json.load(open('results/ex/kaggle-ex4.json'))['records']}; bars=BARS[600,2] if (600,2) in BARS else json.load(open('results/ex/kaggle-ex5.json'))['records'][-1]['bars']
bars={(q if q=='line' else int(q)):v for q,v in bars.items()}; out=[]
for (k,i),r in list(A.items())[int(sys.argv[1])::2]:
    X,labs,_=make(k,8201,i,600); D=J.dist(X); E=U.tree(D); o=G.both(E,S.core(D),G.inverse_dimension(D),2,6); rec=dict(kind=k,i=i,ks=r['ks'],ward=r['out']['ward']['found'],ward_ok=r['out']['ward']['exact'])
    for h in ('own-ground','own-strict'):
        q=G.keep(o,bars,h=='own-strict'); e=np.flatnonzero(q)[np.argsort(-E[q,2],kind='stable')]; rec[h]=dict(w=E[e,2].tolist(),at=[[ar(y,S.split_at(E,np.isin(np.arange(len(E)),e[:m-1]))) for m in range(2,len(e)+2)] for y in labs])
    out.append(rec)
json.dump(out,open(f'/tmp/try7_{sys.argv[1]}.json','w') if False else open(sys.argv[2],'w'))
