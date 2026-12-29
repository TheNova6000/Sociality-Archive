# Code

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

Scripts for this thread go here, one file per experiment: `a01_nesting.py`, `a02_tree_likeness.py`, and so on.

- They may **read** the main project's data and modules (`../data/`, `../pipeline/process/`), but never write into them.
- Results go to `../results/`, named after the experiment (`a01-nesting.json`).
- Run from the project folder: `& $py Abstractions/code/a01_nesting.py`
- Only syllabus tools: NumPy, pandas, scikit-learn, SciPy (`scipy.cluster.hierarchy` for trees and cophenetic correlation).

- `lab.py` starts, locks and checks experiments. Larger experiments get a folder (`a09/`).
- `kaggle_run.py` sends a run to Kaggle as a private notebook and brings the results back.
- `a09/`: `data.py` makes the data, `trees.py` builds trees, `levels.py` decides which levels are real, `baselines.py` holds the rivals, `dev*.py` are development runs, `check_data.py` is the self-check.
- `a12/`: the benchmark battery (`battery.py` loads only the 32 development sets).
- `system/`: the level finder v1.3 and the panel of nine real sets.
- `ex/`: the EX loops. `exN.py` runs an experiment, `recountN.py` judges it against its threshold a second way, `lookN.py` are quick looks that explain and claim nothing (each names its card in its first lines). Shared parts: `answers*.py` (proposed groupings and measures), `choosing.py` (repeatability, weighted silhouette), `worlds*.py` (made-up data).
- `guard.py`: looks after our programs on the laptop (memory, threads, priority); start heavy programs with `guard.py run`.

**EX18 (2026-12-23):** `ex/ex18m.py` measures, `ex/ex18.py` trains and compares seven judges, `ex/recount18.py` reads the result by fixed rules, `ex/test18.py` tests that reader; `ex/adequate.py` = step C (smallest number of round groups that could have made the data), `ex/worlds5.py` = test kind `drops`.

**EX19 and the long run (2026-12-24):** `ex/look69.py` = number of groups with own radii; `ex/ex19.py`, `ex/recount19.py` = small test; `ex/ex20m.py`, `ex/ex20.py` = measuring and judging for the long run on fresh sets (seed 8911), written before EX19's result.
