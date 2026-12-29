# C32. Choose the grouping that needs the least room for unseen points (research card, 2026-12-23 07:35, idea I44)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

**Component:** number of groups and the "no groups" gate. **State:** research and a practice look; no experiment planned yet. **Cause it should answer:** EX11's judge says "one group" on small sets of boxes with weak borders although the right answer is in the list ([log](../experiment-log-ex.md)).

## Source and how it was read
Shin, Rinaldo & Wasserman 2019, *Predictive clustering*, arXiv 1903.08125: sections 1 to 5, text of the PDF. Background they use: conformal prediction (Vovk et al. 2005), not read.

## The four questions
1. **What it does.** k-means on half of the data; on the other half the score of each point against its nearest centre (distance over the group's spread, plus terms for spread and share); the 90% point of these scores gives the size of each ball; take the k whose balls together take the least room. Balls that share a data point are one group.
2. **Why it works.** The 90% promise holds for any distribution. More balls fit the data more closely but each costs room, so the room falls and then rises.
3. **Shown on.** Drawings only; no benchmark, no score.
4. **Where it should fail.** Thin rings need many small balls, and random ups and downs decide between nearly equal sizes (they add a bootstrap test, not built here). Half the data is lost for grouping.

## Three ways to use it
(a) alone; (b) as a gate, one ball against many; (c) as a measure of every answer in the judge's list. (c) needs a region for answers that are not balls: open.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|

**Practice look (2026-12-23 07:35; `code/ex/trysize.py`, seed 8699, 10 made-up sets in each of the ten families, development only; way (a), alone).** Mean AR **.606 against .617 for HDBSCAN 1%**: difference -0.011 (95% -0.096 to +0.081), no gain. Better on gauss, many and boxes (.57 against .43), much worse on tails (.45 against .80) and curves (.08 against .44).
- **As a gate it is not good enough:** one group right on 17 of 24 sets, on boxes only 2 of 5; "one" said wrongly on 10 of 76.
- It fails where its picture of a group (a ball) is wrong: long tails and thin curves.
- **Conclusion:** not used alone and not as the gate. Way (c), a measure for the judge, stays open but moves down the list; the paper's bootstrap test was not built, so this is not a verdict on the paper.
