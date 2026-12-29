import json,sys,numpy as np,two as T
from trees import build
from ex4 import make
A=json.load(open('results/ex/kaggle-ex4.json'))['records'][int(sys.argv[1])::2]; b=json.load(open('results/ex/kaggle-ex5.json'))['records'][-1]['bars']; bars={(q if q=='line' else int(q)):v for q,v in b.items()}
out={}
for r in A:
    X,labs,_=make(r['kind'],8201,r['i'],600); K=T.splits(X,bars); W=[build(X,'ward')[1](k) for k in r['out']['ward']['found']]
    for m,(L,who) in T.combine(K,W).items(): o=out.setdefault(f"{r['kind']}|{m}",[0,0,0]); o[0]+=len(L)==len(labs) and all(T.ar(a,c)>=.9 for a,c in zip(L,labs)); o[1]+=1; o[2]+=who=='ward'
json.dump(out,open(sys.argv[2],'w'))
