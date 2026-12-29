"""Review of EX17 (card C36, 6e): does its own check notice data from the wrong seed?   SHAPES_SEED=<seed> review17b.py"""
import ex17 as X, sys
S = X.E.saved('results/ex/kaggle-ex15-table.npz')
for f, i in (('gauss', 3), ('highdim', 3)):
    r = next(r for r in S if r['name'] == f and r['i'] == i); q = r['F'][:, :3] if '3' in sys.argv[1:] else r['F'][:, 0]
    o = X.one((r['part'], f, i, r['names'], q.astype(float).tolist())); print('seed', X.SHAPES, f, 'answers', len(r['names']), 'missing', o.get('missing'), 'moved', o.get('moved'), o.get('error', '')[-200:])
