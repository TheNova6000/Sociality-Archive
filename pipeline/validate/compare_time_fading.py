"""Choosing step for experiment 010: does it help if similarity fades with the time between two articles?

New similarity = cosine x e^(-hours apart / fade). Uses labels already seen, so this is for CHOOSING, not proof.
"""
import json
import sys
from datetime import datetime

import numpy as np

import compare_events as ce
import events
from scores import bcubed, pairwise

RECIPES = {"headline": (1, 0, 0), "headline + text": (1, 1, 0), "text + names": (0, 1, 1)}


def main():
    labels = {r["url"]: r["event"] for r in json.loads((ce.ROOT / "pipeline/labels/events-2026-12-20.json").read_text("utf-8"))}
    rows, tables = ce.prepare(labels)
    truth, times = [labels[r["url"]] for r in rows], [r["published"] for r in rows]
    hour = np.array([datetime.fromisoformat(t).timestamp() / 3600 for t in times])
    apart = np.abs(hour[:, None] - hour[None, :])
    print("best F1 with precision >= 0.80, all", len(rows), "articles")
    for name, weights in RECIPES.items():
        cosine = ce.mix(tables, weights)
        for fade in (np.inf, 96, 48, 24, 12):
            table = (cosine * np.exp(-apart / fade)).astype(np.float32)
            best = None
            for cut in np.arange(0.16, 0.60, 0.04):
                found = events.group_online(table, times, cut)
                p, r, f = pairwise(truth, found)
                if p >= 0.80 and (best is None or f > best[2]):
                    best = p, r, f, cut, found
            if best:
                p, r, f, cut, found = best
                print(f"{name:16} fade {fade:>4} h  cut {cut:.2f}  P {p:.2f}  R {r:.2f}  F1 {f:.3f}  B-Cubed {bcubed(truth, found)[2]:.3f}", flush=True)
            else:
                print(f"{name:16} fade {fade:>4} h  never reaches precision 0.80", flush=True)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
