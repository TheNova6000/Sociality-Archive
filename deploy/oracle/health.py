"""How the collector on the Oracle server is doing. Runs ON the server (Python 3.9, standard library only).

    python3 health.py <since, ISO UTC>    prints the facts as JSON

Used two ways:
  - check.py on the laptop sends this file over SSH and reads the JSON back (deploy/oracle/check.py).
  - alert.py on the server imports it and sends a phone alert when something serious changes.
Reads only. Marks below were set 2026-12-24 before the first report was read.
"""
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
from datetime import datetime, timedelta

HOME = os.path.expanduser("~/sociality")
SERVICE = "sociality-collector"
ROUND_LATE_MIN = 70       # a round is due every 30 min
MEMORY_WARN_MB = 170      # service is capped at 200 MB
DISK_WARN_PCT = 90
FREE_RAM_WARN_MB = 60     # the whole machine has ~500 MB, shared with another project


def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.strip()


def gather(since):
    """since: ISO date in UTC, e.g. 2026-12-24T03:30:00+00:00"""
    jsince = since[:19].replace("T", " ") + " UTC"   # journalctl cannot read ISO dates
    log = "journalctl -u %s --since '%s' --no-pager" % (SERVICE, jsince)
    h = {"since": since}
    h["log_lines"] = int(run(log + " -o cat | wc -l") or 0)
    h["service"] = run("systemctl is-active " + SERVICE)
    props = run("systemctl show %s -p NRestarts -p MemoryCurrent -p ActiveEnterTimestamp" % SERVICE)
    h["props"] = dict(line.split("=", 1) for line in props.splitlines() if "=" in line)
    disk = shutil.disk_usage(HOME)
    h["disk_used_pct"] = round(100 * disk.used / disk.total, 1)
    mem = dict(line.split(":", 1) for line in open("/proc/meminfo"))
    h["ram_free_mb"] = int(mem["MemAvailable"].split()[0]) // 1024
    h["journal_errors"] = run(log + " -o cat | grep -iE -B2 -A6 'traceback|error|exception|killed' | tail -80").splitlines()
    h["crashes"] = run(log + " -o short-iso | grep -E 'Main process exited|Scheduled restart|oom'").splitlines()
    db = sqlite3.connect("file:%s/data/archive.db?mode=ro" % HOME, uri=True, timeout=30)
    q = lambda sql, *a: db.execute(sql, a).fetchall()
    h["last_request"] = q("SELECT MAX(at) FROM requests")[0][0]
    h["requests"] = q("SELECT status, COUNT(*) FROM requests WHERE at > ? GROUP BY status", since)
    h["new_articles"] = q("SELECT COUNT(*) FROM articles WHERE first_seen > ?", since)[0][0]
    h["articles_total"] = q("SELECT COUNT(*) FROM articles")[0][0]
    # Each feed's most recent answer, kept when it was not a normal one.
    h["failing"] = q("""SELECT r.source, r.method, r.url, r.status, r.note, r.at FROM requests r
        JOIN (SELECT url, MAX(at) m FROM requests GROUP BY url) x ON r.url = x.url AND r.at = x.m
        WHERE r.status NOT IN (200, 304) ORDER BY r.source""")
    h["backing_off"] = q("SELECT url, failures, blocked_until FROM states WHERE blocked_until > ? ORDER BY failures DESC",
                         time.time())
    return h


def problems(h, now):
    """Returns (serious, feeds). Serious ones go to the phone; feed trouble only to the laptop report."""
    serious = []
    if h["service"] != "active":
        serious.append("Service is %s, not active." % h["service"])
    last = datetime.fromisoformat(h["last_request"]) if h["last_request"] else None
    if not last or now - last > timedelta(minutes=ROUND_LATE_MIN):
        serious.append("No request since %s (a round is due every 30 min)." % h["last_request"])
    mem = h["props"].get("MemoryCurrent", "")
    if mem.isdigit() and int(mem) / 2**20 > MEMORY_WARN_MB:
        serious.append("Collector uses %.0f MB (cap 200)." % (int(mem) / 2**20))
    if h["ram_free_mb"] < FREE_RAM_WARN_MB:
        serious.append("Server has only %d MB free memory." % h["ram_free_mb"])
    if h["disk_used_pct"] > DISK_WARN_PCT:
        serious.append("Disk %s%% full." % h["disk_used_pct"])
    if h["log_lines"] == 0:
        serious.append("Could not read the collector log for this period, so log errors are unknown.")
    if h["crashes"]:
        serious.append("Collector stopped or restarted %d time(s) in this period." % len(h["crashes"]))
    if h["journal_errors"]:
        serious.append("Errors in the collector log.")
    feeds = ["%d feed(s) did not answer normally last time." % len(h["failing"])] if h["failing"] else []
    return serious, feeds


if __name__ == "__main__":
    print(json.dumps(gather(sys.argv[1])))
