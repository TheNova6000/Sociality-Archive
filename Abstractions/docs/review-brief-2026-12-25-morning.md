# Brief for the outside review of 2026-12-25, morning

> **Guide.** *What:* Record of past work. *Use it when* you ask how a result came about. *Watch out:* history: read, do not rewrite.

Asked for by the owner (/adversarial-review). One reviewer, as soon as one of the two helpers is done. Read and run only.

**Question:** do last night's conclusions hold, and is the direction right?

## Surface
| # | What | Where |
|---|---|---|
| 1 | Clean test EX30: plan, frozen files, the set, the reader | `docs/experiment-log-ex.md` (EX30), `code/news_local/{clean3_pool,clean3_labels,groups_prepare,ex30_prepare,recount30,after30}.py`, `Abstractor/code/ex30/`, `results/ex30/` |
| 2 | look102, judge of groups: is the idea dead, or only this build? | card C65, `Abstractor/code/groups/{judge,look102}.py`, `results/look102/` |
| 3 | look103, adjusting the space | card C66, `look103.py`, `results/look103/` |
| 4 | look104, sentence model in NumPy | card C67, `code/news_local/{minilm,look104}.py`, `results/look104/` |
| 5 | Learning set 1 and its labels | `code/news_local/{learn1_pool,learn1_labels}.py`, `results/news-learn1/` |
| 6 | Claims in `docs/LOOP-NEWS.md`, `docs/presentation-news.md`, `Abstractor/EXPERIMENTS.md`, `Abstractor/HANDOFF.md` | are any too strong or wrong? |

## Lenses
A. **Correctness:** real bugs. Suspects named by the author: the judge's bar (.5) against what F1 wants (a lower one); weights by the root of the pairs; refused joins that are asked again only when a group grows; pairs under the threshold counted as 0; row order between label files and number files; the pooling and padding in `minilm.py`.
B. **Fairness of EX30:** was anything learned from the window (texts, rarities, cut)? Is the interval right? Was the bar too hard, or the set too small, so that "not passed" says little?
C. **Conclusions:** "counted words end near .70", "learned rules lose to a plain mean", "adjusting does not travel": shown, or only not disproved?
D. **Direction:** given everything, what single step has the best chance of a real gain, and is the aim of .80 to .90 on this score sensible at all? Is F1 over pairs the right score for what a reader of the app sees?

## Not to do
Train or score a new system; send anything to Kaggle; open `../.env` or `~/.kaggle`; put headlines or details into web requests; change files.
