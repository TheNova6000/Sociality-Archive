# C107. Pull stray articles back

> **Guide.** *What:* Card of one component: loose and misplaced articles of a story go back to where they belong; causes, sources, design, proposed marks. *Use it when* you build EX51. *Watch out:* nothing is built; the marks count only after the owner's yes; the Olympics news is well known to us.

Opened 2026-12-27 17:24. The owner: *"we need a very good way to solve this"* and *"its happening normally because of our system isnt that perfect"*; then "Yes, plan it" to a second look at near misses (I164).

## 1. The first idea was checked before it was planned, and it is too small
**Idea:** join two stories that just miss the line. **The most it can gain,** if the judge never errs (`code/newsbits/ceiling.py`, Olympics news sorted by people, labels used):
| | F1 | events of 2 articles torn |
|---|---|---|
| app, .22 | .448 | 17% |
| perfect judge for all that meet by .18 | .488 | 14% |
| perfect judge for all that meet by .14 | .532 | 12% |

**Correction:** "all ten pairs just missed" (`results/torn`) came from pairs chosen because they were near. It does not hold for torn events in general.

## 2. What really became of the torn events of 2 to 5 articles (102 of 428)
| Where the articles outside the main piece are | |
|---|---|
| alone | 104 (62%) |
| **inside a story of another event** | **49 (29%)** |
| in a second story of their own event | 14 (8%) |

73 of the 102 are not whole again even at .08. **Why:** average linkage never takes a join back. An article that once went to the wrong story stays, and its true partner is left alone. The mean over a whole story also hides one very strong partner.

## 3. The repair: what the ladder does already
In EX44 to EX48 stray items are pulled back to the part that describes them best; that step helped the ladder to pass. The app has no such step.
1. Start from the app's stories (.22), unchanged.
2. Every article asks: which story within reach in time describes me in the fewest bits: mine, another, or none?
3. **Gain** = bits saved by the words it shares. A rare word counts much, a common one little; words that stand side by side in the same articles count as one (as in `why.py`).
4. **Price** = log2 of the number of stories it could have gone to. Who looks at 500 stories finds something like itself by luck. No threshold is chosen with labels.
5. It moves only if gain > price. Two rounds at most.

*Example:* "four workers die in toxic gas leak at Durgapur steel plant" asks the Durgapur story: *Durgapur, four, worker* are shared, and the first is rare.

## 4. Sources
| Source | How read | What we take |
|---|---|---|
| Santos and others 2022, [2204.13418](https://arxiv.org/abs/2204.13418) | [passages] | a taught step that merges stories raised F1 from 93.76 to 97.21 and B-cubed from 89.24 to 90.10, **across languages**; for English alone their system stays below others. Repair after grouping can help; theirs is taught with labels |
| Gallé and others 2016, [1607.05142](https://arxiv.org/abs/1607.05142) | [passages] | names beside words were slightly **worse** than words alone at first; names alone worse still; only after the names were cleaned did they help. So no names on their own |
| Our look85 | own | names must meet: -.032. The same lesson |
| Our look102 | own | a taught judge of whole groups: .613 against .676. No taught judge here |
| Our EX47 | own | bits for **every** join: .333 against .447, too careful. Here bits only move articles |

## 5. EX51: plan, not sent
**Data:** Olympics news, 4,009 English headlines, 729 events, sorted by people. *Known to us from EX33 and EX47; the design was shaped by it. A pass here is a development result.* If it passes: once, unchanged, on labelled news never used; a download needs the owner's yes.
**Arms**
| Arm | |
|---|---|
| LIVE | the app |
| **PULL** | the repair |
| LOOSE | the app with a looser cut that gives as many stories as PULL: **is it more than a looser line?** |
| ALONE | only single articles may move (described) |
| PERFECT | always the right story, if it is among those asked (described: the most possible) |

**Marks, set by the owner's yes 2026-12-27 17:26, before any run; they do not move**
| Mark | |
|---|---|
| **Q1** | torn events of 2 to 5 articles: from 24% to at most **20%** |
| **Q2** | F1 above LIVE, whole 95% interval above 0 (events drawn again) |
| **Q3** | B-cubed F1 above LOOSE, whole 95% interval above 0 |
| **Q4** | stories that mix events: at most **25%** (LIVE 24%) |
| **Q5** | words dealt out by chance: at most **5%** of the articles move |

**Predictions:** Q1 35%, Q2 45%, Q3 45%, Q4 55%, Q5 75%; all five 15%.
**Pre-mortem:** (1) many true partners share no rare word in the headline ("dies" and "tribute"): no word method can help. (2) One sport on one day: athletes' names are shared by several events and pull wrongly. (3) Large stories attract, because they hold more words; the bits must count the size of the story. (4) Words in company counted twice.
**What building it changed (17:34, before any run; the marks did not move).** Code: `code/newsbits/pull.py`, `ex51.py`, `read51.py`; seed 8414.
| Found | Done |
|---|---|
| the yes-or-no model of EX47 fines a headline for every word of the story it leaves out; a headline has no room for them | a story is a word book; the gain asks how well it foretells the words that **are** there. The mixing share L is fitted to the archive, without labels |
| asked one by one in time, the partners followed a misplaced article into the wrong story and two events were glued | the clearest move first, then everyone is asked again |
| a lone article joined the wrong story where its partner sat | it asks the partner first: would you rather come out to me? |
| the interval of B-cubed was lopsided: events drawn twice counted against themselves | every article keeps its precision and recall; only its weight changes |

**Q5 read exactly:** a move is a move **into** a story (step 5 above: only that has a price). Articles that leave a story to stand alone are counted apart; in dealt-out words there are no events, so leaving is right there.
**Self-check on made-up titles:** one stray an event: F1 .69 to .98 and more, three seeds; several strays: .70 to .96 and more; nothing wrong: 1 of 450 moves; words dealt out: 0 joins. At 4,008 made-up titles .810 to .900 in 63 s. *Made-up events have words of their own, real ones share athletes and sports: this shows that the code does what it should, not that it will pass.* `read51.py` gives the known numbers of EX47 (.447, .761, +.115).
**Known limit:** an event whose articles all sit in a wrong story has no home to go back to; no step takes stories apart.

**If it fails:** the headline is the limit; then excerpts and article text are the next step, not another rule on headlines.

## What the experiments showed
| Test | Aim | Result | Kept |
|---|---|---|---|
| calculation, 2026-12-27 | how much can a second look at near misses gain? | at most 17% to 12% for events of 2 | the first idea is dropped |
| calculation, 2026-12-27 | where are the torn articles? | 62% alone, 29% in a wrong story | the plan above |
| **EX51** | pull back | **not passed, 2 of 5:** torn 24.8% (LIVE 23.8%), F1 +.004 (-.003 to +.014); lone articles joined 20 right, 24 wrong | not kept; more text than the headline is needed |
