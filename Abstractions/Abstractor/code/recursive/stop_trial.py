import sys,numpy as np; sys.path.insert(0,'Abstractor/code/recursive'); import recursive as R, zoom as Z
clear=float(sys.argv[1]); g=np.random.default_rng(int(clear*100)); bars={'95% (now)':.95,'50%':.5,'no copies':None}
types={'one story, 2-3 events':lambda:Z.room(g,1,int(g.integers(2,4)),(1,3),clear),'2 stories of 2 events':lambda:Z.room(g,2,2,(1,2),clear),'3 stories, one event each':lambda:Z.room(g,3,1,(1,3),clear),'unrelated articles':lambda:Z.room(g,int(g.integers(4,8)),1,(1,1),clear),'big: 6 stories of 2 events':lambda:Z.room(g,6,2,(1,3),clear)}
for name,make in types.items():
    r={b:[] for b in bars}
    for _ in range(40):
        B,p,S,E=make()
        while len(B)<4: B,p,S,E=make()
        u=B.any(0); b,q=B[:,u],p[u]; w=lambda x:-np.log(q); t=R.tree(R.match(b,w(b))); s=Z.savings(b,q,t); i=int(s.argmax()); X=[R.shuffle(b,g) for _ in range(20)]; m=[Z.savings(x,q,R.tree(R.match(x,w(x)))).max() for x in X]; a,c=np.triu_indices(len(B),1)
        for k,l in bars.items():
            ok=s[i]>max(0,-1e9 if l is None else np.quantile(m,l)); y=Z.stop(t,i) if ok else np.zeros(len(B),int); r[k].append((ok,((y[a]==y[c])==(S[a]==S[c])).mean()))
    print(f'clear {clear} {name:26s}',' | '.join('%s: split %3.0f%%, pairs right %.2f'%(k,100*np.mean([x[0] for x in v]),np.mean([x[1] for x in v])) for k,v in r.items()))
