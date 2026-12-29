# Survey 12: Kimes taken apart, levels without borders, and stacked structures

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Written 2026-12-22 at the owner's request ("dissect Kimes from pure maths, map it to our architecture; how to deal with weak and stacked levels; something like an FFT for groupings"). Three parts: **A** the anatomy of Kimes's method against ours, with one offline check; **B** when a level can be seen at all, and what to do when it has no clean border; **C** how to separate structures laid on top of each other.

How sources were read: **[source]** = the paper's own text was read (TeX source or full text); **[abstract]** = the abstract or a passage; **[resolved]** = the reference was confirmed in OpenAlex (title, authors, year, venue) but its content is described from memory; **[memory]** = not confirmed.

---

## A. Kimes et al. 2017 (SHC), piece by piece

Kimes, Liu, Hayes, Marron, *Statistical significance for hierarchical clustering*, Biometrics 2017, arXiv 1411.5259 **[source: TeX of sections 2 to 4, 7]**.

### A1. The method in maths
1. **Tree.** Ward linkage on squared Euclidean distance. Chosen because Ward "may be interpreted as characterizing clusters as single Gaussian distributions".
2. **Hypotheses at node j** (items under the node, N_j of them): H0: they come from **one Gaussian**; H1: they do not.
3. **Statistic.** Either the linkage value (Ward merge height), or the **2-means cluster index** of the tree's own split: CI = (SS₁ + SS₂) / TSS (within-half sum of squares over total).
4. **Luck data.** Fit one Gaussian to the node's items. Because Ward + Euclidean is unchanged by shifting and rotating, only the **eigenvalues** of the covariance are needed: simulate from N(0, diag(λ₁…λ_p)). For p > N, a factor model λ = signal + σ_b² with hard or soft thresholding (Huang et al. 2015).
5. **p-value.** Re-run the **whole Ward clustering** on each luck data set (so the selection effect is copied), compute the same statistic, and use the **Gaussian-fit p-value** (normal fitted to 100 luck values).
6. **Multiple testing.** Meinshausen (2008): test node j at α·(N_j−1)/(N−1); go down only where the parent passed. This controls the family-wise error rate.
7. **Smallest node tested:** N_min = 10.
8. **Theory.** Under H0 the p-value is uniform (exact level). Under two spherical Gaussians, Ward separates them at the root if (σ₂² − σ₁²)/n < μ² with μ² = ‖μ₁−μ₂‖²/p (Theorem 1, after Borysov, Hannig and Marron 2014), and then the p-value goes to 0 (Theorem 2).
9. **Their best variant** in simulations: SHC2 with the 2-means index ("SHC2₂").

### A2. Mapping to our A10 code (`code/a10/splits.py`)

| Kimes component | Ours | Same? |
|---|---|---|
| Ward on Euclidean | Ward on standardised features | Same |
| Statistic: CI = (SS₁+SS₂)/TSS | "spread" = h²/2 / total. Ward height h satisfies h²/2 = between-halves sum of squares, and total = TSS, so **spread = 1 − CI** | **Identical** (a checked identity, not an analogy) |
| Luck: Gaussian with the node's eigenvalues | `gauss` luck: normal draws times the node's singular values | Same (the "sample" eigenvalue method, which Huang et al. show is **conservative**, because the split itself inflates the first eigenvalue **[abstract + passage]**) |
| Re-cluster each luck data set | `top()` re-runs Ward on each | Same |
| Gaussian-fit p, 100 luck sets | norm.sf, B = 100 | Same |
| Meinshausen bar, parent must pass | Same bar, top-down | Same |
| N_min = 10 | SMALLEST = 10 | Same |
| — | **two more luck models**: flat, one-peak | Ours only |
| — | **width (gap) check**: closest pair across the split ≥ (1 + √(8/d)) × typical nearest distance | Ours only |
| — | **lasting ≥ 0.7**, kept half ≥ 5 items | Ours only (TBEST-like) |

**So our rule is Kimes's best variant plus three filters.** Nothing in Kimes is missing from ours. The question is what the filters do.

### A3. The key difference is the meaning of H1
Kimes's alternative is **"not one Gaussian"**. A ring, a curve, a skewed or heavy-tailed cloud are all "not one Gaussian", so Kimes calls them structure. Our working definition (research plan, 2026-12-22) wants **"a collection told apart from luck with a clear border"**. The filters are how our rule says "clear border".

### A4. Offline check: could a better luck model replace the filters? (no new runs)
`code/a10/offline_nulls.py` re-reads the saved round 4 to 8 results (`results/a10/kaggle-dev-splits-7*.json`) and scores five rules. Log: `results/a10/log-offline-nulls-dev.txt`.

| Rule | Empty data given a box (d = 2 / 5 / 10 / 22) | True boxes found (d = 2 / 5 / 10 / 22) |
|---|---|---|
| Kimes (Gaussian luck) | 35% / 31% / 30% / 31% | 79% / 89% / 89% / 93% |
| One-peak luck only | 22% / 23% / 22% / 25% | 70% / 84% / 85% / 89% |
| Flat luck only | 11% / 17% / 22% / 22% | 62% / 85% / 87% / 92% |
| Kimes and one-peak | 18% / 19% / 19% / 20% | 69% / 83% / 85% / 88% |
| **Round 8 (Kimes + width + lasting)** | **6.1% / 1.0% / 0.5% / 0.8%** | **77% / 88% / 89% / 93%** |

Which empty shapes fool which luck model (all feature counts): ring 330 of 352 (Kimes) / 246 (one-peak); curve 327 / 242; spiral 179 of 272 / 98; cross 70 of 272 / 190. Round, stretched, core-and-halo: almost never.

**What this shows:**
1. **On made-up data the filters cost almost nothing** (true boxes found within 2 points of Kimes) and cut false boxes from about 30% to about 1%. The rule is not "off balance" there.
2. **No luck model alone fixes it.** Rings, curves and spirals really are not one peak; they are shapes, not groups. Only a **border** measure separates "shape" from "group". So the width check is the component Kimes lacks, not a bolt-on.
3. **So why does Kimes beat us on frogs (13 to 4)?** Because frog species are "not one Gaussian" but **have no clear border**. Kimes and our rule answer **different questions**. On frogs, Kimes's extra finds are splits without borders, and some of them happen to follow species.

**Conclusion of part A:** the architecture is sound and comparable; it is Kimes plus a border requirement. The frog gap is not a tuning fault. It is the definition: **our rule finds bordered groups; real data often has levels as tendencies without borders.** We need a second, separate instrument for that (part B), not a looser rule.

Two smaller findings:
- Kimes Theorem 1 shows Ward is fragile when groups have **unequal spreads**: a big diffuse group can be split before a tight one is separated. Frog species differ in spread and size, which may add to the problem.
- Gao, Bien and Witten 2022 **[resolved]** give an exact "selective" test for the difference between two clusters found by hierarchical clustering, conditioning on how they were found. Kimes instead copies the selection by re-clustering luck data. Both handle the double use of the data; ours does it Kimes's way.

---

## B. Levels without clean borders, and when a level can be seen at all

### B1. Is it data scarcity or missing dimensions? The maths separates them
For two groups with means ±μ and noise of variance 1 per feature, n items and d features, ordinary PCA sees the split only if the signal ‖μ‖² is above about **√(d/n)**. This is the spiked-covariance phase transition: Baik, Ben Arous and Péché 2005 **[resolved]** (complex case; the real case is a later result **[memory]**). Banks, Moore, Vershynin, Verzelen and Xu 2018 **[resolved]** give information-theoretic limits for clustering of the same form. Kimes Theorem 1 gives the Ward version: μ² = ‖μ₁−μ₂‖²/p must beat the spread difference over n.

This splits the owner's question in two:
- **More items** (n up) lower the bar: an underpowered real level gets stronger as n grows.
- **More features help only if they carry signal.** Features that carry none raise the bar (d up). Adding dimensions is not free.

**A test that follows from this (new, cheap):** the **growth curve**. Subsample the data at 25%, 50%, 75% and 100%, and measure the level's strength against luck (z) at each. A real but underpowered level grows roughly like √n; a luck artefact does not grow. This tells "real but too few items" from "not there" without needing more data.

### B2. Measuring a level as a tendency, not as boxes
| Tool | What it gives | Needs labels? | Read |
|---|---|---|---|
| Variance share of a partition (between / total) against random partitions | How strongly a grouping orders the data, even with overlap (this is our regroup test, T3; Wiest 2026) | Yes, or a found partition | [source], earlier surveys |
| Prediction strength (Tibshirani & Walther 2005); stability (Lange et al. 2004) | Does a k-group cut repeat on new halves of the data? | No | [resolved] |
| Clusterability tests: dip test of unimodality (Hartigan & Hartigan 1985), dip-means (Kalogeratos & Likas 2012); review by Adolfsson, Ackerman & Brownstein 2019 | Is there more than one peak, along chosen directions? | No | [resolved] |
| Parametric-bootstrap likelihood ratio for mixtures | One vs two soft components | No | [memory] |
| Growth curve (B1) | Real but underpowered vs absent | No | new here |

**Proposed second instrument:** for each found cut, report **strength** (variance share, z against luck) and **repeatability** (prediction strength), next to the bordered-box answer. A level can then be "real tendency, no border", which is what the frogs show.

### B3. Working with scarce real data anyway
- **Borrow strength across branches** (partial pooling, as in the HBCL project): a weak level in each branch can be clear when branches are tested together. This is also the A11 idea, so cross-branch checks help detection, not only validation.
- **State the detection limit** (I15) with the √(d/n) formula as the first guess, checked by simulation.
- **Keep the honest third answer:** "not measurable here".

---

## C. Stacked structures: an FFT for groupings?

### C1. Why the FFT works, and what carries over
The Fourier transform separates stacked waves because (1) the signal is a **sum** of parts, (2) there is a fixed **basis** of independent ("orthogonal") pieces, and (3) each piece has a **scale** (frequency). Each part has a version for groupings:

| Fourier idea | Version for groupings | Sources |
|---|---|---|
| Signal = sum of waves | Data = sum of group effects from **several groupings** (ancestry + ecology + collection + noise): X ≈ Σ_k G_k M_k + E, where G_k is a membership matrix | Additive clustering (Shepard & Arabie 1979) **[resolved]**; latent features, Indian buffet process (Griffiths & Ghahramani 2011) **[resolved]**; crossed variance components [memory] |
| Basis on a line (sines) | Basis **on a tree**: Haar wavelets on a tree (Gavish, Nadler & Coifman 2010); treelets (Lee, Nadler & Wasserman 2008); on a phylogeny: phylogenetic eigenvector maps (Guénard, Legendre & Peres-Neto 2013) | **[resolved]** |
| Basis on a graph | Eigenvectors of a graph Laplacian = "graph frequencies" (Shuman et al. 2013); diffusion wavelets (Coifman & Maggioni 2006) | Shuman **[resolved]**; Coifman & Maggioni [memory, not found in OpenAlex] |
| Power spectrum (energy per frequency) | **Level spectrum**: share of the variance at each depth of the tree (from the Haar coefficients). Peaks = levels | New combination; Haar-on-tree is known |
| Scale = time of zoom | Diffusion time in Markov stability (survey 10) | survey 10 |
| Remove one frequency, look at the rest | **Peeling**: find a grouping, project it out, cluster what is left (non-redundant clustering, Cui, Fern & Dy 2007) | **[resolved]** |
| Different signals in different channels | Different groupings live in different **feature subsets**: biclustering (Madeira & Oliveira 2004), subspace clustering | **[resolved]** |

### C2. The honest limit
Fourier works because sines are **fixed in advance** and **orthogonal**. Groupings are **unknown** and usually **not orthogonal** (ancestry and diet are related). So there is no exact "FFT for groupings". The workable substitutes:
1. **Known candidate groupings** (domain labels): fit them together as a sum (variance components). This is exact and cheap, and it is the enrichment idea, I14.
2. **Unknown groupings:** peel (find, remove, repeat), or search feature subsets. These are approximate and need a luck model at every step.
3. **Level spectrum on one tree:** a quick summary of where variance lives by depth; peaks mark levels, flat means scale-free.

---

## D. What changes in our architecture (proposal, for the owner)

| # | Change | Why (from this survey) |
|---|---|---|
| 1 | Keep the box rule (Kimes + border). Name it the **bordered-level instrument** | A4: sound on made-up data; Kimes plus the border Kimes lacks |
| 2 | Add a **tendency instrument**: strength (variance share vs luck), repeatability (prediction strength), growth curve | B: frogs show levels without borders |
| 3 | Add a **detection limit** to every report (√(d/n) first guess, then simulation) | B1, I15 |
| 4 | Add **peeling** and **explain-by-known-labels** for stacked structures | C, I14 |
| 5 | Try the **level spectrum** (Haar on the Ward tree) as a cheap summary | C1 |
| 6 | Check Ward against **unequal spreads** | Kimes Theorem 1 |

Each is a development step with predictions written first; none changes a locked file or a pass mark.
