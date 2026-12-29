# Collector (phase 1a)

> **Guide.** *What:* The collector's files and commands. *Use it when* you change how articles are found. *Watch out:* obey robots.txt; if a site refuses, stop.

Finds new articles from 8 sources and saves them in `data/archive.db`.

| File | Its one job |
|---|---|
| `collect/sources.json` | Where to look |
| `collect/polite.py` | Download a page without being a nuisance |
| `collect/discover.py` | Turn a page into a list of articles |
| `collect/store.py` | Save them, one row per article |
| `collect/collect.py` | Run the other four in order |

Run from the project folder in PowerShell:

```
$py = "C:\Users\srikr\.venvs\term2\Scripts\python.exe"
& $py pipeline/collect/collect.py               # one round
& $py pipeline/collect/collect.py --every 30    # every 30 minutes, Ctrl+C stops it
& $py pipeline/collect/collect.py --report      # what we have
& $py -m unittest discover -s pipeline/tests    # tests, no internet needed
```

It needs `requests` and `beautifulsoup4`.

The analysis steps are in `process/` (`events.py` groups articles, `pieces.py` finds what was new), and the experiments in `validate/`. The method: `documentation/How-the-pipeline-works.md`. See `documentation/handoff.md` for every command.
