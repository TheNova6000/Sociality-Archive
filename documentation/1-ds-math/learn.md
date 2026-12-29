# Learn: data science part, for the viva

> **Guide.** *What:* Study notes for data science, with questions a teacher may ask. *Use it when* you prepare for the viva. *Watch out:* plain words, one example each; numbers must agree with How-the-pipeline-works.md.

Read beside the code. Each section: the idea, a small example, likely questions.

## The path of one article
`collect.py` finds it → `clean.py` checks it → `events.py` puts it in an event → `bundles.py` compares wording → `pieces.py` finds what was new → `support.py` scores the event → `change.py` measures change. `analyse.py` runs them in order.

## 1. Cleaning (`clean.py`)
Fix odd characters, then give a reason to anything set aside: no title, not English, routine, repeat.
- **Why not delete?** We may be wrong. A reason can be checked and undone.

## 2. Text to vectors (`events.py`)
Each headline becomes a list of numbers, one per 3 to 5 letter piece.
- **TF-IDF:** a piece counts more if it is in this headline, and less if it is in many headlines. "Telangana" is everywhere, so it says little. "Khairatabad" is rare, so it says a lot.
- **Why letter pieces?** Ekadasi and Ekadashi share `eka`, `kad`, `ada`, `das`. As whole words they share nothing.

## 3. Cosine similarity
`cos = (a . b) / (|a| |b|)`. It is the cosine of the angle between two vectors: 1 is the same direction, 0 is nothing shared.

Example: a = (1, 1, 0), b = (1, 0, 0). Dot product 1. Lengths 1.414 and 1. Cosine 0.71.
- **Why not distance?** A long article and a short one about the same thing are far apart but point the same way.

## 4. Grouping into events (new since 2026-12-25)
Every article is seen three times: letter pieces, words, first sentences. **Likeness = mean of the three cosines × e^(−hours/48).**
Then *average linkage*: at first every article is alone. Always join the two groups with the highest mean likeness. Stop when it is under .22.
- **Example:** cosines .60, .45, .30 → mean .45. 24 hours apart: .45 × .61 = .27, joined. 72 hours apart: .45 × .22 = .10, not joined.
- **Why not K-means?** It needs the number of events beforehand.
- **Why let it fade with time?** A fire today and a fire last week use the same words. **It is also a weakness:** after 73 hours nothing can be joined directly, so a matter of weeks becomes several stories. Next step: link events into stories without this limit.
- **Why .22?** Chosen on older labelled articles. Then the frozen system was tested on other news.
- **How good is it?** On public news sorted by people (Tokyo Olympics) F1 .448, the old way .372. On our own AI-labelled articles .72 to .73, before .31 to .57.
- **How can it be fast?** After 73 hours even equal articles fall under .22. So only near pairs are compared.

## 5. Precision, recall, F1
If we joined 62 pairs and 51 were right: precision 51/62 = .82. If there were 101 true pairs: recall 51/101 = .50. F1 = 2 × .82 × .50 / (.82 + .50) = .62.
- **Which matters more here?** Precision. Joining unrelated stories would invent agreement.

## 6. Bundles (`bundles.py`)
Nearly the same wording goes in one bundle. The shared core and each paper's extra words are both kept.
- **Did it pass?** No. It failed twice (latest: precision 0.83, recall 0.79). A headline is too short to prove copying, so it is shown as a hint.

## 6b. Pieces of information (`pieces.py`)
The same idea as for events, used once more inside one story: measure how alike all headlines are, then always join the two most alike groups, until none is alike enough. **Two rungs of one tree:** joined down to .10 gives the *bundles* (one message), down to .30 the *details* inside them.
- **Likeness of two headlines:** how much of A is found in B, how much of B in A, and the mean of both. Rare words weigh more.
- **Words everybody uses count little.** In a story about a trade truce, "China" does not separate anything.
- **Forms of a word are one word:** extend, extended, extension. Near words may meet: dense, thick. Names, days and numbers must be the same.
- **Why not headline by headline, in order of time?** That was our first version. "US, China extend trade truce *amid tensions over chip exports*" opened a new box, because the few extra words weighed more than the known message. Looking at the whole story at once repairs that: 11 boxes became one bundle with its details.
- **How good?** Details: F1 .49 against .38 before, on 11 stories where AI readers had said which sentence repeats which. Two readers agree to .80. Not yet tested on fresh stories.

## 7. Support (`support.py`)
Chance that at least one source is right, if independent: `1 - (1-w1)(1-w2)...`

Two newspapers of 0.6: `1 - 0.4 x 0.4 = 0.84`. If their wording is similar, the low end counts them once: 0.6. So we show 0.60 to 0.84.
- **Is 0.84 the chance it's true?** No. The weights are our judgement and real papers aren't fully independent.

## 8. Change (`change.py`)
Average the early vectors, average the late ones, and take 1 - cosine.
- **How do we know it isn't luck?** Shuffle the order 500 times. If fewer than 5% of shuffles drift as much, time order matters.
- **Does it prove a narrative was pushed?** No. Only that the wording changed.

## 9. What ties a story together (`why.py`, new 2026-12-27)
A word ties a story if it is **rare in the archive but common in this story.** Compare two descriptions: every article follows the archive (*alone*), or the story has a habit of its own (*together*). The bits saved are the tie.
*Example:* 4 of 4 articles have the word. Rare word (0.2% of the archive): 35.9 bits alone, 9.7 together, **saved 26.2**. Common word (20%): 9.3 and 2.9, **saved 6.4**.
- **What is a bit?** One yes-or-no answer. A chance p costs log2(1/p) bits: rare things cost more.
- **Which formula is "together"?** The beta-binomial: after some articles used the word, the next one is more likely to. Here the factors are .002, .77, .87, .91: only the first is a surprise.
- **Does it change the groups?** No. It explains a finished story.
- **Does it prove the story is right?** No. A wrong story can have strong common words too.

## 10. Torn stories: what we found and what failed (2026-12-27)
17% of the true events with only 2 articles are torn, 95% of those with 20 and more (news sorted by people). Causes: **too little text** (half of the new articles are only a headline) and **time** (after 73 hours nothing is joined directly).
- **What did you try?** Moving stray articles back: 20 right, 24 wrong, not passed. Reading opening sentences the way the app does today: 3 of 5 marks, not passed. Openings in all three comparisons: F1 .43 to .57 and .37 to .51, promising, not confirmed.
- **Why is a promising result not in the app?** It was seen on the same news that was used for testing. It must hold on other news first.

In full: [What-is-new-explained](../What-is-new-explained.md).

## Say these limits before you are asked
- Our news labels were made by AI. No person has checked them. The Olympics news was labelled by people.
- Attention and near words were not shown to help on their own.
- Mostly headlines, English only.
