# The owner's vision, in their own words

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Read this before planning anything. The idea explained in full: [Abstractor/IDEA.md](../IDEA.md). Copied from the original messages on 2026-12-24, because summaries of long sessions had lost parts of it and the work had drifted to matching words. Do not shorten the quotes. Times are UTC.

| When | Words |
|---|---|
| 12-14 06:46 | "can we somehow use motivation from transformers like can we add positional embeddings which signify the position adding to the vector or article information like something which encodes the position in time and i think we need abstraction boundaries decomposition being using in this" |
| 12-21 05:40 | "we need to find a very general way of using hyper space arrainge data in hyperspace and then find different abstractions of data in forms of dimensions or other ways ... if u see data is embeded in hyper space then a box can be combination of those dimensions and features ... we need a way to navigate the hyper space and find different abstractions over them" |
| 12-21 06:06 | "like somehow use gradent decent over the abstraction over time which try to find different abstractions from clusterd information and data the main thing is a way we try to find abstractions" |
| 12-21 06:12 | "we r building a ai or algorithm or method which can somehow navigate the hyper space trying to find abstractions and more" |
| 12-21 20:23 | "as we zoom out from single invidiual data out to collection over all data there may exist sevaral patterns which also hold up for other branches of the data too ... we want to detect those levels" |
| 12-21 20:31 | "we want to automatically detect the abstraction patterns in any data given and try to cross validate with other branches ... using a gradent decent over each abstraction from lower to higher and adjust and cross validate" |
| 12-21 20:37 | "llm is built on top of this idea but only for text vectors ... it uses it internally and works over this strucutre" |
| 12-22 22:42 | "we need to build a real pure math cs system just like transformers which work on and using hyper space navigating the whole space" |
| 12-24 16:55 | "take whole front part of llm tokeniser roPE and vectors of all of them this was the thing i was imagining from starting and working on this hyper space navigating it" |
| 12-24 17:15 | "take vectors of words and a document having all vectors can be somehow be compared to others on similarity" |
| 12-24 17:23 | "what do u think gradient descen is done on? i say its done in similarity space ... similarity is check each document and lets arriagine it all in a space and gradient decent on this will over time make us find abstractions" |
| 12-24 18:30 | "keep all word vectors over hyperspace over all higher dimensions and use those directions with similarity like not compress whole document into one vector and also not compress whole documents into one dimension for similarity layer" |
| 12-24 19:00 | "what if we try a recursive structure where inside document vectors and words or sentences can be and then documents and out of documents a collection and check over abstractions" |
| 12-25 00:36 | "from single group we try to create more groups from this trying to narrow down by increasing the space of groups more ... so we can use entropy ladder on this abstraction" |

## As steps
1. Put the data into a space of many dimensions, time included.
2. Move through it by going downhill (gradient descent).
3. Start at the lowest level (articles) and climb: events, stories, topics.
4. **Adjust** the space at every level, so that the level becomes clear.
5. **Cross-check** each level on other branches of the data; keep only what holds there.
6. Any data, not only text. No neural network in version 1.

## What has been done of it (update when something changes)
| Step | On points, tables, frogs | On news |
|---|---|---|
| 1 space, time | yes | look91; **look92: articles as sets of word vectors, matched, .643** |
| 2 downhill | annealing (A09, survey 4) | look91: moving only, nothing learned |
| 3 low to high | trees, levels | look91: read off a zoom, not climbed |
| 4 adjust | no | look103: done once, seven weights; does not hold on another branch |
| 5 cross-check between branches | parts | **look102, look103: every set left out once**; it caught two ideas that only looked good |
