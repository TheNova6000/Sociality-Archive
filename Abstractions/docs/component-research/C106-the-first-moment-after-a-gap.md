# C106. The first moment after a gap

> **Guide.** *What:* Card of one component: a blind spot, its repair, plan, result. *Use it when* a state that is visited seldom stays glued to another. *Watch out:* the repair is ours and small; the test data are made to have this fault.

Opened 2026-12-27 16:31, while the test on new people was being built ([C105](C105-new-people-and-the-real-rival.md)). In a made-up recording with four plain activities the hidden Markov model found all four, **the ladder three.** By the lab's rule (13G) no plan with a known fault is sent, so this comes first.

## 1. The blind spot (calculated, nothing guessed)
Order of the activities: walk, sit, walk, **stand**, sit, **lie**. *Stand* and *lie* land in one box. They never follow each other: between them the person sat.
| Two plain activities alone in a box, true names | decomposability |
|---|---|
| walk against sit | 13.5 |
| sit against lie | 24.8 |
| **stand against lie, never next to each other** | **.89: stays glued** |
| the same after the repair | **1.30** |

**Why:** the equation asks *does the name help to predict the next moment, when the two moments before are known?* Within one visit the past already tells nearly all. The great leap from standing to lying happens **outside** the box. And the first moment of every visit, which has no past inside the box, **was left out of the count.** Exactly there the name is worth most.
**Whom it hits:** states visited once or a few times, with other things in between. That is how recordings of people look, and it may be why the ladder stopped early for 5 of 16 people in EX45. *May be: not checked on them; they are seen data.*

## 2. The repair
A message must describe **every** moment. The first one after a gap is now counted too:
> gain = its length in bits as one of the whole box − its length as one of its part  *(both without a past)*
> cost = naming its part, H(shares of the parts among such first moments)

The second moment has only one past step in the box; it is still left out, on the safe side. A box without gaps, like a whole recording, has one such moment, so nothing changes there.
**Could noise pass now?** One bell cut in the middle gains .73 bits at a first moment, its name costs 1. No, by formula.

## 3. Sources
No new search. The rule comes from the description length we use already (C95 to C97): a code must cover all data. Switching models handle it by a starting chance for each state, as the hidden Markov model in `code/bothways/hmm.py` does (Baum-Welch, textbook).

## 4. EX49: plan. One change
**Data, fresh seed 8412, 40 sets each:** the fifteen kinds of EX48, and four new ones:
| Kind | What |
|---|---|
| `once`, `once1`, `once2` | nine small states in three big ones, **each visited once,** 60 to 200 steps, in mixed order; distances as `easy`, `medium`, `hard` |
| `drift` | two plain states, left every 15 steps or so, with a slow drift inside that is **no** group: many gaps, nothing to find below |

Arms: ONCE (Abstractor), BEST (EX48), **ENTRY** (with the first moments).
**Marks, set by the owner's yes 2026-12-27 16:35, before any run; they do not move**
| Mark | |
|---|---|
| **W1** | ENTRY invents in at most **4 of 40** sets of each of `white`, `memory`, `walk`, `wave`, `trend`, and makes more than the two true boxes in at most **4 of 40** `drift` |
| **W2** | `once` kinds: small groups above BEST (whole 95% interval above 0) |
| **W3** | the nine older kinds with groups: neither big nor small ones lower than BEST by more than .01 (whole 95% intervals) |
| **W4** | at most **18** boxes on average over the twelve kinds with groups |

**Predictions:** W1 75%, W2 60%, W3 90%, W4 85%; all four 35%. *(W2 stood at 85% until the self-check: in one made-up `once1` series the repair changed nothing.)*
**Pre-mortem:** (1) `drift` is the risk: each visit sits at another height, and first moments may look like groups. (2) The spread of the whole and the parts at first moments is taken from all items, a small sin in favour of cutting. (3) States close together (`once2`) may stay glued all the same.
**If it passes:** EX50, the 38 new people (C105), with this ladder. **If W1 fails:** the ladder of EX48 goes to the people, with the blind spot named.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| calculation, 2026-12-27 | why is a plain group missed? | the first moment after a gap was not counted: .89, with it 1.30 | the repair |
| EX49, trial | faults and time | 38 sets in 98 s, no faults; the repair changes nothing on the `once` kinds: the ladder of EX48 finds these states already | the owner decides whether the full run makes sense |
| calculation, 2026-12-27 | when does it matter? | at 6 spreads apart little, and only for visits of 10 to 40 steps (.36 to .47); very far apart it decides (.89 to 1.30, section 1) | the blind spot stays open |
| **EX49** | first moments | **dropped by the owner after the trial, counts as not passed** | not kept; the switch `entry` stays in the lab |
