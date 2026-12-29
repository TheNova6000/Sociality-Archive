# Study 013: pull out the facts first, then group

> **Guide.** *What:* A plan written before its test, with the result added. *Use it when* you check what was promised and what came out. *Watch out:* locked: this line was added on 2026-12-25, nothing below was changed.

Date: 2026-12-21. Written before any of it was run. On the 555 seen articles, so it helps us **choose**; it can't prove anything.

## The idea (Sri Krishna's)
Before comparing articles, take each one apart into **who, what, where and when**. Then compare those facts, or use them to narrow down which articles may be compared at all. For timelines, use the facts to find where an old event comes back.

## What the papers say
| Paper | What it does | How well |
|---|---|---|
| [Giveme5W1H, Hamborg 2019](https://ceur-ws.org/Vol-2554/paper_06.pdf) | Extracts who, what, when, where, why, how from news | 0.82 on the first four; "who" 0.91, "when" 0.78, "what" the weakest |
| [MUC-4, 1992](https://aclanthology.org/M92-1002/) | Fixed templates for terrorist incidents: type, date, place, perpetrator, victim, weapon | The classic crime template; listed from memory, not read today |
| [Arulanandam 2014](https://openalex.org/W2406908035) and [Crime Base 2019](https://doi.org/10.1016/j.ipm.2019.102059) | Pull crime type, place and people out of online newspapers | Abstracts only |
| [Rollo & Po 2020](https://doi.org/10.1007/978-3-030-62466-8_23) | **Find a crime's place, then remove repeated reports of the same crime**: our idea, for Italian news | Not readable here (403) |
| [Keith 2017](https://aclanthology.org/D17-1163/) | Names of people killed by police, from news. Keeps only sentences with a police word **and** a death word | General event extractors "perform poorly" on this task |
| [Gun Violence Corpus 2018](https://aclanthology.org/L18-1480/) | Starts from incident records (time, place, people), then finds the news about each | Built **on purpose** with many similar incidents |
| [Kumaran & Allan 2005](https://aclanthology.org/H05-1016/) | Names, topic words and text compared separately | Significant gains |
| [Story Forest 2017/2020](https://arxiv.org/abs/1803.00189) | Keywords → topics → events → **a tree of events per story** over three months | Used at Tencent |
| [Nothman 2012](https://openalex.org/W2103671634) | **Event linking**: tag each mention of an event with the article that first reported it | 150 documents, 501 links |
| [MemeTracker, Leskovec 2009](https://doi.org/10.1145/1557019.1557077) | Follows **phrases and quotes reused** across news over days | 1,810 citations |
| ICEWS, GDELT | "Who did what to whom", where and when, coded from news into a fixed list (CAMEO) | Political events |

**So the idea exists and is well studied.** Nobody has done it for Telangana crime news in English that we could find.

## What we build
Facts from headline, excerpt and saved names, using lists and patterns we can explain (no new software):
- **Where:** Telangana districts and towns, plus capitalised words after "in", "at" or "near"
- **What:** event type from word lists, e.g. murder, theft, drugs, accident, arrest, court, protest, festival, cricket
- **When:** "today", "yesterday", or a weekday, turned into a date using the publication time
- **Who:** capitalised names, with rare names counting more

## Questions and predictions
| # | Question | Prediction |
|---|---|---|
| 1 | How often does each fact come out at all? | Place in about 60% of articles, type in 40%, a name in 80% |
| 2 | Narrowing: only compare articles sharing a place, name or type. How many true pairs survive? | About 90%, while removing most false pairs |
| 3 | Do facts added to the words raise F1, judged without the precision rule and on unseen stories? | A little, about +0.02 |
| 4 | Does a different-place or different-type veto raise precision? | Yes, but it costs recall, because extraction misses things |
| 5 | **Timelines:** for pairs more than 24 h apart, do facts recognise the same event better than words? | Yes, clearly: names and places survive when the wording changes |

## Limits known in advance
- No hand-checked facts, so extraction quality is judged by looking at samples.
- The 15 late pairs come from only 5 events. Any result on them is a hint.

---

# Results (2026-12-21)
Scripts: `pipeline/process/facts.py` (tested in `tests/test_facts.py`) and `pipeline/validate/study_facts.py`.

| # | Predicted | Found | Right? |
|---|---|---|---|
| 1 | Place 60%, type 40%, name 80% | Place 56%, type 59%, a name 99%; a day other than publication only 4% | Roughly |
| 2 | Narrowing keeps 90% of true pairs, drops most false pairs | Sharing a place or name keeps 91% of true pairs and 9.5% of false pairs. **But plain word similarity above 0.15 keeps 94% of true pairs and only 0.5% of false ones** | Works, but words narrow better |
| 3 | Facts added to words: +0.02 | −0.01 to −0.03 on unseen stories. Narrowing by facts first: +0.005, a coin toss | No |
| 4 | A veto raises precision | Different place: −0.06. Different type: −0.03 | No |
| 5 | For pairs over 24 h apart, facts beat words | Shared rare names alone: AUC 0.96, the same as words. Words and facts together: **0.98**. Only 4 events, so a hint | Partly |

## Why facts didn't help grouping
| | Same event | Same story, other event | Other story, within 72 h |
|---|---|---|---|
| Share a rare name | 89% | **61%** | 5% |
| Share a type | 61% | **51%** | 6% |
| Share a place | 25% | 9% | 4% |
| Words above 0.3 | 67% | **10%** | 0% |

**Who, where and the type of event belong to the story, not the event.** Day 6 and day 7 of "no new Nipah cases" have the same place, people and type. What separates events is *what happened, and when*. Those are the hardest facts to extract: in Giveme5W1H, "what" scored lowest. The words already carry these facts, and TF-IDF already weights rare names highly. So adding them counts the same thing twice.

Extraction also makes mistakes, which can be seen in the samples: "drugs" and "college" taken as names, a type found in the excerpt rather than the headline.

## What it does show: two signals for two jobs
| Job | Best signal |
|---|---|
| **Event**: these reports describe one happening | Words, close in time |
| **Story / timeline**: this event continues that one | Facts. Same story shares rare names 61% of the time, other stories 5%. Over 24 h, facts plus words score 0.98 |

Our earlier "story first, then events" test failed because it used words for both levels. Story Forest also uses different signals per level. **The next study should keep words for events and use facts to link events into timelines**, tested on longer time spans than our two days.
