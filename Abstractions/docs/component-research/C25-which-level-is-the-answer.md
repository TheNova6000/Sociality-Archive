# C25. Which level is the one answer? (research card, 2026-12-23, for EX9)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

**Component:** number of groups / levels (branches B and H). **Error it answers:** own-strict (C21) cuts whole long groups on stripes, windows and target (EX8).

## Sources and how each was read
- Huber, Kališnik & Schnider, *AuToMATo*, arXiv 2408.06958v3 (2025). [passages: algorithm, defaults, experiments, limits, through a page reader]
- Chazal, Guibas, Oudot & Skraba, *Persistence-based clustering in Riemannian manifolds* (ToMATo). [search summary; the paper itself could not be opened]
- d'Errico, Facco, Laio & Rodriguez, *Automatic topography of high-dimensional data sets*, arXiv 1802.10549. [passages: the test for peaks, Z values, limits]

## 1. Who has built this, and did it work?
- **ToMATo:** peaks of the density with their prominence; the user picks the number of groups from the diagram of prominences.
- **AuToMATo** picks it from the data: 1,000 bootstrap samples say how far the diagram moves by luck (65% region); peaks more prominent than twice that count. k = 10 neighbours, log density. **It was tested on our benchmark** (v1.1.0, chosen sets, those with outlier labels left out): mean Fowlkes-Mallows .855, DBSCAN with its best setting .846, HDBSCAN .821. These are not our measure (solved sets) and not our 32 sets.
- **DPA:** two peaks are one if the drop to the saddle is less than Z times the errors. The best Z runs from 1.5 to 4 over its data sets, so it is not free of tuning.

## 2. What we saw (labels used, for understanding only: `code/ex/trace8.py`)
- Of 21 benchmark sets with a right answer to compare with, 3 have false splits: stripes 5, windows 1, target 1. Contrast .08 to .15, just above the luck bar.
- No fixed bar works: on a1, a2 and a3 true splits are as weak (.08 to .11).
- In the three sets the longest false split is at least 4 times shorter than the shortest true one. With EX5's level rule (factor 2) exactly these three of the 32 have two levels; the first level has the right number of groups (2, 5, 2).

## 3. The piece
**own-top:** of own-strict's levels (factor 2, set in EX5), give the coarsest as the single answer. No new number.

## 4. What we expect to go wrong
- True groups near each other with one far away: the coarsest level is then too coarse. AuToMATo has one bar for all peaks and would keep them.
- Inside whole long groups with no other split there is only one level, so false splits stay.
- **The three sets were seen before the rule was made. The 32 sets cannot test it.**

## 5. The check question
*Is the finer level false or just finer?* The rule cannot tell. It gives one answer; the other level is still reported.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX9 | own-top on new shapes and 9 real sets | Long and thick 86% (own-strict 50%), far 0% (100%), no groups the same 30 false of 120, real sets no change | A large drop in length does not tell a false split from a finer true one. Which level is wanted cannot be read from the drop alone |
