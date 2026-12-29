# Case study: could a transformer learn to find the structure?

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Written 2026-12-23 at the owner's request, **for later use**. Tag: [generality]. The owner's idea: *"build a autograd engine for this … like a llm but works on all the data types … copy transformers architecture and focus on attention but … more general"*. Nothing here is built yet.

## 1. The answer in short
1. **Yes, people have tried it, and it works to a degree.** The closest is TabClustPFN (2026): a transformer that saw about 5 million made-up tables and then groups a new table, and says how many groups, in one pass.
2. **It is the same recipe as our EX11**: made-up data with known answers → learn → use on new data. EX11 learns to *judge* answers; a transformer learns to *give* them.
3. **Attention really is a kind of clustering.** With one common choice of kernel it is the same equation as mean shift, a known clustering method. Its "sharpness" decides how many groups you see. **That is our question about levels, written as a transformer.**
4. **Gaps that I found open:** none of the two newest models can say "there are no groups"; neither gives levels; rings and winding shapes are hardly covered.
5. **Real data stays hard.** TabClustPFN: mean ARI about .39 on 44 real sets. TabK's groups: .23 on 50. So .85 on real data is far above anything I found.
6. **An autograd engine is worth writing to learn** (about 100 lines), but not for the real training: PyTorch does it, and Kaggle has it installed.

## 2. How deep learning works, piece by piece
*(Textbook knowledge, not looked up for this page, except where a source is named.)*

| Piece | What it does | One-line picture |
|---|---|---|
| **Tensor** | a block of numbers | the data, and everything the network remembers |
| **Parameters** | numbers the network may change | the knobs |
| **Forward pass** | input → many simple steps → answer | mostly multiply, add, bend |
| **Loss** | one number: how wrong is the answer? | the distance to the goal |
| **Autograd** | works out, for every knob, which way lowers the loss | the chain rule, done by walking the steps backwards |
| **Optimiser** (SGD, Adam) | turns every knob a little that way | walking downhill in fog |
| **Data and prior** | what it sees while learning | *what it never sees it does not learn* |

**What an autograd engine is.** Every number remembers which numbers made it and by which step. To learn, start at the loss and go back: each step passes its share of the blame on. For `c = a * b`: blame(a) += b × blame(c). Add the same for +, exp, log and matrix product, and a small network can be trained.

**The families**
| Family | Built-in idea | Good for |
|---|---|---|
| Plain layers (MLP) | none | small tables, last steps |
| Convolution (CNN) | near things belong together, the same everywhere | pictures |
| Recurrent (RNN, LSTM) | one after another, with a memory | sequences, before transformers |
| Graph networks | talk to your neighbours | networks, molecules, **nearest-neighbour graphs** |
| Autoencoder | squeeze and rebuild | shorter descriptions |
| **Transformer** | everybody may listen to everybody; *whom* is learned | text, and by now nearly everything |

## 3. Attention, and why it is clustering
Each item sends a question (query), a label (key) and a content (value). An item compares its question with all labels, turns the matches into shares that add up to 1, and takes the mixture of the contents:

`new x_i = Σ_j share(i,j) · value_j`,  `share(i,j) ∝ exp(β · query_i · key_j)`

**The link** [read through a page reader: *The Mean-Field Dynamics of Transformers*, arXiv 2512.01868]
- On a sphere, with a Gaussian kernel, this movement is **exactly blurring mean shift**: every point moves uphill to where the points are dense. Groups = hills of the density.
- **β is the zoom.** The number of groups that stay for a long time grows with β, about like √β in the cases they could work out.
- **Groups merge step by step.** At large β the nearest two merge first, the rest waits, then the next two. A hierarchy, over the layers.
- Long flat stretches between merges = groups that last. **We call these levels** (A09: a level is where nothing merges for a long time).
- *Limits:* simplified attention; the counts are proven for special cases only.

We already have a relative of this: the annealing tree in `code/a09/trees.py`, where temperature plays the part of 1/β.

## 4. Who has tried it
| Work | What it does | Result | Limit | How read |
|---|---|---|---|---|
| **Set Transformer**, 1810.00825 | attention for sets: the order of rows does not matter | groups four 2-feature Gaussians | fixed number of groups | [search summary] |
| **Deep Amortized Clustering**, 1909.13433 | finds one group at a time until none is left | trained with 1 to 4 groups, works with 12; also bent Gaussians | authors: works on data like the training data | [passages of the PDF, search summary] |
| **ZEUS** | gives every row a new position; then k-means | the baseline of the next one | needs k | [as described by others] |
| **TabClustPFN**, 2601.21656 | number of groups and groups in one pass | made-up: ARI .83; **44 real sets: .39**. Beats 31 methods in rank; on real data not significantly better than k-means or Ward with silhouette | 2 to 10 groups, **never "one"**; up to 1,000 rows, 64 features in training; no levels | [read through a page reader, both parts; tables per data set not seen] |
| **TabK**, 2611.28335 | only the number of groups | 50 real sets: off by 1.04 on average (next best 2.14), exact on half | 2 to 15, **never "one"**; ARI with k-means .23 | [passages of the PDF] |
| **Perceiver IO**, 2107.14795 | one architecture for text, pictures, sound, points | good on several kinds | each kind still needs its own way in and out | [search summary] |
| **CLUBench**, 2605.29933 | 24 methods, 131 sets | deep clustering has no clear advantage over k-means and spectral on average | | [search summary] |

**What it cost.** TabClustPFN: 4 large GPUs, 92 GPU hours, starting from another trained model. TabK: 4.4 million parameters, one A100, 38 hours.

**The lesson that matters most for us:** the training data decides. TabClustPFN on real data: .23 when trained on Gaussian mixtures only, .39 with bent shapes added. TabK: one of five generators left out, the error rises from 1.04 to at least 1.70.

## 5. What "one model for all data types" would mean
A transformer does not read "data". It reads a **set of vectors**. So each kind of data needs a way in; after that the machine is the same.

| Data | Way in | What must not change the answer |
|---|---|---|
| Table | one vector per row (cells mixed by attention over columns) | order of rows and columns |
| Points in space | position | turning, moving, size |
| Text | an existing text model → vectors | |
| Pictures | an existing picture model → vectors | |
| Network | neighbours | names of the nodes |

**A more general way in: distances instead of features.** If the model sees only how far things are from each other (for example the nearest-neighbour graph), any data with a distance fits, and turning and moving cannot matter. That also suits rings and winding shapes, where far apart but connected points belong together. I did not find a published model that does exactly this for clustering with an unknown number of groups; the search was short, so this is **not** a claim that none exists.

## 6. A design to try later: a "level transformer"
1. **In:** nearest-neighbour graph with relative distances (no positions, no names).
2. **Body:** a few layers of attention along the graph, plus a few summary tokens that see everything.
3. **Zoom:** β as an input. The same network is asked at several zooms.
4. **Out, for each pair of neighbours:** same group at this zoom? Groups = connected parts. No limit on the number of groups, **"one group" is possible**, and answers at several zooms give levels.
5. **Learn from:** `code/ex/worlds.py` (ten families, one group included) and the nested makers of A09, EX4 and EX7.
6. **Test:** families left out of training, then the three collections of [LOOP-REBUILD](../../docs/LOOP-REBUILD.md).

**What would show that it is worth it:** better than EX11's judge on left-out families, with the same training data.

### Steps, each small enough to understand
| Step | What | Needs |
|---|---|---|
| 0 | A tiny autograd engine by hand; train it on two moons; check every slope against small nudges | NumPy only, laptop |
| 1 | One attention layer by hand; show that it is mean shift; turn β and count groups | NumPy only. **Fits the core question and the syllabus** |
| 2 | "Same group?" for pairs of neighbours, with a forest (no network) | scikit-learn |
| 3 | The same with a small graph transformer | PyTorch on Kaggle, GPU; the owner's word, because LAB-RULES §7 says "no neural networks in version 1" |
| 4 | Several zooms = levels | after 3 works |

### What could go wrong
- It learns our makers, not structure. Only left-out families show the difference.
- It can be wrong with great confidence, and we cannot read why. EX11's judge can at least tell which measures it used.
- Attention between all pairs grows with n²: 9,000 points need the graph version.
- Time: training is hours, not minutes; Kaggle's free GPU time per week is limited (check the current figure before planning).

## 7. When to come back to this
- **Now:** go on with EX11. It tests the main bet, *learning from made-up data carries over to new shapes*, at a small part of the cost.
- **If EX11 passes on left-out families:** steps 0 to 2 are the natural next piece, then 3.
- **If it does not:** a transformer trained on the same data would probably fail for the same reason; first widen the data.

## Not read, to do before building
The full Set Transformer and ZEUS papers; what graph networks do for "same group?" questions; TabClustPFN's tables per data set; the licences of their code.
