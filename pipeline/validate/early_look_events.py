"""Early look at 010/012, asked for on 2026-12-22 02:15 IST, before the test window closed. NOT the final test.

Runs test_events_final.py unchanged, on a shorter window and with its own files, so the official files stay free.

    python pipeline/validate/early_look_events.py --pool   # write the articles to label
    python pipeline/validate/early_look_events.py          # score once
"""
import sys

import test_events_final as t

t.END = "2026-12-21T20:30"  # 02:00 IST on 22 Dec: everything the collector had found by then
t.POOL = t.ROOT / "data/events_pool_early.json"
t.NEW = t.ROOT / "pipeline/labels/events-early-2026-12-22.json"

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    t.make_pool() if "--pool" in sys.argv else t.main()
