"""Trial of the entropy ladder going down, MADE-UP news only (card C59, 2026-12-25). Not the system yet.   zoom_trial.py find|false <seed>
bits: length of a room's word table under the archive's word shares, held by k. saving: bits of the room minus bits of its parts minus naming the parts. A split is real if its saving is above 0 and above 95% of the best savings in copies with words exchanged inside the room."""
import sys, numpy as np; import recursive as R
from scipy.special import betaln
V=3000; pr=1/np.arange(1,V+1)**.8; pr/=pr.sum(); p0=np.clip(pr*8,1e-4,.5); K=5
def news(g,stories,events,size):
    W,S,E=[],[],[]; e=0; rare=lambda n:g.integers(V//4,V,n).tolist(); kind=g.integers(20,150,4).tolist()
    for s in range(stories):
        about=rare(5)
        for _ in range(events):
            fact=rare(6)
            for _ in range(g.integers(size[0],size[1]+1)): W.append({w for w in kind if g.random()<.8}|{w for w in about if g.random()<.7}|{w for w in fact if g.random()<.8}|set(g.choice(V,8,False,pr).tolist())); S.append(s); E.append(e)
            e+=1
    B=np.zeros((len(W),V),bool)
    for i,w in enumerate(W): B[i,list(w)]=True
    return B,np.array(S),np.array(E)
def bits(b,p): n=b.sum(0); m=len(b); return -(betaln(n+K*p,m-n+K*(1-p))-betaln(K*p,K*(1-p))).sum()/np.log(2)
def saving(b,p,y): k=y.max()+1; return bits(b,p)-sum(bits(b[y==a],p) for a in range(k))-len(b)*np.log2(k)
def ladder(b,p,w):
    t=R.tree(R.match(b,w)); best=(-1e9,None); seen=set()
    for c in 1-t[::-1,2]:
        y=R.cut(t,c+1e-6); k=y.max()+1
        if 1<k<len(b) and k not in seen: seen.add(k); v=saving(b,p,y); best=max(best,(v,k),key=lambda q:q[0]) if best[1] is None or v>best[0] else best; Y[k]=y
    return best
Y={}
def rules(B,g,copies=30):
    u=B.any(0); b=B[:,u]; p=p0[u]; w=lambda x:-np.log((x.sum(0)+K*p)/(len(x)+K)); L=[ladder(x,p,w(x))[0] for x in (R.shuffle(b,g) for _ in range(copies))]; Y.clear(); v,k=ladder(b,p,w(b)); return {'bits tested':Y[k] if k and v>np.quantile(L,.95) and v>0 else None}
which=sys.argv[1]; g=np.random.default_rng(int(sys.argv[2])); names=('bits tested',)
if which=='find':
    for st,ev,size in ((5,3,(1,3)),(5,3,(1,1)),(4,2,(3,6)),(8,1,(1,3))):
        r={a:[] for a in names}
        for _ in range(12):
            B,S,E=news(g,st,ev,size)
            for a,y in rules(B,g).items(): y=np.zeros(len(B),int) if y is None else y; r[a].append((R.f1(y,S),R.f1(y,E) if size[1]>1 else 0,y.max()+1))
        print(f'{st} stories x {ev} events x {size[0]}-{size[1]} articles |',' | '.join('%s: story %.2f event %.2f parts %.1f'%(a,*np.mean(r[a],0)) for a in names))
else:
    for name,make in (('one event, 4',lambda:news(g,1,1,(4,4))[0]),('one event, 10',lambda:news(g,1,1,(10,10))[0]),('one event, 20',lambda:news(g,1,1,(20,20))[0]),('chance words, 8',lambda:R.shuffle(news(g,8,1,(1,1))[0],g)),('chance words, 24',lambda:R.shuffle(news(g,24,1,(1,1))[0],g))):
        c=dict.fromkeys(names,0)
        for _ in range(60):
            for a,y in rules(make(),g).items(): c[a]+=y is not None
        print(name,'| wrongly split in',{a:f'{v/60:.0%}' for a,v in c.items()})
