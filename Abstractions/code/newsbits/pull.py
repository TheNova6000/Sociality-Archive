"""Pull stray articles back to their story. Card C107.   pull.py = self-check on made-up titles
Every article asks: which story describes my headline in the fewest bits?
    a story's word book     share of a word = (1 - L) * its share among the words of the story + L * its share in the whole archive
    gain                    bits saved by using the story's book instead of the archive's. A shared rare word saves many, a common one few; a word the story has never used costs log2(1/L)
                            words that stand side by side in at least 60% of the titles with the rarer one are one phrase: only the strongest counts
    time                    the app's own fading e^(-hours/48), in bits, to the nearest article of the story
    price of moving         log2(number of stories within reach): who may choose among many finds something alike by luck
    who comes to whom       before a lone article joins a story, its best partner there is asked whether it would rather come out
My own story counts with its gain, another with gain - price, being alone with 0. The largest wins.
L is the value that describes the articles best by the other articles of their story: no labels, no threshold."""
import re
from bisect import bisect_left
from collections import Counter, defaultdict
import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from events_live import FADE, TOGETHER, one

NEWS = {'fire', 'bill', 'mine', 'cry', 'interest', 'system', 'serious'}                # the usual list drops them; in news they carry the matter (as in why.py)
SMALL = (ENGLISH_STOP_WORDS - NEWS) | {'say', 'said', 'news', 'read', 'new', 'video', 'watch', 'live', 'update', 'nbsp', 'amp'}
REACH, GRID, SIDE = FADE * np.log(1 / TOGETHER), (.2, .3, .4, .5, .6, .7, .8, .9), .6


def bag(title): return list(dict.fromkeys(w for w in (one(x) for x in re.findall(r'[a-z0-9]+', title.lower())) if len(w) > 1 and w not in SMALL))


class Pull:
    def __init__(self, titles, hours, groups):
        self.bags = [bag(t) for t in titles]; self.h = np.asarray(hours, float); self.v = np.unique(groups, return_inverse=True)[1].tolist(); self.start = list(self.v); n = len(titles); df = Counter(w for b in self.bags for w in b); total = sum(df.values()); self.share = {w: c / total for w, c in df.items()}
        side = Counter(p for b in self.bags for p in {(a, c) for a, c in zip(b, b[1:])}); self.phrase = {p for p, c in side.items() if c >= SIDE * min(df[p[0]], df[p[1]])}
        self.book, self.size, self.times, self.where = defaultdict(Counter), Counter(), defaultdict(list), defaultdict(set)
        for i in range(n): self.put(i, self.v[i])
        self.order = np.argsort(self.h, kind='stable'); self.sorted = self.h[self.order]; self.fresh = max(self.v) + 1; self.L = max(GRID, key=self.fits)

    def put(self, i, s):
        self.v[i] = s; self.book[s].update(self.bags[i]); self.size[s] += len(self.bags[i]); t = self.times[s]; t.insert(bisect_left(t, self.h[i]), self.h[i]); [self.where[w].add(s) for w in self.bags[i]]

    def take(self, i):
        s = self.v[i]; b = self.book[s]; self.size[s] -= len(self.bags[i]); self.times[s].remove(self.h[i])
        for w in self.bags[i]:
            b[w] -= 1
            if not b[w]: del b[w]; self.where[w].discard(s)
        if not self.times[s]: del self.times[s], self.book[s], self.size[s]
        return s

    def fits(self, L):
        """how well the others of a story describe each of its articles, without phrases and time"""
        out = 0.
        for i, s in enumerate(self.v):
            m = self.size[s] - len(self.bags[i])
            if len(self.times[s]) > 1 and m: out += sum(np.log2((1 - L) * (self.book[s][w] - 1) / m / self.share[w] + L) for w in self.bags[i])
        return out

    def gap(self, i, s):
        t = self.times[s]; k = bisect_left(t, self.h[i]); return min(abs(self.h[i] - t[j]) for j in (k - 1, k) if 0 <= j < len(t))

    def gain(self, i, s):
        """article i must not be in story s at this moment"""
        book, m, best, last, total = self.book[s], max(self.size[s], 1), 0., None, 0.
        for w in self.bags[i]:
            c = book.get(w, 0); g = float(np.log2((1 - self.L) * c / m / self.share[w] + self.L))
            if c and last is not None and (last, w) in self.phrase: best = max(best, g)
            else: total += best; best = g
            last = w if c else None
        return total + best - self.gap(i, s) / FADE / np.log(2)

    def reach(self, i, spans):
        lo, hi = spans; return int(((lo <= self.h[i] + REACH) & (hi >= self.h[i] - REACH)).sum())

    def offer(self, i, spans):
        """the best place for article i now -> what the move saves in bits, where to (its own story: 0)"""
        old = self.take(i); lonely = old not in self.times; stay = 0. if lonely else self.gain(i, old); price = np.log2(max(self.reach(i, spans), 1)); best, to = (stay, old) if stay >= 0 else (0., self.fresh)
        for s in {s for w in self.bags[i] for s in self.where[w]} - {old}:
            if self.gap(i, s) <= REACH and (g := self.gain(i, s) - price) > best: best, to = g, s
        self.put(i, old); return best - stay, to, 'left' if best <= 0 else 'joined' if lonely else 'changed'

    def rather(self, i, s, spans):
        """i wants to go to story s. Its best partner there may rather come out to i -> that partner, or None"""
        mine = set(self.bags[i]); rare = lambda j: sum(-np.log2(self.share[w]) for w in mine & set(self.bags[j])); j = max((k for k in self.near(i) if self.v[k] == s), key=rare, default=None)
        if j is None or self.v[i] == s: return None
        home = self.v[i]; price = np.log2(max(self.reach(j, spans), 1)); self.take(j); stay = max(self.gain(j, s), 0.) if s in self.times else 0.; come = self.gain(j, home) - price - stay; self.put(j, s); return j if come > 0 else None

    def near(self, i): a, b = np.searchsorted(self.sorted, [self.h[i] - 2 * REACH, self.h[i] + 2 * REACH]); return self.order[a:b].tolist()

    def run(self, rounds=2, only_alone=False):
        """All are asked, the clearest move is made first, and everyone is asked again when their turn comes: else the partners follow a misplaced article into the wrong story.   -> groups, counts of what moved"""
        rows = [i for i, s in enumerate(self.v) if not only_alone or len(self.times[s]) == 1]; moved = dict(joined=0, changed=0, left=0)
        for _ in range(rounds):
            spans = np.array([t[0] for t in self.times.values()]), np.array([t[-1] for t in self.times.values()]); asked = [(self.offer(i, spans)[0], i) for i in rows]; now = 0
            for _, i in sorted((-b, i) for b, i in asked if b > 0):
                saves, to, kind = self.offer(i, spans)
                if saves > 0 and to != self.v[i] and kind == 'joined' and not only_alone and (j := self.rather(i, to, spans)) is not None: i, to, kind = j, self.v[i], 'changed'
                if saves > 0 and to != self.v[i]: self.take(i); self.put(i, to); self.fresh += to == self.fresh; moved[kind] += 1; now += 1
            if not now: break
        first = {}; return np.array([first.setdefault(x, len(first)) for x in self.v]), moved


if __name__ == '__main__':
    import newsbits as B
    f1 = lambda v, y: B.pairs(np.unique(v, return_inverse=True)[1], y)[2]
    def damaged(seed, twice):
        """80 of 450 articles put wrong: 40 alone, 40 in another event. twice: an event may lose more than one of its three"""
        g = np.random.default_rng(seed); titles, hours, y = B.made(g); order = np.argsort(hours, kind='stable'); titles, hours, y = [titles[i] for i in order], hours[order], y[order]; bad = y.copy()
        stray = g.choice(len(y), 80, replace=False) if twice else np.array([g.choice(np.flatnonzero(y == e)) for e in g.choice(150, 80, replace=False)]); bad[stray[:40]] = 1000 + np.arange(40)
        for i in stray[40:]: bad[i] = y[g.choice(np.flatnonzero((np.abs(hours - hours[i]) < 40) & (y != y[i])))]
        return titles, hours, y, bad
    for twice, least in ((False, .97), (True, .93)):                                       # events without a home left cannot be repaired by moving
        r = []
        for seed in range(3): titles, hours, y, bad = damaged(seed, twice); p = Pull(titles, hours, bad); v, moved = p.run(); r.append((f1(bad, y), f1(v, y)))
        print('several strays an event' if twice else 'one stray an event    ', 'F1 before and after:', ' '.join('%.3f>%.3f' % x for x in r), moved, 'L', p.L); assert min(x[1] for x in r) > least
    v, moved = Pull(titles, hours, y).run(); print('nothing wrong: moves', moved); assert sum(moved.values()) <= 5
    g = np.random.default_rng(1); d = B.deal(titles, g); v, moved = Pull(d, hours, np.arange(len(d))).run(); print('words dealt out, all alone at first: moves', moved); assert moved['joined'] <= .05 * len(d)
    q = Pull(['carbon monoxide kills', 'carbon monoxide kills', 'durgapur plant shut', *['city council vote %d' % k for k in range(100, 160)]], np.zeros(63), np.arange(63)); q.take(0); a = q.gain(0, 1); q.phrase = set(); assert q.gain(0, 1) > a + 5; print('a phrase counts once: %.1f bits, else %.1f' % (a, q.gain(0, 1)))
    t = ['zorba fire kills qix'] + ['trump tariff canada vote', 'trump tariff canada senate', 'trump tariff canada market', 'zorba fire toll qix'] + ['filler%s other%s' % (chr(97 + k // 26) + chr(97 + k % 26), chr(97 + k // 26) + chr(97 + k % 26)) for k in range(676)]; v, _ = Pull(t, np.zeros(len(t)), [0, 1, 1, 1, 1, *range(2, 678)]).run(); assert v[0] == v[4] and v[1] == v[2] == v[3] != v[0], v[:5]; print('a partner in a wrong story comes out to the lone article')
