"""look100, checks after the verdict (exploratory): the recipe with the old rarities; is the ladder more than a bend in the likeness?"""
import sys,json,glob,contextlib,io,numpy as np
sys.path[:0]=['Abstractor/code/together','Abstractor/code/recursive','Abstractor/code']
with contextlib.redirect_stdout(io.StringIO()): exec(open('code/news_local/recount100.py',encoding='utf8').read().split("lo = np.quantile")[0].replace('len(sys.argv) > 1','False'))
old=json.load(open(glob.glob('results/look85/kaggle*.json')[0]))['sets']
for a,k in (('OLD RECIPE','LETTERS'),('OLD TEXT','TEXT')):
    for s in Q: assert (np.array(old[s]['y'])==Y[s]).all(); P[a,s]=table(s,old[s][k]['groups'])
    V[a]=np.array([tot(a,w) for w in draws])
print('recipe with the rarities of 17,000 articles %.3f, of 20,000 (look100) %.3f'%(tot('OLD RECIPE',one),tot('RECIPE',one)))
for a in ('LEAD','SMALL','SMALL+ladder','SMALL+combination','RECIPE'):
    for b in ('OLD RECIPE','OLD TEXT'): print('  %-18s minus %-10s %+.3f (%+.3f to %+.3f) better on %d'%(a,b,tot(a,one)-tot(b,one),*np.quantile(V[a]-V[b],[.025,.975]),sum(f(score(P[a,s],one[s]))>f(score(P[b,s],one[s])) for s in Q)))
for a,b in (('SMALL+ladder','SMALL'),('SMALL+ladder','LEAD'),('SMALL+combination','SMALL')): print('  %-18s minus %-10s %+.3f (%+.3f to %+.3f)'%(a,b,tot(a,one)-tot(b,one),*np.quantile(V[a]-V[b],[.025,.975])))
import look100 as L; L.load(L.T.DATA)
for s in Q: _,a,b=L.graph_clues(s); L.D[s]['C']|=dict(ladder=a,magnets=b)
lead={s:L.D[s]['S']['LEAD'][L.D[s]['k']] for s in Q}
def bend(s): v=lead[s]; return np.column_stack([v,v**2,np.sqrt(v)]+[np.maximum(v-q,0) for q in (.1,.2,.3,.4)])
def rank(s):
    d=L.D[s]; K=np.zeros((d['n'],)*2); K[d['i'],d['j']]=K[d['j'],d['i']]=d['S']['LEAD']; o=np.argsort(np.argsort(-K,1),1); a,b=d['i'][d['k']],d['j'][d['k']]; r=np.minimum(o[a,b],o[b,a]); q=np.maximum(o[a,b],o[b,a]); top=np.sort(K,1)[:,-1]; return np.column_stack([1/(1+r),1/(1+q),K[a,b]/np.maximum(top[a],1e-9),K[a,b]/np.maximum(top[b],1e-9)])
def show(n,X): e=[L.loss(X,s) for s in Q]; r=L.arm(X); c=sum(L.count(s,np.array(r[s]['groups'])) for s in Q); print('  %-44s error %s sum %.0f | F1 %.3f'%(n,np.round(e,0).astype(int).tolist(),sum(e),L.f1(c)))
T={s:L.table(s) for s in Q}; lad=lambda s:np.column_stack([L.D[s]['C']['ladder'],L.D[s]['C']['ladder']*L.D[s]['t']]); st=np.column_stack
show('SMALL',T); show('SMALL + ladder',{s:st([T[s],lad(s)]) for s in Q}); show('SMALL + bends of the likeness',{s:st([T[s],bend(s)]) for s in Q}); show('SMALL + bends + ladder',{s:st([T[s],bend(s),lad(s)]) for s in Q}); show('SMALL + bends + nearest ranks',{s:st([T[s],bend(s),rank(s)]) for s in Q}); show('SMALL + bends + nearest ranks + ladder',{s:st([T[s],bend(s),rank(s),lad(s)]) for s in Q})
