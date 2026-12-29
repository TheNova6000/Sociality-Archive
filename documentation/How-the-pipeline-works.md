# How the pipeline works, in Sociality and for other data

> **Guide.** *What:* The method, step by step, all benchmarks and limits. *Use it when* you explain or change how stories and bundles are made. *Watch out:* numbers come from Abstractions/docs/Results-Ledger.md; copy changes to Abstractor/IN-SOCIALITY-AND-BENCHMARKS.md.

Last updated: 2026-12-27. For the group, for friends and for the viva. Details: [Architecture](Architecture.md), research in `Abstractions/`, the general program in `Abstractor/`.

## 1. One idea
> any data → **translator** → points in one space → **grouping** → groups inside groups → **a check**

A computer cannot compare two headlines, two pictures or two animals directly. So a small *translator* turns each item into a row of numbers. Similar items get similar rows. After that, the same kind of mathematics works for everything: likeness is the cosine between two rows, and the most alike are joined first.

**The translator decides what can be found. The check decides what we believe. The user decides what they want.**

## 2. What changes from one kind of data to the next
| Data | One item | What the translator measures | What counts as chance |
|---|---|---|---|
| News titles | a headline | words; pieces of 3 to 5 letters | the words of all headlines, mixed and dealt out again |
| Program code | a function | words in names; functions it calls; letter pieces | the same, with names and calls |
| Pictures of digits | an 8 by 8 picture | pixels; rows and columns; blurred pixels | points from one bell curve with the same spread |
| Movement | seconds of a phone sensor | values over time; frequencies | one bell curve |
| Animals | an animal | its traits | the traits, mixed and dealt out again |

**What stays the same:** every row has length 1, several measurements stand side by side with equal weight, the same tree (Ward), the same luck test (a split must beat 19 copies without groups), the same smallest group (6). Nothing was tuned for one kind of data.

## 3. What is different in Sociality
Sociality uses the same idea, but **not the same program**. News has something the other data does not have: time. And a reader needs one clear answer, not a tree.

| | General program (Abstractor) | Sociality |
|---|---|---|
| Views of an item | two or three, by kind of data | three: letter pieces, words, first sentences |
| Time | not used, but a judge of its own for time data since version 1.1 (`kind="series"`) | likeness fades: halved after 33 hours |
| Joining | Ward: smallest growth of the spread | average link: highest mean likeness |
| Where it stops | luck test at every split | mean likeness under .22, fixed on old news |
| Output | a tree, or "nothing here" | events, and inside them pieces of information |

Why no luck test in Sociality? On news it cut events too fine (263 groups for 211 events). A fixed line did better there.

## 4. Sociality step by step
1. **Collect.** The Oracle server reads feeds every 30 minutes and saves title, excerpt, time and link.
2. **Clean.** Repeats, other languages and routine items are set aside with a reason, never deleted.
3. **Events** (`events.py`). Likeness of two articles = mean of three cosines × e^(−hours/48). The two most alike groups are joined, again and again, until the best mean likeness is under .22.
   *Example:* .60, .45 and .30 give .45. With 24 hours between them: .45 × .61 = **.27**, so they are joined. After 72 hours: .45 × .22 = **.10**, not joined.
4. **Pieces of information** (`pieces.py`, stories of 5 articles or more). **The same grouping again, inside the finished story.** Likeness of two sentences = how much of each is found in the other. Words everybody in the story uses count little, rare ones much. The two most alike groups are joined, and the tree is read on two rungs: **.10 gives the bundles** (one message), **.30 the details** inside them. So: event, bundle, detail, article.
   - *extend*, *extended* and *extension* are one word. *Dense* and *thick* may meet. Names, days and numbers must be the same.
   - **Why not one by one?** The first version read in order of time and ignored what was already said. It passed its test for *known or new* (72%), but as bundles it was poor: a small extra ("amid tensions over chip exports") opened a new box. Now all 30 articles on the US-China truce are one bundle.
   - **Hint:** headlines about different kinds of happening (arrest, win, protest, probe) are made a little less alike. Of several kinds the newest in the story counts: a probe into a death is a probe.
5. **Name.** A piece is named by the headline most like the others in it. A story also shows up to four rare words its headlines share.
6. **Show.** Node reads the result from MongoDB, React draws the timeline. Repeats are folded, never deleted, and every headline links to its source.

**Oracle collects, Python thinks, Node serves.**

### New since 2026-12-27: step 4b, why do these articles belong together? (`why.py`)
**Why:** a reader should be able to check a story, not only believe it.
**What:** up to five words or phrases for every story of 3 articles or more, strongest first, each with the number of articles that say it. It explains the finished story and changes nothing.
**The idea:** a word ties a story if it is *rare in the archive but common in this story.*
**How:** for every word two descriptions are compared. *Alone:* every article follows the share of the whole archive. *Together:* the story has a habit of its own for this word. The bits saved by *together* are the tie.
| 4 of 4 articles have the word | alone | together | saved |
|---|---|---|---|
| rare word, in 0.2% of the archive | 35.9 bits | 9.7 bits | **26.2** |
| common word, in 20% | 9.3 bits | 2.9 bits | **6.4** |

Words that stand side by side are one phrase and count once. Example: *Christmas truce, in 17 of 18*.
**Limit:** strong words do not prove that the story is right, and no reader has been asked yet. In full, with the formula: [What-is-new-explained](What-is-new-explained.md), section 1.

## 5. What it did to the archive
| | Old way, 24 December | **New way, 25 December** |
|---|---|---|
| Articles collected | 22,146 | **26,538** |
| Stories | 14,881 | 15,955 |
| Stories with two or more articles | 2,162 | **3,825** |
| Stories where bundles separate the information | 24 (two or more bundles of like headlines) | **468** (pieces of information) |

In the 468 stories of five or more articles, **3,646 articles became 501 bundles and 78 single reports.** Part of the growth comes from the 4,392 new articles, not only from the new method.

## 6. Every benchmark: what we got, and the best we found
**Read this first.** F1 and the Rand index are 1 when perfect. "Best found" is the best result *we* found, not proof that none is better. "Fair?" says whether the two numbers may be compared.

### News into events (F1 over pairs of articles)
| Data | Labels by | Before | **Ours** | Best found | Fair? |
|---|---|---|---|---|---|
| Our news, 555 articles | AI | .570 | **.719** | none, our own data | used for building |
| Our news, 379 articles | AI | .372 | **.730** | none | used for building |
| Telangana, 563 fresh articles | AI | .417 | **.616** ✅ | none | clean test, earlier version (letters only) |
| All subjects, 1,323 articles | AI | .515 | **.704** | none | clean test; advantage not shown (one cricket match decides) |
| **Tokyo Olympics, English, 4,009 titles** | **people** | .372 | **.448** ✅ | none for English alone | clean test |
| Tokyo Olympics, nine languages | people | | **.204** | **.340** (WAC, neural network; .156 for an older method) | partly: they read whole texts and several languages, we read titles only |
| US shooting news, 510 articles | people | .495 | **.499** | .569 (k-means, in our own run) | clean test; no gain |
| Large stories (Miranda), 8,065 articles | people | .534 | **.512** | **.941** (learned weights) | their score is for the usual split with training; ours without |

### One machine, five kinds of data
*Fit:* how well the best group of the tree matches each known group. It uses the answer to pick the group, so chance gets the same help.

| Data | Known groups | **Fit** | Chance | As one flat list: **ours** | Best standard method we ran | Best found elsewhere |
|---|---|---|---|---|---|---|
| News titles | 211 events | **.76** | .22 | .27 | .39 (HDBSCAN) | see above |
| Program code | 95 files | **.59** | .16 | .19 | .24 (HDBSCAN) | not looked for; our own collection |
| Digits | 10 | **.85** | .19 | **.73** ✅ | .70 (k-means) | no comparable score found |
| Movement, one person | 6 activities | **.83** | .32 | **.75** | .52 (HDBSCAN) | .99 on all people (2025), but its network was trained **with** labels: not comparable |
| Animals | 7 classes | **.93** | .43 | **.64** ✅ | .40 (HDBSCAN) | not looked for |

As one flat list our test counts **2 of 5** (digits and animals). Movement is better for the six activities, but at the coarse split "moving or still" k-means reached .97 and ours .35, so it was counted as lost. The standard methods were run once, before our repair; the data is the same.

**Levels invented in data without groups:** 59 of 60 before a repair, **1 of 60** after it.

### How hard can it get? (40 made-up sets a step; a step needs 32)
| Step | Numbers | Words |
|---|---|---|
| Nothing inside: says so | 40 ✅ | 39 ✅ |
| Easy, one level | 40 ✅ | 40 ✅ |
| **Medium, two levels** | 14 | **40** ✅ |
| Hard, three levels | 0 | 0 |

### Tables of numbers
| Benchmark | **Ours** | Standard method | Best found | Fair? |
|---|---|---|---|---|
| Made-up levels, locked test A09 (480 sets) | **94.6%** right ✅ | gap statistic 48.1% | none, our own test | yes, same data |
| The same, 1,320 sets without groups | **99.3%** right ✅ | gap statistic 42.7% | none | yes |
| 32 sets of the Gagolewski battery, not told how many groups | 2 solved (first version); mean Rand **.796** (last) | HDBSCAN 14 solved, .775 | **.950** mean of the best listed answer per set; best single method .85 on all 61 | no: those were **told** the number of groups |
| Nine real tables, accuracy | **.737** | k-means .703 | Rand .79 for methods trained with the labels | no, other task |
| 47 life-like tables (ClusBench) | **.171** | k-means .155 | **.450** best listed | no: best of many, picked with the labels |
| Iris, wine, breast cancer | .54, .77, .60 | k-means **.55, .88, .69** | not looked for | same data |

### Known or new? (guessing gives 50%)
| Test | **Ours** | Simple comparison | Best found |
|---|---|---|---|
| Seven unused events, 255 sentences, two AI readers | **72.0% and 71.2%** ✅ (mark 70%) | 70.9% | no score on the same task. Nearest: NovAScore, correlation .63 with people on whole articles, with a language model |

### Bundles of the same information (F1 over pairs of headlines)
| 11 stories, truth from AI readers | First version | **Now** | Two readers with each other |
|---|---|---|---|
| used for building, not a clean test | .38 | **.49** (details) | .80 |

## 7. What this means
- **Better than what Sociality had:** clearly on two clean tests, one of them with labels by people. Not shown on the other three.
- **Not a record anywhere.** Trained networks are better on the public news sets. Ours needs no training, no labels to build the groups, and every step can be done by hand.
- **The idea travels:** five kinds of data, one machine, only the translator changed.
- **Attention was not shown to help** for known or new, and in the bundles it was slightly worse. It is no longer in the app.

## 8. Limits, before anyone asks
- Our own news was labelled by AI. No person has checked those labels. The Olympics and the shooting news were labelled by people.
- Bundles by the owner's rule (one message with its reactions): B-cubed .916 on 12 locked stories, before .889; calling everything one bundle gives .921. **So it hardly finds a second happening in a story.** Details: about half of the pairs that belong together are found.
- Changed numbers are hardly recognised yet.
- **Time is a limitation.** Likeness fades with the hours, so two articles more than 73 hours apart cannot be joined directly, even if they are equal. The return of Sheikh Hasina is cut into many stories: on 27 December 76 have her name in a headline, and the four largest tell the same matter. This does not fit the goal of a timeline over weeks. Plan: link events into stories without a limit of hours (`Abstractions/docs/component-research/C89-stories-over-many-days.md`).
- **The archive is one week old.** Half of the stories last under 17 hours, so there are few bundles over several days to see or to test.
- **Stories are torn, small ones too** (measured 2026-12-27 on 4,009 headlines sorted by people): 17% of the events with 2 articles, 32% with 4 to 5, 76% with 10 to 19. Two causes: too little text, and time. Two repairs were tested and not passed; a third is promising but not confirmed.
- **Opening sentences are missing since 2026-12-23.** The program that reads them was made for Telangana only and is started by hand. Half of the new articles have only a headline. All of this in detail: [What-is-new-explained](What-is-new-explained.md), sections 5 to 7.
- Groupings that cross (subject and language) do not fit into a tree.

## 9. Sources
Tokyo Olympics news: Novak and others, arXiv 2502.06648, and Novak's PhD thesis (scores). News stream: Miranda and others 2018. Gun Violence Corpus: Vossen and others 2018. Battery: Gagolewski 2022, 2024. ClusBench. Movement and Zoo: UCI repository. Digits: scikit-learn. Movement .99: Woo and others 2025, PMC12399724 [abstract]. NovAScore: arXiv 2409.09249 [abstract]. Word vectors: GloVe. Our own numbers: `Abstractions/docs/Results-Ledger.md`.
