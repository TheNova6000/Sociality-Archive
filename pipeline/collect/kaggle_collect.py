"""Run the collector on Kaggle as a PRIVATE script, then merge what it found into data/archive.db.

    python pipeline/collect/kaggle_collect.py push <hours>     # start a run for <hours> (at most 11.5)
    python pipeline/collect/kaggle_collect.py status
    python pipeline/collect/kaggle_collect.py merge            # after it has finished: fetch and merge

Why: the laptop's collector kept stopping. Kaggle runs it on Google's machines, with internet on.
It takes along the 'states' table (ETags, and how long each site asked us to stay away) and one request row per
source and method, so politeness rules carry over and nothing counts as a first round. The token is read from
~/.kaggle/access_token and never printed. Requests made on Kaggle are marked "[kaggle]" in their note.
"""
import base64
import io
import json
import sqlite3
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import store

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "data/archive.db"
NAME = "sociality-collector"
TOKEN = (Path.home() / ".kaggle/access_token").read_text().strip()
API = "https://www.kaggle.com/api/v1/kernels/"


def call(url, body=None):
    r = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                               headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json",
                                        "User-Agent": "python-client"})
    try:
        return json.loads(urllib.request.urlopen(r, timeout=120).read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Kaggle said {e.code}: {e.read()[:300].decode(errors='replace').replace(TOKEN, '***')}")


def user():
    return call("https://api.kaggle.com/v1/security.OAuthService/IntrospectToken", {"token": TOKEN})["username"]


def get(what):
    return call(API + what + "?" + urllib.parse.urlencode({"userName": user(), "kernelSlug": NAME}))


def push(hours):
    hours = float(hours)
    if not 0 < hours <= 11.5:
        raise SystemExit("hours must be between 0 and 11.5 (Kaggle stops scripts at 12)")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for f in ("collect.py", "discover.py", "polite.py", "store.py", "sources.json"):
            z.write(HERE / f, f)
        z.writestr("seed.db", store.seed(LOCAL))
    text = f'''# Sociality News Archive collector, private run
import base64, io, os, shutil, subprocess, sys, zipfile
zipfile.ZipFile(io.BytesIO(base64.b64decode("{base64.b64encode(buf.getvalue()).decode()}"))).extractall("/tmp/c")
shutil.copy("/tmp/c/seed.db", "/kaggle/working/archive.db")
with open("/kaggle/working/collector.log", "w") as log:
    try:
        subprocess.run([sys.executable, "-u", "/tmp/c/collect.py", "--every", "30", "--db", "/kaggle/working/archive.db"],
                       stdout=log, stderr=subprocess.STDOUT, timeout={int(hours * 3600)})
    except subprocess.TimeoutExpired:
        log.write("stopped on schedule\\n")
'''
    r = call(API + "push", {"slug": f"{user()}/{NAME}", "newTitle": NAME, "text": text, "language": "python",
                            "kernelType": "script", "isPrivate": True, "enableGpu": False, "enableInternet": True,
                            "datasetDataSources": [], "competitionDataSources": [], "kernelDataSources": [], "categoryIds": []})
    if r.get("error"):
        raise SystemExit(r["error"])
    print("sent", NAME, "version", r.get("versionNumber"), f"for {hours} h")


def status():
    s = get("status")
    print(s.get("status"), s.get("failureMessage") or "")


def merge():
    out = get("output")
    files = {Path(f["fileName"]).name: f["url"] for f in out.get("files", [])}
    if "archive.db" not in files:
        raise SystemExit(f"no archive.db in the output yet: {list(files)}")
    folder = ROOT / "data/kaggle"
    folder.mkdir(exist_ok=True)
    for name, url in files.items():
        (folder / name).write_bytes(urllib.request.urlopen(url, timeout=300).read())
    store.merge(folder / "archive.db", LOCAL, "kaggle")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    {"push": lambda: push(args[1]), "status": status, "merge": merge}.get(args[0] if args else "", lambda: print(__doc__))()
