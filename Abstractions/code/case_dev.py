import sys; sys.path.insert(0, 'Abstractions/code'); from case_score import *
C = json.load(open('Abstractions/results/look120/cases.json', encoding='utf8')); Rd = json.load(open('Abstractions/results/look120/readers.json')); LOCK = [bool(c['locked']) for c in C]
DEV = [(f'S{i + 1}', c['titles'], np.array(Rd['reader2'][i])) for i, c in enumerate(C) if not c['locked']]
def line(name, P, S): e = sum(pairs(p, c[2])[0] == pairs(p, c[2])[1] == pairs(p, c[2])[2] for p, c in zip(P, S)); return f'{name:34} pairs %.3f (%.2f, %.2f) B3 %.3f (%.2f, %.2f)' % (*f1(P, S), *bcubed(P, S)) + f' exact {e} of {len(S)}'
if __name__ == '__main__':
    for n, S in (('REAL, open', DEV), ('MADE', MADE)):
        T = [tree(X.likeness(rows(H), A)) for _, H, _ in S]; print(n); print(line('always one bundle', [np.zeros(len(c[2]), int) for c in S], S))
        for l in (.30, .20, .16, .14, .12, .10, .08, .06): print(line(f'line {l:.2f}', [fcluster(t, 1 - l + 1e-9, 'distance') for t in T], S))
    for (n, H, y) in DEV:
        t = X.likeness(rows(H), A); p = fcluster(tree(t), 1 - .12 + 1e-9, 'distance'); z = pairs(p, y)
        if not z[0] == z[1] == z[2]: print(f'\n{n} true {len(set(y))} found {len(set(p))}'); [print(f'  true {a} found {b}  {h[:105]}') for h, a, b in zip(H, y, p)]
