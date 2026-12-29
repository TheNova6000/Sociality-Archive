# C11. kNN-graph (spectral) clustering as the missing baseline (research card, 2026-12-22 11:33)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

The owner asked (11:30) how our system differs from kNN and kNN-based clustering. X19 compared us with Ward+CH, k-means+silhouette, GMM+BIC and HDBSCAN; dev-instruments B3 added Louvain on a kNN graph (it split one Gaussian into 6 to 7 groups). **Spectral clustering on a kNN graph, the strongest graph method available in scikit-learn, was never run.** This card sets it up fairly.

## Sources and how each was read
| Source | How read |
|---|---|
| von Luxburg, "A tutorial on spectral clustering", *Statistics and Computing* 17, 2007, doi 10.1007/s11222-007-9033-z (arXiv 0711.0189) | **Passages read in full:** §8.1 (choosing the graph and its k), §8.3 (number of clusters, eigengap heuristic), §8.4 (the k-means step) |
| scikit-learn 1.10 `SpectralClustering` documentation | **Read in full** |

## The method, as recommended
1. **Graph:** a k-nearest-neighbour graph, connected; for k, "on the order of log(n)" or tried by hand. Their worked example uses k = 10. *No well-founded rule exists* (§8.1, the author's words).
2. **Number of groups:** the **eigengap heuristic**. Take the eigenvalues of the normalised Laplacian and choose k where λ1..λk are small and λk+1 is much larger. It "works well if the data contains very well pronounced clusters, but in ambiguous cases it also returns ambiguous results" (§8.3).
3. **Labels:** k-means on the first k eigenvectors (§8.4).

## Against ours
- It can, in principle, say "one group": the eigengap is largest after λ1. But there is no luck model, so there is no calibrated "no".
- It follows connected shapes (rings), which Ward cannot.
- Its output is flat, while ours is a tree. That favours ours under union scoring, because we offer more groups. To be fair, it is also run with the true k (an upper bound that no real use has).

## Plan: experiment X90 (a baseline, not a change to our system)
- **Spectral:** 10-NN graph (and k = round(log n) + 1 as a check), eigengap k in 1..12, normalised Laplacian, scikit-learn `SpectralClustering(affinity='nearest_neighbors')`.
- **Data:** the 9-set real panel at seed 8101, and made-up data: one Gaussian, ring, two Gaussians.
- **Scoring:** `union_score`, as X19.

## What the experiments showed (written back 2026-12-22 12:58; figures from the [ledger](../Results-Ledger.md#loop-5-one-row-per-experiment-written-2026-12-22-from-1237-one-by-one-from-the-log), all development)

| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| X90 | Spectral (10-NN, eigengap k) against ours, panel seed 8101; S1 to S4 written before | Spectral 12 classes, 35 false; true-k spectral 17, 26; ours 11, 8. One Gaussian in 2-D: eigengap picks 8 to 11 groups | Same class count, four times the false groups: the luck test is our difference. The graph's grouping is better when k is known |
| X92, X92b | Our leaf count as k, spectral draws the groups | 3 seeds: 37/129, 14 false, against the tree's 34/129, 23 | Small gain on both counts; loses the nesting |
