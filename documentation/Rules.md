# Rules

> **Guide.** *What:* How we work, and what the system may not do. *Use it when* before any change. *Watch out:* these rules stand above every other document.

For anyone, person or AI, who works on this project. Read [Memory.md](Memory.md) first, then this.

## 1. The loop: how every component gets built

1. **Survey.** Find what others already did: papers, real systems, official documentation. Compare several methods. Save as `survey.md`.
2. **Pre-register.** Before testing, write the question, methods, predictions, measures and decision rule in `prereg-NNN-name.md`. Lock it. Say what was already seen.
3. **Build** the simplest version that can be tested.
4. **Test.** Two kinds: *code tests* (does it do what we meant?) and *validation* (is the method any good on data it wasn't tuned on?).
5. **Write the result** in the pre-registration, including when it fails or a prediction was wrong.
6. **If it fails:** look at the actual mistakes, research why, then write a *new* pre-registration. Never move the pass mark after seeing the result.
7. **Document and move on.** Update `Memory.md`. Write `learn.md` for the viva.

## 2. Honesty rules

- Tune on one part of the data, report on another part that was never looked at.
- Compare against a simple baseline. A method that can't beat it isn't used.
- Report failures, refusals, missing data and small samples.
- Never invent a source, number or quotation. Mark what was read directly and what came from a search summary.
- If something wasn't tested, say "not tested".

## 3. What the system may and may not do

- **Events and claims, not people.** No profiles of individuals. Hide victims' and private persons' names from FIRs.
- **Public sources only.** Obey `robots.txt`. If a site refuses, stop. No proxies or disguises.
- **Never republish articles.** Store link, title, date, a short excerpt and our own analysis. An article page may be read once, in memory, to make word counts and fingerprints. Its text is not saved.
- **A score isn't the truth.** It shows who said something and how many independent owners agree. Always show the reasons.
- **An FIR proves a complaint was recorded,** not that it's true.
- **Copies aren't confirmations.** Count independent owners, not articles.
- **Coverage isn't reality.** More articles about crime doesn't mean more crime.
- State ownership as a fact. Never label a paper "biased".

## 4. Simple enough to defend

- If a step isn't in the syllabus, or can't be explained in about a minute, it doesn't go in version 1.
- No neural networks, no Discovery.AI, no social media in version 1.

| Part | Use | Don't use |
|---|---|---|
| Data science and maths | Python, NumPy, pandas, scikit-learn, matplotlib | Deep learning, paid APIs |
| Backend | Node, Express, MongoDB, React | Other frameworks without asking |
| Data structures | C++17 and the standard library. The structure being assessed is written by us | A ready-made search library |

Install only what a component needs, inside the project or the `term2` Python environment. Record why in `Memory.md`.

## 5. Code

- One file, one job. Short functions, plain names.
- Keep internet access separate from logic, so logic can be tested offline.
- One broken source must never stop the others. Log the error; never hide it.
- Times are stored in UTC. An unknown date is `null`, never a guess.
- Running a step twice must give the same result as running it once.
- Every bug fix gets a test that fails without it.
- Passwords go in `.env`, never in code or Git. `data/` never goes in Git.

## 6. This is a personal laptop

- 15.7 GB of memory, shared with a browser and an editor. Check free memory before a heavy job.
- One heavy job at a time, at low priority. Aim to stay under 1 GB.
- Work in blocks instead of building huge tables. Nothing here needs a GPU.
- Say what is running in the background, and how to stop it.

## 7. Documents

- `documentation/` is divided by subject: `1-ds-math`, `2-backend`, `3-cpp`, `4-frontend`. Each component has its own folder.
- Project-wide files sit at the top: PRD, Architecture, Rules, Phases, Design, Memory, handoff.
- Plain words and short sentences. Dates as `YYYY-MM-DD`.
- A locked pre-registration is never rewritten. Changes go in its log with a reason.

## 8. Ask Sri Krishna first

- Downloading any dataset.
- Publishing anything: GitHub, deployment, the Oracle machine.
- Spending money, or creating accounts.
- Deleting data or documents that can't be recreated.
- Changing the goal, the sources, or anything already decided in `Memory.md`.
