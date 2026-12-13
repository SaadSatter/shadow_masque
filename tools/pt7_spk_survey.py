"""PT-7 part 1 r2 (#276): spk2 and spk3 side by side over every development start, both seats, both
opponents. Dev starts only (tuning, tuning_ledge, validation_b); never held-out or H7. Read-only report,
no engine change. Not a test and not evidence for a final claim: it is the Tech Lead's check of #276.

    uv run python -m tools.pt7_spk_survey [--out FILE.tsv]

Columns: sweeps and lunges the bot issued; knockdowns_made (rising edges of the opponent's knockdown);
min_kd_gap (fewest frames between two successive knockdowns of the opponent, 0 if fewer than two: a
small value means a repeated-knockdown sequence); hits_landed and hits_taken (heart changes); result.
"""

from __future__ import annotations

import argparse
import sys

from agents import modes
from evaluation.spec import episode_factory, load_scenario_file
from pop.versus_runner import VersusLimits, VersusRunner
from tests.test_t44c1_qa import _all_starts, _opp

BOTS = ("baseline-weapon-spk2", "baseline-weapon-spk3")
COLS = ("file", "start", "seat", "opp", "bot", "sweeps", "lunges", "knockdowns_made", "hits_landed",
        "hits_taken", "min_kd_gap", "result", "frames")


def run_one(fn, scn, sid, seat, kind, bot):
    sc = load_scenario_file(f"evaluation/scenarios/{fn}.json")[scn]
    st = next(s for s in sc.starts if s.id == sid)
    other = "B" if seat == "A" else "A"
    s = {"kd": 0, "prev": 0, "hp_o": None, "hit": 0, "hp_m": None, "taken": 0, "last": None, "gap": 0}

    def hook(frame, view):
        o, m = view.observe(other)["me"], view.observe(seat)["me"]
        kd = o["knocked_down_frames"]
        if kd > s["prev"]:
            s["kd"] += 1
            if s["last"] is not None and (s["gap"] == 0 or frame - s["last"] < s["gap"]):
                s["gap"] = frame - s["last"]
            s["last"] = frame
        s["prev"] = kd
        if s["hp_o"] is not None and o["hp"] < s["hp_o"]:
            s["hit"] += s["hp_o"] - o["hp"]
        if s["hp_m"] is not None and m["hp"] < s["hp_m"]:
            s["taken"] += s["hp_m"] - m["hp"]
        s["hp_o"], s["hp_m"] = o["hp"], m["hp"]

    r = VersusRunner(episode_factory(sc, sid), {seat: modes.make_controller(bot), other: _opp(st, kind)},
                     limits=VersusLimits(), threaded=False, on_frame=hook).run(0)
    inputs = [str(x["input"]) for x in r["traces"][seat] if "input" in x]
    out = r.get("outcome") or {}
    return (inputs.count("SWEEP"), inputs.count("LUNGE"), s["kd"], s["hit"], s["taken"], s["gap"],
            r.get("status"), out.get("reason", ""), out.get("frames", ""))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    rows = [COLS[:-2] + ("status", "reason", "frames")]
    for fn, scn, sid in _all_starts():
        for seat in "AB":
            for kind in ("standin", "b4"):
                for bot in BOTS:
                    rows.append((fn, sid, seat, kind, bot, *run_one(fn, scn, sid, seat, kind, bot)))
    text = "\n".join("\t".join(str(c) for c in r) for r in rows) + "\n"
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
