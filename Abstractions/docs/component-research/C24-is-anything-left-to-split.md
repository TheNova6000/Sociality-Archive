# C24. Is anything left to split in this answer? (research card, 2026-12-23, for EX8)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

**Component:** the judge (branch A, idea I30). **Error it answers:** dunn rewards coarse answers with one clean gap (EX6: s1, mk4); EX7: Ward's levels were real but not all of them.

## Sources and how each was read
- Vardakas, Kalogeratos & Likas 2023, *UniForCE*, arXiv 2312.11323. [passages: method, settings, results and limits, read through a page reader]
- Kalogeratos & Likas 2012, *Dip-means*, NeurIPS. [passages: the test and the algorithm]
- Hartigan & Hartigan 1985, the dip test. [through the two papers above; our program was checked against the definition instead]
- *Benchmarking of clustering validity measures revisited*, arXiv 2511.05983. [search summary]

## 1. Who has built this, and did it work?
- **Dip-means** asks of every group whether it still has more than one peak, by looking at the distances from each member. If so it is split again. By the UniForCE paper it stops too early when there are many groups.
- **UniForCE** cuts the data into about 50 small pieces and asks neighbouring pairs "one peak or two?" with the dip test, on the line through their centres, with equal numbers from both. One-peak pairs are joined. By its own table, best or equal best AMI on 8 of 10 data sets (another method is higher on Mice Protein and on Optdigits). It runs these tests to **build** an answer; I found nobody using them to **judge** finished answers.
- The benchmark of validity measures, by its summary: measures differ much in how they treat too many or too few groups.

## 2. What else does the same job?
Our own kept splits (own-strict, C21): splits of Lumbermark's tree where both sides beat luck. They are already saved for every set.

## 3. What we expect to go wrong
- UniForCE needs pieces of 25 to 50 points and groups above about 50 points (their words). 15 of our 32 sets have under 1,250 points.
- A judge built on own-strict can never blame own-ground, which makes the same splits and more. It is not neutral.
- It can blame an answer only for joining, not for cutting.

## 4. What we measured before choosing (made-up, 80 sets, seed 8401: `code/ex/try8.py`, `try8b.py`)
Right pick among HDBSCAN 1%, mixture, k-means, Ward and own-ground. A perfect judge gets 71.

| Judge | Right | Against dunn |
|---|---|---|
| dunn | 64 | |
| UniForCE pairs, cut + joined | 49 | worse |
| UniForCE pairs, the worse of the two | 55 | worse |
| left, reject (own-strict) | 65 | +6 -5 |
| left, reject if more than half joined | 66 | +5 -3 |
| left and dunn, sum of ranks | 65 | +6 -5 |

- **The pair judge is dropped.** With 600 to 1,000 points there are only 10 to 18 pieces, and one piece spans a whole stretch of a ring or a bar. UniForCE's own answer was right on 24 of 80. This says nothing about large data, where it was made to work.
- A first version missed joined groups when a third group lay between them; the self-check found it. Pairs are now asked along the shortest tree inside each group.
- `left` changes about eleven picks and gains almost nothing.

## 5. The check question
*Can the piece be right and the system still not gain?* Yes: with the four answers of EX5's pool a perfect judge gets 21 of 32, and dunn already gets 17.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX8 | "left, reject" and "half" on the saved answers of the 32 sets | 14 and 16 against 17 for dunn (four answers); 13 and 15 against 15 (five). Same scores after the sides were repaired (log, correction) | The judge inherits every false split of own-strict. Not worth another try until the splits are right on long, thick groups |
