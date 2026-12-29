"""Puts one guide line under the title of every document: what it is, when to use it, what an AI must watch.
Safe to run again: it renews the lines of the documents in OWN; in all others a line that is already there stays as it was written, and only missing ones are added.   python documentation/add_guides.py"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARK = "> **Guide.** "
OWN = {  # path: (what it is, use it when, watch out)
 "README.md": ("Front door: what the project is and how to start it", "you are new or want to run it", "test every command after changing it"),
 "data/README.md": ("What each data file is", "you look for a file or a backup", "data is private; never delete, move to old/"),
 "documentation/README.md": ("Reading order and index", "you do not know where something stands", "add every new document here, then run add_guides.py"),
 "documentation/How-the-pipeline-works.md": ("The method, step by step, all benchmarks and limits", "you explain or change how stories and bundles are made", "numbers come from Abstractions/docs/Results-Ledger.md; copy changes to Abstractor/IN-SOCIALITY-AND-BENCHMARKS.md"),
 "documentation/Architecture.md": ("The parts and what they hand to each other", "you change a file format, the API or a folder", "keep it equal to the code"),
 "documentation/Memory.md": ("Diary of facts and decisions, oldest first", "you need to know why something is as it is", "only add lines with date and time; never rewrite old ones"),
 "documentation/handoff.md": ("Every command", "you run, collect, analyse, test", "one collector at a time; copy archive.db before a merge"),
 "documentation/To-do.md": ("What is open, most important first", "you start a session and ask what next", "tick, do not delete; the owner decides the order"),
 "documentation/Future-applications.md": ("Where the idea could go: other fields, and a language model without a neural network", "you choose the next project or want the larger picture", "marks show what is proven, guessed or dreamed; nothing in sections 4.4 to 6 is built"),
 "documentation/Phase-1-closed.md": ("End of the first phase: state, lessons, way back, next phase with Bay's lab", "you return after a break", "a record of 2026-12-25; write a new document for the next phase"),
 "documentation/Prompts.md": ("Ready prompts for work with an AI", "you open an AI for this project", "fill the brackets; keep the honest-test prompts as they are"),
 "documentation/Phases.md": ("Plan and state of every phase", "you ask what is finished", "a failed test stays marked as failed"),
 "documentation/PRD.md": ("What the project must do and will not do", "a new wish comes up", "changes only with the owner"),
 "documentation/Rules.md": ("How we work, and what the system may not do", "before any change", "these rules stand above every other document"),
 "documentation/Design.md": ("How the website should look", "you touch the website", "light blue, white, near-black; the logo stays unchanged"),
 "documentation/1-ds-math/learn.md": ("Study notes for data science, with questions a teacher may ask", "you prepare for the viva", "plain words, one example each; numbers must agree with How-the-pipeline-works.md"),
 "documentation/1-ds-math/ladder.md": ("The ladder idea: from facts up to patterns", "you want to understand the vision", "an idea, not what is built"),
 "documentation/1-ds-math/problem-space.md": ("Why events and bundling failed at first", "you wonder why the method was changed", "describes 20 and 21 December; since replaced"),
 "documentation/1-ds-math/1c-events/prompt-orchestration-for-stories.md": ("The prompt that joined Sociality with the Abstractions research", "you want to see how it began", "history; done since 25 December"),
 "documentation/3-cpp/learn.md": ("Study notes for the C++ search", "you prepare for the viva", "keep examples small enough to do by hand"),
 "documentation/4-website/backend-folders.md": ("Which backend folder holds what", "you add a route, model or service", "controllers do not touch the database directly"),
 "documentation/4-website/topics-and-areas.md": ("Rules for topic, area and state", "a story has a wrong label", "rules only, never tested against labels made by hand"),
 "deploy/oracle/README.md": ("The collector on the server", "you fetch articles or look at its health", "never print the server's address or key; one collector at a time"),
 "pipeline/README.md": ("The collector's files and commands", "you change how articles are found", "obey robots.txt; if a site refuses, stop"),
 "Abstractor/README.md": ("The library: install, use, limits", "you want groups from data without labels", "keep the numbers honest; run the tests after a change"),
 "Abstractor/HOW-IT-WORKS.md": ("The machine explained with an example by hand", "you explain the library", "describes recursive=False; time data has its own document, THE-LADDER.md"),
 "Abstractor/IN-SOCIALITY-AND-BENCHMARKS.md": ("Copy of How-the-pipeline-works.md for friends", "you share the folder", "change the original, then copy"),
 "Abstractor/tests-new/PLAN.md": ("The test plan, written before the run", "you check whether a mark was moved", "locked: never change it"),
 "Abstractor/tests-new/RESULTS.md": ("Results of the ladder and the five kinds", "you need a number", "add new tests below, do not mix them with old ones"),
 "Abstractor/older-results/README.md": ("What came before the library", "you look for older results", "kept apart on purpose"),
 "Abstractions/README.md": ("Front door of the research", "you want to know what was asked and found", "newest state stands in handoff.md section 0"),
 "Abstractions/CLAUDE.md": ("Instructions for an AI in this folder", "an AI starts here", "read them fully before acting"),
 "Abstractions/handoff.md": ("State of the research and how to go on", "you continue the research", "section 0 first"),
 "Abstractions/LAB-RULES.md": ("Rules of every experiment", "before any test", "marks belong to the owner and never move after a result"),
 "Abstractions/SESSION-PROTOCOL.md": ("What a session does at start, during and at the end", "every research session", "end with code/lab.py check"),
 "Abstractions/Memory.md": ("Short state and decisions of the research", "you need a decision", "only add"),
 "Abstractions/docs/Results-Ledger.md": ("Every measured number, one row each", "you quote a number", "only add rows; failed tests stay"),
 "Abstractions/docs/Hypotheses.md": ("Every claim and whether it held", "you have an idea: was it tried?", "change a state only with a test behind it"),
 "Abstractions/docs/Lab-Notebook.md": ("What happened, newest first", "you want the story of a day", "one or two sentences for each entry"),
 "Abstractions/docs/Ideas-Queue.md": ("Ideas not tried yet", "you look for the next step", "check Hypotheses.md first"),
 "Abstractions/docs/loops.md": ("Every run that was sent, and how to send one", "before a Kaggle run", "never send a second copy of a running one"),
 "Abstractions/docs/LOOP-NEWS.md": ("Rules and STATE of the news loop", "a timer or session continues the loop", "do what STATE says; paused by the owner on 25 December"),
 "Abstractions/docs/OWNERS-VISION.md": ("The owner's vision in their own words", "before planning anything new", "quotes stay as they are"),
 "Abstractions/docs/SYSTEM.md": ("The first level finder, version 1", "you compare with the library", "history; the library is in Abstractor/"),
 "Abstractions/docs/the-tree.md": ("The mathematics, with one worked example", "you study or explain the maths", "check examples by hand after a change"),
 "Abstractions/docs/learn.md": ("One-minute answers for the viva", "you practise", "plain words"),
}
KINDS = [  # the first pattern that fits
 (r"(^|/)prereg-|plan-0", ("A plan written before its test, with the result added", "you check what was promised and what came out", "locked: this line was added on 2026-12-25, nothing below was changed")),
 (r"component-research/C\d+", ("Card of one component: what others found, plan, result", "you touch this component or have the same idea", "the last table says what was kept; marks are never moved")),
 (r"component-research/README", ("Index of all cards", "you search for an idea", "one row for each new card")),
 (r"survey|research-0|deep-dive|papers|methods-|method-map|does-the-score|case-study", ("What others found, with sources", "you choose a method or need a source", "it says how much of each source was read; do not claim more")),
 (r"experiment-log|loop-plan|LOOP-|morning-report|review|audit|archive|research-log|loop-news-state", ("Record of past work", "you ask how a result came about", "history: read, do not rewrite")),
 (r".", ("Working document of the research", "its title is your question", "if it disagrees with Results-Ledger.md, the ledger is right")),
]


def line(path):
    key = path.relative_to(ROOT).as_posix()
    what, when, watch = OWN.get(key) or next(t for pattern, t in KINDS if re.search(pattern, key))
    return f"{MARK}*What:* {what}. *Use it when* {when}. *Watch out:* {watch}."


def documents():
    for base in ("documentation", "Abstractions", "Abstractor", "deploy", "pipeline", "data"):
        for path in sorted((ROOT / base).rglob("*.md")):
            parts = path.relative_to(ROOT).parts
            if path.name != "health.md" and not {"node_modules", "old", "results", "experiments"} & set(parts[1:-1]):  # experiments/: plans locked by a checksum
                yield path
    yield ROOT / "README.md"


if __name__ == "__main__":
    changed = 0
    for path in documents():
        text = path.read_bytes().decode("utf-8")
        end = "\r\n" if "\r\n" in text else "\n"
        rows = [r for r in text.split(end)]
        if path.relative_to(ROOT).as_posix() not in OWN and any(r.startswith(MARK) for r in rows):
            continue  # written by hand: keep it
        rows = [r for r in rows if not r.startswith(MARK)]
        title = next((i for i, r in enumerate(rows) if r.startswith("# ")), None)
        if title is None:
            print("no title:", path.relative_to(ROOT))
            continue
        rest = rows[title + 1:]
        while rest and not rest[0].strip():
            rest = rest[1:]
        new = end.join(rows[:title + 1] + ["", line(path), ""] + rest)
        if new != text:
            path.write_bytes(new.encode("utf-8"))
            changed += 1
    print(changed, "documents have a new guide")
