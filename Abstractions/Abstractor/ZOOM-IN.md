# Zooming in: splitting a group again inside its own space

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Written 2026-12-25. The owner: *"it normally groups all court orders ... but what if we take this and test them individually like from single group we try to create more groups from this trying to narrow down by increasing the space of groups more ... we can somehow find sub groups which r correct answers in a way it narrowed down the space so we can use entropy ladder on this abstraction"*.
Status: **researched, planned, reviewed from outside and corrected. Run once on known data, look98, 2026-12-25 01:04: splitting again helps (passed), the new weights hardly matter; the court room of section 1 fell into its real stories.** Survey: [docs/surveys/zoom-in.md](docs/surveys/zoom-in.md). Plan: [card C59](docs/cards/C59-zoom-in.md).

## 1. The idea in plain words
look97 put unrelated rulings of the High Court in one group. That group is not useless. **It is a smaller room.**
- In all news, *court* is a telling word: few articles have it. So court articles stick together.
- Inside the court room everybody says *court*. It tells nothing any more. What tells now is *HYDRAA*, *RTI portal*, *cash-for-vote*.

So: **take the group, forget what all its members share, give the remaining words the whole space, group again.** Then the same inside each new group, until nothing real is left.
```
 all news --(what is rare in the news?)--> court rulings | drugs | Assembly | ...
 court rulings --(what is rare among rulings?)--> cash-for-vote | HYDRAA land | RTI portal | ...
 cash-for-vote --(what is rare inside it?)--> appeal filed | hearing moved to January
```
The first climb went **up** (RECURSIVE.md). This goes **down**. The wrong groups of the way up become the rooms for the way down.

## 2. Formally
**Weight of a word inside group G** = how surprising it is there:

    weight(w | G)  =  - log p(w | G),      p(w | G) = (n_G(w) + k * p(w)) / (|G| + k)

n_G(w) = articles of G with the word, p(w) = its share in all news, k = how much we trust the whole archive against the small group. Large k: the old weights. Small k: only the group counts.

*Example with invented numbers (22 rulings, k = 5):*
| Word | share in all news | weight in all news | in the group | weight inside |
|---|---|---|---|---|
| court | 1 in 20 | 3.0 | 22 of 22 | **0.2** |
| HYDRAA | 1 in 500 | 6.2 | 2 of 22 | **2.6** |

*HYDRAA* counted twice as much as *court* before; inside the room it counts about thirteen times as much. Nobody made a list of court words: the group itself says which words are dull.

**The space grows.** With the shared part gone, the same few words must carry all differences, so articles that looked close move apart. That is the owner's "increasing the space".

## 3. The entropy ladder on it
The uncertainty about an article splits into steps (chain rule of entropy):

    H(article) = H(kind) + H(story | kind) + H(event | story) + H(the rest | event)

Every zoom answers one term and leaves the next. (The formula explains the picture; the program computes the bits below.)
- **Bits of a room** = how long its table of words is if written with the archive's word shares.
- **Saving of a split** = bits of the room - bits of the parts - the bits needed to say who is in which part.
- **A split is real** if it saves bits, and more than nearly all copies of the room with exchanged words can save.

Both halves are needed: on made-up news bits alone split pure chance every time; with the copies 3 to 7%.
The rungs are kept: first real split = stories, the ones below = events and finer. Different places may have different heights: voter lists many, a single road accident none.

## 4. What we know already
| Known | Meaning |
|---|---|
| look97: the wrong groups are kinds of news (courts, drugs, Assembly) | the rooms exist |
| look97: after the round that joins widest, .696 of all true story pairs are inside one room; after round 2, .594 | **the ceiling:** pairs in different rooms can never be joined below. Even a perfect split could reach at most F1 .82 and .75; since rooms under 4 are not split, .80 and .71 |
| look94 looked inside only three groups, with the old weights | tells nothing about this idea |
| look97: on made-up news shuffled copies show no false level | the test for "real" works, at least there |

## 5. What can go wrong
1. **A good group is broken.** Inside one true story the name of the story is shared by all, so its weight falls to nearly nothing too, and the story falls into its events. That is right as a next level and wrong if we wanted stories. The system cannot know the **name** of a level, only that there is one.
2. **Words that only one article has** get the highest weight and can match nothing.
3. **Small groups.** With 3 to 5 articles the counts say little; k must hold against it. Most of our groups are small.
4. **Always finding something.** Group, then test on the same articles, and every split looks good. Cell biology met this problem and calls it over-clustering. Answer: compare with exchanged words, treated in the same way.
5. **Early mistakes stay.** For going down only, theory says it is weaker than going up, because wrong early splits are locked in. Therefore up first, then down.
6. **Names alone do not always help:** the paper of 2004 says so in its abstract.

## 6. One sentence for the presentation
> "When the system puts all court news together, I do not throw the group away. I go inside, ignore the words everybody there uses, and group again by what is left."
