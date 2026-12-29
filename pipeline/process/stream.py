"""Group a stream of articles into events, after Miranda et al. (2018). See deep-dive-miranda.md.

Comparing an article with an event gives a short list of numbers (clues): cosines, and closeness in time.
A weight for each clue turns the list into one score. The best event above the cut-off gets the article.
"""
import numpy as np

OPEN_FOR = 72  # hours after its last article


class Events:
    """The events so far. `tables` holds one article-by-article table of cosines per clue, NaN where unknown."""

    def __init__(self, tables, hours, flags=(), shape="gauss", width=24, link="average"):
        self.known = [~np.isnan(t) for t in tables]
        self.tables = [np.nan_to_num(t) for t in tables]
        self.flags, self.hours = flags, hours
        self.shape, self.width, self.link = shape, width, link
        self.label = np.full(len(hours), -1)
        self.count = 0
        n = len(hours)
        self.size, self.hour_sum = np.zeros(n), np.zeros(n)
        self.oldest, self.newest = np.zeros(n), np.zeros(n)
        self.last = np.zeros(n, dtype=int)
        self.length2 = [np.zeros(n) for _ in tables]  # squared length of each event's summed vector

    def _sum(self, values, i):
        return np.bincount(self.label[:i], weights=values[:i], minlength=self.count)[:self.count]

    def _near(self, gap):
        gap = np.abs(gap)
        return np.exp(-gap / self.width) if self.shape == "exp" else np.exp(-gap ** 2 / (2 * self.width ** 2))

    def clues(self, i):
        """One row per event: cosines, whether each cosine is known, closeness to newest, middle and oldest, flags."""
        m, columns, known = self.count, [], []
        for table, has, length2 in zip(self.tables, self.known, self.length2):
            if self.link == "average":
                # Cosine with the average, without building it: sum of cosines / length of the summed vector.
                value = self._sum(table[i], i) / np.sqrt(np.maximum(length2[:m], 1e-12))
            elif self.link == "closest":
                value = np.zeros(m)
                np.maximum.at(value, self.label[:i], table[i, :i])
            else:
                value = table[i, self.last[:m]]
            columns.append(value)
            known.append(self._sum(has[i].astype(float), i) > 0)
        h = self.hours[i]
        times = [self._near(h - self.newest[:m]), self._near(h - self.hour_sum[:m] / self.size[:m]), self._near(h - self.oldest[:m])]
        flags = [self._sum(f[i], i) / self.size[:m] for f in self.flags]  # share of the event's articles
        return np.column_stack([*columns, *known, *times, *flags]).astype(float)

    def open(self, i):
        return self.hours[i] - self.newest[:self.count] <= OPEN_FOR

    def add(self, i, event=None):
        """Put article i in an event, or in a new one. A decision is never changed later."""
        if event is None:
            event = self.count
            self.count += 1
            self.oldest[event] = self.hours[i]
        for table, length2 in zip(self.tables, self.length2):
            members = self.label[:i] == event
            length2[event] += 2 * table[i, :i][members].sum() + table[i, i]
        self.label[i] = event
        self.size[event] += 1
        self.hour_sum[event] += self.hours[i]
        self.newest[event], self.last[event] = self.hours[i], i


def group(events, score, cut):
    """score(i, clues) -> one number per event. Articles must be in time order."""
    for i in range(len(events.hours)):
        best = None
        if events.count:
            values = np.where(events.open(i), score(i, events.clues(i)), -np.inf)
            top = int(np.argmax(values))
            if values[top] >= cut:
                best = top
        events.add(i, best)
    return events.label.tolist()


def equal_weights(cosines, use_time):
    """The hand-made score: the average of the known cosines, times closeness to the newest article."""
    def score(i, clues):
        known = clues[:, cosines:2 * cosines]
        mean = (clues[:, :cosines] * known).sum(1) / np.maximum(known.sum(1), 1)
        return mean * clues[:, 2 * cosines] if use_time else mean
    return score


def lessons(events, truth, most=20):
    """Walk through the stream with every earlier article correctly placed. Returns what a model can learn from:
    pairs (article, clues, right event?) and, for each article, (clues' highest values, does its event exist yet?)."""
    place, pairs, starts = {}, [], []
    for i in range(len(truth)):
        if events.count:
            clues, is_open = events.clues(i), events.open(i)
            own = place.get(truth[i])
            exists = own is not None and bool(is_open[own])
            order = [e for e in np.argsort(-clues[:, 0]) if is_open[e] and e != own][:most]
            pairs += [(i, clues[e], 0) for e in order]
            if exists:
                pairs.append((i, clues[own], 1))
            if is_open.any():
                starts.append((i, clues[is_open].max(0), int(exists)))
        events.add(i, place.get(truth[i]))
        place.setdefault(truth[i], events.label[i])
    return pairs, starts
