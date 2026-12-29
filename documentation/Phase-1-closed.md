# Phase 1 is closed: what we have, what we learned, how to go on

> **Guide.** *What:* End of the first phase: state, lessons, way back, next phase with Bay's lab. *Use it when* you return after a break. *Watch out:* a record of 2026-12-25; write a new document for the next phase.

25 December 2026. Started 20 December (Sociality) and 21 December (Abstractions). The owner: *"this is the end of this development phase and we shall return again going deeper and work on bays lab with this"*.

## 1. What stands
| Part | State |
|---|---|
| Collector | runs on the Oracle server every 30 minutes, about 60 papers |
| Archive | 26,538 articles, 15,955 stories |
| Events, bundles, details | 468 stories of 5 or more articles have bundles and a timeline by day |
| Search, API, website | work; states and topics as filters; phone and dark mode |
| Library `Abstractor` | `abstract(data)`: any data without labels in, a tree or "nothing here" out |
| Report, slides, study notes | written; yellow gaps in the report are for the owner |
| Tests | 90 Python, 18 API, 8 library; 18 typical news situations, 11 solved |

The ladder as built: **event → bundle → detail → article.** The ladder as wanted: **story → event → bundle → detail → article.**

## 2. What was shown, and what was not
| Shown | Not shown or failed |
|---|---|
| Events: better than our first method on two clean tests, one labelled by people (.448 against .372) | No gain on three other news tests; trained networks are better on public sets |
| One machine finds known groups in five kinds of data | It does not say which level is wanted; two levels surely only in texts |
| It says "nothing here" on data without groups (99 of 100) | The tree depends a little on the draw of luck |
| Known or new: 72%, guessing 50% (AI readers) | Bundles: .916, but "everything is one bundle" has .921 |
| Recursive ladder: better in noisy tables | Recursive ladder: worse in texts |

## 3. What we learned
1. **Clean input beats clever ideas.** Website menus saved as text cost more than most methods gained.
2. **Decide late.** Headline by headline tore bundles apart; the whole story at once put them together.
3. **Ask the owner what the word means.** With "one message and its reactions" two readers agreed on 23 of 24 stories. With our own rule they had not.
4. **One good example proves nothing.** Two levels repaired the truce story and harmed the others.
5. **Suggest, do not force.** Hints help a little after the judge, and harm as a rule.
6. **Check the test, not only the method.** Four times the fault was in our test: luck copies made wrongly, a mark that could not fail, made-up words that spelled out their group, answers by ChatGPT taken for a person's.
7. **Shared words show the subject, not the message.** Counting words ends near here.

## 4. The largest open problem: time
Likeness fades with the hours, so nothing more than 73 hours apart is joined directly. Hasina's return became 11 stories. The owner does not want this limit. Plan: `Abstractions/docs/component-research/C89-stories-over-many-days.md`. It needs 14 days of news or more; the collector is filling them.

## 5. The next phase: Bay's lab
The original wish was that this research becomes **fuel for Bay's lab**, not the other way round. Bay's lab keeps knowledge in three memories: *running* (just now), *session* (this conversation), *knowledge* (for good). Its modules are not bound to physics.

**What fits together**
| Bay's lab has | We have | Together |
|---|---|---|
| **slow forgetting**: strength = ln of the sum of t^(-1/2), every new report refreshes it | a wall at 73 hours | stories over weeks: a matter stays alive as long as it is reported. **First lead:** on 24 December slow forgetting was level on our news and much better on other news (look88; described, not a passed test) |
| facts with a count of supports | bundles: 30 articles, one message | support = independent papers for one message, not number of articles |
| concepts found by counting | names, near words, kinds of happening | merge words that mean the same concept |
| knowledge as a flat store | a tree with a check against luck | levels in the knowledge: which concepts belong under which |

**First steps, in this order**
1. Read, change nothing: Bay's lab `docs/System.md`, `research/Concept-Graph-Architecture.md`; here cards C53 (news memory), C43 (suggest, not force), C30 (averaging trees), C89 (time).
2. Smallest test: link events into stories with slow forgetting instead of the 48-hour fading (which causes the 73-hour limit), on public news with long stories. Plan and marks first. Our own news counts too (look88 already saw it level there), once there are 14+ days; control: shuffled times; AI labels are called AI.
3. Then `abstract()` on the lab's own concepts: does it find sensible levels, or say "nothing"?
4. Only then connect the two projects.

*Known from before, so not to be repeated:* three memories at once gave no gain for grouping events (look89); the surprise clue gave none (look87).

**The larger picture**, other fields and a language model without a neural network: [Future-applications.md](Future-applications.md).

## 6. How to come back
Open an AI in this folder and give it:
```
We return to the project after a break. Read CLAUDE.md, documentation/Phase-1-closed.md, documentation/To-do.md and the last 10 lines of documentation/Memory.md.
Check: how many days of news does the archive have now, does the collector run (python deploy/oracle/check.py), do all tests pass?
Then tell me in 10 lines where we stand, and propose the first step of section 5. Change nothing before my yes.
```

**State of things at the end**
- The website runs from the files: `npm run start:local` in `backend`, `npm run dev` in `website`.
- The online database is half updated. Run `npm run import` once before using `npm start`. Compressed traffic is switched on in `db.js` and not tried yet.
- The loop for news experiments is finished. Nothing runs on Kaggle.
- The older `Presentation.pptx` has a wrong number; use `Presentation-corrected.pptx`.
