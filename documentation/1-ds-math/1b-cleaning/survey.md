# Survey: cleaning the collected articles

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-20. Labels: [abstract] = only the abstract or search record was read. [tested] = measured on our own data.

## What is wrong with our data [tested, 4,089 articles, first round]
- **Most articles have a headline and no excerpt.** News sitemaps give no excerpt. Only The Hans India and the State Portal nearly always have one; about half of Telangana Today's do.
- **Other scripts:** all 20 PIB items are Hindi, and 4 of 11 State Portal titles aren't in Latin letters.
- **Repeated headline in one paper:** 9 cases. Most are the same story published twice, seconds or hours apart.
- **Routine pages:** daily horoscopes, city weather, gold and fuel prices. They look almost identical every day, so they'd form false "events".
- **Labels inside headlines:** "Watch:", "| Explained".
- 21 to 24 articles per round have no date.

## What others found
- Short text lacks shared words ("sparsity"), which makes clustering harder. [Ahmed et al. 2022, survey, abstract](https://doi.org/10.3390/app13010342)
- Cleaning choices have been compared directly, on tweets ([Naseem et al. 2020, record only](https://doi.org/10.1007/s11042-020-10082-6)) and Turkish news ([Torunoglu et al. 2011, abstract](https://doi.org/10.1109/inista.2011.5946084)). The right choice depends on the task, so it should be tested.

## Methods compared
| Choice | Good | Bad |
|---|---|---|
| Heavy cleaning (stem, drop numbers and short words) | Fewer distinct words | A headline has about 10 words; "Rs 75 crore" or "654 people" can identify an event |
| **Light cleaning (fix characters, strip labels, set aside pages that aren't news)** | Keeps clues, easy to explain | Leaves more work for TF-IDF |
| Language-detection library | Handles many languages | Extra dependency; script check is enough for Telugu and Hindi script |

**Choice:** light cleaning. Stemming and stop words are tested later, in event detection, where their effect can be measured.

**Nothing is deleted.** A set-aside article stays in the database with a reason.
