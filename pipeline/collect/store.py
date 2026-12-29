"""Save what we find in one SQLite file. MongoDB takes over in the backend phase.

articles  : one row per article
sightings : which method saw which article, and when it first did (needed for the experiment)
requests  : the result of every page we checked
states    : what each page told us last time (ETag, and how long to stay away)
"""
import hashlib
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS articles (
  url TEXT PRIMARY KEY, source TEXT NOT NULL, title TEXT, excerpt TEXT,
  published TEXT, first_seen TEXT NOT NULL, relevant INTEGER NOT NULL, fingerprint TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sightings (
  url TEXT, method TEXT, first_seen TEXT NOT NULL, first_round INTEGER NOT NULL, PRIMARY KEY (url, method));
CREATE TABLE IF NOT EXISTS requests (
  at TEXT, source TEXT, method TEXT, url TEXT, status INTEGER, found INTEGER, new INTEGER, note TEXT);
CREATE TABLE IF NOT EXISTS states (
  url TEXT PRIMARY KEY, etag TEXT, last_modified TEXT, failures INTEGER, blocked_until REAL);
"""


class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def add(self, item, source, method, now, relevant, first_round):
        """Save one sighting. Returns True if this method had not seen the article before."""
        fingerprint = hashlib.sha256(f"{item['url']}\n{item['title']}\n{item['excerpt']}".encode()).hexdigest()
        self.db.execute("INSERT OR IGNORE INTO articles VALUES (?,?,?,?,?,?,?,?)",
                        (item["url"], source["id"], item["title"], item["excerpt"],
                         item["published"], now, int(relevant), fingerprint))
        # Another method may know something the first one didn't. Fill gaps, never overwrite.
        self.db.execute("""UPDATE articles SET published = COALESCE(published, ?),
                           title = CASE WHEN title = '' THEN ? ELSE title END,
                           excerpt = CASE WHEN excerpt = '' THEN ? ELSE excerpt END,
                           relevant = MAX(relevant, ?) WHERE url = ?""",
                        (item["published"], item["title"], item["excerpt"], int(relevant), item["url"]))
        added = self.db.execute("INSERT OR IGNORE INTO sightings VALUES (?,?,?,?)",
                                (item["url"], method, now, int(first_round)))
        return added.rowcount == 1

    def log(self, now, source, method, url, status, found, new, note):
        self.db.execute("INSERT INTO requests VALUES (?,?,?,?,?,?,?,?)",
                        (now, source["id"], method, url, status, found, new, note))

    def seen_before(self, source, method):
        """Has this method ever worked for this source? If not, this is its first round."""
        return self.db.execute("SELECT 1 FROM requests WHERE source=? AND method=? AND found > 0 LIMIT 1",
                               (source["id"], method)).fetchone() is not None

    def get_state(self, url):
        row = self.db.execute("SELECT * FROM states WHERE url=?", (url,)).fetchone()
        return dict(row) if row else {"etag": None, "last_modified": None, "failures": 0, "blocked_until": 0}

    def set_state(self, url, etag, last_modified, failures, blocked_until):
        self.db.execute("INSERT OR REPLACE INTO states VALUES (?,?,?,?,?)",
                        (url, etag, last_modified, failures, blocked_until))

    def commit(self):
        self.db.commit()


def merge(path, target, tag):
    """Add what another collector found (Kaggle, the Oracle server) to our archive. Safe to run twice.

    tag marks its requests in the log, e.g. "[kaggle]"; only requests newer than the last merge with that tag are added.
    """
    db = sqlite3.connect(target)
    db.execute("ATTACH ? AS k", (str(path),))
    before = db.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    with db:
        db.execute("INSERT OR IGNORE INTO articles SELECT * FROM k.articles")
        db.execute("""UPDATE articles SET published = COALESCE(published, (SELECT published FROM k.articles a WHERE a.url = articles.url))
                      WHERE published IS NULL AND url IN (SELECT url FROM k.articles)""")
        db.execute("INSERT OR IGNORE INTO sightings SELECT * FROM k.sightings")
        db.execute(f"""INSERT INTO requests SELECT at, source, method, url, status, found, new, TRIM(note || ' [{tag}]')
                      FROM k.requests WHERE note != 'seed from laptop' AND note NOT LIKE '%[%]'
                      AND at > COALESCE((SELECT MAX(at) FROM main.requests WHERE note LIKE '%[{tag}]'), '')""")
        db.execute("INSERT OR REPLACE INTO states SELECT * FROM k.states")
    after = db.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
    db.close()
    print(f"merged from {tag}: {after - before} new articles ({before} -> {after})")
    return after - before


def seed(path):
    """A small database for another collector: states, plus one successful request per source and method.

    It carries the politeness rules (ETags, how long each site asked us to stay away) and makes sure nothing
    counts as a first round, but no articles: whatever the other collector finds comes back through merge().
    """
    src = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    out = sqlite3.connect(":memory:")
    out.executescript(SCHEMA)
    out.executemany("INSERT INTO states VALUES (?,?,?,?,?)", src.execute("SELECT * FROM states"))
    out.executemany("INSERT INTO requests VALUES (?,?,?,?,?,?,?,?)", src.execute(
        "SELECT MAX(at), source, method, '', 200, 1, 0, 'seed from laptop' FROM requests WHERE found > 0 GROUP BY source, method"))
    out.commit()
    return out.serialize()


if __name__ == "__main__":
    # python pipeline/collect/store.py merge data/oracle/archive.db oracle
    # python pipeline/collect/store.py seed  data/oracle-seed.db
    import sys
    from pathlib import Path
    ARCHIVE = Path(__file__).parents[2] / "data/archive.db"
    if sys.argv[1:2] == ["merge"] and len(sys.argv) == 4:
        merge(Path(sys.argv[2]), ARCHIVE, sys.argv[3])
    elif sys.argv[1:2] == ["seed"] and len(sys.argv) == 3:
        Path(sys.argv[2]).write_bytes(seed(ARCHIVE))
        print("wrote", sys.argv[2])
    else:
        raise SystemExit("use: store.py merge <other archive.db> <tag>   or   store.py seed <out.db>")
