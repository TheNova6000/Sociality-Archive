# Survey 13. What is the real benchmark for our system, and what target would mean "new"? (2026-12-22, 12:28)

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Asked by the owner at about 12:23: "what can be ultimate bench mark and if we complete that can change a lot … we can develop something only when we can measure it and compare it to something".

Researcher hat. Source tags as in rule 10: [full] whole text read, [passages] the named parts read, [abstract], [inference] my reasoning.

## 1. What our system claims to do (so the benchmark must test it)
Our system does three things. Most clustering benchmarks test only part of one of them.

| | Job | What a benchmark must measure |
|---|---|---|
| J1 | Find the groups **without being told how many** | Agreement with expert labels (adjusted Rand index), **with k not given** |
| J2 | **Say "no group" when there is none**: calibration | False groups on structure-free data, per kind of empty data |
| J3 | Find **levels** (groups inside groups) and check they **hold across branches** | Agreement at each level of a known hierarchy; transfer between branches |

## 2. What the field uses

### 2a. The field-standard battery: Gagolewski's benchmark suite (J1)
- **Gagolewski, "A framework for benchmarking clustering algorithms", SoftwareX 2022**, doi 10.1016/j.softx.2022.101270 [abstract]. Data: github.com/gagolews/clustering-data-v1, licence **GNU AGPL-3** [full, LICENSE file read 12:28].
- **Gagolewski, Cena, Bartoszuk & Brzozowski, "Clustering with minimum spanning trees: how good can it be?", J. Classification 2024**, doi 10.1007/s00357-024-09483-1, open access [passages: abstract, §1, §3.1, §3.2, Table 3, §4].
  - **61 data sets** (n < 10,000, d ≤ 3) from FCPS (Thrun & Ultsch 2020), SIPU (Fränti & Sieranoja 2018), Graves, Other, WUT; **81 reference labellings**. 25 labellings come from outside experts ("third-party").
  - Score: **adjusted Rand index (AR)**, the maximum over the reference labellings. Noise points are ignored.
  - **Every algorithm is told k**, the true number of clusters (§3.1: "fed with the data matrix X and k as defined by the reference label vector").
  - Table 3, the best result per data set over all methods, including their oracle ("Max All"):

    | Labellings | Sets with AR < 0.8 | Sets with AR ≥ 0.95 | Median AR | Mean AR |
    |---|---|---|---|---|
    | third-party only (25) | 2 | 20 | 1 | .96 |
    | all (61) | 3 | 53 | 1 | .97 |

    "Max Obs." (the best actual method output, not the oracle): 51 of 61 at ≥ 0.95, mean .97.
  - The top single method is **Genie** (Gagolewski's own); the paper says MST methods "often outperform K-means, Gaussian mixtures, spectral clustering, Birch, density-based, and classical hierarchical agglomerative procedures".
  - **The open gap, in their own words (§4):** "we have only focused on partitional clustering methods that guarantee to return a fixed-in-advance number of clusters k. In the future, it would be interesting to … study cluster hierarchies". Also: "a separate analysis … should be performed on medium- and large-dimensional data".
- FCPS on its own: Thrun & Ultsch, Data in Brief 2020, doi 10.1016/j.dib.2020.105501 [abstract]: "challenges that any algorithm should be able to handle".
- CLUBench (KDD 2026, doi 10.1145/3770855.3817483) [abstract]: a large benchmark including deep and foundation-model clustering. Outside our syllabus (no neural networks in v1).

### 2b. Calibration benchmark: scSHC (J2)
- **Grabski, Street & Irizarry, "Significance analysis for clustering with single-cell RNA-sequencing data", Nature Methods 2023**, doi 10.1038/s41592-023-01933-9, PMC11282907 [passages: abstract, introduction, start of Results].
  - **They extend Kimes's SHC, the same parent as our system.** It is the nearest published relative.
  - Benchmark: data simulated from **one** population, plus real data with known populations. Reported: **number of clusters found and ARI**.
  - "In the one-population dataset, our clustering pipeline was the only method that correctly found just one cluster; other approaches found anywhere from 2 to 15 clusters."
  - Their data are gene counts, with a count model. That is a different data type from ours.

### 2c. Hierarchy benchmarks (J3)
- **Dendrogram purity** (Heller & Ghahramani 2005 [known]; used by Kobren et al. 2017, PERCH, arXiv 1704.01858 [abstract]) scores a whole tree against flat labels. PERCH's sets are large and need learned features (outside v1).
- **A search for a benchmark of "levels that hold across branches" found none** (OpenAlex, 12:26: "benchmark graphs hierarchical community structure multiscale detection", 2 results, neither relevant). Earlier surveys (10, T2) found the closest work to be Holt & Jønsson 2014 (taxonomic ranks across birds and mammals). **"Not found" is not "does not exist"** (rule 10).

> **Correction, 2026-12-22 13:17 (from the paper's Table 4, card [C15](component-research/C15-one-partition-from-a-tree.md)).** The figures above are the *oracle* over all methods, not a method anyone can run. The best single method, Genie (G = 0.3, told k), solves **35 of 61** (AR ≥ .95) with mean AR **.85**; on the 25 third-party labellings, 12 of 25 and .85. A newer method told k, Lumbermark (arXiv 2604.07143, 2026), is slightly better on average. The suite is now at v1.2.0 (2026-10-22); we use v1.1.0, the paper's version.

## 3. Where we stand against these, honestly [inference from our own logs]
- We have **never run on the Gagolewski battery**. Our panel overlaps the UCI part of the wider suite (wine, ecoli, glass, yeast, …) [inference; to verify from the repository listing].
- **Expected weak spot:** the 61 sets are mostly **2-D shapes** (rings, spirals, chains). Our Gaussian luck model treats a ring as several groups (E34: 8 to 10 false groups per 2-D ring). On this battery we will probably lose to Genie, even before counting that Genie is told k.
- **Expected strong spot:** calibration (J2). v1.3 gave 0 groups on one Gaussian in every run we made today. scSHC's headline is the same property.

## 4. Proposed targets (for the owner: rule 11, the owner sets the marks)
Ordered from "field-standard, hardest to fake" to "our own contribution".

| Target | Benchmark | Bar that would mean something | Why it would matter |
|---|---|---|---|
| **T1** | Gagolewski battery v1.1.0, 61 low-dim sets, **k not given** | (a) beat every **k-free** baseline (HDBSCAN, spectral with eigengap, Gaussian mixture with BIC) on the number of sets solved (AR ≥ 0.95); (b) reach the **best k-given method** (Genie) on the 25 third-party labellings | (b) would be a method that is **not told k** matching the best method that **is**, on the field's own battery. Their §4 names this setting as open |
| **T2** | Calibration, scSHC style | False groups on structure-free data ≤ 5%, with the **95% upper bound** ≤ 5%, for **each** empty kind (Gaussian, skewed, heavy-tailed, ring, curve, uniform box), while keeping T1's score | No over-clustering **and** competitive accuracy. scSHC shows the first half on counts; we would show both on the standard battery |
| **T3** | Levels across branches | No public benchmark found. We would **build and publish one**: data with a known two-level truth, split into branches (penguin sex, HAR/DSA people, a taxonomy) | Being first is only claimable as "not found in searches X, Y" |

**Suggested order:** T2 first (closest to done, and the property that makes T1 honest). Then T1 (the hard, field-recognised number). T3 is the long-term contribution.

## 5. Pre-mortem: how could each target be "passed" and still be wrong? (Critic hat)
- **T1:**
  - Tuning on the battery, then reporting on it: the battery must be **split** into development and test sets (e.g. the 25 third-party labellings held out as test), under a lock.
  - "Max over reference labellings" favours methods that output many alternative partitions. We must output **one** partition per run (or one per level, each scored on its own).
  - Comparing a k-free method with k-given numbers taken from a paper, under different preprocessing. Rerun the baselines ourselves under the same conditions (rule 4).
- **T2:**
  - Empty kinds chosen to suit our luck model. Fix the list **before** running, and include shapes we know we fail (rings).
  - Calibration bought by finding nothing. It must be reported together with T1's accuracy, never alone.
- **T3:**
  - A benchmark built by us, for us. Its truth must come from outside (species, activity labels, taxonomy), and simple baselines must be run on it too.

## 6. What a first step would cost [inference]
- Download the battery on Kaggle (rule 8: public data is downloaded by Kaggle). Run v1.3 with no k on all 61 sets, plus the three k-free baselines. 2-D sets are small, so this should take minutes.
- A development run on a fixed development half first. Then pre-register with ranged predictions and a pre-mortem, lock, and test once on the held-out half.
