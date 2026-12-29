# C31. Cut fine, then join: pieces of a mixture or of k-means joined into groups (research card, 2026-12-23 04:37)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

**Component:** number of groups and proposer. **State:** research, no plan, nothing built. Prepared while EX11 runs; the experiment opens only after EX11 and EX12 are closed.

**Why this one:** a mixture with BIC says far too many groups on shapes (32 sets, EX6 and A12: mk2 60 for 2, chameleon_t5 43 for 6, ring 19 for 2), but it is our best free answer on graph (.86) and mk3 (.88). Its pieces may be right and only need joining.

## Sources and how each was read
| Source | How read |
|---|---|
| Baudry, Raftery, Celeux, Lo & Gottardo 2010, *J. Comput. Graph. Stat.*, PMC2953822 | [sections 2 to 4.4] |
| Almodóvar-Rivera & Maitra, **KNOB-SynC**, arXiv 1805.09505 | [method, results tables VIII and IX, discussion of the 2-D results; proofs and data preparation not read] |
| Hennig 2010, *Adv. Data Anal. Classif.* 4, 3-34 | [abstract; and the manual of `fpc::mergenormals`, which carries out all its methods] |
| Vardakas et al. 2023, UniForCE, arXiv 2312.11323 | [method, settings and discussion; results table not read] |
| ISO-SPLIT, arXiv 1508.04841 | [parts, see the research log] |

## 1. Who has built this?
All start with many pieces and join; they differ in **which pair** and **when to stop**.

| Method | Pieces | Join the pair that ... | Stop |
|---|---|---|---|
| Baudry et al. | mixture, number by BIC | removes most uncertainty about membership (entropy) | bend in the entropy curve, or the number given by ICL; the authors say this is **not** a formal test |
| DEMP (Hennig) | mixture | is most often confused with each other | a fixed bar |
| Ridgeline (Hennig) | mixture | has one hump along the line of highest density | when no pair has |
| UniForCE | k-means, 50 | has one hump on the line through both centres (dip test) | when no pair has |
| **KNOB-SynC** | k-means, number by the jump statistic, up to max(√n, 50) | overlaps most, measured from the **real distances of points to their centres**, not from a normal curve; several pairs at once | when the total overlap stops falling |

**Hennig's warning:** the data alone cannot say which parts belong together; every rule brings its own idea of a group.

## 2. Results they report (number of groups not told; AR)
KNOB-SynC against 13 methods, their data, their preparation, their own method:

| | KNOB-SynC mean AR (computed by us from their tables) |
|---|---|
| 13 two-dimensional shape sets | 0.91 (lowest .55, "Path-based") |
| 10 real tables (their artificial Simplex set left out) | 0.69 |

On sets we also use: wine .92, E. coli .72, yeast .22. Our k-means with silhouette: .90, .70, .12 ([research log](../research-log.md)); **so the gain on these three is small except on yeast.** Preparation and versions may differ.
Joining mixture parts by entropy (MMC) or DEMP is much weaker in the same tables (for example Bullseye .15 and .21, KNOB-SynC 1.0).

**Weak spots seen in their tables:** the number of groups is often too high while AR stays high, because small crumbs are left (Compound 19 for 6, Half-ringed 16 for 2, Path-based 21 for 3).

## 3. What we already tried
- **UniForCE has been tested by us** (card [C24](C24-is-anything-left-to-split.md), 80 made-up sets of 600 to 1,000 points): its own answer right on 24 of 80. With so few points there are only 10 to 18 pieces. 15 of the 32 sets have under 1,250 points. The method map wrongly called it "not tried"; corrected.
- EX4 to EX9 split from the top with luck tests; joining from the bottom by overlap has not been run.

## 4. The check question: right piece?
- **For:** answers "how many" and "which shape" together; every join is recorded, so the order of joins is a tree and may give levels.
- **Against:** s3 and s4 overlap truly: overlap joins them, so no help there. Two touching groups joined by a dense bridge will be joined.
- **"No groups":** one round cloud cut into pieces overlaps everywhere and should join back into one. *Not shown in their tables: no set with one group.* This must be a test case.
- The jump statistic can itself fail; EX11's list of answers already holds k-means with many numbers.

## 5. What a first plan should hold (not a pre-registration)
1. KNOB-SynC written by us from the paper, checked on Aggregation-like made-up shapes and on empty sets.
2. The same joining on mixture pieces, since pieces with their own direction fit long groups with fewer pieces.
3. First on fresh made-up data, one look at the 32 and the 9 real sets.
4. As **proposer** for the learned judge, and alone.

## 6. Added 2026-12-23 04:58, from the paper's source text and a first build
- **Correction to section 1:** the joining bar κ is not free of choice: six values are tried and the one with the smallest final overlap is kept. Data with more than 10 features are first turned into kernel components.
- Overlap of joined groups: [1 − mean H(distance to the nearest centre of the other)] **to the power of the number of pieces**. Large groups therefore look separate and stop growing. Seen in our build: one round cloud ends as 5 groups.
- **What "one group" is, the paper does not define:** the total overlap needs at least two groups.
- Their package (SynClustR) is GPL; not opened beyond its description, nothing copied.

## 7. Added 2026-12-23 05:20: second version, practice data only
A tree over the pieces holds a good answer more often than Ward (best cut with labels .875 against .827), but joining the same pieces by plain distance already gives .861. Without labels the number rule fails (.52, HDBSCAN .57). Details in the [log](../experiment-log-ex.md), number 13. **Use: proposer for the learned judge.** Open: finer pieces for thin shapes; a learned "same group?" for each edge (card C29), since the usual overlap differs between data sets.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX13 | Paper's version and our second version, alone and as proposers | Fresh made-up data .492 and .530 (HDBSCAN .639); 32 sets .458, .408; 9 real sets .222, .200; raises the best possible answer by .003 | Not adopted. The tree is good (.903 with the right cut), the rule for the cut is not. The authors' scores were not reproduced |
