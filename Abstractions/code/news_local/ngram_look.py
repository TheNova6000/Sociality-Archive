"""Do word n-grams of headline and excerpt carry something single words do not? Reads the used, labelled sets; no method, no setting. Card C62.   ngram_look.py"""
import sys,json,sqlite3,re,collections,glob,numpy as np
sys.path[:0]=['code/news_local']; import news_prepare as N, clean, pairs_prepare as PP
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS as STOP
db=sqlite3.connect(f"file:{(N.MAIN/'data/archive.db').as_posix()}?mode=ro",uri=True); db.row_factory=sqlite3.Row; R={r['url']:r for r in clean.clean([dict(r) for r in db.execute('SELECT * FROM articles')]) if not r['reason'] and r['published']}
def grams(r):
    out={1:set(),2:set(),3:set(),'pair':set()}
    for t in (r['title'],r['excerpt'] or ''):
        w=re.findall(r"[a-z0-9]+",t.lower().replace("’s",'').replace("'s",'')); c=[x for x in w if x not in STOP and len(x)>1]
        out[1]|=set(c)
        for n in (2,3): out[n]|={' '.join(c[a:a+n]) for a in range(len(c)-n+1)}
    return out
D=collections.Counter(); G={u:grams(r) for u,r in R.items()}
for g in G.values():
    for n in (1,2,3): D.update((n,x) for x in g[n])
M=len(R); J=json.load(open(glob.glob('results/look85/kaggle*.json')[0]))['sets']; near=[]; ts=[]; feats=[]
V={}
for f in glob.glob('results/look*/kaggle-*.json'):
    try: S=json.load(open(f)).get('sets',{})
    except Exception: continue
    for a in S.get('old',{}):
        try:
            g=[np.array(S[s][a]['groups']) for s in PP.SETS]
            if [len(x) for x in g]==[555,379,563]: V[f+a]=g
        except Exception: pass
rows=[]
for k,(s,(q,key)) in enumerate(PP.SETS.items()):
    L=sorted((r for r in json.loads(q.read_text('utf-8')) if r['url'] in R),key=lambda r:R[r['url']]['published']); g=[G[r['url']] for r in L]; y=np.array(J[s]['y']); h=np.array([np.datetime64(R[r['url']]['published'][:19]).astype('datetime64[s]').astype(float)/3600 for r in L]); i,j=np.triu_indices(len(y),1); e=y[i]==y[j]; found=np.zeros(len(i),bool)
    for v in V.values(): found|=v[k][i]==v[k][j]
    for a,b,t,fd in zip(i,j,e,found):
        w=g[a][1]&g[b][1]
        if not w and not t: continue
        two=g[a][2]&g[b][2]; rare=lambda n,S:max((np.log(M/D[n,x]) for x in S),default=0); rows.append((t,fd,len(w),sum(np.log(M/D[1,x]) for x in w),len(two),rare(2,two),len(g[a][3]&g[b][3]),abs(h[a]-h[b])))
A=np.array(rows,float); t=A[:,0]==1; print('true pairs',int(t.sum())); print('share of true pairs with a common: word %.0f%%, 2 words in a row %.0f%%, 3 in a row %.0f%%'%tuple(100*(A[t][:,c]>0).mean() for c in (2,4,6)))
u=t&(A[:,1]==0); print('true pairs no method finds:',int(u.sum()),'| common word %.0f%%, 2 in a row %.0f%%, 3 in a row %.0f%%'%tuple(100*(A[u][:,c]>0).mean() for c in (2,4,6)))
print('same amount of shared words (sum of rarity), within 48 hours: how many are one event?')
near=A[:,7]<48
for lo,hi in ((5,10),(10,15),(15,20),(20,30),(30,50)):
    b=near&(A[:,3]>=lo)&(A[:,3]<hi); z=[(m.sum(),100*A[m][:,0].mean() if m.sum() else 0) for m in (b&(A[:,4]==0),b&(A[:,4]>0),b&(A[:,5]>=8),b&(A[:,6]>0))]; print(f'  {lo}-{hi}: no phrase {z[0][1]:.1f}% of {z[0][0]} | a phrase {z[1][1]:.1f}% of {z[1][0]} | a rare phrase {z[2][1]:.1f}% of {z[2][0]} | 3 in a row {z[3][1]:.1f}% of {z[3][0]}')
