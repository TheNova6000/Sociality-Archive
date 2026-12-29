import json,sys,numpy as np
R=[r for f in sys.argv[1:] for r in json.load(open(f))]; kinds=sorted({r['kind'] for r in R})
def lv(w,rule):
    s=[np.log(w[i]/w[i+1]) for i in range(len(w)-1)]; n=len(w); keep=set()
    if rule[0]=='f': keep={i for i,x in enumerate(s) if x>np.log(float(rule[1:]))}
    if rule[0]=='o' and len(s)>=3:                      # stands out: more than c times the mean of the smaller jumps, taken from the largest inward
        q=np.argsort(s); 
        for j in range(len(s)-1,1,-1):
            if s[q[j]]>float(rule[1:])*np.mean([s[v] for v in q[:j]]) : keep={int(v) for v in q[j:]}
    return [i+2 for i in range(n) if i==n-1 or i in keep]
def ok(r,f,at): return (f==r['ks'] and all(at[j][k-2]>=.9 for j,k in enumerate(f))) if r['ks'] else not f
rows={}
for h in ('own-ground','own-strict'):
    for rule in ('f2','f1.7','f1.5','f1.4','f1.3','f1.2','o3','o4','o5','o6'):
        for comb in (0,1):
            v={k:0 for k in kinds}
            for r in R:
                a=ok(r,lv(r[h]['w'],rule),r[h]['at']); v[r['kind']]+= r['ward_ok'] if comb and r['ward'] else a
            g=lambda p:sum(v[k] for k in kinds if k.startswith(p)); print(f"{h} {rule:5s} {'ward first' if comb else 'alone':10s} round {g('round')}/60 {[v[f'round {j}'] for j in (1,2,3)]} shapes {g('rings')+g('bars')}/80 {[v[k] for k in ('rings 1','rings 2','bars 1','bars 2')]} none-ok {sum(v['none:'+k] for k in ('round','stretched','flat','skewed','heavy'))}/100 curve,ring {v['none:curve']},{v['none:ring']}")
