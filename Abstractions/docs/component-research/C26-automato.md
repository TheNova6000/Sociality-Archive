# C26. AuToMATo: which hills of the density are real? (research card, 2026-12-23, for EX10)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

**Component:** a proposer that also decides how many groups there are, "one" included (branches B, C and F). **Error it answers:** HDBSCAN finds groups in empty data (30 of 35, EX1; 120 of 120, EX9); our splits cut single spirals (EX9).

## Sources and how each was read
- Huber, Kališnik & Schnider, *AuToMATo: An Out-Of-The-Box Persistence-Based Clustering Algorithm*, arXiv 2408.06958v3 (2025). [passages: algorithm, defaults, experiments, limits, through a page reader]
- The authors' public code and GUDHI's ToMATo code. [read in part, for details the paper leaves open]. The authors' code is under the AGPL; **nothing is copied**, `code/ex/peaks.py` is our own text.
- Chazal, Guibas, Oudot & Skraba, ToMATo. [search summary]

## 1. Who has built this, and did it work?
The authors, on chosen sets of the benchmark collection we use (v1.1.0; sets with outlier labels left out): mean Fowlkes-Mallows .855 against .846 for DBSCAN with its best setting and .821 for HDBSCAN. It uses a mean of scores; we count solved sets (AR at least .95), so the figures cannot be compared with ours. I found no test on data without groups in what I read.

## 2. How it works
1. Density at each point from its 10 nearest neighbours, as a logarithm.
2. Walk from dense to thin. Each point joins the hill of its densest neighbour. Where two hills meet, the lower one has a prominence: its peak minus the meeting height.
3. Draw the data again 1,000 times with replacement, and measure how far the diagram of (peak, meeting height) moves.
4. Keep the hills with a prominence of at least twice the 65% point of that movement. Hills that never meet stay apart.

**Same job elsewhere:** HDBSCAN (no luck test), our own-strict (luck from flat data, C21), DPA (errors of the density, C25).

## 3. What we expect to go wrong
- Copies of points in a new draw make the density look higher than it is, so the band may be wide: weak but true hills are lost (touching groups).
- Neighbour graph with k = 10: small loose pieces count as groups, whatever their size.
- Scaling every feature to 0..1 changes the shape of the data; the authors do it, so we do.

## 4. The check question
*Is it right for our problem?* It answers "how many" and "any at all" from the data themselves, without a flat luck model. That is the part ours does worst.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX10 | Our version, authors' defaults, on the 32 sets, empty data and thick shapes | 11 of 32 (HDBSCAN 14), nothing new for the pool; false groups 1 of 35 and 8 of 72; thick shapes with groups 48 of 60 | Drawing the data again judges "any groups at all?" better than our luck from flat data. As a proposer it is too careful on touching groups. Next: as a gate, on the real sets |
