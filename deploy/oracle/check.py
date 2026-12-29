"""Ask the Oracle server how the collector is doing, from this laptop.

    python deploy/oracle/check.py            # report since the last check
    python deploy/oracle/check.py --hours 24 # report the last 24 hours
    python deploy/oracle/check.py --quiet    # print one line unless there are problems (used at session start)

It sends health.py over SSH, which reads the server's own records (read-only), and writes
    data/oracle/health.md    - the report a person (or Claude) reads
    data/oracle/health.json  - the same, as data
Nothing on the server is changed. Exit code 0 = healthy, 1 = problems, 2 = server unreachable.
"""
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import health  # noqa: E402  (same checks the server's phone alert uses)

ROOT = HERE.parents[1]
SERVER = json.loads((HERE / "server.json").read_text())
OUT = ROOT / "data" / "oracle"


def ask_server(since):
    cmd = ["ssh", "-i", str(Path(SERVER["key"]).expanduser()), "-o", "ConnectTimeout=20",
           "-o", "BatchMode=yes", SERVER["host"], "python3", "-", since]
    done = subprocess.run(cmd, input=(HERE / "health.py").read_text(encoding="utf-8"),
                          capture_output=True, text=True, timeout=180)
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip() or f"ssh exit {done.returncode}")
    return json.loads(done.stdout)


def report(h, found, now):
    when = lambda t: datetime.fromtimestamp(t, timezone.utc).astimezone().strftime("%d %b %H:%M")
    mem = int(h["props"].get("MemoryCurrent", "0") or 0) if h["props"].get("MemoryCurrent", "").isdigit() else 0
    lines = [f"# Oracle collector health - {now.astimezone():%Y-%m-%d %H:%M}", "",
             f"**{'PROBLEMS' if found else 'HEALTHY'}** - checked since {h['since']}", ""]
    lines += [f"- {p}" for p in found] or ["- Nothing wrong."]
    lines += ["", "## Numbers",
              f"- Service: {h['service']}, up since {h['props'].get('ActiveEnterTimestamp', '?')}, "
              f"restarts since install {h['props'].get('NRestarts', '?')}",
              f"- Memory: collector {mem / 2**20:.0f} MB, server free {h['ram_free_mb']} MB; disk {h['disk_used_pct']}%",
              f"- Last request: {h['last_request']}",
              f"- New articles: {h['new_articles']} (server total {h['articles_total']})",
              "- Answers: " + ", ".join(f"{s}: {n}" for s, n in h["requests"])]
    if h["failing"]:
        lines += ["", "## Feeds whose last answer was not normal", "",
                  "| source | method | status | note | when | url |", "|---|---|---|---|---|---|"]
        lines += [f"| {s} | {m} | {st} | {note} | {at[5:16]} | {u} |" for s, m, u, st, note, at in h["failing"]]
    if h["backing_off"]:
        lines += ["", "## Backing off (collector leaves these alone until)", ""]
        lines += [f"- {u} - {f} failures, until {when(b)}" for u, f, b in h["backing_off"]]
    if h["crashes"] or h["journal_errors"]:
        lines += ["", "## Log errors", "", "```", *h["crashes"], *h["journal_errors"], "```"]
    return "\n".join(lines) + "\n"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    quiet = "--quiet" in sys.argv
    status = ROOT / "data" / "update-status.txt"  # written by pipeline/update.py, the daily way into MongoDB
    if status.exists():
        print("Last MongoDB update:", status.read_text(encoding="utf-8").strip())
    now = datetime.now(timezone.utc)
    state = OUT / "last-check.txt"
    if "--hours" in sys.argv:
        since = now - timedelta(hours=float(sys.argv[sys.argv.index("--hours") + 1]))
    elif state.exists():
        since = datetime.fromisoformat(state.read_text().strip())
    else:
        since = now - timedelta(hours=24)
    try:
        h = ask_server(since.isoformat(timespec="seconds"))
    except Exception as e:
        text = f"# Oracle collector health - {now.astimezone():%Y-%m-%d %H:%M}\n\n**UNREACHABLE** - {e}\n"
        (OUT / "health.md").write_text(text, encoding="utf-8")
        print(text)
        sys.exit(2)
    serious, feeds = health.problems(h, now)
    found = serious + feeds
    h["problems"] = found
    (OUT / "health.json").write_text(json.dumps(h, indent=1), encoding="utf-8")
    text = report(h, found, now)
    (OUT / "health.md").write_text(text, encoding="utf-8")
    state.write_text(now.isoformat(timespec="seconds"))
    if quiet and not found:
        print(f"Oracle collector healthy: {h['new_articles']} new articles since {since.astimezone():%d %b %H:%M}.")
    else:
        print(text if not quiet else "Oracle collector has problems - full report in data/oracle/health.md:\n\n" + text)
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
