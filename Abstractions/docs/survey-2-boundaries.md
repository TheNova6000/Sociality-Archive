# Survey 2: where does one level of abstraction end and the next begin?

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-21. Continues [survey.md](survey.md), which covered trees. This one covers **boundaries** (does a level exist, and at what threshold?) and the **order/disorder cycle**.

How each source was read:
- **[passages]**: selected full-text passages, not the whole paper.
- **[abstract]**: abstract only.
- **[known]**: standard result stated from memory; existence checked on OpenAlex.

Searched: OpenAlex, Firecrawl's paper index. "I found none" below means none in these searches, not proof that none exists.

## 1. The question
Put articles in boxes: same information, same event, same pattern, same domain. At what point does one box type turn into the next, can data show that point by itself, and does the same structure repeat over time?

## 2. What already exists (closest work first)
| Source | What they did | What is left open | Read |
|---|---|---|---|
| [Altuncu, Yaliraki & Barahona 2018](https://arxiv.org/abs/1808.01175) | 9,000 Vox articles, similarity graph, scanned all resolutions with Markov Stability. Kept partitions that are **robust** (500 re-runs agree) and **persistent** (last over a range of scales). Chose 4 levels, 28 down to 5 groups, that were nearly nested without being forced to be | Levels are topics, not copy/event/pattern. No ground truth. No test that the levels come back in another period in the passages read | [passages] |
| [Hanley & Durumeric 2025](https://arxiv.org/abs/2506.00277) | News grouped into stories, topics, themes with embeddings whose first dimensions hold coarse meaning. Pairwise F1 about 0.72 to 0.85 across levels | **Their three thresholds are tuned on labelled data, and the number of levels is fixed at three.** They don't ask whether a level exists | [passages] |
| [Izgorodin 2026, Semantic Level of Detail](https://arxiv.org/abs/2603.08965) | Titled "Discovering Abstraction Boundaries". Spreads heat over a graph and marks scales where the picture changes suddenly. WordNet depth agreement tau = 0.79 | Tested where a hierarchy is known to be there. The author says hidden hierarchies are an open question. On random graphs a fallback rule can still report one false boundary. Single-author preprint | [passages] |
| [Haschka & Bakarji 2025](https://arxiv.org/abs/2512.23471) | Loosens a density threshold step by step and records merges; agreement with labels peaks at middle densities. IMDB sentiment showed no such peak | Step size and starting radius are chosen by hand. Shows that not every labelled idea is a level in the data | [passages] |

**So multi-level news clustering is not new, and neither is the phrase "abstraction boundary".** What I did not find: a test on news that (a) finds the levels without labels, (b) checks them against identity labels (copy, event), and (c) checks that the same boundaries return in later periods. That combination is the opening.

## 3. How to tell that a level is real
| Idea | Source | Use | Read |
|---|---|---|---|
| Plateau: a real level survives a wide range of thresholds | [Delvenne et al. 2010](https://doi.org/10.1073/pnas.0903215107); [Lambiotte et al. 2014](https://doi.org/10.1109/tnse.2015.2391998) | The main detector | [abstract] |
| Significant scales against a random graph | [Traag et al. 2013](https://doi.org/10.1038/srep02930) | Score for a cut | [abstract] |
| Significance for each split of a dendrogram | [Kimes et al. 2017](https://doi.org/10.1111/biom.12647) | Is this split real? | [abstract] |
| Is there any cluster structure? Dip test on pairwise distances | [Ackerman et al. 2016](https://arxiv.org/abs/1602.06687); [Hartigan & Hartigan 1985](https://doi.org/10.1214/aos/1176346577) | A cheap first check | [abstract] / [known] |
| Learn the number of levels by shortest description | [Peixoto 2014](https://doi.org/10.1103/physrevx.4.011047) | Comparison method | [known] |
| Match/non-match score mixture | [Fellegi & Sunter 1969](https://doi.org/10.1080/01621459.1969.10501049) | Threshold = where two score distributions cross at the costs you choose | [known] |
| **Some levels cannot be detected** | [Peel & Schaub 2020](https://arxiv.org/abs/2009.07525) | In a model network, a level can exist and still be impossible to recover; nearby levels can help or hide it | [passages] |
| Random data also gives "communities" | [Zhang & Moore 2014](https://doi.org/10.1073/pnas.1409770111) | Always test against a null | [abstract] |
| A cosine value has no fixed meaning; it depends on the model | [Tacheny 2026](https://arxiv.org/abs/2601.16907) | No universal number such as "0.8 = same event" | [abstract] |

## 4. Order and disorder
The phrase covers two different things.

**A. Across scale (zooming out).** [Villegas et al. 2022](https://arxiv.org/abs/2203.07230) [passages] measure the entropy S of heat spreading on a network and its rate of change, C = -dS / d(log t).
- **Peaks in C mean the network has special scales.** Those are candidate levels.
- **Flat C means the network looks the same at every zoom.** Then no level is special and any boundary is a human choice.

This turns "recursive structure of abstraction" into a measurement with two opposite answers. If news were perfectly self-similar, it would have **no** natural boundaries. "Repeats at every scale" and "has clear levels" pull against each other.

**B. Across time (a story's life).**
| Source | Finding | Read |
|---|---|---|
| [Kleinberg 2002](https://doi.org/10.1145/775047.775061) | Bursts in document streams nest inside longer bursts | [abstract] |
| [Klimek, Bayer & Thurner 2011](https://arxiv.org/abs/1102.2091) | Blog events behave like earthquakes: power-law sizes, power-law decay. The size exponent differs by type: beta = 1.00 (outside trigger) vs 0.57 (built up from inside) | [passages] |
| [Lugos & Gruppi 2026](https://arxiv.org/abs/2604.14315) | 126,602 articles on disasters and violence: volume, drift and spread of wording peak 4 to 5 days in, volume is back to normal after about 10 days, spread narrows slowly | [passages] |
| [Wang et al. 2026](https://arxiv.org/abs/2608.21472) | One shooting's coverage fits an outside shock plus self-excitation (Hawkes) | [abstract] |
| [Dzogang et al. 2016](https://doi.org/10.1371/journal.pone.0165736) | US/UK papers 1836 to 1922: only about 2% of words are strongly periodic, mostly yearly | [abstract] |

**Reading:** order → disorder → order within *one* event has support. A regular repeating *cycle* does not: only a small share of words is periodic, and bursts are irregular. "Recurring shape at irregular times" is the safer hypothesis. Any power-law claim needs a proper test ([Clauset et al. 2009](https://doi.org/10.1137/070710111)).

## 5. Patterns (box 3)
Learning "murder → arrest → bail" shapes is called **event schema induction**: [Li et al. 2021](https://arxiv.org/abs/2104.06344), [CEO 2023](https://arxiv.org/abs/2305.13521) (builds a hierarchy of event types from text), [Li et al. 2023](https://arxiv.org/abs/2307.01972) (uses LLMs) [all abstract]. Survey: [Norambuena et al. 2023](https://arxiv.org/abs/2302.08351).

## 6. Abstraction in other fields
| Field | "A good abstraction is..." | Source | Read |
|---|---|---|---|
| Information theory | the shortest summary that keeps what matters for a **chosen** question | [Tishby et al. 2000](https://arxiv.org/abs/physics/0004057) | [known] |
| Physics | what is left after averaging details away repeatedly | [network renormalization review](https://arxiv.org/abs/2412.12988) | [abstract] |
| Causality | a coarse model that gives the same answers to interventions | [Beckers & Halpern 2019](https://arxiv.org/abs/1812.03789) | [abstract] |
| Emergence | a level where the coarse description predicts better than the fine one | [Hoel et al. 2013](https://doi.org/10.1073/pnas.1314922110) | [abstract] |
| Psychology | a "basic level" people prefer (chair, not furniture or armchair) | [Rosch et al. 1976](https://doi.org/10.1016/0010-0285(76)90013-x) | [known] |

Common thread: an abstraction is good **for a purpose**. No field here offers one purpose-free answer, so "solve abstraction" is too big a claim. "Detect which levels a dataset supports" is answerable.

---

# Our proposal (ours, not from the papers; untested)

## 7. A level is what you agree to forget

> Correction, 2026-12-21: the general form of this idea is already published (Yu, Mineyev & Varshney 2018). See [survey-3](survey-3-general.md) §3.

Give each level a function f that keeps some details and drops others. Two articles share a box when f gives the same answer for both.

| Box | f keeps | f forgets |
|---|---|---|
| 0 copy | the wording | paper, page layout |
| 1 same information | the set of claims | wording |
| 2 same event | who, where, when, what happened | extra claims and angle |
| 3 same pattern | what happened, roles, order | **who, where, when** |
| 4 domain | broad kind | what exactly happened |

Why this helps:
- **"Same f(x)" is always an equivalence relation.** Cosine above a threshold is not (a≈b and b≈c doesn't give a≈c). This is the transitivity problem in [the-tree.md](the-tree.md) §1.
- **Levels nest when each f can be computed from the one below** (f₂ = g(f₁)).
- It gives a *reason* for a boundary: the point where one more kind of detail is dropped.
- In practice f is noisy, so matching is approximate and some of the transitivity problem returns.

**Copy is not the same as "same information".** Two reporters can state the same facts in different words. Our bundles are level 0; level 1 isn't built.

**Story is a side branch.** Copy → information → event → pattern → domain asks "same thing, with less detail?". A story asks "what is this event *part of*?". An arrest and a court hearing share a story and have different patterns.

## 8. One cosine ruler cannot reach the top
From [the ladder study](../../documentation/1-ds-math/ladder.md) on 555 articles, median similarity at which pairs join:

| copy | event | story | same kind | unrelated |
|---|---|---|---|---|
| 0.64 | 0.38 | 0.07 | 0.03 | 0.02 |

There is room for a boundary between copy and event, and between event and the rest. Story, kind and unrelated sit within 0.05 of each other. The likely reason is §7: a pattern *forgets* names and places, which are what our similarity rewards. So hide names, places and dates **before** comparing for box 3. Only 3 copy pairs are in that table, so the copy number is weak.

## 9. When we would say a level exists
All of these, fixed before looking:
1. **Plateau:** the grouping barely changes over a wide range of thresholds.
2. **Stable:** it survives dropping random articles or words.
3. **Beats the null:** shuffled data doesn't show it as strongly.
4. **Recurs:** the same boundary appears in a different time window.
5. **Means something:** it matches human labels made without seeing the grouping.

Failing 1 to 3 means "not detected with this signal", not "doesn't exist" (Peel & Schaub).

## 10. Tests
| # | Question | Data |
|---|---|---|
| [A06](../experiments/A06-boundary-scan.md) | Can a scan find planted levels, and stay silent when there are none? Then: what does it find in our 555? | Synthetic, then the 555 |
| [A07](../experiments/A07-forgetting.md) | Does hiding names, places and dates reveal the pattern level? | The 555 |
| [A08](../experiments/A08-recurrence.md) | Do boundaries and the order/disorder shape return over time? | Needs a multi-year dataset |

## 11. A problem in A02 to fix before locking it
A02 compares with "shuffled article labels". Relabelling articles relabels the tree too, so **the cophenetic correlation comes out identical**. Shuffling only one side would run, but a tree always fits the data it was built from better than that, so passing says little. Shuffle the *words* between articles (or the similarity values between pairs) and rebuild the tree.

## Limits of this survey
- No paper was read cover to cover. Read Altuncu 2018, Hanley 2025 and Izgorodin 2026 in full before claiming novelty.
- Several 2025 and 2026 items are preprints.
- Lugos & Gruppi's text and figure caption disagree on which measure peaks on day 4 and which on day 5.
