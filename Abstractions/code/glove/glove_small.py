"""Make a small file of public word vectors. Card C47.   glove_small.py <0> <words / 60000> <processors>   (Kaggle, internet)
GloVe 6B, 100 numbers a word, Pennington, Socher and Manning 2014 (Stanford; Public Domain Dedication and License). Built from counts of words that occur together, a weighted matrix factorisation, not a neural network. Keeps the most frequent words. No data of ours is used. Writes glove-small.npz."""
import gzip, sys, urllib.request, numpy as np
URL = 'https://github.com/RaRe-Technologies/gensim-data/releases/download/glove-wiki-gigaword-100/glove-wiki-gigaword-100.gz'      # the same vectors, copy of the gensim-data project (128 MB; Stanford's own file, 822 MB, did not arrive in 35 minutes)
if __name__ == '__main__':
    n = int(60000 * float(sys.argv[2])); W, V = [], []; urllib.request.urlretrieve(URL, '/tmp/g.gz')
    with gzip.open('/tmp/g.gz', 'rt', encoding='utf-8') as f:
        first = f.readline().split(); assert first[1] == '100', first      # this copy starts with a line: words, numbers a word
        for line in f:
            a = line.rstrip().split(' '); W.append(a[0]); V.append(np.array(a[1:], np.float32))
            if len(W) == n: break
    V = np.array(V); assert V.shape == (n, 100); u = V / np.linalg.norm(V, axis=1, keepdims=True); at = {w: i for i, w in enumerate(W)}; print('nearest to', {w: [W[i] for i in np.argsort(-u @ u[at[w]])[1:6]] for w in ('shrink', 'arrested', 'crore') if w in at})
    np.savez_compressed('glove-small.npz', words=np.array(W), vectors=V.astype(np.float16)); print('done', n)
