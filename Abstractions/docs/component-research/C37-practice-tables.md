# C37. What the judge practises on: made-up tables (component 1, its training data)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Written 2026-12-23, while EX15 ran. Nothing built yet. Source: `reports/Clustering plan after EX15.md`.

## 1. Why
On made-up families the judge has AR .837, on the nine real sets .599 (plain accuracy .742; EX14). Our ten families are mostly shapes on paper. Only `warp` bends its groups, in 2 to 6 features.

## 2. Who built this piece before
| Who | Recipe | What it showed | Read |
|---|---|---|---|
| TabClustPFN 2601.21656 | clouds with a set overlap + clouds sent through a random invertible map + columns with few values | real tables, median AR: clouds only .227, bent only .341, both .385 | [passages] |
| ZEUS 2505.10704 | the same idea, number told | real tables, mean AR .406 to .574 | [passages] |
| TabK 2611.28335 | five makers | every maker is needed; long thin groups most | [passages] |
| ClusBench 2606.10673 | smooth copies of 200+ real tables | no test of practice for a judge read | [passages] |

## 3. Other ways to do this job
- **ClusBench:** closer to real tables. Needs the owner's yes. Best as the **check**, even if we practise on our own.
- **More of the same families:** helps too. In TabK, taking away three quarters of the data (error 1.72) did about the same harm as taking away the least useful maker (1.70).
- **Special training for unseen data:** not better than plain training (DomainBed, [abstract]).

## 4. Choice for the first try
Five table families, 4 to 40 features, 1 to 12 groups, a quarter with one group, ranges set **without looking at any real or benchmark set**:
1. `bent`: clouds through a random invertible map of several layers (NumPy only).
2. `overlap`: stretched clouds of unequal size with a set amount of overlap.
3. `long`: groups along lines.
4. `skewed`: each column bent by its own increasing curve, plus useless columns and copies of columns.
5. `steps`: columns rounded to few values, a few category columns.

## 5. The check question, and traps
**Right component?** For real tables this has the most direct evidence we found. For rings and other shapes it changes nothing or hurts, so shapes are watched.
- A map that folds groups into each other makes labels nobody could find. Each family needs a check that a classifier told the labels can separate them.
- Our own tables may still differ from real ones. Only ClusBench or one last look at the nine sets can show that.
- The papers trained neural networks; a forest may gain less.

## 6. Built, 14:18 (no result yet)
- `code/ex/worlds3.py`: the five makers. Self-check, 24 sets per kind, seed 7777, AR of a classifier told the labels (sets with several groups): bent .877, overlap .828, long .981, skewed .873, steps .918; k-means told the number .49 to .70. A few sets are hard even when told (least .63).
- `code/ex/ex16.py`: the experiment, **written before its plan**, because rule 13B lets EX16 open only after EX15 is closed. Every judge is compared on the same sets, also with an equal number of practice sets, so that "more data" is not mistaken for "more varied data".
- `code/kaggle_run.py push` can now read the saved output of one earlier run of ours (last argument), so EX15's shapes need not be measured again. Not tried on Kaggle yet.
- **Trial, 14:29:** the whole program from start to end on 15 tables and 44 saved sets, with either base judge: no errors. Its scores mean nothing at this size. 5 s per table on the laptop, so on Kaggle about half an hour of measuring and about 1.5 to 2 hours for some 30 judges: **2 to 3 hours**, longer if EX15's two-step judge is the base.
- `code/ex/recount16.py`: how it will be counted, written before any result.

## 7. Draft of EX16's plan (15:55, before EX15's result was seen; it becomes the log entry once EX15 is closed)
**Question:** does practice on several kinds of made-up tables carry over to a kind never practised on?
**Changes:** only the practice sets. **Held:** answers, measures, forest, 200 trees. **Data:** EX15's 1,500 shapes as saved; 5 x 150 new tables, seed 8902.

Predictions:
- **P1.** Unseen kinds of table, shapes + tables minus shapes only: between +.02 and +.08 mean AR, interval above 0.
- **P2.** With no more practice sets than before (90 per shape + 600 tables) at least half of that gain stays: variety, not amount.
- **P3.** Left-out shapes: within .01 either way.
- **P4.** `overlap` is the lowest kind of table for both judges.
- **P5.** `long` gains least from the other four kinds, because none of them looks like it.
- **P6.** Nine real sets: mean AR rises by 0 to .05. 32 sets: within .02. One look each, not used to choose.

Pre-mortem. *Looks good and is wrong:* the five kinds share parts of one maker (cloud sizes, how far groups are apart, a quarter with one group), so "never seen" is only partly true; the gain may be learning our maker's habits. The nine real sets are the only outside check, and nine sets show only large effects. *Fails for a dull reason:* 750 tables are few beside 1,500 shapes; reading EX15's output may fail (the program stops in its first seconds then). *Hidden cost:* the judge may learn to split more on round data; the 35 empty sets are watched.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX16 | the judge with and without practice on five kinds of made-up tables | unseen tables +.061 (+.042 to +.080), unseen shapes -.012 (-.019 to -.005), real sets AR +.013 (interval touches 0) | not adopted. The idea works for tables; its price is that single groups with long tails are split. Next try, if any: idea I58, on fresh sets |
