# Rules here

> **Guide.** *What:* Working document of the research. *Use it when* its title is your question. *Watch out:* if it disagrees with Results-Ledger.md, the ledger is right.

The full rules are in `../LAB-RULES.md`. In short:
1. **Read [docs/OWNERS-VISION.md](docs/OWNERS-VISION.md) first.** The work serves that idea; do not replace it quietly.
2. Research before building. Plan, prediction, what may go wrong, and the pass mark in writing **before** a run.
3. One change at a time, always against the normal recipe and a shuffled or simpler control.
4. Real tests run on Kaggle, as numbers only; no headlines or article text leave the laptop. On the laptop only short checks on made-up data.
5. Never average **raw** word vectors (look92; reasons in docs/WHY-IT-WORKS.md).
6. No neural network in version 1. Every step must be explainable.
7. The three labelled sets were used many times: for choosing only. A claim needs new articles, labelled before any method runs.
8. AI labels are called AI labels.
9. Write down failures like successes, in EXPERIMENTS.md and the card, at once.
10. Nothing goes into the live app without the owner.
