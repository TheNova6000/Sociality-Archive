# Survey 11: "real levels" in Rosas et al. 2024 vs our order/disorder levels

> **Guide.** *What:* What others found, with sources. *Use it when* you choose a method or need a source. *Watch out:* it says how much of each source was read; do not claim more.

Date: 2026-12-22 (loop task T1, idea I12). Owner's request: extract the information from this paper and see where our work agrees with it.

Main source: Rosas, Geiger, Luppi, Seth, Polani, Gastpar & Mediano 2024, "Software in the natural world: a computational approach to hierarchical emergence", arXiv 2402.09090. Read: [passages] (sections III.2, III.4, III.5, V.1, appendix A.7, case-study list). Background: Hoel, Albantakis & Tononi 2013, PNAS, DOI 10.1073/pnas.1314922110 [abstract].

## 1. What the paper says, in simple words

| Their term | Meaning | Read |
|---|---|---|
| Micro process X | The system in full detail, changing over time | [passages] |
| Coarse-graining Z = f(X) | Group micro states into boxes; Z is "which box are we in" | [passages] |
| **Informational closure** | Knowing the micro detail does not help predict the box's future: the box predicts itself as well as the full detail does. I(Z past; Z future) = I(X past; Z future) | [passages] |
| **Causal closure** | All causes that matter for Z are at Z's own level. Proven equal to informational closure (their Theorem 1) | [passages] |
| **Computational closure** | The box process runs its own "program" (its ε-machine, the smallest predictor) inside the system's program | [passages] |
| **Strong lumpability** | For a Markov chain: grouping states gives a process that is still Markov for any start. Information test: H(Z_{t+1} given Z_t) = H(Z_{t+1} given X_t) | [passages] |
| Main result | A system has closed levels **if and only if** its causal states are strongly lumpable (Theorem 3) | [passages] |
| **Lattice of levels** | All closed coarse-grainings form a lattice (any two have a common finer and a common coarser one). Not a single chain: two real levels need not sit inside each other | [passages] |
| Theory space | Levels that run the **same program** (for example two copies of one process) count as one level. In theory space the lattice is simpler, and the paper calls it "the blueprint of the functional architecture of a complex system" | [passages] |
| Finding levels from data | Use existing algorithms for lumpable partitions: coarsest lumpable partition by refinement (Derisavi et al. 2003), eigenvector conditions (Barr & Thomas 1977; Jacobi & Görnerup 2008), quasi-lumpable spectral and information methods for noisy data | [passages] |
| Examples | Cellular automata, Ehrenfest urns, Ising model, random walks on networks, recurrent neural networks | [passages] |
| Hoel 2013 | A coarse level can carry **more** causal information than the micro level ("macro beats micro") | [abstract] |

## 2. Where it agrees with what we do

**1. Strong lumpability is an order/disorder condition.** Write the transition matrix P (states × states) and the membership matrix H (states × boxes). Then P·H gives, for each state, its chance of jumping into each box. Strong lumpability says **every state in a box has the same row of P·H**. In our words:

- order = how different the boxes' P·H rows are from each other;
- disorder = how much the P·H rows vary **inside** a box;
- strongly lumpable = disorder exactly 0; quasi-lumpable = disorder small.

This is the same between/within split we use (Ward), applied to *how states behave* (where they jump) instead of *where items sit*.

**2. Finding the coarsest lumpable partition is top-down splitting.** Start with one box and split any box whose members have different jump rows, until no box needs splitting. That is the same shape as our Kimes-style descent: split while the disorder inside a box is too big, stop when it is not.

**3. Levels are nested, and the paper also finds trees too narrow.** Their closed levels form a lattice, not a chain. Our handoff §1 already asks to "find where the data refuses to be a tree". The paper gives a reason that can happen: two real levels that are not inside each other (in an Ising model, total energy and parity can both be closed).

**4. "Same level in different branches" has a name there.** In theory space, two levels that run the same program are one level. Our cross-branch question ("is 'family' the same kind of level in birds and frogs?") becomes: are the programs at that level equivalent? This gives our core question a precise meaning in time-based systems.

## 3. Where it differs

| | Rosas et al. 2024 | Our project |
|---|---|---|
| Data | States changing over time (Markov chains, processes) | A fixed table of items (no time yet) |
| What makes a level real | The level predicts itself; micro detail adds nothing | The spread between boxes beats the spread inside, more than luck |
| Null / luck | Exact equality in theory; quasi-lumpable for noise, no standard luck test | Luck models (Gaussian, flat, one-peak) and Kimes p-values |
| Output | A lattice of closed levels | A tree of boxes, with kinds (confirmed, possible, collection) |
| Cross-branch | Equivalence of programs (theory) | A planned statistical test |
| Cost | Needs ε-machines or long time series | One tree and simulations |

## 4. A bridge we can test (idea, not a result)

If a system is a Markov chain, give each state the features "its row of P" (or of P^t, where the time step t acts as the zoom, as in Markov stability, Delvenne et al. 2010). Then:

1. Our level finder on those rows **proposes** boxes cheaply.
2. The lumpability gap H(Z_{t+1}|Z_t) − H(Z_{t+1}|X_t) **checks** each proposed level: near 0 means closed.

Prediction to test on made-up data: in a chain with planted nested lumpable blocks plus noise, the boxes our finder confirms are the lumpable blocks, and their lumpability gap is near 0, while random partitions of the same sizes have a clearly bigger gap.

This would connect our static tool to the dynamic meaning of "real level", and give the owner's "ontology of a system" a definition: **the levels that are both separate (our test) and self-predicting (closure).**

## 5. Honest limits

- Read in passages, not cover to cover; the proofs were not checked.
- Strong lumpability is exact and rarely holds in real data; the quasi-lumpable methods were not read.
- In section 4 the features P·H depend on the boxes themselves, so the bridge uses rows of P, not P·H. Whether that is enough is exactly what the toy test would show.
- Nothing here is a result yet.

## T1b result: toy Markov chain (loop, 2026-12-22, development)
`code/a11/lumpable.py`, seed 6100, 10 chains per setting; log `results/a11/log-lumpable-dev.txt`. 60 states = 3 top blocks × 4 sub-blocks × 5 states, both levels exactly lumpable, then mixed with noise eps. Features of a state = its row of P; Ward tree; cut at 12 and at 3 boxes.

| eps | within-block concentration | ARI at 12 | ARI at 3 | lumpability gap: true / found / random | height jump at 12 (typical 1.0) |
|---|---|---|---|---|---|
| 0 | 20 | 1.00 | 1.00 | 0.000 / 0.000 / 0.67 | 4.6 |
| 0 | 2 | 1.00 | 1.00 | 0.000 / 0.000 / 0.71 | 1.6 |
| 0.3 | 20 | 1.00 | 1.00 | 0.008 / 0.008 / 0.68 | 4.0 |
| 0.3 | 2 | 1.00 | 1.00 | 0.007 / 0.007 / 0.72 | 1.6 |

What it shows: when the closed levels exist, clustering the rows of P finds them exactly, and the found boxes have the same near-zero lumpability gap as the true ones (random boxes: about 0.7). So "small within-box spread of P·H" and our order/disorder reading agree here.

**Caveat, honest:** this toy is too easy. Each state sends 60% of its mass to its own sub-block, so a row of P names its block directly. The height jump at 12 also fades when the within-block mass is uneven (1.6 at concentration 2). The real check is a chain where blocks are lumpable but rows do **not** point at their own block (for example, a block that always jumps to one other block). Next step if pursued: that harder chain, and our luck-checked rule instead of fixed cuts at 12 and 3.
