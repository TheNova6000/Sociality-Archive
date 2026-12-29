# C68. One event, or two steps of a story: count before building

> **Guide.** *What:* Card of one component: what others found, plan, result. *Use it when* you touch this component or have the same idea. *Watch out:* the last table says what was kept; marks are never moved.

Opened 2026-12-25. Source: [survey event-or-story-step](../../Abstractor/docs/surveys/event-or-story-step.md) (a helper's research, 2026-12-25 morning).

## What we learned and what it changes
| We learned | From | Change |
|---|---|---|
| The largest wrong joins are steps of one story and news of one kind | audit, EX30 | look for signs of a step: stage, place, number, opinion |
| A veto pays only if its sign is 3.5 to 4.3 times more frequent in wrong joins | survey (arithmetic) | **count first**, build only what reaches that |
| Others had no gain from verb lists, names and places | survey (WordNet on ECB+, Nallapati 2004) | low hopes |
| Teaching a model "same event?" matters more than its size | survey (HLGD .626 untaught, .828 taught) | proposal for version 2 |

## look105: the count (used sets; word lists fixed before the first count; `code/news_local/count_conflicts.py`, `results/look105/counts.txt`)
EQUAL joins 2,078 right and 1,102 wrong pairs. A sign must be 3.5 times more frequent in wrong joins to pay.
| Sign in the two headlines | in wrong joins | in right joins | times | F1 if all such pairs are cut (.700 now) |
|---|---|---|---|---|
| both are reviews, opinions, questions or lists | 3.0% | .4% | **6.9** | .701 |
| arrest on one side only | 8.3% | 1.6% | **5.3** | .703 |
| both have a stage, none in common | 4.6% | 1.0% | **4.8** | .701 |
| different places | 2.2% | .8% | 2.7 | .699 |
| one is a review, opinion, question or list | 17.2% | 7.0% | 2.5 | .689 |
| plan against done | 1.6% | 1.1% | 1.5 | .697 |
| reaction on one side only | 8.3% | 6.4% | 1.3 | .680 |
| numbers in both, none in common | 11.0% | 17.2% | .6 | .630 |
| both of one kind (police, court, record) | 11.3% | 20.7% | .5 | .612 |

**Reading:** three signs are real, but **rare**. All of them cut perfectly would give about +.003 each. Numbers that differ even speak **for** one event: two reports of one accident give different counts. **None is built.** This closes the proposals "stands alone" and "stage ladders" of the survey.
*Limit:* headlines only, English word lists by hand, pairs cut one by one (a real veto acts on groups).

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| look105 | signs of a story step, counted | real but rare, at most +.003 each | nothing built; "count before building" |
