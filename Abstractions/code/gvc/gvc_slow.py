"""look88, part 2, described: forgetting by a power law on the Gun Violence Corpus (used in EX28, so development data now). Card C53.   gvc_slow.py <0> <scale> <processors>   (Kaggle, internet)
Same letters, average link; e^(-hours/48) against (1 + days)^(-1/2) against none; all cuts."""
import json, numpy as np, gvc
s, l, h, y = gvc.corpus(); i, j = np.triu_indices(len(y), 1); same = y[i] == y[j]; d = abs(h[i] - h[j]) / 24; out = {}
for name, t in (('title and 32 words', s), ('whole body', l)):
    C = gvc.cosine(t)[1]; D = abs(h[:, None] - h[None]) / 24
    for f, F in (('e48', np.exp(-D / 2)), ('power', (1 + D) ** -.5), ('none', np.ones_like(D))):
        for c in np.round(np.arange(.02, .62, .02), 2): g = gvc.link(C * F, c); p = g[i] == g[j]; out[f'{name}|{f}|{c}'] = [int((p & same).sum()), int(p.sum()), int((p & same & (d >= 2)).sum())]
json.dump(dict(true=int(same.sum()), late=int((same & (d >= 2)).sum()), counts=out), open('gvc_slow.json', 'w')); print('done')
