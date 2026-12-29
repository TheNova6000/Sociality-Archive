# C22. Merge many answers into one: evidence accumulation (research card, 2026-12-23 00:02)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Tag: [experiment]. Component: **merging** (branch D), as a new proposer and as another way to combine finished answers. Follows [C17](C17-many-methods-one-judge.md) (judge) and [C21](C21-each-side-against-its-own-ground.md). Aimed at E48: thick, long groups are cut up.

## Sources and how each was read
| Source | How read |
|---|---|
| Fred & Jain 2002, "Data clustering using evidence accumulation", *ICPR* | [passages: the threshold rule, all of §3 (results) and §4 (conclusions)] |
| Fred & Jain 2005, "Combining multiple clusterings using evidence accumulation", *IEEE TPAMI* | [search summary]: the "lifetime" rule. The paper could not be opened |
| Lourenço, Fred & Jain 2010, "On the scalability of evidence accumulation clustering", *ICPR* | [passages: rule for the number of groups per run, note on Table I] |
| Huang, Wang & Lai 2016, "Locally weighted ensemble clustering", arXiv 1605.05011 | [passages: definitions 3, 5, 6; test set-up in §V] |
| "Weighted clustering ensemble: a review", arXiv 1910.02433 | [word search only] |

## 1. Same component elsewhere
- **Fred & Jain:** run k-means many times with many small groups. Two points that often land together are similar. A single-link tree on this similarity joins the small pieces ("split and merge"). They found half-rings and spirals that k-means cannot find alone.
- **How many groups:** 2002, cut at half the votes; 2005, the number of groups that lasts longest on the scale of votes.
- **k per run:** between √n/2 and √n (one of two rules of the 2010 paper). Too few pieces mix true groups; too many leave crumbs.
- **On data with no groups** (300 even points, 5 features) they mostly got one group at a threshold of half the votes, for k up to 10.

## 2. What else does this job
- Merging **finished answers of different methods** with votes weighted by how much the other answers agree with each group (Huang et al.). **They test it told the true k, or with the best k picked afterwards. We have neither.**
- Picking the answer that agrees most with the others.
- Picking by a judge (EX1, EX5: 16 and 17).

## 3. What goes wrong, by their own words
- "The method performs poorly in situations of **touching clusters**." They suggest combining different algorithms.
- Low-quality answers can spoil the merge (Huang et al.).

## 4. What we measured before choosing (made-up, 800 points, 5 sets each, 100 runs: `code/ex/try6.py`)
| Right, of 5 | single link | average link |
|---|---:|---:|
| 9 round groups, sd .15 / .2 (nearly touching) | 5 / **0** | 5 / 4 |
| 25 round groups | 4 | 5 |
| two thin rings / two thick rings | 5 / 3 | 0 / 0 |
| two thick bars | **5** | 0 |
| uneven density | 3 | 0 |
| no groups: Gaussian, square, thick ring, 10 features | **20 of 20** | 0 to 4 |
| no groups: skewed | 4 | 0 |

(single link with our repair: groups under 1% of the points do not count.) With average link the true groups barely outlast the pieces (.11 of the scale against .62), so its number of groups is not usable.
**Single link is right exactly where EX5's rule fails (thick, long, one ring) and wrong where EX5's rule works (touching round groups).**

## 5. The check question
Right piece? As a **member of the pool**, yes. As the only method, no: a third or more of the benchmark has touching groups.
Expected to go wrong: the judge (dunn) must now choose among five answers; it may prefer the merge's coarse answers.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX6 | eac alone, in the pool, a weighted merge of five answers, and the middle answer | 11, 15, 8 and 16 of 32 (EX5's pool 17, always-H 14); eac false on 2 of 35 | The tree of votes is useful (some cut right on 18 to 20 sets), the longest lifetime is not: it says one group on 18 of 32. Its wins are HDBSCAN's wins. Merging answers of unlike methods keeps the worst cuts of each |
