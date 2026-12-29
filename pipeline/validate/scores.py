"""How close is our grouping to the answer key?"""
from itertools import combinations


def f1(precision, recall):
    return 2 * precision * recall / (precision + recall) if precision + recall else 0.0


def pairwise(truth, found):
    """Count pairs of articles: joined correctly, joined wrongly, missed."""
    right = wrong = missed = 0
    for i, j in combinations(range(len(truth)), 2):
        same, joined = truth[i] == truth[j], found[i] == found[j]
        right += same and joined
        wrong += joined and not same
        missed += same and not joined
    precision = right / (right + wrong) if right + wrong else 1.0
    recall = right / (right + missed) if right + missed else 1.0
    return precision, recall, f1(precision, recall)


def bcubed(truth, found):
    """Score each article's group, then average over articles."""
    n = len(truth)
    precision = recall = 0
    for i in range(n):
        real = {j for j in range(n) if truth[j] == truth[i]}
        ours = {j for j in range(n) if found[j] == found[i]}
        precision += len(real & ours) / len(ours) / n
        recall += len(real & ours) / len(real) / n
    return precision, recall, f1(precision, recall)
