"""PT-7-p1-eval: the scripted weapon bots (spk1, spk2, spk3) over every development start, both seats, against
the stand-in and baseline-4 (the Tech Lead's survey `tools.pt7_spk_survey`, reused unchanged, with spk1 added),
and a labelled spotlight on the guard-sweep loops V7-7 seat B and V7-8 seat A. Development starts only.

    python -m evaluation.pt7_p1_loops [--out FILE.tsv]

Read-only measurement. Not held-out, no training, no paid call.
"""

from __future__ import annotations

import argparse
import sys
from collections import defaultdict

from tests.test_t44c1_qa import _all_starts
from tools.pt7_spk_survey import COLS, run_one

BOTS = ("baseline-weapon-spk1", "baseline-weapon-spk2", "baseline-weapon-spk3")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ns = ap.parse_args(argv)
    rows = []
    for fn, scn, sid in _all_starts():
        for seat in "AB":
            for kind in ("standin", "b4"):
                for bot in BOTS:
                    rows.append((fn, sid, seat, kind, bot, *run_one(fn, scn, sid, seat, kind, bot)))
    hdr = COLS[:-2] + ("status", "reason", "frames")
    text = "\n".join("\t".join(map(str, r)) for r in [hdr, *rows]) + "\n"
    if ns.out:
        open(ns.out, "w").write(text)
    agg = defaultdict(lambda: defaultdict(int))
    for r in rows:
        a = agg[r[4]]
        a["runs"] += 1
        a["max_sweeps"] = max(a["max_sweeps"], r[5])
        a["over150"] += r[5] > 150
        a["sweeps"] += r[5]
        a["lunges"] += r[6]
        a["kd"] += r[7]
        a["landed"] += r[8]
        a["taken"] += r[9]
        a["kd20"] += r[7] >= 20
        a["draws"] += str(r[12]).startswith("draw")
    for b, a in agg.items():
        print(b, dict(a))
    print("\nspotlight (sweeps lunges kd landed taken min_kd_gap result reason frames)")
    for r in rows:
        if (r[1], r[2]) in {("V7-7", "B"), ("V7-8", "A")}:
            print(r[1], r[2], r[3], r[4], r[5:])
    return 0


if __name__ == "__main__":
    sys.exit(main())
