"""The small sentence model all-MiniLM-L6-v2, computed with NumPy only, from the files in the laptop's cache. For the comparison of card C67, not for version 1.   Self-check: minilm.py
Steps: pieces of words (WordPiece) -> 6 layers of attention (12 heads, 384 numbers) -> mean over the pieces -> length 1."""
import glob, json, os, struct, unicodedata, numpy as np
HOME = sorted(glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots/*/')))[-1]
def tensors():
    b = open(HOME + 'model.safetensors', 'rb').read(); n = struct.unpack('<Q', b[:8])[0]; H = json.loads(b[8:8 + n]); return {k: np.frombuffer(b, {'F32': np.float32, 'I64': np.int64}[v['dtype']], offset=8 + n + v['data_offsets'][0], count=int(np.prod(v['shape'], dtype=int))).reshape(v['shape']) for k, v in H.items() if k != '__metadata__'}
VOC = {w.rstrip('\n'): i for i, w in enumerate(open(HOME + 'vocab.txt', encoding='utf-8'))}; W = tensors()
def words(t):
    t = ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if unicodedata.category(c) != 'Mn'); out = ['']
    for c in t:
        o = ord(c)
        if c.isspace() or unicodedata.category(c)[0] == 'C': out.append('')
        elif unicodedata.category(c)[0] == 'P' or 33 <= o <= 47 or 58 <= o <= 64 or 91 <= o <= 96 or 123 <= o <= 126 or 0x4E00 <= o <= 0x9FFF: out += [c, '']
        else: out[-1] += c
    return [w for w in out if w]
def pieces(t, most=128):
    ids = []
    for w in words(t):
        a, got = 0, []
        while a < len(w):
            b = len(w)
            while b > a and (('##' if a else '') + w[a:b]) not in VOC: b -= 1
            if b == a: got = [VOC['[UNK]']]; break
            got.append(VOC[('##' if a else '') + w[a:b]]); a = b
        ids += got
    return [VOC['[CLS]']] + ids[:most - 2] + [VOC['[SEP]']]
norm = lambda x, k: (lambda m: (x - m) / np.sqrt(((x - m) ** 2).mean(-1, keepdims=True) + 1e-12) * W[k + '.weight'] + W[k + '.bias'])(x.mean(-1, keepdims=True)); lin = lambda x, k: x @ W[k + '.weight'].T + W[k + '.bias']
from scipy.special import erf
def forward(I, M):
    x = norm(W['embeddings.word_embeddings.weight'][I] + W['embeddings.position_embeddings.weight'][:I.shape[1]][None] + W['embeddings.token_type_embeddings.weight'][0], 'embeddings.LayerNorm'); B, T, D = x.shape; split = lambda y: y.reshape(B, T, 12, D // 12).transpose(0, 2, 1, 3)
    for l in range(6):
        p = f'encoder.layer.{l}.'; q, k, v = (split(lin(x, p + 'attention.self.' + n)) for n in ('query', 'key', 'value')); a = q @ k.transpose(0, 1, 3, 2) / np.sqrt(D // 12) + (1 - M[:, None, None]) * -1e9; a = np.exp(a - a.max(-1, keepdims=True)); a /= a.sum(-1, keepdims=True); x = norm(x + lin((a @ v).transpose(0, 2, 1, 3).reshape(B, T, D), p + 'attention.output.dense'), p + 'attention.output.LayerNorm'); h = lin(x, p + 'intermediate.dense'); h = h * .5 * (1 + erf(h / np.sqrt(2).astype(np.float32))); x = norm(x + lin(h, p + 'output.dense'), p + 'output.LayerNorm')
    v = (x * M[..., None]).sum(1) / M.sum(1, keepdims=True); return v / np.linalg.norm(v, axis=1, keepdims=True)
def encode(texts, batch=64):
    P = [pieces(t) for t in texts]; o = np.argsort([len(p) for p in P]); out = np.zeros((len(P), 384), np.float32)
    for a in range(0, len(o), batch):
        k = o[a:a + batch]; T = max(len(P[i]) for i in k); I = np.zeros((len(k), T), int); M = np.zeros((len(k), T), np.float32)
        for r, i in enumerate(k): I[r, :len(P[i])] = P[i]; M[r, :len(P[i])] = 1
        out[k] = forward(I, M)
    return out
if __name__ == '__main__':
    v = encode(['The weather is lovely today.', "It's so sunny outside!", 'He drove to the stadium.']); s = v @ v.T; print('likeness: %.4f %.4f %.4f; reference .6660 .1046 .1411 (older version of the sbert.net quickstart, from memory; the page of 2026-12-25 shows another model)' % (s[0, 1], s[0, 2], s[1, 2])); assert np.allclose([s[0, 1], s[0, 2], s[1, 2]], [.6660, .1046, .1411], atol=2e-3); u = encode(['High Court halts demolition', 'HC stops razing of buildings', 'High Court grants bail to actor']) ; u = u @ u.T; print('made-up headlines: same fact in other words %.2f, same words but another event %.2f' % (u[0, 1], u[0, 2]))
