# Run the collector on the Oracle Cloud server

> **Guide.** *What:* The collector on the server. *Use it when* you fetch articles or look at its health. *Watch out:* never print the server's address or key; one collector at a time.

Written 2026-12-24. Why: the laptop's collector gets killed when memory is low, Kaggle stops after 11.5 hours and needs a hand-over, and session crons die with the session. A small always-on server can run the collector **all the time**. It only needs Python with `requests` and `beautifulsoup4`, and uses well under 400 MB, so a free-tier machine is enough.

What runs there: only the collector (`collect.py --every 30`, 62 sources, 83 RSS feeds). Grouping, search and the website stay on the laptop.

## 1. On the laptop: make the bundle
```
bash deploy/oracle/pack.sh
```
Makes `data/oracle-bundle.tar.gz` (about 20 KB): the collector, `sources.json`, the two server files, and a **seed database**: every site's ETag and "stay away" time, but no articles (the same seed Kaggle gets).

## 2. Copy it to the server
Use your own server address and key; they are not written into any project file.
```
scp -i <your key> data/oracle-bundle.tar.gz <user>@<server address>:~
```
`<user>` is usually `ubuntu` (Ubuntu image) or `opc` (Oracle Linux image).

## 3. On the server: set up and start
```
ssh -i <your key> <user>@<server address>
tar -xzf oracle-bundle.tar.gz
bash sociality/deploy/setup.sh
```
`setup.sh` installs Python, makes a venv, runs **one round** so you can see it works, then installs a systemd service that runs a round every 30 minutes, restarts it if it stops, and starts it again after a reboot.

Watch it: `journalctl -u sociality-collector -f`  ·  stop it: `sudo systemctl stop sociality-collector`

No inbound ports are needed: the server only makes outgoing requests.

## 4. Bring the articles into MongoDB
One command does everything below and the upload: `python pipeline/update.py`. Windows runs it daily at 13:00 (task "Sociality update"), only while plugged in and online; a missed run starts later. Log: `data/update.log`; last result: `data/update-status.txt`, shown at every session start. Restart the backend afterwards, so that its search has the new articles.

By hand, on the laptop:
```
mkdir -p data/oracle
scp -i <your key> <user>@<server address>:~/sociality/data/archive.db data/oracle/archive.db
python pipeline/collect/store.py merge data/oracle/archive.db oracle
cd pipeline/process ; python analyse.py ; python export_search.py
```
Merging is safe to repeat: articles already there are skipped, and the server's requests appear in the log marked `[oracle]`.

## Rules
- **Run one collector at a time** (server, Kaggle or laptop), or each site gets asked twice as often. While the server runs, don't push Kaggle runs.
- After changing `sources.json` on the laptop, copy the new file to `~/sociality/pipeline/collect/` and `sudo systemctl restart sociality-collector`.
- The server's address may be in a different country than India; some Indian sites refuse foreign addresses (we saw 403s from The Hans India on Kaggle). Check the first round's output for 403s.

## Installed 2026-12-24 (what happened)
- Server: `recursive-kg-vm`, Always Free VM.Standard.E2.1.Micro, India South (Hyderabad), Oracle Linux 9.8, user `opc`, about 500 MB usable memory. It also runs another project (a Neo4j container, a small API and a keep-warm cron); the collector is capped at **200 MB** and runs at low priority so it can't crowd them out. It used about 21 MB in its first round.
- The server has **Python 3.9**. It can't read dates ending in "Z", so `discover.to_utc` now turns "Z" into "+00:00" (same result on the laptop's newer Python; all tests pass). Nothing was installed with dnf; only `requests` and `beautifulsoup4` went into a venv.
- **SELinux** (enforcing) does not let systemd start a program inside a home folder, so the service runs `/usr/bin/python3` and finds the venv's packages through `PYTHONPATH`.
- Scripts must have Unix line endings (`sed -i 's/\r$//' deploy/oracle/*.sh`), or bash fails with "pipefail: invalid option".
- Running since 2026-12-24 04:42 UTC (10:12 IST). First rounds from the Hyderabad address: Indian Express and DNA India refused (403), now paused by the collector's backoff.

## First merge, 2026-12-24 12:49 IST
- Copied a safe snapshot (sqlite backup to /tmp on the server, then scp), so the running collector was not disturbed.
- Server had 7,638 articles after ~2.5 h; 1,056 were new to the laptop (most overlapped the laptop's 09:34 round).
- Laptop 17,480 → 18,536 articles. Backup: `data/archive-2026-12-24-before-oracle-merge.db`.
- Rebuild: 12,988 stories, 1,827 with 2+ articles; 17,385 searchable; set aside: 72 repeat, 841 not English, 238 routine.

## Second merge, 2026-12-24 22:35 IST
- Health check first: collector active since 09:30 UTC, no restarts, 48 MB, server 200 MB free, disk 41%; 2,099 new articles since 11:55 UTC, 11,358 on the server. Paused feeds: Indian Express, DNA (403), Hans India (403), ESPN (202), GDELT (429).
- Same safe snapshot + scp. 3,610 new articles: laptop 18,536 → 22,146. Backup: `data/archive-2026-12-24-before-oracle-merge-2.db`.
- Rebuild: 14,881 stories, 2,162 with 2+ articles; 20,338 searchable; set aside: 89 repeat, 1,469 not English, 250 routine; 169 without a date. Took about 11 min.
- 22:55 IST, owner asked for it: `npm run import` into Atlas `sociality`. Now 14,881 events, 20,338 articles (the searchable ones; the 1,808 set aside are not imported). Atlas size: data 16.6 MB, storage 8.8 MB, indexes 8.5 MB (about 17 MB of 512 MB). Every local article is in Atlas.

## Fourth merge, 2026-12-27 00:27 IST
- Same safe snapshot + scp; server had 22,890 articles. 7,076 new: laptop 26,538 -> 33,614. Backup: `data/backup-2026-12-27-before-oracle-merge/`.
- Rebuild: 19,301 stories, 4,787 with 2+ articles, 621 with bundles; 29,711 searchable; set aside: 145 repeat, 3,376 not English, 382 routine. Took about 5 min.
- Import into Atlas with the owner's yes: 39 min, complete. Key fields of every record and 78 full stories compared with the laptop: no difference. Atlas: 17 MB + 10 MB indexes.

## Fifth merge, 2026-12-27 15:19 IST
- 3,035 new articles: laptop 33,614 -> 36,649. No new backup kept (owner). The scp ended with "connection reset", but the file was whole: same SHA-256 as on the server. **Lesson:** compare the checksum before merging, and stop on an scp error.
- Rebuild: 20,708 stories, 5,178 with 2+ articles, 684 with bundles; 32,152 searchable. Took 9 min.
- Upload to Atlas with the owner's yes, by a one-off script that reads Atlas and sends only what differs: 6,244 of 52,860 records, **42 seconds** (full import: 39 min). Every record compared with the laptop: no difference. Atlas: 21 MB + 11 MB indexes.

## Sixth merge, 2026-12-29 09:38 IST
- Safe snapshot + scp, same SHA-256 on both sides; server had 37,110 articles. 11,180 new: laptop 36,649 -> 47,829. Backup: `data/old/backup-2026-12-29-before-oracle-merge/`.
- Rebuild: 26,145 stories, 6,671 with 2+ articles, 935 with bundles; 41,460 searchable; set aside: 217 repeat, 5,579 not English, 573 routine. Took about 12 min.
- Upload to Atlas at the owner's request, only what differs, by a one-off script: 14,895 new and 4,653 changed article and story records, 149 regrouped stories and 1 article removed; 56 seconds with the check. Every record equals the laptop. Atlas: 36 MB + 14 MB indexes of 512 MB. `import.js` is not changed.

## Health check from the laptop (added 2026-12-24)
`python deploy/oracle/check.py` (or `--hours 24`) logs in over SSH, reads the server's own records read-only, and writes
`data/oracle/health.md` + `health.json`. Exit 0 healthy, 1 problems, 2 unreachable. Server address and key: `deploy/oracle/server.json`.
It flags: service not active; no request for 70 min; collector over 170 MB; server under 60 MB free; disk over 90%;
crashes/restarts and tracebacks in the log for the period; log unreadable; feeds whose last answer was not 200/304; feeds backing off.
Marks were set before the first report was read.

First report (2026-12-24 15:00 IST): no crash since install (the 3 log lines are the SELinux failures at 04:40 UTC, before the fix).
Five feeds abnormal from the Hyderabad address: Indian Express and DNA (403), The Hans India (failing), GDELT (7 failures, paused), ESPN (202 empty page every round).

Fix the same day: `polite.py` only backed off on 403/429/5xx, so ESPN's 202 was asked again every round. Now **every answer that is not 200 or 304 backs off**:
429/5xx pause the whole site, anything else pauses that page. Test `test_odd_replies_pause_that_page`; 68 pipeline tests pass. Copied to the server and restarted 09:30 UTC.
Checker bug found while building it: journalctl cannot read ISO dates and silently returned nothing, so the check now uses "YYYY-MM-DD HH:MM:SS UTC" and reports an unreadable log as a problem.

## Errors reach the laptop and the phone (added 2026-12-24)
The checks live in one file, `health.py`, so the laptop and the server never disagree.
- **Laptop, every session:** `.claude/settings.json` has a SessionStart hook running `check.py --quiet`. A healthy server gives one line;
  problems print the full report into the session, so Claude sees them at once. It never blocks the session (60 s limit, always exits 0).
- **Phone:** `alert.py` runs on the server from `sociality-alert.timer` at :20 and :50 (between rounds), 60 MB cap.
  It posts to ntfy.sh on a private random topic (`~/sociality/alert-topic` on the server, `deploy/oracle/alert-topic.txt` here; keep it private).
  Only serious problems go to the phone (service down, no round for 70 min, crash/restart, tracebacks, memory, disk, unreadable log);
  feed trouble stays in the laptop report. The same alert is not repeated within 6 h; "all clear" is sent once on recovery.
  Test: `python3 ~/sociality/deploy/oracle/alert.py --test`. Logic checked offline with a fake sender (alert, no repeat, all clear, new alert).
- Phone setup: install the ntfy app, "Subscribe to topic", paste the topic, server `ntfy.sh`.
