# Survey 3: is there a general theory of abstraction, beyond news?

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-21. Continues [survey-2](../../../docs/survey-2-boundaries.md). News is now only one example; the question is about any form of information.

How each source was read: **[passages]** selected full-text passages; **[abstract]** abstract or search summary only; **[known]** standard result stated from memory. Nothing here was read in full. "I found none" means none in these searches. Several sources are recent preprints, not peer reviewed as far as I know.

## 1. The question
Does every body of information (news, sciences, mathematics, living things) form levels of abstraction, with a life cycle? Is there a research field for it, a pure-maths structure under it, and can it be done?

## 2. Verdict
| Part of the idea | Verdict |
|---|---|
| Levels of abstraction can be defined exactly in maths | **Yes, already done** (§3) |
| Real data in many fields has levels | **Often, not always** (§4) |
| Levels sit on one ladder (1, 2, 3, 4, 5…) | **Not in general.** They form a lattice, with many ladders inside it (§3) |
| Everything has the same life cycle | **Partly supported for scientific fields. Not shown for everything** (§5) |
| One method finds the true levels of anything, with no assumptions | **No.** Known results stand against it (§6) |
| One method finds levels in many fields once you state what may be forgotten | **Open and possible** (§7) |

## 3. The pure maths that already exists
**Abstraction = a partition.** [Yu, Mineyev & Varshney 2018](https://arxiv.org/abs/1807.11167) [passages] define an abstraction of a set X as a partition of X (an equivalence relation). "Higher level" means "coarser". All partitions of X form a **lattice**: any two have a finest common coarsening and a coarsest common refinement. They then show that symmetry groups generate abstractions: things that can be turned into each other by an allowed change count as the same.

Two consequences for us:
1. Our "a level is what you agree to forget" (survey-2 §7) is **not new in general form**. This is the same idea, stated properly.
2. They point out that abstractions can be **incomparable**: grouping shapes by colour and by number of sides, neither is above the other. So "level 3" only has meaning along one chosen chain. In news, "same place" and "same kind of event" are like this.

| Other formal theories | Main idea | Read |
|---|---|---|
| [Millidge 2021](https://arxiv.org/abs/2106.01826) | An abstraction is a summary that answers a chosen set of **questions**; its error is "leakiness". Says abstraction is always relative to the questions | [passages] |
| [Wentworth & Lorell 2025](https://arxiv.org/abs/2509.03780) | When must two observers find the *same* abstraction? When a hidden variable makes the parts independent **and** can be read from any single part (temperature of a gas). It does not always exist | [passages] |
| [Yu & Varshney 2024](https://arxiv.org/abs/2404.03131) | Learning information lattices; link to compression | [abstract] |
| [Beckers & Halpern 2018](https://arxiv.org/abs/1812.03789), [Rischel & Weichwald 2021](https://arxiv.org/abs/2103.15758) | When a coarse causal model is a true summary of a fine one; the second uses category theory | [abstract] |
| [Rosas et al. 2024](https://arxiv.org/abs/2402.09090) | When a higher level runs by itself, without needing the lower one | [abstract] |
| [Equitz & Cover 1991](https://doi.org/10.1109/18.75242) | When going from coarse to fine loses nothing. It is a condition, not a guarantee | [abstract] |
| [Carlsson & Mémoli 2013](https://arxiv.org/abs/1011.5270) | Which clustering rules respect the structure of the data (category theory) | [abstract] |
| [Schindler & Barahona 2023](https://arxiv.org/abs/2305.04281) | Topology for a sequence of groupings that do **not** nest perfectly; measures how badly they fail | [abstract] |
| [Silvescu & Honavar 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC11010485/) | Two separate moves: grouping similar things, and joining neighbouring things. Our "is-a" and "part-of" | [abstract] |

**Is there a field?** Yes, but scattered under many names: information theory, lattice and order theory, causal abstraction, applied topology, renormalization in physics, representation learning, science of science. I found no single field that owns the whole question.

## 4. Do levels show up outside news?
- **Images, text, speech, movement sensors.** [Wiest 2026](https://arxiv.org/abs/2612.20107) [passages], posted 2026-12-12, is the closest work to the general claim. It tests whether parent categories group their children better than 2,000 random regroupings of the same sizes. It passed in **18 of 22** cases. Failures are informative: spoken digits do not group by language, and movement does not group by person. **Limits the paper states:** hierarchies are *supplied*, not discovered, and the result depends on how the data is represented. The passages read do not test change over time. Single author, preprint.
- **Mathematics.** [Aksenov et al. 2026](https://arxiv.org/abs/2603.20396) [passages] studied Mathlib, a library of computer-checked maths. Fully unwrapping a definition into basic symbols roughly **doubles its length for each extra layer** of definitions (0.95 to 1.10 bits per layer), up to 362 layers. Abstraction works as compression. These layers are "built from" layers, not "kind of" layers.
- **Maths, a warning.** [Li et al. 2026](https://arxiv.org/abs/2604.24797) [abstract]: the subject folders people made differ from the logical structure; 50.9% of links cross folders. Human subjects are not simply the levels in the data.
- **Networks.** [Mengistu et al. 2016](https://arxiv.org/abs/1505.06353) [abstract]: in simulations, hierarchy evolved only when connections had a **cost**. A possible reason why levels exist at all.
- **Not always a tree.** [Kemp & Tenenbaum 2008](https://doi.org/10.1073/pnas.0802631105) [abstract]: one method choosing between trees, lines, rings, grids and more finds different forms in different data.

## 5. Is there a life cycle?
- [Singh et al. 2021](https://arxiv.org/abs/2107.03749) [passages]: arXiv fields rise and fall along one curve once time is rescaled; 66 of 72 fields fit. **Caution:** the 72 were picked from 175 by requiring one single peak, at least 3 years from both ends of the data. So fields still growing, or with several peaks, were removed first. It shows that fields which rise and fall do so with a similar shape, **not** that every field does.
- [Chavalarias & Cointet 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3569444/) [passages]: closest to our order/disorder cycle. The inner density of a field grows after birth, **dips to a low point around a split or merge, then rises again**, and falls before death. These are averages and correlations, and the authors call the reading of causes speculation.
- [Chavalarias, Lobbé & Delanoë 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8606253/) [abstract]: same group, now formally defining *level* and *scale* of knowledge over time. **Must read in full: probably the nearest work to the whole idea.**
- [Liu et al. 2017](https://arxiv.org/abs/1704.00875) [abstract]: merging of fields is predictable, splitting much less.

A dip then a rise is a measurable version of "disorder, then new order". I found it for science only, not shown as a law across kinds of data.

## 6. What stands against a fully universal version
| Result | What it blocks | Read |
|---|---|---|
| Ugly duckling theorem (Watanabe 1969) | With all possible features weighted equally, any two things are equally similar. "Similar" always needs a choice of what matters | [known] |
| No free lunch (Wolpert & Macready 1997) | No method is best on every possible problem | [known] |
| [Locatello et al. 2019](https://arxiv.org/abs/1811.12359) | The true hidden factors can't be recovered from data alone without assumptions | [known] |
| Kleinberg 2002 | No flat clustering rule meets three simple wishes together | [known] |
| [Peel & Schaub 2020](https://arxiv.org/abs/2009.07525) | Some levels exist but can't be detected from the data | [abstract] |
| Kolmogorov complexity | The perfect "shortest description" can't be computed, only approximated | [known] |

They don't kill the idea. They say **what may be forgotten has to be an input**. After that, everything can be measured.

## 7. A version that is possible
**Given** data X, a similarity that states what may be forgotten, and a time window:
1. scan all scales and keep groupings that are stable and beat a null model;
2. measure how well they nest (§3, Schindler & Barahona);
3. repeat in later windows: do the same levels return, and does density dip around splits and merges?
4. run the **same procedure, unchanged,** on several fields where some structure is already known.

| Test data | What is known | Kind of level |
|---|---|---|
| Synthetic, planted levels ([A06](../../../experiments/A06-boundary-scan.md)) | everything | any |
| arXiv papers | official categories, dates | is-a |
| Mathlib | exact dependencies, versions | part-of |
| News | our copy and event labels | both |

**The gap.** The pieces exist separately: definitions (§3), a cross-domain test with supplied hierarchies (Wiest), a life cycle in science (Chavalarias). I found none that **discovers** the levels, checks them against known ones, **and** follows them over time with one unchanged procedure across several fields. That is the possible contribution.

**What would prove it wrong.** Structure-free data gives levels too; or levels change completely with a small change in representation; or the density dip shows up equally when dates are shuffled.

## 8. To read in full, in this order
1. Yu, Mineyev & Varshney 2018, sections 2 and 3 (the maths; sets and partitions are in our syllabus).
2. Chavalarias, Lobbé & Delanoë 2021 (level, scale, time).
3. Wiest 2026 (the cross-domain test).
