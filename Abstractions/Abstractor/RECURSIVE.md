# The recursive Abstractor: one rule at every size

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Written 2026-12-25. The owner: *"what if we try a recursive structure where inside document vectors and words or sentences can be and then documents and out of documents a collection and check over abstractions can this be possible"*.
Status (2026-12-25 00:29): **built (`code/recursive/`) and tested once (look97): not passed on our news** ([C58](docs/cards/C58-the-recursion.md)). It joins kinds of news as well as stories. On public headlines it climbs to the ten stories (F1 .825) and stops by itself.

## 1. The answer
**Yes, it is possible, and it makes the system simpler:** instead of one method for words, another for articles and a third for stories, there is **one rule that is used again on its own results.**

> A thing is a set of smaller things.
> Two things are alike if their smaller things find good partners.
> Things that are alike enough become one bigger thing.
> Start again with the bigger things.

## 2. The levels
```
 LEVEL 5   topics         set of stories
 LEVEL 4   stories        set of events          <- sign seen on public headlines (look91)
 LEVEL 3   events         set of articles        <- works: .64 on our news
 LEVEL 2   articles       set of sentences       (today: directly a set of words)
 LEVEL 1   sentences      set of words           not tried
 LEVEL 0   words          points in the space    given (word vectors, learned pairs)
```
Words, sentences and articles are given by the text. From events upwards the levels are **found**. The number of levels is not fixed: the system stops when nothing real is left to join.

## 3. The rule, formally
For a thing A = {(a_1, w_1), (a_2, w_2), ...}: parts a_i with an importance w_i, all w_i together 1.

    like(A, B)  =  1/2 * [ sum_i  w_i * max_j like(a_i, b_j)   +   sum_j  v_j * max_i like(a_i, b_j) ]  *  time(A, B)

- The word `like` stands on **both sides**: likeness of things is made from the likeness of their parts. That is the recursion.
- It ends at the words: like(word, word) = 1 if equal, a learned value for pairs such as hc = high court, the cosine if above the limit, else 0.
- `time` fades with the gap between A and B, more slowly on every higher level. At the story level it may be left out (look91).
- **What is left over**, the parts without a partner, is kept: it says what only A tells.

**One round of the climb**
```
 things = articles
 repeat
     K        = like(every thing, every other thing)
     groups   = join things that are alike                (the tree)
     real     = keep a group only if it beats shuffled things    (entropy, chance)
     closed   = nothing important is lost by joining       (closure)
     things   = real groups + things left alone
     adjust   the importance of the parts, check on another branch
 until no real group is found
 number of rounds = height of the ladder
```

## 4. An example (made up)
| Level | A | B | Alike because |
|---|---|---|---|
| words | *halts* | *stops* | near in the space |
| sentences | "High Court halts demolition" | "HC stops razing of buildings" | each word has a partner |
| articles | paper 1 | paper 2 | their main sentences have partners |
| events | {court order, reported by 4 papers} | {state appeals the order, 3 papers} | same names and case, other action |
| stories | {order, appeal, new hearing} | {protest of the residents, meeting} | the same buildings and people |

At the event level the left-over (*halts* against *appeals*) is what makes them **two** events of one story.

## 5. Why this fits what we have measured
| We saw | The recursion |
|---|---|
| Averaging destroys, matching works (look92: .24, .64) | matching is used on **every** level; nothing is ever averaged |
| Most missed pairs are parts of one happening, not the same words (68 of 118) | groups are compared with groups; five reports know more words than one |
| 67 of 118 missed pairs hang together through other articles | a group reaches what a pair cannot |
| Stories appear when time is left out, events when it is in (look91) | every level has its own time |
| One pull for all levels does not rest (look93) | every level is its own round, with its own scale |

## 6. Who has done parts of it [abstracts]
| Work | What it shares | What it does not do |
|---|---|---|
| Hierarchical optimal transport, 1906.10827 | matching of matchings: documents as sets of topics, topics as sets of words; easier to explain and faster, about as good | two levels, not found by climbing |
| Hierarchical sentence factorization, 1803.00179 | parts of sentences matched at several sizes | inside one sentence only |
| **Nested block model, 1310.4377, for text 1708.01677** | **the same recursion:** groups become the points of the next round, the shortest description decides how many levels; no neural network | counts words, no word matching, no time; made for topics |
| RAPTOR, 2401.18059 | groups text pieces, sums each group up, groups the summaries again, **recursively from the bottom** | the summaries are written by a large language model; no test whether a level is real |
| NavTree, 2610.06902 | finds that the gain of such trees can come from the **tree**, not from the summaries | for questions, not for events |
| **Renormalization** in physics, 1809.09632, 2412.12988 | the same step again and again, each time a coarser picture; good steps keep the information that matters | physical systems and networks |
| Persistence and renormalization, 2612.24768 | what lives long while zooming is what survives the coarser picture | theory |

**So the principle is old and respected: physics calls it coarse-graining.** **Corrected after the longer search:** the recursion with an entropy rule is **not new**; the nested block model has it. What we did not find is the combination: matching of word sets instead of counts, time per level, and news events. That is not a claim that nobody did it.

## 7. What can go wrong
1. **Mistakes climb.** About one of three joined pairs of articles is wrong today. A wrong event makes a wrong story. Therefore only real, sure groups may climb.
2. **Big things resemble everything.** A story of 200 articles has a partner for any word. The importance must be shared out, and both directions counted.
3. **Best partner twice** forgives twice: one good sentence may make two articles alike. The limit must rise with the level, or be tested against shuffled things on each.
4. **Short texts.** Of 563 fresh articles 134 have no excerpt: article = one sentence. The sentence level only pays with whole articles.
5. **Levels may not exist.** On our news no resting places were shown (look93, look94).
6. **Cost.** Each level compares all pairs; from events upwards there are few things, so the lowest level is the dear one.

## 8. How to test it, in small steps
One step at a time; plan, prediction and bar before each run. **No Kaggle run without the owner.**
| Step | Question | Against | Needs |
|---|---|---|---|
| R1 | Is a group compared as a **set of articles** better than as one bag of words? | average link; one bag | nothing new; our three sets |
| R2 | Does a second round (events into stories) find the stories people marked? | the plain tree, .840 on HLGD | public headlines; then story labels on our news |
| R3 | Does the sentence level help? | article as a set of words | whole article text |
| R4 | Is each level real? | things with exchanged parts, the lower level kept whole | R1, R2 |
| R5 | Adjust importance per level by descent | no adjusting | R4, a branch kept aside |
| R6 | The same program on other data: rows into groups into families (frogs, tables) | the older system | R4 |

**Changes after the survey ([survey](docs/surveys/recursive-structure.md)):**
- R1 and R2: every group likeness is compared with random groups **of the same size**.
- R2: the nested block model for text is the strong opponent, next to the plain tree. It needs a program we do not have (ask the owner).
- R2 on HLGD can only show that the recursion is not worse: the plain tree is already at .840. **The deciding test is our own news with story labels.**
- R3: sentences can remove false pairs, they cannot find missed ones; measure precision.
- New R2b: after each round a group may be **split again**, so that mistakes do not climb.

**Expected:** R1 between -.03 and +.03 at events (it is near to what average link does). R2 is the interesting one. If R2 fails, the recursion is only elegant, not useful.

## 9. In one sentence
> "A word is matched with words, an article with articles, a story with stories, always by the same rule. I do not build the levels; I let one rule run again on its own results and count how often it finds something real."

**The way down** from the too wide groups: [ZOOM-IN.md](ZOOM-IN.md).
