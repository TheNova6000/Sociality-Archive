"""Recount look108 from its saved groups, with own code: F1 over pairs, against the labels in results/base2."""
import numpy as np
from collections import Counter
S=['old','mid','fresh','learn1','clean3']; G=np.load('results/look108/groups.npz'); Y={s:np.load(f'results/base2/{s}.npz')['y'] for s in S}
pairs=lambda c:sum(v*(v-1)//2 for v in c.values())
for arm in dict.fromkeys(k.split('|')[0] for k in G.files):
    T=np.zeros(3); one=[]
    for s in S:
        g=G[f'{arm}|{s}'].tolist(); y=Y[s].tolist(); k=[i for i in range(len(y)) if y[i]>=0]
        r=np.array([pairs(Counter((g[i],y[i]) for i in k)),pairs(Counter(g)),pairs(Counter(y[i] for i in k))],float); T+=r; one.append(round(2*r[0]/(r[1]+r[2]),3))
    print(f'{arm:15}F1 {2*T[0]/(T[1]+T[2]):.3f}  P {T[0]/T[1]:.3f}  R {T[0]/T[2]:.3f}  true pairs {T[2]:.0f} ',*one)
