# C28. Two published transformers, taken apart (research card, 2026-12-23, for EX12)

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

**Why:** the owner: *"take the papers and test how much they score and try to understand it deeply, dissecting whole system and rebuilding into ours"*. Background: [case study](../case-study-deep-learning.md).

## Sources and how each was read
| Source | How read | Licence |
|---|---|---|
| TabClustPFN, paper arXiv 2601.21656v3 | [through a page reader, both parts] | |
| TabClustPFN, code (`cluster.py`, `model/decision.py`, `model/decoders.py`, parts of `model/learning.py`) | [read as text] | **CC BY-NC 4.0: no commercial use.** Used for this test only; nothing copied |
| TabK, paper arXiv 2611.28335 | [passages of the PDF] | |
| TabK, code (`architecture/model.py`, `head.py`, `inference.py`) | [read] | MIT |
| ZEUS, `README`, `evaluation.py` | [read]; needs the number of groups, so **not tested now** | Apache 2.0 (in `legal/`) |

## The parts, side by side with ours
| Step | TabClustPFN | TabK | Ours (EX11) |
|---|---|---|---|
| **Way in** | attention over the cells of each column, then over rows; starts from another trained model (TabICL) | each column described by 50 of its quantiles + the cell's value; the columns averaged into one vector per row | about 200 answers of known methods |
| **Order of rows and columns** | rows: no matter | neither matters, by construction | neither matters |
| **Body** | 6 rounds: group markers look at the rows, rows look at the markers | 4 layers, every row looks at every row | 30 measures of each answer |
| **Out** | row against marker → share per group | nothing per row | the best of the answers |
| **How many groups?** | makes the answer for **every k from 2 to 10**, measures how much its groups overlap (PᵀP, sorted), and a small network picks k | one summary vector → chance of each k from 2 to 15 | a forest predicts the score of each answer |
| **"One group"** | **not possible** | **not possible** | possible |
| **Feedback while learning** | soft version of AR: the score itself is the loss, so names of groups do not matter | near misses in k are punished less than far ones | predicts AR |
| **Training data** | 5 million tables: Gaussian mixtures and bent ones | mixture of five makers, rings among them | 1,500 sets, ten families |

## What is worth taking (ideas, not code)
1. **Answer for every k first, then judge.** TabClustPFN found by itself what we do. Good sign for our design.
2. **Overlap of soft groups as evidence for k.** We have only hard groups. *A cheap version:* the certainty of the mixtures' and k-means' assignments as new measures.
3. **Train on the score itself** (soft AR). For a later network of ours.
4. **Near misses count less** when learning k.
5. **Mixed makers matter most:** real data .23 → .39 by adding bent shapes; TabK's error rose from 1.04 to 1.70 or more when one of five makers was left out.

## The check question, and what we expect to go wrong
*Is this the right piece for us?* As a proposer, perhaps on real tables. Limits by design: at most 10 groups (15 for TabK): seven of the 32 sets have 15 to 50 groups. Never "one group". Features are treated one by one before rows meet, so **turned or winding shapes in 2 features** (rings, moons) may be hard. Trained with up to 1,000 rows; our sets have up to 9,000.

## What the experiments showed
| Experiment | What was tested | Result | What it means for this card |
|---|---|---|---|
| EX12 | Both models as published, on our sets | TabClustPFN: 32 sets .432, 9 real sets .546, made-up with 2 to 10 groups .652; TabK with a mixture .443, .492, .573. EX11's judge .747, .614, .817 | Good on clouds, near 0 on curves; the number of groups is their weak point too. Not adopted |
