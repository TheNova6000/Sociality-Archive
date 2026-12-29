"""Bring the server's new articles into MongoDB, start to end. Windows runs it once a day (task "Sociality update").

    python pipeline/update.py

copy from the server -> merge -> group into stories -> check -> upload what changed.
Log: data/update.log. Result of the last run: data/update-status.txt. Any failure stops it; the next run starts again.
"""
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FILES = ("events.json", "search.tsv", "search-urls.json")
PYTHON = str(Path(sys.executable).with_name("python.exe"))  # the task runs pythonw, which has no output to read
QUIET = {"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.BELOW_NORMAL_PRIORITY_CLASS} if os.name == "nt" else {}
# The same ssh as in Git Bash, by its full path: Windows' own ssh refuses the key file as it is saved now.
GIT_TOOLS = Path("C:/Program Files/Git/usr/bin")
SSH, SCP = ((str(GIT_TOOLS / f"{n}.exe") if (GIT_TOOLS / f"{n}.exe").exists() else n) for n in ("ssh", "scp"))
SNAPSHOT = "/tmp/sociality-update.db"
# Runs on the server: a safe copy while the collector keeps writing, and its checksum.
TAKE_SNAPSHOT = f"""
import hashlib, os, sqlite3
a = sqlite3.connect("file:" + os.path.expanduser("~/sociality/data/archive.db") + "?mode=ro", uri=True)
b = sqlite3.connect("{SNAPSHOT}"); a.backup(b); b.close()
h = hashlib.sha256()
with open("{SNAPSHOT}", "rb") as f:
    for part in iter(lambda: f.read(1 << 20), b""): h.update(part)
print(h.hexdigest())
"""


def log(text):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S} {text}"
    with open(DATA / "update.log", "a", encoding="utf-8") as f:
        f.write(line + "\n")
    if sys.stdout:
        print(line, flush=True)


def finish(process, name, secrets=()):
    """Wait for a program. Its error text may hold the server's address, so that is taken out."""
    out, err = process.communicate()
    if process.returncode:
        text = (err or out or "").strip()[-600:]
        for secret in secrets:
            text = text.replace(secret, "<hidden>")
        raise RuntimeError(f"{name} failed: {text or process.returncode}")
    return out


def start(cmd, **more):
    return subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                            encoding="utf-8", errors="replace", cwd=ROOT, **QUIET, **more)


def fetch():
    """Copy the server's database here. Only a whole copy (same checksum) replaces the last one."""
    server = json.loads((ROOT / "deploy/oracle/server.json").read_text())
    key, host = str(Path(server["key"]).expanduser()), server["host"]
    options = ["-i", key, "-o", "ConnectTimeout=20", "-o", "BatchMode=yes"]
    secrets = (host, host.split("@")[-1], key)
    new = DATA / "oracle/archive-new.db"  # scp gets it as a relative path: it would read "D:" as a server
    try:
        wanted = finish(start([SSH, *options, host, f"python3 -c '{TAKE_SNAPSHOT}'"]), "snapshot", secrets).strip()
        finish(start([SCP, *options, f"{host}:{SNAPSHOT}", "data/oracle/archive-new.db"]), "copy", secrets)
    finally:
        start([SSH, *options, host, f"rm -f {SNAPSHOT}"]).communicate()
    if hashlib.sha256(new.read_bytes()).hexdigest() != wanted:
        raise RuntimeError("the copy is not whole: checksum differs")
    os.replace(new, DATA / "oracle/archive.db")


def check(old, new):
    """Stop when the new analysis looks wrong. The archive only grows, so it must not have clearly fewer articles."""
    links = json.loads((new / "search-urls.json").read_text("utf-8"))
    lines = (new / "search.tsv").read_text("utf-8").count("\n")
    events = json.loads((new / "events.json").read_text("utf-8"))["events"]
    if lines != len(links):
        raise RuntimeError(f"search files don't match: {lines} lines, {len(links)} links")
    before = len(json.loads((old / "search-urls.json").read_text("utf-8"))) if (old / "search-urls.json").exists() else 0
    if not events or len(links) < 0.99 * before:
        raise RuntimeError(f"only {len(links)} articles and {len(events)} stories, before {before} articles")
    return len(links), len(events)


def swap(old, new, keep):
    """Put the new files in place and keep the last ones. If one file is locked, put everything back."""
    keep.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        if (old / name).exists():
            shutil.copy2(old / name, keep / name)
    try:
        for name in FILES:
            os.replace(new / name, old / name)
    except OSError:
        for name in FILES:
            if (keep / name).exists():
                shutil.copy2(keep / name, old / name)
        raise


def update():
    fetch()
    log("copied from the server")
    log(finish(start([PYTHON, "pipeline/collect/store.py", "merge", "data/oracle/archive.db", "oracle"]), "merge").strip())
    new = DATA / "new"
    new.mkdir(exist_ok=True)
    steps = [(name, start([PYTHON, f"pipeline/process/{name}.py", str(new)])) for name in ("export_search", "analyse")]
    for name, process in steps:  # they run side by side
        finish(process, name)
    articles, stories = check(DATA, new)
    log(f"grouped: {articles} articles, {stories} stories")
    swap(DATA, new, DATA / "old/last-update")
    log(finish(start(["node", "pipeline/upload/import.js"]), "upload").strip())
    return f"{articles} articles, {stories} stories in MongoDB"


def main():
    # Only one run at a time. The lock is freed by itself when this program ends, even after a crash.
    lock = sqlite3.connect(DATA / "update.lock", timeout=0)
    try:
        lock.execute("BEGIN EXCLUSIVE")
    except sqlite3.OperationalError:
        log("another update is running: nothing done")
        return 1
    try:
        result, code = "OK " + update(), 0
    except Exception as error:
        result, code = f"FAILED {error}", 1
    log(result)
    (DATA / "update-status.txt").write_text(f"{datetime.now():%Y-%m-%d %H:%M} {result}\n", encoding="utf-8")
    return code


if __name__ == "__main__":
    sys.exit(main())
