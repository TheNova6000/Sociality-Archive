# Clustering plan for unknown group number

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Written 2026-12-23 10:05 by the session alone (no helpers), with Firecrawl and OpenAlex. Development figures only. How each source was read is in the last table.

## The answer in short
1. **Our real weakness on tables is what we practise on.** Our judge learns only from shapes we made up. ClusBench (2026) offers about 2,780 sets modelled on real tables. Using it is the biggest change in the plan, and **needs the owner's yes**.
2. **.85 accuracy on real tables in general is not supported by anything read.** On 48 real tasks, number of groups not told, the best of 11 methods averages .57. Picking the best method per task with the labels gives .71. Our nine sets are easier; our judge has .769 there.
3. **No single method wins everywhere.** Many answers plus a judge is still the right design, but published learned judges gain little on real data.
4. **Torque Clustering moves up, with a warning:** good on 48 tables, very poor on 11 other real sets.

## What our own experiments say
| Fact | Evidence |
|---|---|
| Good answers are in the list; choosing fails | made-up data: EX11, EX13 |
| On the nine real sets even a perfect choice misses .85 | ceiling .838 plain accuracy; EX11 judge .769 (AR .614) |
| Joining small pieces, merging answers and two ready-made transformers did not help | EX13, EX6, EX12 |
| A straight measure is wrong on thin shapes, a path measure is wrong on touching clouds | practice for EX14; EX14 tests using both |

## What others found
### Choosing the number of groups (Leiber et al., 2026-12-18)
About 45 ways compared. Mean AR over their 11 real sets, **averaged by us from their Tables 26 and 27**:

| Method | Mean AR |
|---|---|
| Best of their k-means and tree answers, picked with labels | .788 |
| **HDBSCAN** | **.685** |
| DPA (density peaks) | .570 |
| Gap statistic, weighted / plain | .566 / .543 |
| UniForCE | .500 |
| Silhouette | .404 |
| Eigengap | .380 |
| Torque | .225 |
| DBCV (3 sets missing, counted as 0) / DISCO | .222 / .172 |

- **DISCO, the path measure in EX14, does well on long shapes and badly on real data when used alone.** So it must stay one signal beside others.
- On data without groups, gap and BIC correctly say "one group"; silhouette cannot. The paper says HDBSCAN is poor there, as we saw.
- HDBSCAN leads here but is among the weakest in the next table. **The choice of data sets decides the winner.**

### Real tables, number not told (Hofmeyr 2025, 48 tasks)
Mean plain accuracy, **averaged by us from Table 4** (two glued figures in the PDF text were split by hand; this moves a mean by less than .02):

| Method | Mean accuracy | Tasks at .85 or more |
|---|---|---|
| Spectral (SPUDS) | .570 | 2 |
| k-means + silhouette | .554 | 4 |
| Smoothing (CNS, the author's own) | .553 | 2 |
| Torque, straight / cosine distance | .520 / .507 | 4 / 6 |
| HDBSCAN | .463 | 4 |
| Mixture + BIC | .407 | 1 |
| Best method per task, with labels | .709 | 11 |

On eight of these tasks that match our real sets, k-means has about .70, against .55 over all 48. **So our nine sets are easier than usual.** Torque with cosine distance is best on more tasks than any other method, but uneven.

### Learned judges
| Study | Gain on real data |
|---|---|
| CLUBench, 131 sets, number told | selector .597 accuracy, always k-means .586, perfect choice .747 |
| ClustRecNet, 20 tables, number not told | mean AR .252, best older selector .210. On its own made-up data it has .878 |

The drop from .878 to .252 is the warning for us: **success on made-up data does not carry over by itself.** It may also reflect labels that are not groups.

### Practice data like real tables: ClusBench
- 278 kinds, ten samples each, 5,000 rows, drawn from a smooth model of each class of 200+ real sets. Tables whose classes no tree method could recover at all were removed.
- **It contains models of all nine of our real sets.** Those and their near copies must be excluded.
- Sources are under CC BY 4.0 and MIT. **No licence file was found for the repository itself.**
- Limit: labels are still classes, not proven groups.

### Branches looked at again
| Branch | Decision | Why |
|---|---|---|
| Torque | try as an extra answer | cheap; independent results conflict |
| Shared-shape mixtures (`tied`) | try first | one word of code; .949 on Italian wines |
| Smoothing (CNS) | maybe later | level with k-means on accuracy; author tuned on the same sets |
| Tests at each tree split (Wu et al. 2025) | not now | assumes round normal groups; finds too few when there are many |
| k*-means | not now | round groups only |
| Isolation kernels / psKC | wait | promising for uneven density; abstracts only |
| Sum over all tree cuts, attention as motion | after the judge | fits the owner's direction; no evidence found that it finds the number better |

## The plan
The live version is in [LOOP-REBUILD.md](../docs/LOOP-REBUILD.md), "Plan from the deep research".

## What is not known
- Whether practice on real-like tables helps. No study read tests exactly this; it is our bet.
- Whether .85 can be reached on our nine sets. The gap from .769 needs better answers **and** better choices.
- Spike sorting, ecology, image segmentation, older books and papers not in English were not searched this time.

## Sources
| Source | Read |
|---|---|
| Leiber et al., The Cluster Count Conundrum, arXiv 2612.30845 | results, advice, Tables 23, 24, 26, 27 [passages] |
| Hofmeyr, Clustering by Nonparametric Smoothing, arXiv 2503.09134 | methods, results, Table 4 [passages] |
| Hofmeyr, ClusBench, arXiv 2606.10673, and its name and source lists | most of the text [passages] |
| CLUBench, arXiv 2605.29933 | Tables 3 and 8 [passages] |
| ClustRecNet, arXiv 2509.25289 | Tables 3, 4, 6, limits [passages] |
| DISCO, arXiv 2503.00127 | Table 4 [passages] |
| Wu, Bien, Panigrahi, Hierarchical Clustering With Confidence, arXiv 2512.06522 | example, conclusion, number test [passages] |
| k*-means, arXiv 2505.11904; Torque, arXiv 2004.13160 | matching lines only |
| Point-set kernel 2002.05815; isolation kernel on trees 2010.05473; SCMax 2511.09211; attention 2305.05465, 2512.01868, 2610.04493 | [abstract] |
| Jeon et al., Measuring the Validity of Clustering Validation Datasets, 2503.01097 | [abstract]: labels often do not match groups |
