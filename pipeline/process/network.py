"""Group articles by looking at a whole window at once, after Staykovski et al. (2019) and Linger & Hajaiej (2020).

Every article is a point. Similar articles are linked. Events are the tight groups in this network.
Unlike reading one by one, two halves of an event can still find each other.
"""
import numpy as np
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform


def pair_scores(tables, hours, shape="gauss", width=36):
    """Average of the known cosines for each pair, faded by the time between the two articles."""
    total, known = np.zeros_like(tables[0]), np.zeros_like(tables[0])
    for table in tables:
        has = ~np.isnan(table)
        total[has] += table[has]
        known += has
    score = total / np.maximum(known, 1)
    if width:
        gap = np.abs(hours[:, None] - hours[None, :])
        score = score * (np.exp(-gap / width) if shape == "exp" else np.exp(-gap ** 2 / (2 * width ** 2)))
    np.fill_diagonal(score, 1)
    return score


def linked(score, cut, how="average"):
    """Join the two closest groups again and again, until the closest pair scores below the cut-off.

    average: groups are as close as their average pair. single: as their best pair. complete: as their worst pair."""
    if len(score) < 2:
        return [0] * len(score)
    tree = linkage(squareform(np.clip(1 - score, 0, 1), checks=False), how)
    return fcluster(tree, 1 - cut + 1e-9, "distance").tolist()


def rejoin(label, score, cut):
    """Second look: after reading one by one, join whole groups whose average pair scores above the cut-off."""
    groups, label = np.unique(label, return_inverse=True)
    member = np.eye(len(groups))[label]               # member[i, g] = 1 if article i is in group g
    sums, size = member.T @ score @ member, member.sum(0)
    while True:
        average = sums / np.outer(size, size)
        np.fill_diagonal(average, -1)
        a, b = np.unravel_index(int(average.argmax()), average.shape)
        if average[a, b] < cut:
            return label.tolist()
        sums[a] += sums[b]                            # the joined group's totals are just added up
        sums[:, a] += sums[:, b]
        size[a] += size[b]
        sums[b], sums[:, b] = -np.inf, -np.inf        # group b is gone
        label[label == b] = a
