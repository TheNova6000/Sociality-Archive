# Survey 7: testing abstractions on real data

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

2026-12-21. A short survey to design A10. How each source was read is in brackets.

## 1. The warning: labels are not the truth
Peel, Larremore & Clauset 2017, *Science Advances*, "The ground truth about metadata and community detection in networks" [abstract and quoted passages]. Real networks have no planted groups. People use known labels as if they were the right answer, and the paper argues that this is unjustified: a method that disagrees with the labels may be wrong, or it may have found a different, real pattern.

**What it means for us [inference].** Species, genus and family come from ancestry. Our measurements may show a different abstraction, such as body size or habitat. So "we did not find family" has two possible causes, and a fair test must separate them:

| Cause | How we tell |
|---|---|
| The measurements do not contain that level | Look at **every** cut of the tree. If the best one still disagrees with the labels, no choice of level could have found it |
| The level is there and our rule missed it | A cut agrees well with the labels, but our rule did not pick it |

This is the project's own question in small: **which abstractions does this view of the data keep, and which has it already forgotten?**

## 2. Candidate data
| Data | Items | Measurements | Known nested levels | Licence | Read |
|---|---|---|---|---|---|
| **Anuran Calls (MFCCs)**, UCI, doi 10.24432/C5CC9H | 7,195 frog-call syllables | 22 sound features | recording (60 frogs) → species (10) → genus (8) → family (4) | CC BY 4.0 | [full data page] |
| **AVONET**, Tobias et al. 2022, *Ecology Letters* | Bird species worldwide, as species averages | 11 continuous traits, 6 ecological variables | species → genus → family → order [known] | Not checked | [search summaries] |

## 3. What is hard about the frog data
- **Very unequal sizes:** one species has 3,478 syllables, another 68. A09 showed unequal sizes are a weak spot.
- **Species and genus are nearly the same level:** 10 species in 8 genera, and only two genera have more than one species.
- **A recording carries its background noise**, so recordings may separate because of the place, not the frog.
- **Values were scaled per syllable** to between −1 and 1 by the authors.
- The recording level has 60 groups. Our method looks at 2 to 30 boxes, so it cannot see that level without a change.

## 4. Decision proposed
Frogs for development, birds for the locked test. Different animals and different measurements make the test a real one.
