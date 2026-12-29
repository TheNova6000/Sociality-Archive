# Survey: how much support does an event have?

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-20. Labels: [read], [abstract] as before.

## What others did
- **Intelligence services** rate two things separately: the source (A to F) and the information (1 to 6). Grade 1 is "confirmed by independent sources". [Wikipedia, citing US Army FM 2-22.3, read](https://en.wikipedia.org/wiki/Intelligence_source_and_information_reliability)
- **Truth discovery** estimates source reliability and truth together, from sources that disagree. [Li et al. 2016 survey, read in part](https://arxiv.org/abs/1505.02463)
- The same survey says some methods assume sources are independent, and that others handle copying by **grouping dependent sources and combining at group level**. That is our owner and bundle step.
- [Dong et al. 2009](https://doi.org/10.14778/1687627.1687690) [abstract] study how source dependence affects finding the true value.

## Why not full truth discovery?
It learns reliability from many sources answering the same question, such as a book's price. We have 8 sources and headlines, with no structured answers to compare. So version 1 uses fixed weights that anyone can read and challenge.

## Our formula
Each independent voice has a weight w between 0 and 1. Support is the chance that at least one is right, **if** they were independent:

`support = 1 - (1 - w1)(1 - w2)...`, capped at 0.95

| Source type | Weight | Why |
|---|---|---|
| Government record | 0.8 | Official, but can be wrong or one-sided |
| Newspaper | 0.6 | Edited, named publisher |
| Blog | 0.3 | Often unedited |

An FIR gets 0.9, but only for "this complaint was recorded". It says nothing about guilt.

**The weights are our judgement, in the order Sri Krishna set. They weren't measured.** The result is called *support*, not *truth* or *probability*.

**Low and high.** High: one voice per owner. Low: owners whose headlines have similar wording are merged too.
