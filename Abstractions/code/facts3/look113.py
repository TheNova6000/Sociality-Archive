"""look113: known or new with one fixed line, three events. Card C83.   look113.py <seed> <scale> <processors>"""
import base64, json, zlib
import numpy as np
from event_numbers import DATA
LINE = .30
def said(B, article, w):
    """largest share of a sentence's weight found in one earlier sentence of another article, and which one"""
    S = ((B * w) @ B.T.astype(float)) / np.maximum((B * w).sum(1, keepdims=True), 1e-9); a = np.array(article); S[a[None, :] >= a[:, None]] = 0; return S.max(1), S.argmax(1)
def run(d, K=5):
    B = np.zeros((len(d['rows']), len(d['p'])), bool)
    for i, x in enumerate(d['rows']): B[i, x] = True
    p = np.array(d['p']); s, m = said(B, d['article'], -np.log((B.sum(0) + K * p) / (len(B) + K))); plain = said(B, d['article'], np.ones(len(p)))[0]; X = B[:, np.array(d["digit"], bool)]
    return dict(said=s.tolist(), match=m.tolist(), plain=plain.tolist(), answer=['n' if s[i] < LINE else 'c' if (X[i] & ~X[j]).any() and (X[j] & ~X[i]).any() else 'k' for i, j in enumerate(m)])
if __name__ == '__main__':
    t = run(dict(p=[.01] * 6, digit=[False] * 4 + [True] * 2, rows=[[0, 1, 2, 4], [0, 1, 2, 5], [0, 1, 2], [3]], article=[0, 1, 2, 3])); assert t['answer'] == ['n', 'c', 'k', 'n'], t['answer']
    json.dump([run(d) for d in json.loads(zlib.decompress(base64.b85decode(DATA)))], open('look113.json', 'w')); print('done')
