"""Write the cleaned articles for the C++ search engine. Line n of both files is article n."""
import json
import sqlite3
import sys
from pathlib import Path

import clean

ROOT = Path(__file__).parents[2]


def main(db_path=ROOT / "data/archive.db", folder=ROOT / "data"):
    db = sqlite3.connect(f"file:{Path(db_path).as_posix()}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    rows = [r for r in clean.clean([dict(r) for r in db.execute("SELECT * FROM articles")]) if not r["reason"]]
    # clean_text already turned tabs and new lines into single spaces, so they can't break a line.
    lines = "".join(f"{r['published'] or ''}\t{r['title']}\t{r['excerpt']}\n" for r in rows)
    (folder / "search.tsv").write_text(lines, encoding="utf-8", newline="\n")
    (folder / "search-urls.json").write_text(json.dumps([r["url"] for r in rows]), encoding="utf-8")
    return len(rows)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    # An optional folder, like analyse.py: export_search.py data/new
    print(main(folder=Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data"), "articles written")
