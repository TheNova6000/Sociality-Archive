# The ladder: from facts up to patterns

> **Guide.** *What:* The ladder idea: from facts up to patterns. *Use it when* you want to understand the vision. *Watch out:* an idea, not what is built.

Date: 2026-12-21. Sri Krishna's idea: every article, every bundle and every event is distinct, and each level adds information. One structure should let us go **down** to the facts and **up** to patterns, and grow later.

## The rungs
| Rung | What it is | Example | Signal that finds it |
|---|---|---|---|
| 0. Facts and claims | Who, what, where, when, numbers, quotes | "50 stab wounds", "Warangal" | Extraction ([013](1c-events/prereg-013-facts-first.md)) |
| 1. Article | One paper's report | The Hindu's report | We collect it |
| 2. Bundle | Copies of one text | PTI story in three papers | Shared 5-word runs ([Nicholls](1d-bundling/deep-dive-nicholls.md)) |
| 3. Event | One happening, many reports | The ex-minister's brother is murdered | Wording, close in time ([012](1c-events/prereg-012-whole-window.md)) |
| 4. Story / timeline | Events that continue each other | Murder → arrests → court | Shared rare names and places (013) |
| 5. Pattern / case type | Stories with the same shape, any year | "Political murder → arrests → bail" | A template: who did what, then what followed |

## What already exists in research
| Rung | Research | What it gives us |
|---|---|---|
| 0 | 5W1H extraction, Giveme5W1H 2019 | Facts from articles |
| 2 | Text reuse, METER 2002, Nicholls 2019 | Bundles |
| 3 | Topic Detection and Tracking since 1998 | Events |
| 3 inside 3 | [HiEve, 2014](http://www.lrec-conf.org/proceedings/lrec2014/pdf/1023_Paper.pdf) | Events contain sub-events, e.g. a festival contains a boat procession |
| 4 | Story Forest 2017; event linking, Nothman 2012 | Story trees; links to the first report |
| 5 | [Narrative schemas, Chambers & Jurafsky 2009](https://doi.org/10.3115/1690219.1690231) | Learns chains like arrested(police, suspect) → convicted(judge, suspect) from text, with no labels |
| 5 | MUC-4 templates (1992); ICEWS/CAMEO codes | Fixed shapes for kinds of events |
| 5 | Crime linkage analysis ([Tonkin 2011](https://doi.org/10.1111/j.2044-8333.2010.02007.x), [Woodhams 2018](https://doi.org/10.1111/lcrp.12144)) | Police link crimes to one offender by **behaviour, place and time**, scored with Jaccard. That's our maths |
| All | Case-based reasoning (listed from memory, not read today) | Solve new cases by finding similar old ones |

"Inverted pyramid" also names a journalism rule: the most important facts come first. Here it means the opposite: from many distinct articles up to a few patterns.

## Is the ladder in our data?
On one average-link tree of the 555 seen articles: `pipeline/validate/study_ladder.py`

| Rung | Pairs | They first share a group at a similarity of (middle) |
|---|---|---|
| Copy (labelled) | 3 | 0.64 |
| Same event | 225 | 0.38 |
| Same story, other event | 1,399 | 0.07 |
| Other story, same kind | 4,481 | 0.03 |
| Unrelated | 147,627 | 0.02 |

| Telling a rung from the one below | AUC |
|---|---|
| Copy vs same event | 0.93 (only 3 copy pairs) |
| Event vs story | 0.92 |
| Story vs kind | 0.84 |
| Kind vs unrelated | 0.72 |

**The rungs come in order on one tree.** Cut it low and 96% of events stay whole inside a group, so events nest inside stories. Higher rungs get harder to separate with wording. That fits 013: higher rungs need other signals, namely facts for stories and templates for patterns.

## How it can grow
- **Down:** split articles into sentences and claims. Who said what, and which numbers changed between reports.
- **Up:** with years of data, rung 5 lets us compare a new case with old ones of the same shape.
- **One structure:** every node keeps links to its originals. Every rung is a level of the same tree: one tree, many cut-offs, each found by its own signal.
