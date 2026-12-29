# Clustering plan after EX15

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Written 2026-12-23 by the session alone, with Firecrawl and OpenAlex. It builds on this morning's report, `Clustering plan for unknown group number.md`. EX15 was still running: nothing here uses its result.

## The answer in short
1. **Change what the judge practises on. This comes first.** Three separate studies trained on made-up data and tested on real tables. In all three, more varied practice data gave clearly better results on real tables. Nothing else we read has evidence this direct.
2. **We can start without anyone's permission.** The recipes are published, so we write our own made-up tables. ClusBench stays the better check, and still needs the owner's yes.
3. **Then better answers for tables, then better choosing.** On our nine real sets even a perfect choice gives plain accuracy .838 (AR .704).
4. **.85 on the nine real sets is unlikely by 2026-12-25.** It needs better answers and almost perfect choosing. That is our judgement, not a measured fact.

## Where we stand
| Collection | Best judge | Perfect choice from our list | So the problem is |
|---|---|---|---|
| Made-up, unseen families | AR .837 (EX14) | .951 | choosing |
| 32 development sets | AR .801 (EX5's pool); EX14 .745 | .964 for EX14's list | choosing |
| 9 real sets | plain accuracy .769, AR .614 (EX11) | plain accuracy .838, AR .704 | both |

## Finding 1: practice data decides what carries over
| Study | Practice on round or stretched clouds | Practice on varied data | Measured on |
|---|---|---|---|
| TabClustPFN 2601.21656, Table 7 | median AR .227 | **.385** with bent clouds added | real tables |
| ZEUS 2505.10704, Table 5 | mean AR .406 (with categories) | **.574** with bent clouds added | real tables |
| TabK 2611.28335, Table 2 | not tested alone | taking out any one of five kinds raises the error in the number of groups from 1.04 to between 1.70 and 3.56; long thin groups matter most | 50 real tables |

**Our gap:** of our ten families only `warp` bends its groups. It has 2 to 6 features and one sine wave. None has skewed columns together with useless ones, or columns with few values.

**Limits.** These are neural networks with thousands of practice sets; ours is a forest with about 1,500. The same direction is likely, the same size is not. Their real scores are still low.

A fourth system warns the same way: PoAC (2409.16218) has mean AR .70 on made-up sets like its practice data, and .22 on 22 real ones.

## Finding 2: other ways to look at a table
| Way | Evidence | Decision |
|---|---|---|
| Scale each column by its spread **inside** groups (pooled scaling; EDO) | EDO paper: one of the two usually beats equal spread, neither always; few data sets | try |
| Weight columns by how well they separate (SHARK 2508.07952) | with useless columns very strong on made-up data (.31 to .88 in one setting). Real, number told, AR: iris .72 to .89, glass .17 to .22, wine **.90 to .82**, yeast level | try, as an extra answer only |
| Fewer, bent directions first (2604.22099, 20 real sets) | hierarchical grouping gains from kernel PCA; k-means gains are not significant; mixtures do not gain | one try with hierarchical grouping |
| Shared-shape mixtures, Torque | from this morning's report | try |

All are **extra answers**. None may replace the present ones, because each loses somewhere.

## Finding 3: choosing
- **Repeatability works on curved shapes.** CARVE (2606.00327) groups two random parts of the data and asks if they agree. Rings: AR .97 to 1.00, silhouette .65 to .72. On round clouds silhouette is equal or better. That paper gave each shape a method that suits it, tried only 3 to 7 groups with 5 true, and used made-up data only.
- We rejected repeatability as a gate before (X12). Here it is one measure among many, and only for a short list, because it is slow.
- **Silhouette after weighting the columns** (FIR 2503.00379) agrees better with the truth when columns are useless: .59 to .92 at best, usually only .01 to .06. Cheap.
- **Comparing answers** as Bay's lab does: test `look51` is running, see card C36.
- **Confidence does not carry over by itself.** Papers on changed data find that confidence set on old data becomes unreliable. A "is this right?" gate must be set on families left out.

## Finding 4: what not to do
- No special training tricks for unseen data: DomainBed (2007.01434) found careful plain training as good. [abstract]
- No merging of answers now: EX6 did not gain, and the paper on weighting single groups (1605.05011) showed us no numbers in the parts we could read.
- No ready-made transformer: EX12 did not help.

## The plan
The live version, with thresholds, is in `docs/LOOP-REBUILD.md`, section "Plan after EX15". In order: close EX15; practice tables; new answers; choosing; whole system once; then the owner's direction (moving through the space, levels).

## What is not known
- Whether a forest gains from varied practice as the networks did. The first step tests exactly this.
- Whether made-up tables are enough without real-like ones such as ClusBench.
- Pooled scaling's own paper is closed: known here from its abstract and from the EDO paper.
- Two OpenAlex searches on scaling failed because the daily budget was used up; one on learned judges gave nothing new.

## Sources
| Source | Read |
|---|---|
| TabClustPFN 2601.21656; ZEUS 2505.10704; TabK 2611.28335 | data recipes and ablation tables [passages] |
| PoAC 2409.16218 | results, Tables 5 to 7 [passages] |
| CARVE 2606.00327 | method, Tables S2 to S9 [passages] |
| SHARK 2508.07952; FIR 2503.00379 | result tables [passages] |
| EDO transformation PMC9202178 | results, discussion [passages] |
| Dimension reduction study 2604.22099 | results [passages] |
| Locally weighted ensembles 1605.05011; AutoClustering review 2602.18348 | method and overview only [passages] |
| Pooled variable scaling, doi 10.1093/bioinformatics/btaa243; DomainBed 2007.01434; confidence under changed data 1906.02530, 2207.08977 | [abstract] |
