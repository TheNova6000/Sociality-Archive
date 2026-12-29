# Survey 10: the correct names for our problem

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-22. Question from the owner: before going to domains, find the proper field terms for what we are trying to do, so the problem statement uses the right words.

Read labels: [passages] = read parts of the full text; [abstract] = abstract only; [known] = general knowledge, not re-read today.

## 1. Our problem in our own words

Zoom out from single items to the whole collection. At each zoom, measure **order** (spread between groups) against **disorder** (spread left inside groups). Where order clearly wins, there is a **level**. Then ask: **do the same levels show up in other branches** that were not used to find them?

## 2. The problem split into parts, with field names

| Our words | Field name(s) | Key sources | Status in the field |
|---|---|---|---|
| Is there any group structure at all? | **Clusterability**; **testing homogeneity against clustering** | Hennig & Lin 2015 (arXiv 1502.02574) [abstract]; Simovici & Hua 2019 (arXiv 1908.10833) [abstract] | Solved for one data set |
| Is this branch of the tree a real box? | **Significance of hierarchical clustering**; **statistically distinct branches** | Kimes et al. 2017 SHC [known, survey 8]; Sun & Krasnitz 2014, TBEST (DOI 10.1186/1471-2164-15-1000) [passages] | Solved for one data set |
| "How long a branch lasts" (our measure) | **Tightness** = 1 − h(node)/h(parent) (TBEST); **persistence** / **lifetime** across scales | TBEST [passages]; Carlsson & Mémoli 2008 (arXiv 0808.2241) [abstract]; Srivastava et al. 2018 (arXiv 1811.00102) [abstract]; Bot, McInnes & Aerts 2026 PLSCAN (arXiv 2512.16558) [abstract] | **Not ours.** TBEST defined almost the same number in 2014, with a randomised null |
| Zooming out | **Multiscale / multiresolution clustering**; **scale-space clustering**; Markov time as a "zooming lens" | Delvenne, Yaliraki & Barahona 2010 (DOI 10.1073/pnas.0903215107) [abstract]; Schaub et al. 2012 (arXiv 1109.5593) [abstract] | Solved for one data set (networks too) |
| A level = a zoom where structure is stable | **Characteristic scales**; **scale breaks / discontinuities**; **robust partitions** | Barichievy et al. 2018, discontinuities against a resampled neutral model (DOI 10.1002/ece3.4297) [passages]; Nash et al. 2014 (DOI 10.1890/13-1315.1) [abstract] | Ecology does this, mostly in 1 dimension (body sizes) |
| How tree-like the data is overall | **Ultrametricity**; δ-hyperbolicity | Murtagh 2008 (arXiv 0805.2756) [abstract]; Chourasia et al. 2026 (arXiv 2512.20926) [abstract] | A score, not a list of levels. Warning: high-dimensional data looks ultrametric anyway |
| Recursive order and disorder | **Hierarchical variance partitioning**; **variance components**; nested ANOVA; intraclass correlation; PERMANOVA; energy-distance split (DISCO) | Smith 1994 (PMID 8141245) [abstract]; McMahon & Diez 2007 "scales of association" (DOI 10.1111/j.1461-0248.2007.01036.x) [abstract]; Wiest 2026 [passages] | Solved **when the levels are given** |
| Systems built from nearly separate parts | **Near-decomposability** (Simon 1962); **levels of organisation**; **hierarchy theory** | Bousquet & Slotine 2015 (arXiv 1512.08464) [abstract]; Bich & Bechtel 2022 [abstract] | Theory; few data tests |
| A box found here is found again elsewhere | **Cluster replicability / reproducibility**; **prediction strength**; **cross-study replicability**; **stability** | Kapp & Tibshirani 2007 (DOI 10.1093/biostatistics/kxj029) [abstract]; Lange et al. 2004 [abstract]; Masoero et al. 2023 (DOI 10.1214/22-sts871) [abstract]; Crow et al. 2018 MetaNeighbor (DOI 10.1038/s41467-018-03282-0) [passages] | Solved for **the same kind of item in new data** (same cell types in a new lab) |
| The same **levels** in different branches | **Rank comparability**; **rank normalisation**; **temporal banding** | GTDB, Parks et al. 2018 (DOI 10.1038/nbt.4229) and methods page [passages] | Done **by a fixed rule on a dated tree**, not by a test |
| Comparing two trees | **Tree distance**; **dendrogram comparison**; element-centric similarity | Smith 2022 TreeDist (DOI 10.1093/sysbio/syab100) [passages]; Gates et al. 2019 (DOI 10.1038/s41598-019-44892-y) [abstract]; Podani et al. 2009 [abstract] | Tools exist |
| A box that only reflects how data was collected | **Batch effect**; **pseudoreplication**; confounding | Hurlbert 1984; Nygaard et al. 2016 [known, survey 8] | Known |
| A tree learned with unlimited depth | **Bayesian nonparametric hierarchies**: nested CRP, nested HDP; nested stochastic block model | Blei, Griffiths & Jordan 2010 (arXiv 0710.0845) [abstract]; Peixoto 2014 (arXiv 1310.4377) [abstract] | Solved as models; no check that levels repeat across branches |
| Which clusters are "true"? | **Natural kinds**; aim-dependent truth | Hennig 2015 "What are the true clusters?" (arXiv 1502.02555) [abstract] | Truth depends on the aim, so we must state ours |

## 3. The closest paper: Wiest 2026, "The Hierarchical Data Hypothesis"

arXiv 2612.20107, posted 2026-12-12. [passages]

- **What it says:** in real data, broad categories hold what their subcategories share. Each finer split adds new variation, but subcategories of one parent stay closer to each other than to other parents. **The pattern repeats across scales.** This is our "recursive order and disorder", in other words.
- **How it tests:** for each parent→child link, it splits variation with the energy distance into a part the parents already explain and a part that first appears at the children. Then it asks whether the real parents group their children better than **random regroupings of the same sizes**. No model is fitted.
- **Results:** holds in 18 of 22 cases across images, text, speech and wrist sensors. Fails when a label is not a real parent: wrist recordings group by activity but not by wearer.
- **What it does not do (its own limits):** "We test hierarchies supplied with the data". It needs **given labels**. It does not find the levels itself, and it does not ask whether different branches share the same levels.

So Wiest tests a **given** tree. We aim to **find** the levels with no labels and then **cross-validate them across branches**. Wiest's random-regrouping test is a ready check for the levels we find, so we should use it, not compete with it.

## 4. The problem statement in field terms

> **Unsupervised discovery and cross-branch validation of characteristic hierarchical scales.**
> Given unlabelled data, (1) find the levels of hierarchical cluster structure (scales where between-group variation is significantly larger than within-group variation, against a null model), and (2) test whether these levels are **comparable across branches** not used to find them (same count, same relative depth, same spacing), while (3) separating real levels from **collection (batch) effects**.

Short title option: *Are levels of abstraction shared? Discovering and cross-validating characteristic scales in hierarchical data.*

## 5. What is solved and what is open

| Part | Solved? |
|---|---|
| Is there structure? Is this branch real? (one data set) | Yes: SHC, TBEST, SigClust, Hennig's bootstrap |
| Our "lasts" measure | Yes: TBEST tightness, persistence. Not ours |
| Zoom / scales in one data set | Yes: scale-space, Markov stability, persistence |
| Variance split by level, when levels are given | Yes: variance components, Wiest 2026 |
| Same boxes again in new data | Yes: MetaNeighbor, prediction strength |
| Same **levels** across **different branches**, found without labels, tested against a null | **Not found in what we read.** GTDB does it by a fixed rule; ecology's scale breaks do it in 1-D; Wiest needs labels |
| Doing it together with collection-effect checks | **Not found** |

Caution: "not found" is not "does not exist". Searches covered the paper index and the field names above.

### 5b. Repeat check on OpenAlex (loop task T2, 2026-12-22)

Two semantic searches hit the daily limit again; keyword searches worked.

| Paper | What it does | How close | Read |
|---|---|---|---|
| **Holt & Jønsson 2014**, "Reconciling Hierarchical Taxonomy with Molecular Phylogenies", Syst Biol (DOI 10.1093/sysbio/syu061) | Asks whether genus, family and order mean the same age **across clades** of birds (9,993 species) and mammals (5,020). Cuts dated trees at one age per rank ("temporal banding", Avise & Johns 1999) and compares with **random monophyletic splits** (1,000 runs): 0 = fully consistent, 1 = no better than random | **Closest found to our cross-branch question.** But it tests **given** ranks against a **dated** tree; it does not find levels in feature data | [full abstract and summary text via OpenAlex] |
| Hibbett et al. 2005, automated phylogenetic taxonomy (DOI 10.1080/10635150590947104) | Rank-free naming from trees in fungi | Related | [title, part of abstract] |
| Keim & Percival 2014, "Assessing characteristic scales using wavelets", JRSS C (DOI 10.1111/rssc.12079) | "Characteristic scale ... has no widely accepted precise definition"; defines it as peaks in wavelet variance across scales | Same idea for time series | [abstract] |
| Andrle 1996; Chen 2021 | Data can be **scale-free** (self-similar, no characteristic scale) instead of having levels | A warning: "no levels" must be a possible answer | [abstract] |

**What this changes:**
1. Holt & Jønsson found bird **genera** only a little better than random at being consistent with the dated tree, and orders the most consistent. **For our bird test, genus labels are a weak truth; orders and families are stronger.** That should go into the A10/A11 pass marks discussion with the owner.
2. Their "random monophyletic splits" null is a ready luck model for the cross-branch test (A11): compare the levels we find in each branch with random ways of cutting the same tree.
3. Our new claim still stands, now sharper: **finding levels in feature data without labels or dates, and testing that they are consistent across branches.**

## 6. What changes for the project

1. Use these words: *characteristic scales*, *significance of hierarchical clustering*, *tightness/persistence*, *variance partitioning*, *cluster replicability*, *rank comparability*, *batch effects*.
2. Credit TBEST (2014) for our "lasts" measure as well as Bongiorno et al. 2022.
3. Use Wiest's random-regrouping test as a second check on any level we find.
4. Our new claim is only part (2): **cross-branch comparability of levels found without labels**.
