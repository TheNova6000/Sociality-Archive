# Facts for grouping news events

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

2026-12-24. Asked by the owner: *let the system pull out main points, date, time, place, crime and more, so that events are easier to group; and how do news archives normally work?* Done by one session, no helpers. **[passages]** = parts of the paper read; **[abstract]** = abstract only; **[search]** = from a search summary; **[own]** = our data.

## Short answer
1. **Real systems group by words and time first, and add facts afterwards.** Facts are mostly used to describe an event, to search it and to link events, less to form it.
2. **Facts can help, but not all of them.** What happened (the action) and when carry most. Place and people help little in telling two similar events apart, because one long story shares them. Two independent sources agree on this: a crime news corpus and our own study 013.
3. **Best use for us:** words make a short list of possible pairs; facts decide only the doubtful pairs. Not facts as a filter, and not facts added to every score.

## How news archives work
| Step | What systems do | Sociality |
|---|---|---|
| Find articles | feeds and news sitemaps (Common Crawl news, Media Cloud) [earlier survey] | the same, 62 sources |
| Clean | drop very short pages, find copies | the same |
| Turn into numbers | TF-IDF of words. Event Registry: rarity of words counted over the last 10 days [passages, 1] | TF-IDF, whole archive |
| Group | each article joins the nearest group or starts one. Event Registry: cosine limit .4, **groups close when the oldest article is 4 days old** [passages, 1]. The EU monitor: 4-hour window, groups stay open while articles arrive [earlier survey] | limit .38, 72 hours |
| Name the event | place, date, people and topics are read **from the finished group** [passages, 1] | partly |
| Link events | Event Registry links groups across languages with facts; Story Forest hangs events in story trees [passages, 1, 2] | not built |

So the 72 hour limit is normal. It exists for speed and to stop old groups swallowing new events. Dropping it needs a second step that links events, not one endless group.

## Do extracted facts help? What was measured
| Study | Result | Reading |
|---|---|---|
| Event Registry, "same event?" for pairs of **groups** in two languages [passages, 1] | text links alone 78.3%, people, places and keywords 88.5%, both 89.4%; place yes/no with time difference and one more simple feature 54.8% | Facts are strong between whole groups. A bare "same place" is nearly useless |
| Saravanakumar 2021, stream of English news [passages, 3] | TF-IDF 86.4, with time 91.7, with an entity-aware language model 94.8 (without the entity part 92.0) | Time adds 5 points, marking names 3. Their TF-IDF already has separate lists for names |
| Bugert 2021, **gun crime news** [passages, 4] | hiding the action or the time hurts most; **place and people "barely contribute"** | Crimes of one kind share places and words; the action and the day differ |
| Gu 2025, terror reports, against experts [passages, 5] | TF-IDF search F1 .10, embeddings .59, a language model reading pairs .63 (after cutting long digests into events); .35 without the cutting | Reading pairs helps most where events look alike. Still "not reliable" without people |
| SemEval 2022, second-placed system [passages, 6] | adding place, organisation, date and number similarity gave a significant gain; most of its worst errors rated different stories about the same people or topic as too similar | Same trap as ours |
| Story Forest, Tencent [passages, 2] | keywords make topics, then a trained "same event?" check on pairs: V-measure .71 to .96 | **Two steps beat one** |
| Jiang 2021 [passages, 7] | text beyond the first few hundred words adds little | Headline and opening are enough to extract from |
| Our study 013 [own] | facts added to every score: -.01 to -.03; "different place" as a veto -.06; same story shares a rare name 61%, same event 89% | Place, people and type belong to the story |

**Crime systems.** A Modena group combines crime type, description, place and date to find repeated reports of one crime [search, 8]: the owner's idea. Their scores could not be read here. Extraction itself is imperfect: Giveme5W1H is right .82 of the time on who, what, when, where, and "what" is its weakest [passages in the earlier survey, 9].

## What to extract, in order of worth
| Fact | Worth | How, without a neural network |
|---|---|---|
| **What happened** (action: died, arrested, sentenced, seized) | high | word lists of 17 types exist (`facts.py`); compare the action words themselves, not only the type |
| **When it happened**, not when it was printed | high, but found in only 4% of our articles | "yesterday", weekdays, dates |
| **Numbers**: dead, injured, rupees, kilos | promising, not measured by any source read | number with its unit; 11 dead against 11 lakh |
| Rare names | already in TF-IDF | keep for linking events into timelines |
| Place, crime type | low for grouping, **high for search, maps and filters** | exists |
| Main points | not measured for grouping in what was read | first two sentences |

## Proposal (nothing built)
**Step 1:** words and time give a short list; clear pairs are joined, clear strangers are not. **Step 2:** for pairs in the doubtful middle, a small trained rule (logistic regression, explainable) looks at action, event day, numbers, names, place, same paper. **Step 3:** facts are saved for every event, for search and filters. **Step 4, later:** facts link events into timelines beyond 72 hours.
*Test:* tuned on the 555 articles, judged on **newly labelled** days: the 379 have now been used too often. *First look:* how many of the pairs 012 misses lie in the doubtful middle? If few, step 2 cannot help.
*Risk:* 013 already found no gain from facts over all pairs. New here is only the use on doubtful pairs, with action and numbers.
A language model for step 2 has the strongest evidence, but the PRD says no neural networks in version 1. That is the owner's choice.

## Not known
Whether any of this holds for Indian English local news; the Modena scores; two PDFs (Zavarella 2020 on repeated conflict reports, and Modena 2022) could not be read. Numbers of different studies cannot be compared: other data, other measures.

## Sources
1. [Rupnik et al. 2016, News across languages (Event Registry)](https://arxiv.org/abs/1512.07046) 2. [Liu et al. 2018, Story Forest](https://arxiv.org/abs/1803.00189) 3. [Saravanakumar et al. 2021](https://arxiv.org/abs/2101.11059) 4. [Bugert et al. 2021](https://arxiv.org/abs/2011.12249) 5. [Gu et al. 2025](https://arxiv.org/abs/2503.06778) 6. [Singh et al. 2022](https://arxiv.org/abs/2205.15812) 7. [Jiang et al. 2021](https://arxiv.org/abs/2112.06166) 8. [Rollo, Po and Bonisoli 2022](https://ceur-ws.org/Vol-3194/paper28.pdf) 9. [Hamborg et al. 2019](https://arxiv.org/abs/1909.02766). Not read: [Zavarella et al. 2020](http://ceur-ws.org/Vol-2794/paper6.pdf). Our own: `documentation/1-ds-math/1c-events/prereg-013-facts-first.md`, `papers-dissected.md`, `1a-collection/survey.md`.
