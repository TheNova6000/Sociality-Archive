# C83. Take an article apart: what is known already, what is new?

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. The owner: *"a new article can have total new information or some information from past ... we need to make the system disect article into already known and new information by which even analysis paper ... can have extra information like prediction and their prespectives"*. **First trial run; waits for the owner's answers.**

## Why
A written review of look111, passed on by the owner (author not stated, so not used as labels): the bundles are parts of an **event**, not yet the **same information**. Medals of all sports, all fog reports, 7 and 8 dead lie together. An article often says several things, so one box per article cannot be right.
**Change:** the unit is a sentence, not an article. Every event keeps a growing list of facts. Each sentence of a new article is *known* (joins a fact), *changed* (same fact, other number) or *new* (opens a fact).

## Sources
| Source | Finding | For us |
|---|---|---|
| Soboroff, Harman 2005, "Novelty Detection: The TREC Experience", H05-1014 [parts read] | exactly this task: new sentences in an ordered stream. "A hard problem": a sentence holds little data, the threshold is critical and difficult; opinions much harder than events; people differ too | start with events; measure two readers |
| Ai and others 2024, NovAScore, 2409.09249 [abstract] | novelty of a document from its small pieces of information, each compared with the past | same plan; they use language models, we do not |
| Ghosal and others 2018, TAP-DLND 1.0, 1802.06950 [abstract] | news by event, labelled as new or not, whole documents | possible public test; downloading needs the owner's yes |

## What we have
Titles for all; excerpt or opening of about 300 letters for part; **no whole articles are saved**. Pages read: 3,500 with an opening. In the largest events 19 of 64, 11 of 50, 21 of 45 were read. Analysis stands mostly deep in the text, so it cannot be tested with this.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| **look112** (2026-12-25 15:31) | known, changed or new, one event | **VOID (2026-12-25 15:31): the 40 answers came from ChatGPT, not from the owner, and it withdrew them as careless.** No verdict | open until a person has judged |

## look112, the trial (the owner's yes, 2026-12-25; `code/facts/`)
**Data:** the event "Trump meets Eisenkot", 50 articles, titles and the openings we already have, cut into sentences, in order of time. Only word numbers go to Kaggle. A sentence that mostly repeats its own article is left out.
**Rule, fixed before the run.** For every sentence: which *earlier* sentence of *another* article already says most of it? Words count by their rarity inside the event (weights of C59, K = 5). *Said already* = share of the weight of its words found in that one earlier sentence (one way: only the new one must be covered).
- **known:** at least half is said already, and more than in 95% of 200 copies with words exchanged
- **changed:** the same, but each of the two has a number the other lacks ("three" = 3)
- **new:** all others. It opens a new fact; known and changed join the fact of their sentence.

Half is our own number: "most of it". Beside it, only described: luck alone; half alone.
| Mark | |
|---|---|
| **K1** | with the owner's answers on the first 40 sentences, given before the system's are shown: the same answer known or changed / new in at least 75%, **and** at least 10 points above always giving the more frequent answer |
| **K2** | in exchanged copies at most 5% of the sentences are called known or changed |
| **K3** | changed: only counted and shown, too few for a mark |
**Names:** an event is called by the words most of its titles share. Shown, not marked.
*Predictions:* K1 45%; K2 95%. Main error: the same in other words is called new.
*Pre-mortem:* 40 sentences are few (one answer = 2.5 points); long sentences say several things; the owner's "known" may mean the subject, not the fact.
*Before any result was read (version 1 on Kaggle not fetched):* proofreading the sheet showed torn half sentences, as openings are cut at 300 letters. The cutting was repaired, incomplete last pieces are dropped, and the run sent again (version 3; version 2 still cut at "Dec."; also not fetched). Rule and marks unchanged.

**K2 is void (seen after the run):** a sentence of a copy counts only above the 95% line of the same copies, so at most 5% is built into the rule. 2.9% shows nothing. What can be said: "at least half" alone would call 9.6% of the sentences in exchanged copies known. Only K1 decides.

> **VOID (2026-12-25 15:31): the 40 answers came from ChatGPT, not from the owner, and it withdrew them as careless.** Everything below that says "owner" means ChatGPT and proves nothing. Its later corrections are not used either: they were made after my hints. Points 3 and 4 (faults seen in the system itself) stand.

## Result of look112 (2026-12-25 15:26; `results/look112/after-answers.txt`)
| | system: known | system: new |
|---|---|---|
| **owner: known** | 8 | 6 |
| **owner: new** | 3 | 23 |

1. **K1 passed, with nothing to spare:** 31 of 40; 30 were needed for both parts.
2. **The answers themselves are in doubt.** Sentences 13 to 29 and 32 to 40 go new, known, new, known without a break. Some do not fit the words: 27 is almost the same sentence as 25, called new; 36, 38 and 40 repeat "no immediate plan" of 32, called new. Asked of the owner, not assumed.
3. **Plain faults of the system, whoever judges:** 36, 38 and 40 are called new although the fact is known (said .40 to .49, just under half). Long sentences share a small part with a short earlier one.
4. Nothing was called changed: this event has hardly any changing numbers. The kind is untested.
5. Luck alone 78%, half alone 75%: no difference that 40 sentences could show.
*Predictions:* K1 45%, passed. Main error "same in other words is called new": right (6 of 9).
**Next:** a second reader fills the same sheet without seeing any answers; then an event with changing numbers.

## Claude's reading of sentences 41 to 85 (2026-12-25 15:36, asked for by the owner; `results/look112/claude-41-85.txt`)
**An AI's judgement, by the one who wrote the rule:** answers fixed before the system's were seen, no mark set, no proof. Used to find faults.
| | system: known | system: new |
|---|---|---|
| **Claude: known** (27) | 9 | 18 |
| **Claude: new** (17) | **0** | 17 |

Same in 26 of 44 (59%, 43 to 73%); always "known" gives 61%. **As a yes or no it is no better than guessing.**
1. **When it says known, it was right every time (9 of 9). It finds only a third of the known ones.**
2. **The measure is good, the line is not:** a known sentence has a higher share than a new one in 93% of the pairs.
3. **The luck test is too strict for short titles:** "Trump says no immediate Iran action" is covered to 1.00 and still called new.
4. Other faults: the same in other words ("nothing immediate"); a fact spread over two earlier sentences.
**Next:** learn the line on one set of events labelled by people, judge it on others. Not on these answers.

## A fresh reader without context (the owner's idea; written before its answers)
A new sub-agent gets only the 85 sentences and the instructions of the sheet, not the rule, not any answers. Reported: how far it agrees with Claude on 41 to 85 (are those answers fair?), with the system on all 85, and how well the measure orders known and new. Still an AI: no mark, no proof.

### Its answers (2026-12-25 15:40; `results/look112/fresh-ai.txt`)
| | |
|---|---|
| fresh reader and Claude, 41 to 85 | the same in 42 of 44 (not 76 and 83) |
| rule of look112 against the fresh reader, 84 sentences | **58%**; always "known" 65%: the rule as fixed does not work |
| "known" said by the rule | right 20 of 20, but only 20 of 55 found |
| order: known above new | **91% (84 to 96%)** |
| line learned on 1 to 40 (.33, no luck test), tried on 41 to 85 | 86%; always the same 66% |
| line learned on 41 to 85 (.29), tried on 1 to 40 | 80%; always the same 65% |

On its first 40 answers the rule has 62%, so mark K1 would not have been reached. The learned line was looked at after the run; both halves are one event with the same sentences coming back, and the reader is an AI. **A clue for the next test, not a result.**
**Next test:** share said already, one line of about .3, no luck test, on other events; events with changing numbers among them.

## look113, three other events (the owner's yes, 2026-12-25; written before any answer; `code/facts3/`)
**Events:** the other large ones with changing numbers: Hasina and the clashes (64 articles), strikes and truce in Ukraine (45), fog in Delhi (36). The Games are left out (many separate results). Judged: the first 60 sentences of each, in order of time.
**Rule, fixed:** *said already* as in look112; **known from .30**, no luck test; changed = known, and each of the two sentences has a number the other lacks.
**Reader:** one new sub-agent without context, only the sentences and the instructions. An AI, not a person.
| Mark | |
|---|---|
| **M1** | new or told before (known and changed together): the same in at least 75% of all sentences, and at least 10 points above always the more frequent answer |
| **M2** | told before stands above new in at least 80% of the pairs, in **each** event |
| **M3** | changed: at least half of the reader's are found and at least half of the system's are right; judged only if the reader has 8 or more |
Beside it, no mark: plain share of words without weights; place in the row alone (later sentences are more often known).
*Predictions:* M1 50%, M2 60%, M3 25%. *Pre-mortem:* dates count as changed numbers; Hasina's name fills short titles.

*Version 1 on Kaggle stopped at its own self-check (0/1 given where false/true was needed, in the check, not in the rule); version 2 sent. No answer had been seen.*

### Result of look113 (2026-12-25 15:47; `results/look113/result.txt`, `why.txt`)
| | Hasina | Ukraine | fog | all |
|---|---|---|---|---|
| same as the reader | 75% | 64% | 60% | **66%** (59 to 73%) |
| always "told before" | 72% | 69% | 83% | **74%** |
| order | 84% | 80% | 79% | |
| order, words without weights | 83% | 78% | 68% | |
| "told before" right | 30 of 32 | 24 of 29 | 27 of 29 | 81 of 90 |
| found | 30 of 43 | 24 of 40 | 27 of 48 | 81 of 131 |

**M1 NOT PASSED** (66%, less than always one answer). **M2 NOT PASSED** (fog 79%, 80% needed). **M3 passed, narrowly:** 12 of the 22 changed facts found, 12 of 21 reported are right.
1. **What holds:** when it says told before, it is right nine times in ten; death tolls, drones and flights are recognised as changed.
2. **What fails:** 50 of 131 told sentences are called new: the same in other words, mostly in long opening sentences. No line repairs that for all events.
3. **A fault of my design:** the reader counts what the same article has said, the rule does not. Its effect is in `why.txt`, looked at after the run.
4. The line of .3 from the first event did not carry over well enough.
*Predictions:* M1 50% no, M2 60% no, M3 25% yes. An AI judged.

**Why it missed, looked at after the run (`why.txt`; a clue for a next test, no result):**
| Compared with | same at line .30 | order: Hasina, Ukraine, fog |
|---|---|---|
| one earlier sentence, other articles (as run) | 66% | 84, 80, 79% |
| one earlier sentence, own article too | 68% | 86, 80, 81% |
| **everything said before, together** | **81%** (always one answer 74%) | 83, 85, 86% |

A long sentence repeats several earlier ones, a piece from each. Comparing it with one sentence cannot see that. My design fault (own article) explains only 2 points. Next version, to be tested on events not used yet: compare with everything said before.

**Corrected after the review of C84 (2026-12-25):** the 81% against 66% above is mostly the line .30, which suited "everything together" and not "one sentence". With its own best line each has 80.7 and 81.8%. In order the two are alike. "Everything said before is better" is not shown.
