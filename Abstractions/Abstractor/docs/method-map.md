# Map of clustering methods: seen, read, unseen

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Made 2026-12-23 04:10; the owner asked for every branch of the field, and how many we had seen. Update the status when a branch is tested.

**How counted.** There is no official list: surveys use from 5 to about 10 large classes. This map is finer, because each branch here has a different **idea of what a group is**. The cut is ours, so the numbers depend on it. New methods appear every month; it is broad, not complete.
**Status** comes from searching our own files (`docs/`, `code/`), not from memory. *Tested* = we ran at least one method of the branch on data; it does not mean every method in it. *Only read* = named in our notes, sometimes in one line. *Unseen* = not in our notes before today, apart from single passing mentions (fuzzy in C4, BIRCH in survey 13).

| Status | Branches |
|---|---|
| Tested | 11 |
| Tested once (EX11, EX12) | 2 |
| Only read, never run | 19 |
| Unseen | 25 |
| **All** | **57** |

## A. Centres and shapes
| Branch | Status | What we used or read | Not tried yet | Its idea |
|---|---|---|---|---|
| Centres (k-means family) | tested | k-means, everywhere; gap statistic | k-medoids, X-means, G-means, PG-means, Dip-means, SubKmeans | each group is a point plus a spread |
| Mixtures of distributions | tested | Gaussian mixtures with BIC; mixtures for yes/no data (R4) | skewed and heavy-tailed mixtures; **joining overlapping parts** into one group (KNOB-SynC, C31: **tested in EX13, our own version, not adopted**) | each group is a cloud with its own shape |
| Bayesian, number of groups left open | only read | nested CRP and HDP, survey 10 | Dirichlet process, mixtures of finite mixtures, mixture of mixtures | a whole distribution over answers, so we know how unsure we are |
| Soft and uncertain membership | **unseen** | nothing | fuzzy c-means, possibilistic, **evidential** (belief functions) | a point may say "both", "neither" or "I do not know" |
| Matrix factorisation | **unseen** | nothing | NMF, symmetric NMF, archetypal analysis | groups are parts that add up; close kin of k-means and spectral |

## B. Trees
| Branch | Status | What we used or read | Not tried yet | Its idea |
|---|---|---|---|---|
| Linkage trees | tested | Ward, average, single, complete | DIANA (top down) | all levels at once |
| Spanning-tree methods | tested | Lumbermark (EX2 to EX9) | Genie itself, only read | follow the shape, watch the sizes |
| Trees by a cost, curved space | only read | Chami et al. 2020, survey 4 | Dasgupta cost, HypHC | a tree can be trained by going downhill |
| Convex clustering | **unseen** | nothing | cluster path (sum of norms) | one knob from "all alone" to "all one"; one best answer for each setting |

## C. Density and topology
| Branch | Status | What we used or read | Not tried yet | Its idea |
|---|---|---|---|---|
| Density with a threshold | tested | HDBSCAN | DBSCAN, OPTICS, **density peaks**, multi-density DBSCAN | groups are crowded places, the rest is noise |
| Hills and persistence | tested | AuToMATo (EX10) | mean shift, ToMATo by hand | a group is a hill high enough to be real |
| Grid and summary methods | **unseen** | nothing | CLIQUE, STING, BIRCH (named once in survey 13) | count in boxes; fast for very big data |
| Isolation and distribution kernels | **unseen** | nothing | **psKC**, kernel k-means, isolation kernel | similarity that adapts to local crowding |

## D. Graphs
| Branch | Status | What we used or read | Not tried yet | Its idea |
|---|---|---|---|---|
| Spectral | tested | kNN graph + eigengap (X90 to X92) | self-tuning; **path distances** (read, C29) | cut the graph where little flows |
| Communities by modularity | tested | Louvain, only on zoo and controls (R7) | Leiden, on the 32 sets | more links inside than chance gives |
| Block models | only read | Peixoto 2014, abstract, surveys 9 and 10 | **nested block model** | levels, and a guard against noise, in one method |
| Random walks and flow | only read | Markov stability, surveys 2, 10, 11 | map equation (Infomap), Markov clustering (MCL) | time of walking = zoom |
| Signed pairs: agree or disagree | **unseen** | nothing | correlation clustering, multicut | number of groups falls out of the pairs; fits C29 exactly |
| Games and message passing | **unseen** | nothing | dominant sets, affinity propagation | points vote or compete; groups peel off one by one |

## E. Physics and motion
| Branch | Status | What we used or read | Not tried yet | Its idea |
|---|---|---|---|---|
| Annealing | tested | early trees, A09 (`dev3_anneal.py`) | - | temperature = zoom; splits are phase changes |
| Magnets (Potts) | tested once | look72: as a measure for the judge, good on shapes | **superparamagnetic clustering** | heat it: groups that stay aligned over a range of heat are real |
| Gravity and quantum | only read | Torque: results in two independent comparisons (report, 2026-12-23) | **Torque Clustering**, quantum clustering | merge unless both are heavy and far apart |
| Synchronising | **unseen** | nothing | Sync, Kuramoto models | groups are what starts to swing together |
| Diffusion condensation | **unseen** | nothing | **diffusion condensation** | let the points flow together and record every level |

## F. Information and statistics
| Branch | Status | What we used or read | Not tried yet | Its idea |
|---|---|---|---|---|
| Tests: is this split real? | tested | SigClust and Kimes; dip test; our own core; UniForCE (card C24: right on 24 of 80 small made-up sets, dropped) | **ISO-SPLIT**, SkinnyDip | a split must beat luck |
| Shortest description (MDL) | only read | Rissanen 1978, survey 1 | MDL for mixtures and trees | a group must pay for itself |
| Information bottleneck | only read | Slonim & Tishby 1999, survey 1 | Still & Bialek: the size of the data limits how many groups can be seen | keep only what tells you something |

## G. Many features, many views
| Branch | Status | What we used or read | Not tried yet | Its idea |
|---|---|---|---|---|
| Subspace and two-way | only read | one line in survey 12 | PROCLUS, sparse subspace clustering, biclustering | different groups live in different features |
| Several answers at once | **unseen** | nothing | NR-Kmeans, AutoNR, orthogonal clusterings | one data set, more than one true grouping |
| Several sources (multi-view) | **unseen** | nothing | multi-view clustering | the same items seen in different ways: our "branches" |
| Transport distances | **unseen** | nothing | Wasserstein barycentres | compare whole clouds, not points |

## H. Combining and learning
| Branch | Status | What we used or read | Not tried yet | Its idea |
|---|---|---|---|---|
| Consensus of many answers | tested | EX6 | weighted consensus | what most answers agree on |
| A learned judge | tested once | EX11: .819 left-out, .747 on the 32 sets, not adopted | PoAC, ML2DAC, AutoClust, all read | learn from data with known answers |
| Transformers trained on made-up data | running / ready | EX12, ready | TabClustPFN, TabK; ZEUS, DAC | learn the whole job |
| Learned "same group?" on a graph | only read | Hi-LANDER, card C29 | - | join step by step |
| Deep clustering | only read | case study | DEC, VaDE, DipDECK, SHADE, contrastive | learn new features and groups together |
| Parameter-free joining | **unseen** | nothing | FINCH, robust continuous clustering, SCMax | join first neighbours, repeat |
| Neural maps | **unseen** | nothing | self-organising map, growing neural gas | a net that lays itself over the data |
| Evolution and swarms | **unseen** | nothing | genetic, particle swarm | search, not a new idea of a group |

## I. Special data and help
| Branch | Status | What we used or read | Not tried yet | Its idea |
|---|---|---|---|---|
| Text and language models | only read | survey 2 | LLM-guided clustering | meaning from outside the data |
| Time series and events | only read | Hawkes, survey 2 | time-series clustering, mixtures of Hawkes processes | order and timing matter: news |
| With hints from a person | **unseen** | nothing | constrained, semi-supervised, active | a few "same" or "different" answers |
| Groups that explain themselves | **unseen** | nothing | interpretable (rule and tree) clustering | each group has a readable rule |

## J. Geometry and motion in high-dimensional space (added after the owner's remark: "navigating the whole space")
| Branch | Status | What we used or read | Not tried yet | Its idea |
|---|---|---|---|---|
| Averaging over all cuts of a tree | only read | HBCL's own code and maths, card C30 | **Bayesian hierarchical clustering**, rose trees, sums over all trees; **Bayesian Blocks** as its node model | every way to cut the tree is weighed at once |
| Attention as motion | only read | case study, arXiv 2512.01868, 2312.10794 | run attention with no training as a clustering method | points attract each other and flow into groups; sharpness = zoom |
| Associative memory (Hopfield) | **unseen** | nothing | **ClAM** (arXiv 2306.03209) | groups are valleys of an energy; each point rolls into one |
| Noise as zoom (scale space, diffusion models) | only read | scale space, survey 10 | "speciation" (arXiv 2611.39479) | add noise: groups melt together one after another, and the moments of melting are levels |
| Geometry shaped by density | **unseen** | nothing | **Fermat distances** (arXiv 2307.05750), geodesics | bend space so that crowded roads are short |
| Spectrum against noise (random matrices) | only read | named in C4 and survey 9 | eigenvalues outside the noise band as a count of groups | how many directions are more than luck |
| Exact optimisation | **unseen** | nothing | semidefinite k-means | a relaxed problem whose best answer can be proved |
| Moments and tensors | **unseen** | nothing | tensor decomposition of mixtures | read the groups from averages of products |
| Rules a method must obey | only read | Kleinberg, surveys 1 to 3 | functorial clustering, Persistable (arXiv 2005.09048) | which methods are possible at all; stable under small changes |
| Coarse-graining (renormalisation) | only read | surveys 2, 3, 9 | as a clustering method on points | average, rescale, repeat; what survives is a level |
| Causal states | only read | survey 11 | for event sequences | same group = same future |
| Distance by compression | **unseen** | nothing | normalised compression distance (arXiv cs/0312044) | alike = one helps to compress the other; any data type |
| Very long random codes | **unseen** | nothing | hyperdimensional clustering | groups are sums of codes; weaker for many groups by one source |
| Groups that change over time | **unseen** | nothing | stream clustering (DenStream), forgetting as in Bay's memory | old evidence fades |

## Where we searched, and where not yet
| Place | State |
|---|---|
| Web search, about 45 searches in this loop | done, mostly summaries |
| Papers opened: Bayesian hierarchical clustering, UniForCE, ClAM, speciation, k-d switching, TabClustPFN, TabK, Hi-LANDER, path distances, and others in the [research log](../../docs/research-log.md) | parts read, none complete |
| Software lists: ClustPy (read); scikit-learn (known) | **R packages (CRAN "Cluster" task view), Julia, ELKI: not looked at** |
| Gagolewski's published results on the 32 development sets | used since A12; read again for our failures, see the [research log](../../docs/research-log.md) |
| Citation chains (who cites the best papers) | **not done**; best way to find what we cannot name |
| Fields with their own names for clustering: astronomy (halo finders), particle physics (jets), neuroscience (spike sorting), genetics (single cell), ecology, linguistics, image segmentation, sociology | astronomy, spike sorting and particle physics: one search each (ISO-SPLIT, Bayesian Blocks, object condensation); **the rest not searched** |
| Books and older work before 1990 (numerical taxonomy) | **not searched** |
| Papers not in English | **not searched** |

**So the map is broad, not finished.** It grows when a row above is done.

## What we adopted
- **In our system now:** linkage trees (the first version), tests against luck (the core), spanning trees with HDBSCAN and mixtures (EX5's pool, .801 on the 32 sets).
- **Tested and not adopted:** consensus (EX6), AuToMATo as proposer (EX10; still a candidate for "no groups"), spectral as the only answer (X90).

## Which unseen or unrun branches first
**Order changed 2026-12-23 10:05 by the deep research (`reports/Clustering plan for unknown group number.md`):** (1) shared-shape mixtures, (2) Torque, straight and cosine distance, (3) medoids or mixtures of t, all as extra answers for the judge; then (4) sums over all tree cuts, (5) attention without training, (6) psKC, (7) Potts, block model, condensation. Torque: good on 48 table tasks (best on more tasks than any other method with cosine distance), mean AR only .225 on 11 other real sets. The table below is the older order, kept for its reasons.

Chosen for our known failures ([error-classes.md](../../docs/error-classes.md)) and for levels. **These are guesses from abstracts and search summaries; each needs its card (rule 1b) before anything is built.**

| Order | Method | Aimed at | Why | Warning |
|---|---|---|---|---|
| 1 (tested, EX13: not adopted) | **Cut fine, then join by overlap: KNOB-SynC** (arXiv 1805.09505, card C31) | number of groups, shapes, real tables | not told k: mean AR 0.91 on 13 shape sets and 0.69 on 10 real tables, in the authors' own tests | their own comparison; no set with one group; does not help s3 and s4 |
| 1b | **Averaging over all cuts of a tree** (card C30) | number of groups, "no groups", levels | same recursion as the owner's HBCL; uses the trees we have | needs a model of "one group" that allows shapes |
| 2 | **Superparamagnetic clustering** (Blatt et al. 1996) | levels | temperature is the zoom, and stable ranges of it are the levels | slow (random simulation); old |
| 3 | **Torque Clustering** (Yang & Lin, TPAMI 2025; arXiv 2004.13160) | number of groups, noise | no settings; "merge unless both heavy and far" is easy to test | strong claims in press texts; results not read |
| 4 | **psKC** (arXiv 2002.05815) | shapes with uneven density | similarity adapts to crowding; time grows with n | has settings of its own |
| 5 | **Nested block model** (arXiv 1310.4377) | levels, "no groups" | whole hierarchy with a guard against noise | works on graphs; a kNN graph is not random links; needs a package, Kaggle only |
| 6 | **Diffusion condensation** (arXiv 1907.04463) | levels | records every level while points flow together | which level is real is left open |
| 7 | **Joining mixture parts** by entropy or confusion (card C31) | overlap and odd shapes | keeps mixtures, repairs their over-cutting | much weaker than KNOB-SynC in that paper's tables |

**Not first:** evolution and swarms (a way to search, no new idea of a group), grids (speed), deep clustering (no clear gain on tables in CLUBench), convex clustering (proved to fail on nearby balls, Dunlap 2024).

## Sources for this map
All by search summary unless said otherwise, 2026-12-23. Summaries are leads, not proof.
- **Lists:** survey rs-8771280 (preprint; headings read: hierarchical, fuzzy, subspace, model, graph, density, search-based, time series); ClustPy README (read through a page reader); interpretable clustering arXiv 2409.00743; categorical data arXiv 2408.17244.
- **Deep:** Zhou et al., *ACM Computing Surveys* 57(3); Lu et al. arXiv 2406.19602; Leiber arXiv 2504.02087.
- **Bayesian and mixtures:** arXiv 2303.17182; mixture of mixtures arXiv 1502.06449; merging PMC8622449.
- **Graphs:** Markov stability arXiv 1109.5593; nested block model arXiv 1310.4377; dominant sets and correlation clustering (several).
- **Added 2026-12-24 00:35:** heat as a measure for the judge (Rose 1990; Srivastava 1811.00102) tested in look71, no gain (card C39). Potts still unseen.
- **Physics:** Potts, NIPS 1995 and *PRL* 76, 3251; quantum arXiv physics/0107063; synchronising arXiv 1411.0189; diffusion condensation arXiv 1907.04463, 2203.14860.
- **Information:** Still & Bialek arXiv physics/0303011; Strouse & Schwab arXiv 1712.09657.
- **Others:** convex arXiv 2507.09077; NMF arXiv 1507.03194; evidential, HAL hal-01397990; consensus arXiv 1910.02433; subspace arXiv 1009.0384, 2103.10656; HypHC arXiv 2010.00402; FINCH arXiv 1902.11266; SCMax arXiv 2511.09211; time series arXiv 2412.20582; Hawkes mixtures arXiv 1701.09177; LLM benchmark CEUR-WS 4323 (classical methods match or beat the LLM-guided ones there).
- **Named from general knowledge, no source looked up yet:** affinity propagation, self-organising maps, growing neural gas, multi-view, constrained, robust continuous clustering, density peaks, OPTICS, grid methods, transport clustering.

**Added 2026-12-23 21:17:** learning the number of groups from made-up data: Zalay 2020 (order of merges in a tree, PLoS ONE 0227788) and Cluster-PFN (arXiv 2510.24318), read in passages, not tested; HAWKS (arXiv 2102.06940), made-up sets evolved to be hard, only read. Simple picking rules without labels: 18 tested in look58, none beats the learned judge. Card [C38](../../docs/component-research/C38-one-new-plan.md), section 2.
