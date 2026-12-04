"""TR-1A: matched development comparison, scroll-run-2 weights vs shipped run-1 weights.

Greedy argmax (PolicyMacro default), pure-Python inference path, opponent baseline-4
(`agents.versus_baseline.make_baseline`), no H7, no held-out file, no training, no sampling.
Two development sets: (1) the distinct training/tuning start combos (the trainer's final-check
plan: every pair of `env.TRAIN_STARTS`, seat x which start); (2) the V7 validation duel starts
(evaluation/scenarios/validation_b.json, tuning split) with seats swapped. Rows feed
`evaluation.e1_reporting` (start-level table, stalemate table).

    uv run --frozen --extra play --extra train python docs/final/orchestration/reports/tr1a/dev_compare.py OUT.json

Run from the repository root of a checkout of experiment/scroll (03ead03). The run-2 weights path is
the read-only artifact; nothing is written there.
"""
from __future__ import annotations

import json
import sys
import time
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))

from agents.rl.policy import SHIPPED_SHA256, SHIPPED_WEIGHTS, file_sha256, make_rl_rival  # noqa: E402
from agents.versus_baseline import make_baseline  # noqa: E402
from evaluation import e1_reporting as E1  # noqa: E402
from evaluation.spec import episode_factory, load_scenario_file  # noqa: E402
from pop import arena  # noqa: E402
from pop.versus import VersusEpisode  # noqa: E402
from pop.versus_runner import VersusRunner  # noqa: E402
from tools.rl import env  # noqa: E402

RUN2 = Path("/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json")
RUN2_SHA = "a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45"
POLICIES = {"run-1 (shipped)": (SHIPPED_WEIGHTS, SHIPPED_SHA256), "scroll-run-2": (RUN2, RUN2_SHA)}


def result(reason, seat):
    if reason and reason.startswith("won:"):
        return "win" if reason.endswith(seat) else "loss"
    return "draw"


def play(factory, seat, path, sha):
    other = "B" if seat == "A" else "A"
    rival = make_rl_rival(path, sha)
    res = VersusRunner(factory, {seat: rival, other: make_baseline()}, copy_mode="json",
                       threaded=False, clock=lambda: 0.0).run(10_000)
    reason = res["outcome"]["reason"]
    return {"result": result(reason, seat), "reason": reason, "frames": res["frames"],
            "state_hash": res["final_snapshot_sha256"], "policy_errors": rival.policy_errors(),
            "fallbacks": res["seats"][seat]["fallbacks"], "status": res["status"]}


def train_start_rows(path, sha):
    plan = [(env.TUNING_STARTS[p], seat, first) for (p, seat, first) in dict.fromkeys(env.COMBOS)]
    plan += [(env.TRAIN_STARTS[p], seat, first) for (p, seat, first) in
             dict.fromkeys(env.TRAIN_COMBOS) if p >= len(env.TUNING_STARTS)]
    rows = []
    for starts, seat, first in plan:
        a, b = starts
        mine, theirs = (a, b) if first else (b, a)
        other = "B" if seat == "A" else "A"
        place = {seat: mine, other: theirs}

        def fac(place=place):
            return VersusEpisode(arena.situation("A"), place, 0, 3600, arena.GUARD_POSTS)

        r = play(fac, seat, path, sha)
        r.update(start=f"{a}|{b}|first={first}", seat=seat, opponent="baseline-4", stochastic=False)
        rows.append(r)
    return rows


def v7_rows(path, sha):
    sc = load_scenario_file(ROOT / "evaluation/scenarios/validation_b.json")["V7"]
    rows = []
    for st in sc.starts:
        for seat in ("A", "B"):
            r = play(episode_factory(sc, st.id), seat, path, sha)
            r.update(start=st.id, seat=seat, opponent="baseline-4", stochastic=False)
            rows.append(r)
    return rows


def summarise(rows):
    c = {k: sum(r["result"] == k for r in rows) for k in ("win", "draw", "loss")}
    st = E1.start_level_summary(rows)
    return {"games": len(rows), **c, "stalemate": E1.stalemate_table(rows),
            "execution_kinds": E1.execution_kinds(rows),
            "start_level": {k: v for k, v in st.items() if k != "table"},
            "mean_frames": sum(r["frames"] for r in rows) / len(rows),
            "policy_errors": sum(r["policy_errors"] for r in rows),
            "fallbacks": sum(r["fallbacks"] for r in rows),
            "reasons": {k: sum(str(r["reason"]) == k for r in rows)
                        for k in sorted({str(r["reason"]) for r in rows})}}


def main(out):
    warnings.simplefilter("ignore")
    t0 = time.perf_counter()
    res = {"weights": {}, "sets": {}}
    for name, (path, sha) in POLICIES.items():
        assert file_sha256(path) == sha, f"{name} hash mismatch"
        res["weights"][name] = sha
        for setname, fn in (("training_tuning_starts", train_start_rows), ("V7_validation_duels", v7_rows)):
            t = time.perf_counter()
            rows = fn(path, sha)
            cell = {"summary": summarise(rows), "rows": rows, "seconds": round(time.perf_counter() - t, 1)}
            res["sets"].setdefault(setname, {})[name] = cell
            s = cell["summary"]
            print(name, setname, s["win"], "W", s["draw"], "D", s["loss"], "L", cell["seconds"], "s", flush=True)
    res["total_seconds"] = round(time.perf_counter() - t0, 1)
    Path(out).write_text(json.dumps(res, indent=1))
    print("total", res["total_seconds"], "s")


if __name__ == "__main__":
    main(sys.argv[1])
