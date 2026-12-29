# Raising the news grouping score

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

2026-12-24, about 18:40. Asked by the owner: *go deep, increase the score, research*. One session, no helpers for the research. **[passages]** = parts read, **[abstract]**, **[card]** = dataset page, **[own]** = our results.

## Short answer
Our limit is not another clue but **too few labelled examples** (E78): about 230 true pairs in the 555. Three ways out, best first:
1. **Learn "same event or not" from public labelled headlines**, then only set one cut on ours.
2. **Compare meaning, not only words**, with a ready-made sentence model. Strongest in the papers; a neural network, which version 1 of the PRD excludes.
3. **Fewer choices, and a cut that needs no labels** (how well separated the groups are).

## What was found
| Source | Finding | For us |
|---|---|---|
| HLGD, Laban et al. 2021 [passages, 1] | 20,056 headline pairs, 3,522 of them the same event, 10 long stories, 34 sources; five people per story; negatives at most 4 days apart, so they are hard. People .90 F1; time alone .59; paraphrase model .63, with time .69; trained model .80, with time **.83** | Same task and same definition as ours: "an action at a specific time and place". Headlines and dates only, like the app |
| HLGD page [card, 2] | licence Apache-2.0, "depends on headlines being fair use" | may be used on Kaggle; not to be republished by us |
| HLGD, error types [passages, 1] | same-event pairs: 37% differ in detail, 30% paraphrase, 26% differ in focus. False friends: 44% other event with the same actors, 36% a follow-up | the same mistakes as ours; people do not reach 1.0 either: about .90 is the ceiling |
| Polimeno et al. 2023 [passages, 3] | sentence model with hierarchical grouping "substantially better" than TF-IDF with a graph, on HLGD's ten broad stories (not on its fine events) | hint for way 2; numbers not read, and another question than ours |
| Couto 2026 [passages, 4] | nothing trained, sentence model, a simple window with a cut: B-cubed .80 to .85; adapted on events of another year: +.007 to +.037. Training a layer on top changed the **scale** of the similarities and made groups flow together | learn from other news, but set the cut again on ours |
| same | how fine to cut "is a convention of whoever annotated it"; the silhouette of the groups came within .002 of the best setting chosen with labels | way 3: one label-free number for the cut |
| Barnes et al. 2015 [passages, 5] | a cut that is right on a small set joins too much on a large one: precision falls as the archive grows | the cut must be tested at archive size; matches our growing chains at .24 |
| Saravanakumar 2021, Miranda 2018 [passages, earlier] | words and time already strong; a sentence model **alone** is worse than words, both together are best | combine, do not replace |
| look80, look81 [own] | six mixes to choose from: worse than one fixed clue; a free pair rule trained on our few labels was the best lead (+.079) | a pair rule is the right shape; it needs more examples |

## Proposal, in order (one at a time)
**A. A pair rule trained on HLGD.** Same simple clues for both sets (letters, title words, words, day difference, numbers), logistic regression, explainable, no neural network. The rule is learned only on HLGD; on the 555 only the cut is chosen. Compared with one fixed clue (letters, 48 hours) with only its cut chosen.
**B. A small sentence model as one more clue**, first as a comparison: how much would the project gain if the rule "no neural networks in version 1" were lifted? Needs our headlines as numbers made on Kaggle, that is, **headline text on a private notebook: not allowed so far, the owner's choice.**
**C. The cut from the data itself**, by silhouette, against the cut chosen with labels.

## Not known
Whether American and international headlines teach anything about Telangana news; HLGD has no single-article stories mixed from hundreds of topics, so its share of "same" pairs (1 in 6) is far from ours (1 in 670): the rule's probability cannot be taken as it is, only its order. B-cubed scores of papers cannot be compared with our pairwise F1.

## Sources
1. [Laban, Bandarkar and Hearst 2021](https://arxiv.org/abs/2105.05391) 2. [HLGD dataset page](https://huggingface.co/datasets/philippelaban/hlgd) 3. [Polimeno et al. 2023](https://arxiv.org/abs/2309.06192) 4. [Couto 2026](https://arxiv.org/abs/2612.02360) 5. [Barnes et al. 2015](https://arxiv.org/abs/1509.03302). Found, abstract only: [Hanley and Durumeric 2025](https://arxiv.org/abs/2506.00277), [Lauren et al. 2026, Louvain and Leiden for linkage](https://arxiv.org/abs/2610.00566), [Meduri et al. 2020, active learning](https://arxiv.org/abs/2003.13114).
