"""HBCL's suggestion step for a judge that picks one of many answers. Card C43, sections 7 and 9.   Self-check: suggest.py
    score(answer) = judge(answer) + min( strength x log lift(answer), share x unsure(answer) )
lift = how much better than usual an answer with this value of the signal is, learned on practice kinds (HBCL: how many times more often than chance). Never below 1: a weak signal says nothing.
unsure = how much the judge's trees disagree about this answer against the judge's first choice. Where they agree, no hint can turn the choice.
"One group" has its own lift, from one value of the signal for the whole set (a curve with two numbers, since there is one case per set only)."""
import numpy as np
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
STEP = (.01, .02, .04, .08, .16); SHARE = (.25, .5, 1.)
class Lift:
    """Learned from practice sets: dict(ar, one = mask of the answer "one group", k). s(r) = a value per answer, u(r) = one value per set, rising = does a larger u speak for one group?"""
    def __init__(self, L, s, u, rising):
        self.s, self.u = s, u; J = [~r['one'] for r in L]; x = np.concatenate([s(r)[j] for r, j in zip(L, J)]); y = np.concatenate([r['ar'][j] for r, j in zip(L, J)]); w = np.concatenate([np.full(j.sum(), 1 / max(j.sum(), 1)) for j in J]); self.mean = max(np.average(y, weights=w), 1e-3); self.up = IsotonicRegression(out_of_bounds='clip').fit(x, y, sample_weight=w)
        o = np.array([r['k'][0] == 1 for r in L]); v = np.array([u(r) for r in L], float)[:, None]; self.base = max(o.mean(), 1e-3); self.alone = LogisticRegression(C=10.).fit(v, o) if 0 < o.sum() < len(o) else None
        if self.alone is not None and (self.alone.coef_[0, 0] > 0) != rising: self.alone = None      # the signal speaks the wrong way: it says nothing about "one group"
    def __call__(self, r, s=None, u=None):
        s = self.s(r) if s is None else s; u = self.u(r) if u is None else u; v = np.log(np.maximum(self.up.predict(np.asarray(s, float)), 1e-3) / self.mean); a = 0. if self.alone is None else np.log(max(self.alone.predict_proba([[float(u)]])[0, 1], 1e-3) / self.base); return np.maximum(np.where(r['one'], a, v), 0.)
def unsure(T):
    """T: one row of scores per tree. -> spread of (answer minus first choice) over the trees; for the first choice itself the middle one of the others."""
    top = int(T.mean(0).argmax()); d = (T - T[:, [top]]).std(0); d[top] = np.median(np.delete(d, top)) if len(d) > 1 else 0.; return d
def pick(s, d, L, c, b): return int((s + np.minimum(c * L, b * d)).argmax())
def choose(Q, names):
    """Q: practice sets with s (judge), d (unsure) and L[name] (lifts), all made without the set's kind. -> (name or None, strength, share, report). A gain must be above its own standard error; neither one-group nor several-group sets may lose more than .005."""
    base = np.array([r['ar'][r['s'].argmax()] for r in Q]); lone = np.array([r['k'][0] == 1 for r in Q]); best = (0., None, 0., 0.); seen = {}
    for h in names:
        for b in SHARE:
            for c in STEP:
                d = np.array([r['ar'][pick(r['s'], r['d'], r['L'][h], c, b)] for r in Q]) - base; g = d.mean(); seen[f'{h} {c} {b}'] = round(float(g), 4)
                if g > max(d.std() / np.sqrt(len(d)), best[0]) and all(d[m].mean() >= -.005 for m in (lone, ~lone) if m.any()): best = g, h, c, b
    return best[1], best[2], best[3], seen
if __name__ == '__main__':
    g = np.random.default_rng(0); L = []
    for i in range(200):      # half the sets have one group: there every split is bad and the signal weak
        k = 1 + i % 2; n = 60; one = np.arange(n) == 0; q = g.random(n); L.append(dict(k=[k], one=one, ar=np.where(one, float(k == 1), q * (k == 2)), v=np.where(one, 0, (.8 * q if k == 2 else .15 * q) + .02 * g.random(n))))
    f = Lift(L, lambda r: r['v'], lambda r: r['v'].max(), False); a = np.array([f(r)[~r['one']].max() for r in L]); b = np.array([f(r)[0] for r in L]); t = np.array([r['k'][0] == 1 for r in L]); print('largest push for a split: truth one %.2f, truth two %.2f | push for "one": %.2f, %.2f' % (a[t].mean(), a[~t].mean(), b[t].mean(), b[~t].mean())); assert a[t].max() == 0 < a[~t].min() and b[t].min() > b[~t].max()
    s = np.array([.60, .55, .2]); l = np.array([0, 2., 0]); sure = unsure(s + g.normal(0, .01, (300, 3))); torn = unsure(s + g.normal(0, .15, (300, 3))); print('unsure about the second: agreeing trees %.3f, disagreeing %.3f' % (sure[1], torn[1])); assert pick(s, sure, l, .16, .5) == 0 and pick(s, torn, l, .16, .5) == 1 and pick(np.array([.9, .4, .2]), torn, l * 9, .16, .5) == 0; print('turns a choice only where the trees disagree: ok')
