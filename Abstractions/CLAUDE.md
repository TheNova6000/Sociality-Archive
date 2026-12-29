# Abstractions: instructions for an AI session in this folder

> **Guide.** *What:* Instructions for an AI in this folder. *Use it when* an AI starts here. *Watch out:* read them fully before acting.

A maths and data science research thread: building, scoring and querying a tree of nested groups (copy → event → story), with the Sociality news archive as the first case.

**Non-negotiable (LAB-RULES §13, after 2026-12-22):** research first (a card for every component, sources read); one experiment at a time, its records written before the next starts; `code/lab.py check` must pass before any new experiment; **after every result, wait for the full review and put everything learned into one redesigned plan before anything runs; a list of experiments is never run as it stands (§13G)**; after any compaction or resume, re-read SESSION-PROTOCOL.md, LAB-RULES.md and handoff.md section 0 from disk before acting. Files are the memory, not the chat.

Before doing anything:
1. Follow [SESSION-PROTOCOL.md](SESSION-PROTOCOL.md): what every session does at the start, during and at the end. It points to [handoff.md](handoff.md) section 0 (where to resume) and [LAB-RULES.md](LAB-RULES.md) (the constraints).
2. Talk with the user first; they want to understand and own each step. Development runs on development data are free; a test run needs a lock (`code/lab.py lock`) and marks the user has agreed.

Always:
- This folder is a **branch**: don't change the existing Sociality project (code, data, docs, backend, website). Results that should flow back are written up here for the user to decide.
- Survey → pre-register → build → test. Never change a pass mark after seeing a result. Label how every source was read.
- Python: `C:\Users\srikr\.venvs\term2\Scripts\python.exe` only; ask before installing anything.
- Read the main project's data **read-only**; write only inside `Abstractions/` (`code/`, `results/`, docs).
- Until the main project's 2026-12-22 test is labelled, use only the 555 seen articles.
- Laptop runs go through `code/guard.py run <program>` (psutil; limit 1 GB for all of ours); `code/guard.py` shows the state.
- Personal laptop: one heavy job at a time, low priority, under ~1 GB. No subagents. Ask before git, GitHub or push.
- Keep it syllabus-explainable: sets, relations, linear algebra, graphs, trees, NumPy / pandas / scikit-learn / SciPy.
- After each step update the records listed in LAB-RULES.md §12, rewrite handoff.md section 0, and run `code/lab.py check`.
- The owner's deal (2026-12-22): freedom to experiment, but **everything documented**. Each experiment gets predictions with a pre-mortem before it runs, its own ledger row after, and its result written back into the research card it used. The full checklist is in SESSION-PROTOCOL.md, "After every experiment".
- Kaggle runs: `code/kaggle_run.py` (token in `~/.kaggle/access_token`, never printed). Check jobs named in handoff section 0 at the start of a session.
