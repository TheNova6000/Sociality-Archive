# Research card: C8, what counts as a level at a node (error class E4, with E3)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Written 2026-12-22 under LAB-RULES §1b, before any loop 3 build. Map: [Component-Map](../Component-Map.md). Read labels: [source] own text read; [passage] parts of the full text read; [abstract]; [resolved] confirmed in OpenAlex, content from memory; [memory].

## The job and the fault
At each node the pipeline decides "is this split a level?". Now: Kimes test (distribution differs from one Gaussian) **and** a border (gap) check, and the border also gates the descent. On frogs, species are real (z 21, growing with data) but have no border, so the decision says no (E4); and a failed border at the top stops the whole descent (E3).

## 1. The same component elsewhere

| Who | How they decide "is this split real?" | Did it work? | Read |
|---|---|---|---|
| Kimes et al. 2017 (SHC) | Ward split vs one-Gaussian null, re-clustered; Meinshausen descent | Yes on Gaussian mixtures; calls any non-Gaussian shape structure (our survey 12 §A4) | [source] |
| **Grabski, Street & Irizarry 2023, sc-SHC** (Nature Methods) | SHC with (1) a **realistic one-population null** for the domain (counts model, gene correlation), not a Gaussian; (2) **re-computing the representation within each node** ("re-applied the dimension reduction procedure to the relevant cells"); (3) **batch-aware**: statistic computed **within each batch** and the median taken; a split that only separates batches is treated as one cluster | Found over-clustering in a lung atlas; recovered validated cell types | [passage] |
| **Petersen, Mucke & Corces 2025, CHOIR** (Nature Genetics) | A **classifier** (balanced random forest) is trained to tell two clusters apart; accuracy is compared with the same classifier on **randomly permuted labels** (100 rounds); not distinguishable → merge. Top-down tree, then **bottom-up pruning**. Batch-aware: compare only within a batch; batch-confounded clusters are merged. Double use of the data is handled only optionally (count splitting, not on by default) | Best of 15 methods on 230 simulated and 5 real data sets, by their benchmark | [passage] |
| Species delimitation by **barcode gap** (Meyer & Paulay 2005; ABGD, Puillandre et al. 2012) | A species = a group with a gap between within- and between-group distances | Fails where the gap is absent; Meyer & Paulay report overlap in comprehensive sampling | [resolved], ABGD [abstract] |
| Species delimitation by **change of branching process** (GMYC, Pons et al. 2006; PTP / mPTP, Kapli et al. 2017) | On the tree, find the depth where branching switches from "between species" to "within species", by likelihood against a one-process null | Widely used (thousands of citations); works without a gap | [resolved] |

## 2. Different components for the same job

| Kind of evidence | Needs a border? | Over-calls shapes? | Fits the syllabus? |
|---|---|---|---|
| Border / gap (ours, ABGD) | Yes | No | Yes |
| Distribution difference vs a null (Kimes, sc-SHC) | No | Yes with a Gaussian null; less with a realistic null | Yes |
| Classifier distinguishability vs permutation (CHOIR) | No | Yes unless the selection is copied (re-cluster the null) or the data split | Yes with a linear classifier (LDA / nearest centre) |
| Change of process along the tree (GMYC-like) | No | Unknown for shapes | Yes (likelihood of merge heights) |
| Tendency of a candidate grouping (regroup, growth curve: V4) | No | No | Yes, but needs a candidate grouping |
| Repeatability (prediction strength, stability) | Partly | No | Yes; on frogs nothing repeats (V4) |

## 3. Lessons from the successful ones
1. **Separate "go down the tree" from "keep this as a level".** sc-SHC and Kimes only gate the descent by significance; CHOIR builds the full tree and then prunes bottom-up. Our border check does both jobs, which is exactly E3.
2. **The null should be one population of the real kind**, not a Gaussian (sc-SHC). For us, the closest generic version is one-peak luck (survey 12 showed it alone is not enough on rings and curves).
3. **Re-represent inside each node** (sc-SHC). We standardise once, globally; inside a branch, the features that matter may differ.
4. **Batch-aware testing** (both). For frogs, a recording is a batch; round 6 and H15 (boxes that are one recording) are this problem.
5. **Distinguishability is a different question from separation** (CHOIR), but it must be calibrated against the clustering step itself (double use of the data, Gao et al. 2022), or it calls every split real.

## 4. The check question: is our component the right one?
For **made-up bordered boxes**, yes (A09 passed; border costs at most 2 points, survey 12 §A4). For **real data**, no: it answers "is there a gap?", while real levels are often "distinct populations without a gap". The better design, from the lessons, is **two outputs from one descent**: descend on calibrated distribution evidence (Kimes or better null), and label each kept split **bordered** or **borderless-but-distinct**, plus batch-aware checks. Shapes (ring, curve) would then appear as "borderless", which must be reported, not hidden.

## 5. Candidate builds, in order (each gets its own pre-registration in loop 3)
1. **Descent gated by Kimes only; border only labels** (fixes E3). Can be checked offline first on saved frog node records (`results/a10/kaggle-dev-frogs-why-5200.json` keeps p, bar, wide_min, wide_5, lasts per node).
2. **Calibrated distinguishability test**: nearest-centre or LDA classifier, cross-fitted on halves, compared with the same procedure on luck data (Kimes-style). Measures "distinct without a border".
3. **Unit-aware (batch-aware) test** after sc-SHC/CHOIR: statistic within units, or on unit means (frogs: recordings).
4. **Re-representation per node** (re-standardise / PCA inside the branch).
5. **GMYC-like two-process fit** on merge heights, as the calibrated version of the level spectrum (V2).

## Still to read (while builds run)
GMYC full method; data thinning (Neufeld et al. 2024) and data fission (Leiner et al. 2023) for continuous data; Gao et al. 2022 test statistic; classifier two-sample tests (Lopez-Paz & Oquab 2017).

## What the experiments showed (written back 2026-12-22 19:26; from the loop plans' status tables and the [ledger](../Results-Ledger.md), all development)

| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| Loop 3 R1, R2, R5 | Border label, change of process, whole-tree switch (cards C8b, C8c) | See those cards: each removes some false finds but misses real levels | No single test of "what is a level" worked alone |
| Loop 5 X27 | Island label (one-hump test) | Shape artefacts labelled island 30/133 (bordered: 102/127); real panel groups 13/25 | Adopted as a label |
| Loop 5 X28 to X30 | Replicated label (split halves) | Real panel: real 12/25, false 2/12 | Adopted as an optional label |
| Loop 5 X53, X55 | Agrees label (sd and nn scales) | Two seeds: 37 real, 0 false agree | Strongest single piece on the panel |
| Loop 5 X61 to X77 | Evidence count 0 to 3 | Panel, 3 seeds: count ≥ 2 keeps 41/70 real, 1/22 false. Fresh sets X77: removes only 15 of 38 false | Ranks stability; does not carry over as a filter (H19) |
