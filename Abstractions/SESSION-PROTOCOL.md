# Session protocol

> **Guide.** *What:* What a session does at start, during and at the end. *Use it when* every research session. *Watch out:* end with code/lab.py check.

What every session does, whoever runs it (a person or an AI). The rules themselves are in [LAB-RULES.md](LAB-RULES.md). State lives in files, never only in a chat.

## Start
1. Read [handoff.md](handoff.md) section 0, then [LAB-RULES.md](LAB-RULES.md) **in full, from the file** (not from memory or a chat summary: rules drifted out of context on 2026-12-22), then the top entry of the [notebook](docs/Lab-Notebook.md).
2. Run the check from the `Abstractions` folder: `& $py code/lab.py check`. Fix what it reports before new work.
3. See whether anything is still running or half finished. Do not start a second copy. Kaggle jobs: `code/kaggle_run.py status <name>` for every job named in handoff section 0; when one is complete, `code/kaggle_run.py fetch <name> loop5` and judge it against the predictions written before it ran.
4. Another session may be working here at the same time (it happened on 2026-12-22). Before acting, list what changed since you last looked (`find . -newermt "<time>" -type f`), follow any existing plan rather than writing a new one, and edit shared records by exact replacements, not whole-file rewrites.
5. Say in one or two sentences where things stand and what this session will do.

## During
The session does the work itself (no subagents) and wears one hat at a time:

| Hat | Job | Must not |
|---|---|---|
| Researcher | Finds what is known and the baseline to beat | Claim from a title alone |
| Designer | Writes the question, predictions and marks | See test data |
| Builder | Writes code and self-checks, runs development data | Touch test seeds |
| Critic | Attacks the plan **before the lock**: how could this pass and still be wrong? | Skip this because the numbers look good |
| Tester | Runs the locked test once | Change anything |
| Scribe | Records results, failures and decisions | Round in our favour |

- **Gate 0, before any build (rule 1b):** a research card exists for the component (same component elsewhere, other components for the same job, proven implementations, "is this the right component?"), and the plan names the component it is meant to fix in the [component map](docs/Component-Map.md). After any run, every failure is traced to a component in the map.
- **Gate 1, before the lock:** marks agreed by the owner, critic's points answered in the plan, self-checks pass, cost known.
- **Gate 2, before belief:** each prediction marked held or failed, baselines reported, surprises checked a second way.
- Record as you go. After each finished step, update the files below; a session can end without warning.

## After every experiment: the owner's deal (2026-12-22)
The owner gives freedom to try anything, **on one condition: everything is documented.** Before any run: `experiments/A1N-name/PREREGISTRATION.md` (or, inside a loop, the log entry) with numbered predictions and ranges, pass marks, what each outcome means, a **Critic / pre-mortem** section, and a research card (rule 1b). After the run, update **all** of these, in this order:
1. the loop log, [experiment-log-loop5.md](docs/experiment-log-loop5.md): result and verdict under the predictions;
2. **its own row** in the ledger, [one row per experiment](docs/Results-Ledger.md#loop-5-one-row-per-experiment-written-2026-12-22-from-1237-one-by-one-from-the-log) (helper `code/records/add_ledger_rows.py <rows file>`); never a range row standing in for several;
3. the research card it used: a row in its "What the experiments showed" table; the [card index](docs/component-research/README.md);
4. [SYSTEM.md](docs/SYSTEM.md) options table and the `levels_v1.py` docstring, if code changed;
5. [Hypotheses](docs/Hypotheses.md), [Ideas queue](docs/Ideas-Queue.md), [Component map](docs/Component-Map.md) errors;
6. [decisions log](docs/decisions-log.md) and [notebook](docs/Lab-Notebook.md);
7. handoff section 0, `Memory.md` ("Now") and the README's "Where it stands", then `lab.py check`;
8. **redesign the next experiment from what was learned** (LAB-RULES §13G) before anything new is sent.

Before any Kaggle push, time the real sizes locally and write the expected run time down: `kaggle_run.py` cannot cancel a run (2026-12-22, X98 ran 2 h 13 min and could not be stopped). Clock times come from `date`, never guessed. Every rate gets a 95% interval; seeds are named.

## End, or before a long break
1. Notebook: a dated entry with what was done, decided (and by whom), broken, and why.
2. Ledger, hypotheses, experiment page and index: new figures and statuses.
3. Handoff section 0: rewrite it so that a stranger could continue.
4. Run `lab.py check` again.
5. Tell the owner, in simple English: what we asked, what came out, what failed, what is next.

## After a chat is compacted or resumed (LAB-RULES §13D)
Do the Start steps again **before any action**, reading the files from disk: this protocol, LAB-RULES in full, handoff section 0. A summary may be wrong, old, or missing rules (this happened on 2026-12-22): trust the files and `date`, and verify every "done" against a file. After about 10 experiments, or once the chat has been compacted, write handoff section 0 and tell the owner it is a good time for a fresh session.

## The order that may not be broken (LAB-RULES §13A, B)
research card (sources read) → **"what we learned and what it changes"** (LAB-RULES §13G) → one new plan with predictions + pre-mortem → small test → long run only for what survived → full review → the 7 records → `lab.py check` passes → only then the next experiment. Never run the next item of a list unchanged after a result. If the check fails, repair the records first and tell the owner how many were missing.

## If two files disagree
Result files beat the ledger, the ledger beats the experiment page, and that beats the handoff. Correct the lower one.
