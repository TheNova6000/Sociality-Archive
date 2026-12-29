# C33. Better answers for real tables (component 2, the proposer)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Written 2026-12-23, while EX14 ran. Nothing built yet.

## 1. Why
On the nine real sets the best answer in our list, picked with the labels, reaches plain accuracy .838 on average; the goal is .85 ([error-classes.md](../error-classes.md)). So a perfect judge is not enough. Weakest ceilings: yeast, glass, digits, ecoli.

**What we offer now for clouds:** k-means, Ward, average link, spectral, and Gaussian mixtures of two kinds only: every group its own full shape (`full`, 15 features or fewer), or its own shape along the axes (`diag`). Three features or fewer are left as they are; more are each brought to equal spread.

## 2. Ways to do this job, from papers
| Way | Idea | Shown to work | Where it fails, or what is not shown | Read |
|---|---|---|---|---|
| **Mixtures with shared shapes** (mclust's families; `tied` in scikit-learn) | all groups share one full shape, only centres differ: far fewer numbers to learn | Scrucca & Raftery 2015, arXiv 1507.07114: Italian wines, shared shape: AR .949, 3 groups found without being told | their other sets prefer other families (crabs .48, voles .82 by default); four small sets only | [passages] |
| **Better starts for mixtures** | start from a hierarchical grouping of transformed data | same paper: scaled SVD start gives crabs .79 against .48, wines 1.00 against .95 | "performed the best in our experiments", few sets; same measurements can also get worse (voles .49 with one of the transformations) | [passages] |
| **Skewed groups:** skewed distributions, or transforming each group | groups need not be symmetric | Gallaugher et al. 2020, arXiv 2011.09152: AIS .85 to .92 | their four methods are "very similar if not identical" to each other. Iris .568, wine (13 variables) .45 to .47, bankruptcy 0. No plain Gaussian mixture in the tables read | [passages] |
| **Mixtures of t** (heavy tails) | outliers pull less | Hennig 2021, arXiv 2102.03645: best on 5 of 30 sets, k told | the author sees no significant difference from Gaussian mixtures and k-means | [passages]; the t paper itself (Andrews & McNicholas 2012): [abstract] |
| **Medoids** (clara) | centres are real points, distances not squared | same study: best on 4 of 30 | same | [passages] |
| **Weight the features** (rescaled k-means) | features that separate groups count more, for each group its own weight | de Amorim & Makarenkov 2021, arXiv 2012.00477, 18 real sets: often higher (iris .92 against .59, zoo .94 against .71) | the two settings were **"supplied with good values"**, as I read it chosen with the labels: ceilings, not results. Finding good settings without labels is left open for real data | [passages] |
| **Other scaling** | range instead of equal spread | same paper: k-means, told k: equal spread is best on only 4 of 18 | differences are small on most sets | [passages] |

## 3. The check question: is this the right component?
Yes for the real sets, no for the other two collections: on made-up data the ceiling is above .90 and choosing fails (EX11, EX13). **More answers also make the judge's work harder**, so each new kind must earn its place.

## 4. Choice for the first try, and why
1. **Shared-shape mixtures (`tied`).** One word in scikit-learn, explained in a minute, and the clearest published gain on a table. We never offered it.
2. **Medoids or mixtures of t** second: published evidence says "sometimes best", not "better".
3. **Not now:** skewed mixtures (many numbers to learn, little difference seen), feature weights (no way to set them without labels yet).

**Added 2026-12-23 10:05 from the deep research (`reports/Clustering plan for unknown group number.md`).** Torque comes second, before medoids: on 48 real tasks, number not told, it is best on more tasks than any other of 11 methods with cosine distance, but averages only .507 plain accuracy (k-means + silhouette .554), and AR .225 on 11 other real sets. So it is a candidate extra answer, never the only one. [passages]. Practice tables: ClusBench (arXiv 2606.10673), our nine sets and near copies excluded.

**Added 2026-12-23 14:08 from the second report (`reports/Clustering plan after EX15.md`).** Three more kinds, all as extra answers: **pooled scaling** (each column divided by its spread inside groups), **column weights without any setting** (SHARK, arXiv 2508.07952, so the objection in number 3 above no longer holds; number told, AR: iris .72 to .89, glass .17 to .22, wine .90 down to .82), **kernel PCA before hierarchical grouping** (arXiv 2604.22099). [passages], pooled scaling itself [abstract]. Until the owner decides about ClusBench they are tested on the made-up tables of card C37.

## 4b. Exact recipes, and what is built (14:38, `code/ex/answers3.py`; for plan step 2, no experiment opened)
| Kind | Recipe | Read |
|---|---|---|
| `weights` (SHARK) | k-means; after each round a column's weight = 1 / its squared spread inside the groups, weights add to 1; repeat until no point moves | arXiv 2508.07952, algorithm 1 and formulas 6, 7 [passages] |
| `kernel` | kernel PCA with rbf, gamma = 1 / number of columns, max(k-1, 2) directions, then Ward. Their linkage and distance were picked by silhouette; ours is Ward only | arXiv 2604.22099, 3.2.2, 3.3.2, tables 3 and 5 [passages] |
| `tied` | one shared shape, best fit of five starts | below |
| `torque`, `torcos` | card C34 | C34 |

- **Pooled scaling is dropped as a kind of its own:** dividing each column by its spread inside the groups is exactly what `weights` does, repeated until it settles [our own derivation; pooled scaling's paper itself known from its abstract, its first guess of the groups may differ].
- **Trap in `weights`:** a column with few values can have spread 0 inside every group and take all the weight. So the spread is never let below 1/1000 of the column's whole spread (our own number). Toy check, 2 real and 12 useless columns: AR .97, k-means .45.
- **Trap in `tied`: the start.** With scikit-learn's usual start, 4 of 10 easy toy sets with long groups got stuck (AR about .4 instead of 1). Random starts were worse. Five starts (k-means and Ward, on the data and on the data made round, Ward on it half round), best fit kept: .80 against .55 on 20 fresh hard toy sets, .898 against .898 on 20 easier ones. The idea of such starts is from arXiv 1507.07114, section 2.
- **Do the `full` mixtures already in our list get stuck too?** Sometimes: see 4d.

## 4c. First look, 14:56 (36 made-up tables with several groups, design seed 7777; explains, claims nothing)
Rise of the best possible AR when one kind is added. Best with today's list: .814.

| Kind | Rise (95%) | Time per set |
|---|---|---|
| weights | +.0047 (0 to .0108) | 1.8 s |
| kernel | +.0021 (0 to .0063) | 2.7 s |
| tied | +.0007 (0 to .0019) | 9.0 s |
| torque, torcos | 0 | .1 s |
| all together | +.0048 (.0002 to .0108) | |

- **On these tables the list we have is nearly as good as the longer one.** The plan asks for +.01 per kind; only `weights` could still reach it.
- It does not say the same for real tables: these are our own makers, and the older methods may suit them.
- `tied` costs most and gives almost nothing here, although it is the one with the best published gain on a real table (wine).

## 4d. Better starts for the mixtures we already have (16:04, `code/ex/look53.py`; 28 practice sets, up to 15 features and 1,500 points, design seed; explains, claims nothing)
| `full` mixtures, five starts minus the usual start | AR (95%) |
|---|---|
| at the true number of groups | +.037 (-.019 to +.104) |
| best over all numbers | +.026 (-.012 to +.078) |
| **best of the whole list, when added** | **+.011 (+.003 to +.020)** |

- **More than all four new kinds together (.005, other sets).** Better on long, overlap, skewed; worse on tails, where the best fit is not the best grouping. So: add it, do not replace the old one.
- Slow: 4 to 25 s per set on the laptop. Starts to be cut, or fewer numbers of groups tried, before any large run.
- **EX18 therefore tests `full` with five starts first**, then `weights` and `kernel`.

**Second look, 16:56 (`code/ex/look54.py`, 35 fresh practice sets, seed 7778): the gain halves.** Best of the whole list +.0048 (+.0004 to +.0110), not +.011. A faster version (8 rounds from each start, only the best goes on, at most 12 groups, at most 1,500 points) gives the same +.0048 in 3.2 s instead of 12.2 s. So better starts are about as useful as the new kinds of 4c, not twice as useful. EX18 asks +.01 per kind; **none has shown that so far.**

## 4e. Is this the next thing to do? (20:56, from `look60.py`, `look61.py`)
On made-up tables a missing good answer costs .128, choosing costs .318; on shapes .049 and .099. And no kind of 4c or 4d has shown the +.01 the plan asks for. **So EX18 as planned will probably not pass on made-up data**, and its real purpose, the nine real sets, needs other real tables (ClusBench, the owner's decision). Whether EX18 stays next is decided after EX17 and look59; thresholds unchanged.

## 5. How to test it without fooling ourselves
- **The nine real sets may not choose.** They have been looked at closely. They get one look at the end.
- Made-up families are clouds and shapes made by us; a gain there says little about real tables.
- So practice needs **other real tables**, public, downloaded by Kaggle. Using new real data is the owner's decision (LAB-RULES §11). **Asked on 2026-12-23; nothing is downloaded before the answer.**
- Measure: rise of the best possible answer (AR and plain accuracy) per kind of answer added, over all practice tables, with a 95% interval.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
