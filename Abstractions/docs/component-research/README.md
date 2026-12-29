# Component research cards: index

> **Guide.** *What:* Index of all cards. *Use it when* you search for an idea. *Watch out:* one row for each new card.

One card per component, written before building (LAB-RULES §1b). Generated 2026-12-22 12:35 from each card's first heading; "used by" filled in by hand from the loop-5 log.

| Card | First heading | Used by |
|---|---|---|
| [C15-one-partition-from-a-tree.md](C15-one-partition-from-a-tree.md) | C15. Turning a tree into one partition, and scoring on the field's battery without k | A12 |
| [C16-tree-builder-for-shapes.md](C16-tree-builder-for-shapes.md) | C16. A tree builder for curved, long and uneven groups (draft) | A12 (F2 = 13, so it is needed) |
| [C17-many-methods-one-judge.md](C17-many-methods-one-judge.md) | C17. Many methods, one judge: combining clustering methods and choosing between them without labels | A12 (ceiling), EX1, EX2, EX3 |
| [C18-lumbermark-without-k.md](C18-lumbermark-without-k.md) | C18. Lumbermark's tree as a proposer, with the number of groups chosen without labels | EX2 |
| [C19-excess-mass-number-of-groups.md](C19-excess-mass-number-of-groups.md) | C19. How many groups: keep a split only if both sides rise above the valley more than luck gives | EX3 |
| [C20-levels-on-the-new-tree.md](C20-levels-on-the-new-tree.md) | C20. Levels on Lumbermark's tree: which zoom levels last longer than luck? | EX4 |
| [C21-each-side-against-its-own-ground.md](C21-each-side-against-its-own-ground.md) | C21. Is each side of a split real, compared with flat ground of its own local dimension? | EX5 |
| [C22-merge-the-answers.md](C22-merge-the-answers.md) | C22. Does merging many answers beat picking one? | EX6 |
| [C23-levels-from-two-trees.md](C23-levels-from-two-trees.md) | C23. Do two trees that must agree place the levels better? | EX7 |
| [C24-is-anything-left-to-split.md](C24-is-anything-left-to-split.md) | C24. Is anything left to split in this answer? A judge | EX8 |
| [C25-which-level-is-the-answer.md](C25-which-level-is-the-answer.md) | C25. Which level is the one answer? | EX9 |
| [C26-automato.md](C26-automato.md) | C26. AuToMATo: which hills of the density are real? | EX10 |
| [C27-a-judge-that-learns.md](C27-a-judge-that-learns.md) | C27. A judge that learns from data with known answers | EX11, EX14: not adopted |
| [C28-two-transformers-taken-apart.md](C28-two-transformers-taken-apart.md) | C28. TabClustPFN and TabK taken apart | EX12 |
| [C29-same-group-or-not.md](C29-same-group-or-not.md) | C29. Same group or not? Learning on the neighbour graph | prepared, no experiment yet |
| [C30-hbcl-tree-averaging.md](C30-hbcl-tree-averaging.md) | C30. What HBCL gives us: averaging over every way to cut a tree | prepared, no experiment yet |
| [C31-cut-fine-then-join.md](C31-cut-fine-then-join.md) | C31. Cut fine, then join: pieces joined by overlap (KNOB-SynC, Baudry, Hennig, UniForCE) | EX13: not adopted |
| [C32-smallest-region.md](C32-smallest-region.md) | C32. Choose the grouping that needs the least room for unseen points | research, practice only |
| [C33-answers-for-real-tables.md](C33-answers-for-real-tables.md) | C33. Better answers for real tables: shared-shape mixtures, starts, t, medoids, weights | prepared, no experiment yet |
| [C34-torque-as-extra-answers.md](C34-torque-as-extra-answers.md) | C34. Torque Clustering: its tree without its stopping rule, as extra answers | code written, toy checks only, no experiment yet |
| [C35-one-group-or-several.md](C35-one-group-or-several.md) | C35. One group or several? A separate question before the judge | EX15: not adopted, .025 worse |
| [C36-choosing-like-hbcl.md](C36-choosing-like-hbcl.md) | C36. How HBCL and Bay's lab choose between many methods; a judge that compares answers | prepared, no experiment yet; EX17 small test: +.015, carried into EX18 |
| [C37-practice-tables.md](C37-practice-tables.md) | C37. What the judge practises on: made-up tables (component 1, training data) | EX16: tables +.061, shapes -.012, not adopted |
| [C38-one-new-plan.md](C38-one-new-plan.md) | C38. The judge rebuilt from everything learned since EX14: table of learnings and what each changes (plan for EX18) | open; EX18's small test read 23:49: tables +.139, long tails harmed; look69 found a repair, EX19 tests it |
| [C39-which-columns-matter.md](C39-which-columns-matter.md) | C39. Which columns separate the groups, do the answers agree on them (owner's idea), and physics: how long a grouping lives when heated | open; look70: right idea, little new for the judge; look71: heat adds nothing; look72: magnets add new information on shapes; EX20 tests both in the judge; closure (look73, look74) stays out. Review: magnets fail on one-group sets; EX22: as columns of the judge they give nothing (-.002) |
| [C40-entropy-ladder.md](C40-entropy-ladder.md) | C40. Build the groups by balancing order and disorder, with a stop inside (the owner's idea; map equation) | open; look75: .648 against HDBSCAN .533 on 300 sets, all from one-group sets; too few groups otherwise |
| [C41-the-guide.md](C41-the-guide.md) | C41. The guide: learned quality of every group in a tree, then the best cut by recursion (HBCL's) | open; look76: .678 against judge D .754, but half D's loss by "too many" and right on other sets (better of both +.040); look77: does not help the judge (-.011 against shuffled) |
| [C42-category-columns.md](C42-category-columns.md) | C42. Tables with category columns: why the judge breaks there, how to scale them | open; look78: categories, not rounding, cause 20% of judge D's loss; look79: leaving them out lifts `steps` .400 to .832; EX20 .763 to .803; EX21: +.031 on fresh sets, real sets hardly move |
| [C43-suggest-not-force.md](C43-suggest-not-force.md) | C43. A new signal multiplies the judge's score a little instead of being a column (HBCL's suggestion step; the owner's idea) | open; first formula was wrong (review), rebuilt against chance; EX23: all hints together not shown to help, the ladder alone +.017; **EX24: ladder confirmed, +.007, passed, better than columns** |
| [C44-practice-on-real-tables.md](C44-practice-on-real-tables.md) | C44. Practice that resembles real tables: paper check of ClusBench (copies of real tables; all nine of our sets are in it) | open; allowed by the owner 2026-12-24 as a check first; **EX25: our judge is level with k-means there**; practice on it not started, loop stopped by the owner |
| [C45-news-as-groups.md](C45-news-as-groups.md) | C45. The system on Sociality's news: hundreds of tiny groups, similarity instead of columns, practice on labelled news | EX26: better than the live app, level with the simple recipe; look80: facts not shown to help; look81 (no article text) next |
| [C46-learn-from-public-headlines.md](C46-learn-from-public-headlines.md) | C46. Learning "same event or not" from 20,056 public headline pairs (HLGD), the cut set on our own news | look82: bar missed; the recipe stays, word clues are used up |
| [C47-meaning-without-a-network.md](C47-meaning-without-a-network.md) | C47. Meaning as one more clue: public word vectors made by counting (GloVe), no neural network, no news text leaves the laptop | look83: does not help (+.009 in a rule, -.126 mixed in) |
| [C48-published-ways-to-form-groups.md](C48-published-ways-to-form-groups.md) | C48. Louvain, label propagation, Markov, Potts and others against average link, on news | look84: none better; average link stays |
| [C49-published-ways-to-compare-articles.md](C49-published-ways-to-compare-articles.md) | C49. Relevance models, BM25, separate fields, names, article text, against letters of headline and excerpt | look85: none passes; article text +.023 on all three sets, not shown |
| [C50-does-the-recipe-travel.md](C50-does-the-recipe-travel.md) | C50. Does the news recipe travel: normal benchmark, other news; which part made the gain | look86: reading all at once matters most; HLGD good (described); **EX28, clean: not passed**, .499 against .495 |
| [C51-the-strong-models-taken-apart.md](C51-the-strong-models-taken-apart.md) | C51. Miranda, Staykovski, Saravanakumar, USTORY, SCStory, vmfstream: how they work, what to borrow | read; no run. Borrow: article text; meaning beside words (needs the owner) |
| [C52-surprise-clue-from-hbcl.md](C52-surprise-clue-from-hbcl.md) | C52. The surprise clue: how much less surprising is B after A; cache, classes and trigger links from HBCL | look87: level with letters, no gain |
| [C53-news-memory-from-bays-lab.md](C53-news-memory-from-bays-lab.md) | C53. Concept reader, support of a combination, slow forgetting, from the owner's Bay's lab | look88: together +.007, not shown; **slow forgetting much better on other news (described)**; look89: three separate blocks, no gain |
| [C54-same-information-in-other-words.md](C54-same-information-in-other-words.md) | C54. Concepts that stand in for each other, learned from our own surest groups | look90: learns true pairs (hc = high court); +.010 and +.004, not shown; again with article text |
| [C55-navigating-the-space.md](C55-navigating-the-space.md) | C55. The owner's original plan: learned pieces, vectors, time as rotation, navigation as attention, levels by zoom | look91: navigation fails; **the normal tree without time finds the ten stories of HLGD by its longest steady stretch, .840 (control, a clue)** |
| [C56-articles-as-sets-of-vectors.md](C56-articles-as-sets-of-vectors.md) | C56. The owner's idea in formal terms: an article is a set of word vectors, compared by matching | **look92: .643, level with the recipe; averaging .243**; ladder finds a level above events |
| [C57-likeness-as-a-profile.md](C57-likeness-as-a-profile.md) | C57. Likeness kept apart in many directions (many heads) instead of one number | look95: .647, highest so far, not shown; next: layers kept apart while grouping |
| [C58](C58-the-recursion.md) | the recursion: one rule used again | look97: **not passed**; stories .563 against .525 (normal tree) and .355 (events only), carried by one large story; joins by kind of news |
| [C59](C59-zoom-in.md) | zooming in: split a found group again | look98: **zooming helps (+.227, passed)**, new weights do not (+.020); court rulings fell into their stories |
| [C60](C60-clean-test-stories.md) | clean test EX29: one step up and zooming in against the normal tree | system frozen, 166 of about 1,900 articles labelled |
| [C61](C61-everything-together.md) | everything together | **look100 passed:** letters + text + first sentences .689 against .625; one small rule + entropy ladder .720 (described) |
| [C62](C62-word-ngrams.md) | word n-grams | rare phrases and vector phrases: not kept in look100; rare **combinations** kept |
| [C63](C63-suggestions.md) | the suggestion system: twelve tools hint after the judge | look101: **not passed** (-.001); hints lower the error, not the F1 |
| [C64](C64-clean-test-all-news.md) | clean test on all kinds of news | **EX30: not passed**; .704, recipe .567, live app .515; without one match .674, .639, .623 |
| [C65](C65-judge-groups.md) | a learned rule that judges groups; body map | look102: **failed**, .613 against .676 |
| [C66](C66-adjust-the-space.md) | adjusting the space, checked on other branches | look103: adjusting does not hold; **equal weights .708, recipe .668**, goes to the clean test EX30 |
| [C67](C67-language-knowledge.md) | is knowledge of language the missing part? | look104: a small sentence model adds **+.038** (.700 to .738); open; not for version 1 |
| [C68](C68-event-or-story-step.md) | one event or two steps of a story: signs counted before building | look105: signs are real but rare, at most +.003 each; nothing built |
| [C69](C69-debug-mode.md) | debug mode: the system taken apart into modules | **found: website menus taken for article text, +.015**; .862 is inside the tree but no sign reads it out |
| [C70](C70-found-or-invented.md) | is a level found or invented? | look106: without the shuffled check zooming invents in 100% of empty rooms, with it in 9 to 12%; true events stay whole |
| [C71](C71-voices-and-attention.md) | learned weights for the voices; words find their meaning by attention | **voices: no gain, equal .723 stays. Attention finds the meaning (.847 against .500) but not the events (.716)** |
| [C72](C72-one-way-suggestions.md) | lower levels suggest to higher ones, one way; is attention right where subjects mix? | **suggestions not passed** (.706 against .723); **attention passed on the edge for subjects** (.434 against .418), all neighbours alike .446 |
| [C73](C73-both-on-public-news.md) | both, suggestions and attention, on large public news | **EX32, attention: not passed** (.420 against .426 without, rare words .451); EX31 on hold, test part unread |
| [C74](C74-concepts-carry-facts-suggest.md) | concepts carry, facts suggest, on a trained space with places and people | review: meaning beside counted words, not instead; trained tables know Warangal and godown, not Revanth or HYDRAA |
| [C75](C75-ai-checks-the-groups.md) | an AI checks our groups on new news (judge of the test, not part of the system) | exam **not passed by one answer:** with the owner .84, but contradicts itself in 5 of 40; joins later steps of a story **Corrected 2026-12-25 15:33: the answers to the 40 pairs came from ChatGPT, not from the owner.** |
| [C76](C76-olympics-news.md) | our frozen system on news sorted by people (Tokyo Olympics) | **EX33 PASSED: .448 against .372 for the live app's way** |
| [C77](C77-last-test-miranda.md) | the last test: our model on the Miranda news stream | EX34: as it is not passed (.512 against .534); both adjusted passed narrowly (.505 against .480) |
| [C78](C78-one-machine-many-translators.md) | one machine, many translators: text, code, pictures, movement, animals (the owner) | **EX35: carries over 5 of 5, says none 5 of 5; as a flat grouping only 1 of 5 as good as standard methods** |
| [C79](C79-the-ladder.md) | how hard can it get: six steps, numbers and words, 40 sets each | **EX36: it sits on medium** (words 2 levels 40 of 40, numbers 14 of 40; hard 0 and 1) |
| [C80](C80-honest-luck.md) | the luck for counted data was dealt wrongly; repair | **EX37 passed all marks:** invented levels 59 of 60 before, 1 of 60 now; EX35 G2 withdrawn for news, code, animals |
| [C81](C81-less-strict-luck.md) | a luck test that sees several small groups side by side | **EX38: three marks passed, the fourth not:** made-up numbers much better, real data cut into pieces; old test stays |
| [C82](C82-bundles-by-zooming.md) | bundles of the same information, by zooming in inside one event | look111: good to the eye, invents nothing; excerpt mark not passed (2 of 5) |
| [C83](C83-known-or-new.md) | take an article apart into known, changed and new information | look113: **not passed** on three events; "known" right 9 times in 10, misses the same in other words |
| [C84](C84-ignore-what-is-known.md) | while comparing, ignore what is known (vectors, attention), bundles with names | **test on seven unused events passed: 72.0 and 71.2% (mark 70, guessing 50, AI readers)**; gain by attention not shown; timeline page |
| [C85](C85-bundles-of-the-finished-story.md) | bundles when the whole story is known | headlines .38 to .50 on used events; in the app; fresh test open |
| [C86](C86-message-and-extras.md) | two levels inside a story: message and extras | one story better, judged stories worse (.50 to .41); not adopted |
| [C87](C87-ladder-and-boxes.md) | the ladder together with the present boxes | no better line for details; **rung .12 = bundles by the owner's rule, in the app, not measured** |
| [C88](C88-many-cases.md) | bundles by the owner's rule on many cases, kinds of happening as a hint | **locked test not passed** (.916, always one bundle .921), better than before (.889); 18 unit cases |
| [C89](C89-stories-over-many-days.md) | stories over many days; the 48-hour fading is a limitation (the owner) | open idea; needs 14 days of news or more |
| [C90](C90-recursive-ladder.md) | the recursive ladder in the general machine | **not passed**: noisy numbers better, texts worse; a switch in the library, off |
| [C91](C91-jepa-prediction-as-the-ladder.md) | JEPA world models: a level is what still predicts itself when looking farther ahead | research only, nothing run; plan waits for the owner |
| [C92](C92-look-ahead.md) | looking ahead: group items by their predicted place; luck copies that keep the memory | EX40, planned, not sent |
| [C93](C93-luck-with-memory.md) | a luck test for data in the order of time | EX41 **not passed**: helps much, not enough; Abstractor invents in time series |
| [C94](C94-jepa-taken-apart.md) | JEPA taken apart: eleven parts, which are core, what each becomes without a network, order of building | research only |
| [C95](C95-the-entropy-ladder-as-one-equation.md) | the entropy ladder as one equation: a box is an abstraction if naming it costs fewer bits than it saves | theory and hand sums; EX42 drafted, after EX41 |
| [C96](C96-two-forces-one-equation.md) | two forces in one equation: order minus ties torn, over the price of changing the box | EX42 dropped after its trial, a miss; goes on in C97 |
| [C97](C97-the-ladder-both-ways.md) | the ladder both ways: stray items pulled back, a box judged by its best division | EX43 **not passed**: 3 of 4 marks; invents nothing, loses some small groups |
| [C98](C98-e-means.md) | e-means from Meta, a faster k-means, and its critics | not adopted (speed, not truth); three ideas taken, I139 to I141; nothing tested |
| [C99](C99-the-price-of-a-place.md) | the price of a place: every part pays by its own size | EX44 **passed, 4 of 4 marks**; weak on data that are no bells |
| [C100](C100-real-movement.md) | real movement: PAMAP2 and MHEALTH, 18 people | EX45 **not passed**, 3 of 4 marks; far better than Abstractor on real people, stops too early for some |
| [C101](C101-own-spread.md) | every part its own spread: one number a part | EX46 **passed, 4 of 4 marks**; but big groups lose .049 on unequal data |
| [C102](C102-two-forces-on-news.md) | the two forces on news: Sociality's grouping step, its cut .22 replaced by bits | EX47 **not passed**, 2 of 4 marks: more precise, misses more; Sociality keeps its cut |
| [C103](C103-the-shorter-of-two.md) | two ways of pulling back, the shorter description wins | EX48 **passed, 4 of 4 marks**: big groups repaired; bursts 36 of 40 |
| [C104](C104-answers-too-close.md) | answers too close: H-JEPA read again, and our word vectors | a look: .57 to .72; vectors suggest only |
| [C105](C105-new-people-and-the-real-rival.md) | 40 new people and a hidden Markov model as rival | EX50 written, not sent; waits for the owner; takes the ladder of EX48 |
| [C106](C106-the-first-moment-after-a-gap.md) | the first moment after a gap was not counted | EX49 **dropped after its trial**, no gain |
| [C107](C107-pull-stray-articles-back.md) | Pull stray articles back to their story | EX51 **not passed**, 2 of 5: headline words cannot tell the own event from a like one |
| [C108](C108-more-than-the-headline.md) | More than the headline: opening sentences | EX52 **not passed**, 3 of 5; the lead: openings in all three comparisons, +.14 on both sets, to be confirmed |
| [C1-units.md](C1-units.md) | Research card: C1, the unit of analysis (recordings as units), loop 3 task R3 (error E18, with E5) | R3; X35, X36 |
| [C4-luck-model-limit.md](C4-luck-model-limit.md) | Research card: C4, the luck model and the detection limit (loop 3 task R4, errors E13 and E19) | R0, R4; X22, X23, X88, X93, X94 |
| [C4b-luck-of-the-right-type.md](C4b-luck-of-the-right-type.md) | Research card: C4b, a luck model of the right data type (loop 4 task Q2, error E21) | Q2; X2, X88, X96 |
| [C7-search-control.md](C7-search-control.md) | Research card: C7, search control (how the tree is walked), for E3 (loop 3 task R1) | R1; X2, X6, X93 |
| [C8-level-evidence.md](C8-level-evidence.md) | Research card: C8, what counts as a level at a node (error class E4, with E3) | R1, R2, R5; X27 to X30, X53, X55, X61 to X77 |
| [C8b-change-of-process.md](C8b-change-of-process.md) | Research card: C8b, a calibrated "change of process" test (loop 3 task R2) | R2; X8, X10 |
| [C8c-whole-tree-switch.md](C8c-whole-tree-switch.md) | Research card: C8c, one switching height across the whole tree (loop 3 task R5, the fix for E16) | R5 |
| [C9-cross-branch-transfer.md](C9-cross-branch-transfer.md) | C9. Do levels found in one branch hold in another? (research card, 2026-12-22 11:01) | X78 to X87b (transfer, IGP) |
| [C10-luck-model-unimodal-margins.md](C10-luck-model-unimodal-margins.md) | C10. A luck model that keeps everything except groups (research card, 2026-12-22 11:15) | X88, X88b, X96 |
| [C11-knn-graph-clustering-baseline.md](C11-knn-graph-clustering-baseline.md) | C11. kNN-graph (spectral) clustering as the missing baseline (research card, 2026-12-22 11:33) | X90 |
| [C12-testing-a-graph-split.md](C12-testing-a-graph-split.md) | C12. How to test a split found by a graph method (research card, 2026-12-22 11:40) | X91, X91b |
| [C13-inheritance-stopping-rule.md](C13-inheritance-stopping-rule.md) | C13. The stopping bar: Meinshausen against the inheritance procedure (research card, 2026-12-22) | X93 |
| [C14-mixture-likelihood-ratio-test.md](C14-mixture-likelihood-ratio-test.md) | C14. A test with power against "two overlapping groups": the mixture likelihood-ratio test (research card, 2026-12-22 12:01) | X95, X96, X96b (addendum: ties) |

Each of C1 to C8c (written back 19:26) and C9 to C14 now ends with "What the experiments showed" (written back 12:58): what each test found and whether the card's idea held.

Not written: C2, C3, C5, C6 (numbers were reserved in the component map, but no card exists). Quality of C12 to C14 against the four §1b questions: see [the audit](../compliance-audit-2026-12-22.md).
