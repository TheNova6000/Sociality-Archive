# Survey: one rule at every size (2026-12-25)

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Question of the owner: can words, sentences, documents and collections be handled by one recursive structure, with a check over the abstractions?
**How it was read:** passages of 1310.4377; of all other papers only the abstract. Eight searches. "Our reading" marks what is ours and not in a paper.

## 1. The nearest relative: the nested block model
| Paper | What it does | For us |
|---|---|---|
| **Peixoto, 1310.4377** | Groups the points of a network. The groups and the links between them form a smaller network, which is grouped again by the same model, "and so on recursively, until we finally reach a model with only one block". The shortest total description (entropy plus the cost of the model) decides the groups and the levels, built so that it does not report false groups in noise | **The owner's recursion with an entropy ladder, already worked out and respected** |
| **Gerlach, Peixoto, Altmann, 1708.01677** | The same for text: documents and words in one network; groups **both** in levels; finds the number of topics itself; no neural network | the opponent to beat for topics and stories |
| Blei and others, 0710.0845 | documents as paths down a tree of topics of any depth | the older, probabilistic form |

**What they do not do (our reading):** they count which words occur in which documents. They do not match word vectors, use no time, and look for topics. The flat form can find only about the square root of N groups; the nested form finds smaller ones. Our events are mostly one or two articles, which is a hard case for this family.

## 2. Matching inside matching
| Paper | What it does |
|---|---|
| Hierarchical optimal transport, 1906.10827 | documents as sets of topics, topics as sets of words; about as good as other methods, much cheaper, easier to explain |
| Multilevel clustering, 1706.03883, 1909.08787 | groups the parts and the wholes **at the same time**, not one after the other |
| Wasserstein K-means, 2209.06975 | for sets, comparing members with members is safer than building one average set |

The last one supports the owner's rule *never average*.

## 3. Climbing in rounds
Rounds of joining are an established way to build a tree: Affinity Clustering and its successor (2101.04818), and a 2026 method that counts choices in both directions while the neighbourhood grows (2610.06795). The second adds a step that **splits a group again** when two groups hang on a thin bridge, and gains much from it on made-up data (.78 to .96, .81 to .99).

## 4. News
| Paper | Finding |
|---|---|
| Story Forest, 1803.00189 | a working system: articles into events, events into growing story trees. Two levels are useful in practice |
| Nicholls and Bright, 1801.07988 | 61,864 UK articles: more than half of the news production lies inside stories |
| Jiang and others, 2112.06166 | time and kind of event belong together: a storm is written about for days, a film for months |

## 5. The brain
Areas of the brain gather over longer and longer times: words, sentences, paragraphs, the whole story (Hasson 2008, Lerner 2011, Chang 2022). Higher levels change more slowly (Kiebel 2008). In one study the picture of the context fits best when it is updated **at the borders of events**, not all the time (Schmitt 2021).
*This is a likeness, not a proof for our program.* It does fit look91: a longer time for a higher level.

## 6. A small piece of mathematics (ours)
**Matching through sentences is stricter than matching words directly.** In one direction, with the weight of a word split as (weight of its sentence) x (weight inside it):

    through sentences:  sum_i w_i * max_j  sum_k u_ik * m(k, j)
    words directly:     sum_i w_i * sum_k u_ik * max_j m(k, j)

where m(k, j) is the best partner of word k inside sentence j. The largest sum is never above the sum of the largest, so the first is never above the second. For words directly each word may find its partner in another sentence; through sentences they must stand **together**.
- So a sentence level can remove false likeness (precision). By itself it cannot find missed pairs.
- Finding missed pairs must come from **comparing groups with groups**.
- It holds for one direction; with both directions mixed inside, as in RECURSIVE.md section 3, it is not guaranteed.

**Big groups look alike by chance.** The best of n random partners grows with n. Every group likeness must be compared with random groups **of the same size**, otherwise the biggest story swallows the rest.

## 7. Not found
No good source on how fast mistakes grow from level to level in such a climb; one search gave nothing useful. That risk has to be measured by us.
