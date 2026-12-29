# The idea

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

**A system that puts things into a space, lets them move until they come to rest, and reads the resting places as levels of abstraction.** The idea is the owner's; this file explains it, says what is proven, and what is not. Opened 2026-12-24.
The owner's own words, unshortened: [docs/OWNERS-VISION.md](docs/OWNERS-VISION.md). Formal research: cards [C55](docs/cards/C55-navigating-the-space.md) and [C56](docs/cards/C56-articles-as-sets-of-vectors.md).

## 1. The idea in one minute
1. Every **word** is a point in a space of many dimensions. Words with near meanings are near.
2. Every **article** is a cloud of such points. It is never squeezed into one average point.
3. Two articles are alike if the words of one find good **partners** among the words of the other.
   And the likeness itself is not one number: they can be alike in names and different in actions. Each direction is kept as its own **layer** ([C57](docs/cards/C57-likeness-as-a-profile.md)).
4. All articles together make a **landscape**: alike ones pull, different ones push.
5. **Gradient descent** lets them move downhill.
6. They come to **rest** in groups: first events, then stories, then topics. These resting places are the **abstraction ladder**.
7. **Entropy** says which rests are real and which are chance.
8. Each level is **checked on other branches** of the data. Then the space is **adjusted**, and it starts again.

A transformer does something like this inside, for text, as a black box (section 6). The aim here is a system where every step can be explained, for any kind of data.

## 2. An example (made-up headlines)
> A: High Court halts demolition in Hyderabad
> B: HC stops razing of buildings in city
> C: High Court halts mining in Warangal

| Compare | Matching word by word | Averaging |
|---|---|---|
| A and B, the same event | High Court = HC, halts = stops, demolition = razing: **alike** | "courts and buildings" |
| A and C, another event | demolition and Hyderabad find no partner: **less alike** | "courts", nearly the same |

Then the climb: A and B meet first (one event); later all court orders meet (a story or topic).

## 3. The parts, formally
| Part | Formula in words | Simple picture |
|---|---|---|
| **Space** | word *i* is a direction x_i of length 1; its importance a_i is its rarity; the a_i of an article add up to 1 | a cloud of points, big and small |
| **Time** | likeness fades with the hours between two articles, e^(-hours/48). The same comes out if the vectors **turn with time** at many speeds (rotary positions, "RoPE") | old news drifts away |
| **Likeness** | for every word its best partner: sum of a_i x worth(best partner), both ways; below a limit a word has no partner | how much of A can be found in B |
| **Leftover** | the importance of the words without a partner | what only one article tells |
| **Descent 1: arrange** | hold: stay near your start. Pull: links between alike articles shrink. Push: strangers move apart. The pull rises slowly | balls and springs |
| **Levels** | places where the groups stay the same while the pull rises | the rungs of the ladder |
| **Entropy** | a level counts only if it lasts longer than in data without structure | is the rung real? |
| **Descent 2: adjust** | change the importance of words or directions so that a level becomes clearer; keep the change only if it helps on data not used for it | learning |

**On what is the descent done?** The likenesses make the landscape; what moves are the places of the articles (descent 1) or the space itself (descent 2). Descent 1 shows what is there. **Only descent 2 can add something new.**

## 4. How far it is built (2026-12-24)
| Part | Code | State | Result |
|---|---|---|---|
| Tokeniser, learned pieces | `code/space/pieces.py` | works | 7,564 pieces from our news in seconds |
| Concept reader (from the owner's Bay's lab) | `code/matching/bay_tagger.py` | works | names, things, actions; 17,235 articles in 26 s |
| Learned meanings | `code/matching/same_info_prepare.py` | works, small | 705 pairs learned alone, e.g. hc = high court, ceasefire = truce; some are wrong |
| **Matching word by word** | `code/matching/match_prepare.py` | **works** | **F1 .643**; averaging the same vectors .243 |
| Time as rotation | `code/space/space.py` | works | equals the fading on average; error .03 with 300 directions |
| Descent 1, first try (pull only) | `code/space/space.py` | failed on news | .249 |
| Descent 1, pull and push | `code/descent.py` | works at events | .632, level with the recipe |
| Descent 1, hold and pull (the climb) | `code/descent.py` | rests at events and stories on made-up news | **real news: .299, no resting place** |
| Entropy ladder | `code/ladder.py` | works on likenesses | stops by itself at 26 to 40 large groups, a level **above** events |
| Levels on real news | `code/levels/rungs.py` | **first test not passed** (look94) | groups form far above chance, but do not rest |
| Descent 2, adjusting | | **not built** | |
| Checking on other branches | | **not built** | |

## 5. The numbers
F1 on three labelled sets together (1,497 articles, 645 true pairs, AI labels; used many times, so for choosing only):

| Way | F1 |
|---|---|
| The live app's way, one by one | .517 |
| Only equal words | .613 |
| Matching by meaning | .621 |
| The simple recipe (pieces of words, all at once) | .642 |
| **Matching by meaning, with learned pairs** | **.643** |
| Averaged vectors | .243 |

**What is shown:** matching beats averaging (+.378, range +.265 to +.486).
**What is not shown:** that matching beats the simple recipe. They are level. The clean test on new articles is still to come.
**A first sign of a real level (look91, a clue, not proof):** on 1,647 public headlines the normal tree, with time left out, rests longest at a grouping that agrees with the ten stories marked by people at .840. No label was used to find it. So time works as a second zoom: with it events, without it stories.
**look93 (gradient descent on this space):** with pull and push .632. The climb by one rising pull does not rest on real news: tight stories fuse before loose events have met. So each group needs its own birth and death (docs/PLAN-LEVELS-1.md).

## 6. The same idea in research
| Part | What others found |
|---|---|
| Levels are in the counts | main directions of word counts split broad topics first, then finer ones (2605.23821, 2026) |
| Rotation = fading | random rotations can copy any well-behaved fading (2607.26369, 2026) |
| Attention groups points | in simplified transformers points gather, rest long, then merge in steps (2512.01868) |
| Attention = matching by descent | softmax attention can solve the matching problem by gradient descent (2410.19931) |
| Matching of words | Word Mover's Distance; partial matching (2306.04116); ColBERT (2004.12832) |
| A climb with one best answer | convex clustering, "cluster path" (1810.02677) |
| Pull and push | t-SNE and UMAP (2007.08902) |

So the parts are known. **Not found in our searches:** all of them in one explainable system that climbs, tests every level against chance, and adjusts itself. The searches were short; this is not a claim that nobody has done it.

## 7. What speaks against it
Why it works at all: [docs/WHY-IT-WORKS.md](docs/WHY-IT-WORKS.md).

0. On our news the gain comes from matching instead of averaging; the **meaning** of the words adds little so far (equal words alone find as many true pairs).
1. With good scaling, word matching is often only a little better than counting words (2105.14403).
2. Everything hangs on the vectors. Ready-made ones do not know HC, Telangana names or local words.
3. Moving points adds no information.
4. Real news has no clean gaps. A level may be blurred or absent.
5. How finely news is cut into stories is partly a habit of people, not a fact of the data.
6. Two gradient descents can fool themselves: a space can be adjusted until it shows what we wish. So nothing counts without data that was not used.

**The next form of the idea** is recursive: words, sentences, articles, events, stories, always by the same matching: [RECURSIVE.md](RECURSIVE.md).

## 8. Its place among the owner's projects
| Project | Job |
|---|---|
| **Abstractor** | finds what belongs together, at every level |
| **Bay's lab** | remembers it: knowledge, running memory, session memory; how far to trust a fact |
| **HBCL** | says it in sentences |
| **Sociality** | shows people what happened, who said it, how it changed |

A loop between them: sure groups teach which words mean the same; better meanings make better groups; several reports of one event make a fact more trustworthy.

## 9. Next steps, in order
1. The levels test: first plan failed (docs/PLAN-LEVELS-1.md); a second, by height and with events kept whole.
2. Labels for **stories** (not only events), so that levels can be measured.
3. Entropy test for each rest: longer than in shuffled news?
4. Descent 2: learn the importance of words on one part of the news, check on another.
5. The same on whole articles, not only headlines and excerpts.
6. Another kind of data (frogs, tables), because the idea is not about news.

**Rules:** no neural network in version 1; heavy runs on Kaggle, not on the laptop; bars fixed before a run; failures written down like successes.

## 10. How to say it in a viva
> "Every word is a point. An article is a cloud of points. I compare clouds by matching their points, let similar ones pull together by gradient descent, and look where they come to rest. Those resting places are levels of abstraction: events, stories, topics. A transformer does something like this inside. Mine is small, but every step can be explained."

If asked what it achieved: *"Matching instead of averaging raised the score from .24 to .64, level with my best simple method. The levels on real news are not proven yet."*
