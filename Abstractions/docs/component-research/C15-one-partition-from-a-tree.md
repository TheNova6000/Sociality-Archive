# C15. Turning a tree into one partition, and scoring on the field's battery without k (research card, 2026-12-22 13:16)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Tag: [experiment]. Needed because the benchmark (survey 13, T1) scores **one flat partition**, while our system outputs a tree of kept groups. Serves experiment [A12](../../experiments/A12-benchmark-battery/PREREGISTRATION.md).

## Sources and how each was read
| Source | How read |
|---|---|
| Gagolewski, Cena, Bartoszuk & Brzozowski, "Clustering with minimum spanning trees: how good can it be?", J. Classification, doi 10.1007/s00357-024-09483-1 | [passages: §3.1, Table 2, §3.4, Table 4, §4] |
| Gagolewski, "Lumbermark", arXiv 2604.07143 (2026) | [passages: abstract, introduction list a) to e), §4.4, Table 3, conclusion] |
| hdbscan documentation, "How HDBSCAN works" (method: Campello, Moulavi & Sander 2013, doi 10.1007/978-3-642-37456-2_14) | [passages: cluster extraction, through a page summary]; the 2013 paper itself [title only] |
| Campello et al. 2013, "optimal extraction of clusters from hierarchies", doi 10.1007/s10618-013-0311-4 | [title only] |
| Langfelder, Zhang & Horvath 2007, Dynamic Tree Cut, doi 10.1093/bioinformatics/btm563 | [abstract] |
| Zameni et al. 2026, code for "Where to Cut the Dendrogram? A Neutral Comparison of Stopping Rules, Including the Case of No Cluster Structure", doi 10.5281/zenodo.24135010 | [abstract]. The archive could not be downloaded; the article was not found on OpenAlex. **To read: it asks almost our question** |
| Published partitions, github.com/gagolews/clustering-results-v1 (AGPL-3) | READMEs and the writing code [passages] |

## 1. Same component elsewhere
- **HDBSCAN** picks non-overlapping groups from its tree by total stability (excess of mass), bottom-up: keep a parent if its own stability beats the sum of its children's.
- **Dynamic Tree Cut** cuts branches by their shape instead of at one height.
- Neither uses a luck test per split; ours does.

## 2. Different components for the same job
| Way | What it does | For us |
|---|---|---|
| **Leaves** (chosen) | Each item gets its deepest kept group | The system's own claim: every split that beat luck is used. No new parameter |
| Top cut | Only the first split's groups | Reported as a second view of the same tree |
| Excess of mass | Choose per branch by stability | A new mechanism with its own choices; a later experiment if over-splitting dominates |
| Best cut by the labels | An oracle | Used only to trace errors, never as our score |

## 3. Proven implementations: what the field reaches on this battery
**All methods below are told k.** From Table 4 of the 2024 paper:

| Method (told k) | 61 sets: AR < .8 / AR ≥ .95 / median / mean | 25 third-party: the same |
|---|---|---|
| **Genie, G = 0.3** | 18 / 35 / .99 / .85 | 7 / 12 / .94 / .85 |
| Ward (our tree builder) | not copied: this part of the table did not extract cleanly | 13 solved < .8, 6 ≥ .95 |

- In 2026 **Lumbermark** (told k) beats Genie slightly on average on most batteries, WUT included (relative mean AR 1 against .92).
- Ward's relative mean AR in the 2026 table: FCPS .60, Graves .35, Other .64, SIPU .80, WUT .53. **Our builder, even when told k, is far below the leaders on shapes.**
- **Correction to survey 13:** its "mean .97, 53 of 61 solved" row is the *oracle* over all methods. The best real single method solves 35 of 61.
- No published score **without k** was found on this battery (one web search, 13:13; "not found" is not "does not exist"). The Lumbermark paper (§1 a) names the split between methods given k and methods that guess it.

## 4. The check question: is this the right component?
Reading out the leaves is right for a first baseline because it adds nothing. The battery will probably show that the **tree builder (C2)** matters more than the read-out: a partition can only be found if some node of the tree holds each group. A12 measures exactly that (the tree's ceiling) before anything is changed.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| A12 | v1.3 leaves on the 32 development sets | 2 of 32 solved, mean AR .32; Ward tree holds the answer on 13 of 32 sets, some linkage tree on 28 | As expected here, the builder matters more than the read-out (13 failures); but 7 more come from stopping early |
