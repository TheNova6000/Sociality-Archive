"""Card C84, step 2: THE TEST, once. Seven events never used for this question. Everything frozen.   step2.py <seed> <scale> <processors>"""
import json
import numpy as np
import engine as E, step1b as B
from numbers_test import load
LINE = {'ONE': 0.25999999999999995, 'ALL': 0.41, 'NEAR': 0.44999999999999996, 'ATT': 0.44999999999999996, 'MEANING': 0.36999999999999994}
LEVEL = 0.7067237511984118
def run(d, V, soft, c):
    rows = [np.array(r) for r in d['rows']]; W = E.weights(rows, d['article'], np.array(d['p'])); ids = np.array(d['vector']); X = V[ids]; s = soft[ids]; own = [E.T.attend(X[r], r, np.array(o), np.zeros(len(r), int), .7, 2., 3., centre=c) for r, o in zip(rows, d['order'])]
    S = dict(ONE=E.one(rows, W), ALL=E.said(rows, W), NEAR=E.said(rows, W, X, s), ATT=E.said(rows, W, None, s, own), MEANING=B.meaning(rows, W, None, own, s, LEVEL)); r = E.bundles(rows, W, S['ATT'], LINE['ATT'], d['title'], d['article'], d['number'])
    return dict(said={k: v.tolist() for k, v in S.items()}, answer=r[0], bundle=r[1], opener=r[2], names=r[3], article=d['article'])
if __name__ == '__main__': M = load(); json.dump(dict(line=LINE, events=[run(d, M['V'], M['soft'], M['centre']) for d in M['events']]), open('step2.json', 'w'), default=float); print('done')
