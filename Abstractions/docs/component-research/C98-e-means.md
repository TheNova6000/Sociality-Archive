# C98. e-means (Meta, November 2026): what it is, and what the ladder can take from it

> **Guide.** *What:* Card of one component: what others found, what fits us. *Use it when* you think of replacing k-means or Ward, or of data that keeps arriving. *Watch out:* nothing here has been tested by us; e-means is about speed, not about finding true groups.

Opened 2026-12-27. The owner: *"i just saw a new paper which is upgrade for k means and vector embeddings e-means from meta u do a deep research on this too"*.

## 1. What it is
Bessa, Mazaré, Szilvasy, Touvron, Picard, Douze, Jégou (Meta FAIR and École des Ponts), *e-means: outperforming k-means (in one-tenth the epochs)*, [arXiv 2611.09501](https://arxiv.org/abs/2611.09501), 6 November 2026. A preprint; it is in the library Faiss.

| | k-means (Lloyd) | e-means |
|---|---|---|
| looks at | all data, then moves the middles | a small batch, then moves the middles at once |
| a middle is | the mean of its items | sum / count, both **moving averages**: N ← γN + (1−γ)n, S ← γS + (1−γ)s, middle = S/N |
| step | none | large at first, small at the end (cosine) |
| an unused middle | stays unused, or is placed again | every 5 batches: if its count is below a tenth of the mean, it is used to split a big group |
| settings | number of groups k | **k too**; batch and step come from two fitted formulas |

**Result, by the authors:** the loss that k-means has after 25 passes is reached in 1.4 to 2.6 passes, 10 to 45 times faster on a GPU (version 1); 0.7 to 1.6 passes, 12 to 102 times (newer abstract). Without the re-use of middles the test loss is 2.24% higher; the slowing step matters by about a quarter of a percent.
**Their own limit:** the formulas are not optimal for very low dimensions and tiny data.

## 2. What others found in the seven weeks since
| Source | Finding | Read |
|---|---|---|
| Assylbekov, [2611.22065](https://arxiv.org/abs/2611.22065) | two counterexamples: re-use **by size alone** can destroy the best solution, with no bound on the loss; forgetting can move a border past an item | [passages] |
| Weiss, [2611.18238](https://arxiv.org/abs/2611.18238) | "small is not dead": a small, far group is real. Asking also for the distance lowers the error by up to about 80% on such data | [passages] |
| Moroni and Pascali, [2612.10064](https://arxiv.org/abs/2612.10064) | why middles starve: a middle made from m items is off by tr(Σ)/m, so small groups look too far away and lose more. Weighing the distance by **m/(m+1)** cures it | [passages] |
| Tiwari and Rathore, [2611.29241](https://arxiv.org/abs/2611.29241) | soft version. The usual softness (2) makes middles fall together in most high-dimensional sets; slower than the old way on small data | [passages] |
| Weiss, [2611.36708](https://arxiv.org/abs/2611.36708) | re-use a middle only if gain minus cost pays, weighed by the evidence | [abstract] |

Passages of 2611.09501 are from version 1; the newest version changed the re-use from size to cost (told in 2612.10064).

## 3. Does it replace something of ours? No
| We need | e-means |
|---|---|
| the number of groups found by itself | must be told k |
| levels, groups inside groups | one flat layer |
| "is this group real?" | never asks; it cuts pure noise into k pieces |
| the order of time | shuffles the items |
| speed on millions of rows | **yes**, but our tables have about a thousand rows, where its formulas are weakest |

A lower loss means items lie closer to their middles. It does not mean the groups are truer.

## 4. What fits the ladder
**a) The cure m/(m+1) is Ward's own rule.** Joining one item to a group of m raises the sum of squares by exactly m/(m+1) · distance². Checked by arithmetic for m = 3, 10, 100. So our tree already has it. **Our step "pull stray items back" (C97) does not**: it uses the plain distance. It matters for small parts only (m = 6: 14%; m = 100: 1%).

**b) We make the mistake that e-means was criticised for.** In `hold` a part with fewer than 6 items is dissolved **by its size alone**, however far away it is. A real group of 5 would be lost. Better: let the equation decide, does keeping the part pay for its names? That is the "gain minus cost" of Weiss 2611.36708, in our bits. *Read from the code; not yet shown to matter.*

**c) Soft names (I137) need care.** The usual softness fails in many dimensions. If we try it, the softness must come from the measured spread, not from a fixed number.

**d) Moving averages for news.** Sum and count with slow forgetting let a story's middle follow the story as it changes from week to week. A candidate for the long timeline without the limit of 73 hours (card C89). The forgetting itself is much older than e-means, which uses it for data that does **not** change.

## 5. What it changes
| We learned | Change |
|---|---|
| e-means buys speed; we lack truth, not speed | not adopted as the splitter |
| size alone must not decide | I139, after EX43 |
| plain distance is unfair to small parts | I140, after EX43 |
| moving sums can follow a story | I141, when 14 days of news are there |

**EX43 stays as written:** one change at a time (LOOP-PREDICT, rule 3). If F2 or F4 fails, first see whether small parts were lost, then take I139 and I140 as one new plan.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| arithmetic, 2026-12-27 | is m/(m+1) Ward's rule? | equal in three cases | yes, as a fact |
| none else | | not run | |
