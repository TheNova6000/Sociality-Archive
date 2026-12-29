# A11-shared-levels: Do levels found without labels in one branch hold in other branches?

Drafted 2026-12-22 by the unattended loop. **DRAFT, not locked. Pass marks are proposals for the owner; nothing here is agreed.**

## Question
This is the project's core question (agreed with the owner on 2026-12-22; [survey 10](../../docs/survey-10-problem-terms.md) §4: *unsupervised discovery and cross-branch validation of characteristic hierarchical scales*).

1. In each branch of a data set, find the levels without labels (the A10 finder).
2. Are those levels **shared** across branches not used to find them, in three senses:
   - **count**: the same number of levels;
   - **depth**: the levels sit at the same relative height of the tree;
   - **spacing**: the ratios between successive level heights are the same.
3. Does the cross-branch test stay quiet when branches do **not** share levels?

## Where it comes from
- Order/disorder at each zoom (the owner's idea, 2026-12-22).
- Holt & Jønsson 2014 ([survey 10](../../docs/survey-10-problem-terms.md) §5b): consistency of given ranks across bird and mammal clades, against random monophyletic splits. A11 does the same for **found** levels in **feature** data.
- Wiest 2026: random regrouping as a check of a level (`code/a11/regroup.py`, self-checked).

## What was already seen
Only made-up data from earlier experiments. No branch data set chosen yet.

## Method (draft)
1. **Per branch:** run the A10 finder (round 8 rule, or whatever A10 settles on). Read the **level heights**: the Ward merge heights at which confirmed boxes are joined, divided by the branch's top height (so the depth runs from 0 to 1). Signature of a branch = (count k, sorted relative heights h₁ < … < h_k, log ratios log(h_{i+1}/h_i)).
2. **Second check per level:** the random-regrouping test (boxes of one level as parents of the boxes below).
3. **Cross-branch, leave one branch out:** from all other branches take the median count, median depths and median log ratios; ask whether the held-out branch is within a tolerance. Score = share of branches that match.
4. **Luck model (null):** keep each branch's own tree, but place its k level cuts at **random heights** of that tree (k drawn from the observed counts across branches). Repeat 999 times; the p-value is the share of luck worlds that match as well as the real one. A second null, after Holt & Jønsson: random monophyletic cuts of each branch's tree with the same box counts.

## Data (draft)
- **Development, made-up:** a "world" of B = 6 branches, each with nested boxes.
  - *Shared:* every branch has the same number of levels (2) and the same between/within ratio at each level, with different centres, sizes and directions.
  - *Not shared:* branches get 1, 2 or 3 levels, or the same count at different ratios.
  - *Flat:* branches with no boxes (12 empty shapes from A10).
  - Sizes 240 points per branch, 5 and 10 features (A10 round 8 is not safe at 2 features).
- **Development, real:** to be chosen with the owner. Candidates: product-export data (nested product codes, many countries; [survey 9](../../docs/survey-9-applications.md) §7), frogs (only one visible level, A10 round 10, so a "not shared above species" check).
- **Test:** to be agreed. Birds stay reserved for A10.

## Baselines
- Count only, from the gap statistic per branch (no tree).
- Given labels, if any, scored with Wiest's test level by level.
- The two nulls above.

## Predictions (draft)
- **P1.** On *shared* worlds, the count matches in most held-out branches and beats the random-heights null.
- **P2.** On *not shared* worlds, the test does not call them shared more often than the chosen false rate.
- **P3.** Depth is noisier than spacing, because the top height of each branch depends on its outliers.
- **P4.** Errors come mostly from small boxes (fewer than 20 items, A10 round 5), which the finder misses.

## Pass marks
**Proposals only, for the owner to accept, change or reject before any lock:**
- Shared worlds called shared (count sense) in at least 80% of worlds.
- Not-shared and flat worlds called shared in at most 5%.

## What each outcome means
- P1 and P2 hold: the cross-branch test works on made-up data; move to real branches.
- P1 fails: the per-branch finder misses too much (A10 problem), or the signature is too noisy.
- P2 fails: the null is too easy; use the monophyletic-cuts null.
