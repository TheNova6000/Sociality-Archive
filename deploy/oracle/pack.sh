#!/usr/bin/env bash
# Run on the laptop (Git Bash), from anywhere. Makes data/oracle-bundle.tar.gz: the collector, its sources,
# this folder's server scripts, and a seed database: every site's ETag and "stay away" time, but no articles
# (the same seed Kaggle gets). What the server finds comes back with store.py merge.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
STAGE="$(mktemp -d)"
mkdir -p "$STAGE/sociality/pipeline/collect" "$STAGE/sociality/data" "$STAGE/sociality/deploy"
cp pipeline/collect/{collect,discover,polite,store}.py pipeline/collect/sources.json "$STAGE/sociality/pipeline/collect/"
cp deploy/oracle/{setup.sh,sociality-collector.service} "$STAGE/sociality/deploy/"
PY="${PY:-/c/Users/srikr/.venvs/term2/Scripts/python.exe}"
"$PY" pipeline/collect/store.py seed "$STAGE/sociality/data/archive.db"   # rules and states only, no articles
tar -czf data/oracle-bundle.tar.gz -C "$STAGE" sociality
rm -rf "$STAGE"
ls -lh data/oracle-bundle.tar.gz
