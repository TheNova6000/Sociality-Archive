# Survey 6: holes, missing dimensions, and the shape of data

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

2026-12-21. Continues [survey-5-explorer.md](survey-5-explorer.md). This is about what a finished system *could* do. It is not a promise for version 1.

How each source was read: **[passages]**, **[abstract]**, **[title only]**, **[known]** = standard result, from memory, **[inference]** = my own reasoning. "I found none" means none in these searches. No experiment was run.

## 1. The question
Can a system look at labelled data, find good abstractions, and then say: "this data is not the full picture; something is missing here"?

| Part | Answer |
|---|---|
| Can a system find holes in data? | Yes, in several fields. |
| Can a system tell that a dimension is missing? | Yes, in special cases: data over time, linear causes, robots taught by people. |
| Does a hole prove a missing dimension? | **No.** It is a hint with at least four explanations. |
| Can it name the missing thing? | Not from the data alone. |
| Can it ever say "the data is complete"? | No. Only "I found no sign of a gap". |

## 2. What dropping a dimension does to a shape
All [known] geometry, with my reading of it.

- **A spring seen from the end looks like a ring.** The hole in the middle of the ring is there because we lost the height. Seen in full, a spring is just a bent line with no closed loop. So a loop *can* be the sign of a missing dimension.
- **A ball's shadow is a filled disc,** even if the ball is hollow. So losing a dimension can also *hide* a hole.
- **A twisted loop can cast a figure-8 shadow.** At the crossing, two different points land on the same spot.
- **An empty region in the shadow is really empty** in the full space, for every value of the hidden feature. What may be false is the *loop* around it.

So holes and missing dimensions are linked, but neither proves the other. The steadier sign is the **collision**: same position, different label or different next step. On the ring made from a spring, two points one turn apart share a spot. If their labels differ, the height was needed.

## 3. A trap: the middle is empty anyway
In many dimensions, almost all of a ball's volume lies near its surface. Points drawn from one ordinary round blob sit on a **thin shell with a hollow centre** ([Lin et al. 2018](https://arxiv.org/abs/1804.02624) [passages]). In 100 dimensions, a standard blob has nearly all its points about 10 units from the centre, give or take 0.7 [known].

So "nothing in the middle of hyperspace" is **normal** and says nothing by itself. A hole counts only if structure-free data of the same size and shape does not have it. This is the survey 5 luck check again.

Two related warnings:
- Ordinary persistent homology (the main hole-finding tool) becomes very sensitive to noise and finds the wrong shape when simple data sits in a high-dimensional space; distances along the neighbour graph work better ([Damrich, Berens & Kobak 2024](https://arxiv.org/abs/2311.03087) [abstract]).
- High dimension is not always bad: most cluster-quality scores kept or improved their sensitivity in one study of made-up data ([Powell 2022](https://arxiv.org/abs/2201.05214) [abstract]).

## 4. Four reasons for a hole

| Reason | Example | How to tell |
|---|---|---|
| Not collected | we never sampled that region | collect there, see if it fills |
| Impossible | an animal with feathers that makes milk | collecting never fills it |
| Not discovered yet | gaps in Mendeleev's table | predict the item, then look for it |
| Only the view | spring seen as a ring; hollow shell in high dimensions | add a feature; compare with structure-free data |

**Work that does this:**
- **Document maps, nearest to the original idea.** [Yadav et al. 2025](https://arxiv.org/abs/2510.14327) [passages] map research papers, find holes with persistent homology, then test which unseen papers fall in them. They expected *newer* papers to fill the holes. Instead *older* papers, from before the data began, filled them more often. They read the holes as **"missing context"**. Limits: it works on topics, not single papers, and truly new ideas may use words the map cannot place.
- **Patients.** [McGee et al. 2024](https://doi.org/10.3390/cancers16152662) [abstract]: loops and voids among 266 leukaemia patients, read as combinations of features that are never seen. Three known clinical factors explained the strongest ones.
- **Species.** [Blonder 2016](https://doi.org/10.1086/685444) [abstract] and [Conceição & Morimoto 2022](https://doi.org/10.1007/s00285-022-01763-x) [abstract]: holes in the space of conditions where a species lives.
- **Stars.** [Contardo et al. 2022](https://arxiv.org/abs/2201.10674) [abstract]: a score for how "gappy" each point in space is. [Xu et al. 2018](https://arxiv.org/abs/1811.08450) [abstract]: gives p-values to cosmic voids.
- **Molecules.** [McGrady et al. 2022](https://arxiv.org/abs/2201.12398) [abstract]: generated valid new molecules that filled 50.8% of the empty regions they tried. So about half could be filled, and the rest stayed empty with that tool.
- **Ideas.** [Obayashi et al. 2026](https://arxiv.org/abs/2610.25662) [abstract]: looks for *supported* gaps in a field's literature and shows that emptiness alone picks poor, far-away regions. [Swanson 1986](https://doi.org/10.1353/pbm.1986.0087) [title only; the story is known]: joined two separate literatures to suggest a link nobody had published.

## 5. Signs that a dimension is missing

**Over time: the strongest case.**
- **False nearest neighbours** ([Kennel, Brown & Abarbanel 1992](https://doi.org/10.1103/PhysRevA.45.3403) [abstract]): two points look close only because we use too few dimensions. Add one; if they fly apart, it was needed. Repeat until no false neighbours remain.
- [Śpiewak 2026](https://arxiv.org/abs/2611.18087) [abstract] proves when this works: under certain conditions on the system, with too few dimensions the share of false neighbours goes to one, and with enough it goes to zero.
- **Takens' theorem** ([1981](https://doi.org/10.1007/bfb0091924) [known]): for suitable systems, the *history* of one measured quantity can stand in for the ones we did not measure. So a missing dimension can sometimes be rebuilt from the past.
- [Chen et al. 2022](https://arxiv.org/abs/2112.10755) [passages]: from video alone, estimates how many variables a physical system needs; correct for the systems with known answers (after rounding to even numbers). The variables it finds are not unique and carry no names.

**Without time.**
- **Hidden causes:** [Silva et al.](https://arxiv.org/abs/1212.2516) [abstract] find unmeasured common causes from patterns among measured features. [Zhang et al. 2016](https://arxiv.org/abs/1607.06617) [abstract]: some patterns cannot be explained as well by any model without a hidden variable.
- **Robots that notice:** [Bobu et al. 2020](https://arxiv.org/abs/2002.00941) [abstract]: the robot asks not only "which explanation is right?" but "**are any of mine right?**". [Lourenço et al. 2023](https://arxiv.org/abs/2304.05238) [abstract]: separates "feature missing" from "feature learned badly", so it does not keep adding features forever. **This is the closest behaviour to what we want.**
- **Errors in groups:** [Eyuboglu et al. 2022 (Domino)](https://arxiv.org/abs/2203.14960) [abstract]: finds hidden groups where a model fails. It found only 36% of 1,235 planted groups. Useful, far from solved.
- **Inventing a concept:** in logic-based learning this is *predicate invention*. [Crespo-Fernandez et al. 2026](https://arxiv.org/abs/2602.17217) [abstract]: builds a hierarchy of invented concepts while repairing its model.

## 6. The hard limit: missing or just random?
If two identical-looking items have different labels, either a feature is missing or the world is random there.
- The best possible error with the given features is called the **Bayes error**, and it can be estimated ([Renggli et al. 2022](https://arxiv.org/abs/2010.08410) [abstract]). It says *how much* is unexplained, not *why*.
- [Young 2026](https://arxiv.org/abs/2606.12646) [passages, single-author preprint] splits uncertainty into three: random; fixed by **more** data; fixed only by **different** data. More of the same data never fixes the third kind, and the usual calibration checks do not show it. That is the formal version of "the given data isn't a complete picture".

**Rule for us:** never report "a dimension is missing". Report "there is unexplained pattern here; a new feature might explain it", and test by adding one.

## 7. How many dimensions does data really have?
- **Intrinsic dimension** = the number of numbers really needed. A curved line in 3D has 1.
- It **depends on zoom.** Close up, noise makes it look large; far away, curves can too ([Di Noia et al.](https://arxiv.org/abs/2405.15132) [abstract]; [Denti et al. 2022](https://doi.org/10.1038/s41598-022-20991-1) [abstract]). They look for a middle "sweet spot". This matches our zoom T: each level may have its own dimension [inference].
- It **differs by region.** [Allegra et al. 2020](https://arxiv.org/abs/1902.10459) [abstract] split data by local dimension alone and found meaningful parts, such as folded and unfolded proteins. [Brown et al. 2022](https://arxiv.org/abs/2207.02862) [abstract] found the same in image sets. **So boxes can differ in how many features they need, not only in where they are.**
- [Facco et al. 2017/18](https://arxiv.org/abs/1803.06992) [abstract]: a simple estimate using only each point's two nearest neighbours. Easy to code and explain.
- [Fefferman, Mitter & Narayanan 2016](https://doi.org/10.1090/jams/852) [abstract]: a formal test of whether data lies near a smooth low-dimensional shape at all.

## 8. Topology and levels
- **Persistent homology**: grow a ball around every point and record when pieces join and holes open and close. Long-lived features count as real ([Carlsson 2009](https://doi.org/10.1090/S0273-0979-09-01249-X) [title only; idea known]). Our "a level must last" is the same idea; the joining of pieces is exactly single-linkage clustering [known].
- [Schindler & Barahona](https://arxiv.org/abs/2305.04281) [passages]: put a whole sequence of groupings, coarse to fine, into this framework. It measures **where levels fail to nest** and picks scales that settle conflicts and then stay unchanged for long. Directly useful: it can tell us when a ladder is the wrong shape. **The most important new find for our main question.**
- [Rolle & Scoccola](https://arxiv.org/abs/2005.09048) [abstract]: hierarchical clustering by density *and* scale together, with a proof that small changes in data cause small changes in the result; the common one-number versions lack this.
- [Kemp & Tenenbaum 2008](https://doi.org/10.1073/pnas.0802631105) [title only; idea known]: chooses the *form* (tree, ring, line, grid) that fits the data best. A reminder that a hierarchy is only one option.

## 9. When is a higher level better than the details?
[Hoel et al. 2013](https://doi.org/10.1073/pnas.1314922110) [abstract]: in some systems the coarse description predicts better than the detailed one ("causal emergence"). [Hoel 2025](https://arxiv.org/abs/2503.13395) [abstract] treats scales as slices of one higher-dimensional object and asks what each adds. This suggests a second test of a level: does it predict something the level below does not show as clearly? How to measure it is still debated [known].

## 10. What a finished system could say

| Output | Based on | Difficulty |
|---|---|---|
| "These levels are real" | surveys 4, 5 | stage 1 |
| "No levels here" | luck check | stage 1 |
| "This box needs 3 features, that one 7" | §7 | medium |
| "These levels do not nest" | §8 | medium |
| "Unexplained pattern in this region" | §5, §6 | medium |
| "Empty region, unlike structure-free data" | §3, §4 | hard in many dimensions |
| "Get *different* data, not more" | §6 | hard |
| "An item like this should exist here" | §4 | hard |
| "The missing feature is X" | needs a person | not possible from the data alone |

## 11. New or not?
Every single row above has been studied by someone. I found none that joins them on **levels**: "at this level the picture is complete, but one level down something is missing". That is a natural question for us, because dropping features is how abstraction works: **every abstraction has missing dimensions on purpose**. The question becomes "did we drop something that this level still needed?" [inference]. This is the idea most worth developing.

## 12. Possible later test (not drafted as an experiment, not locked)
Three features decide the label. Cases: (a) all given; (b) one hidden; (c) all given plus random label errors; (d) one round blob in 50 dimensions. Right answers: (a) no gap; (b) unexplained pattern, in the right region; (c) noise, no pattern; (d) **no hole**. In (b), plant the hidden feature so that it matters only in one region; if it mattered evenly everywhere, (b) and (c) could not be told apart.

## 13. To read in full
1. Yadav et al. 2025. 2. Schindler & Barahona, sections 1 and 2. 3. Bobu et al. 2020. 4. Facco et al. (short, codeable).
