"""ML-SD1-3: classify every BLEND episode (begin to done/failed/replaced) in the 248 SD-1 replays.

Same wrappers as sd13_trace.py (analysis only, answers unchanged), all games greedy at seed 10,000, one process.
Output: sd13_episodes.json (per-game and pooled counts, per-episode rows for the learner seat and for
scripted seats). Run from the repository root:

    uv run --frozen --extra play --extra train python docs/final/orchestration/reports/sd13/sd13_episodes.py OUT.json
"""
from __future__ import annotations

import json
import sys
import time
import warnings
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sd13_trace as T  # noqa: E402
import sd1_replay as R  # noqa: E402
from agents import macros as M  # noqa: E402
from agents.rl.policy import file_sha256, load_net  # noqa: E402


def episodes_of(rows):
    """Split one executor's decision rows into BLEND episodes."""
    eps, cur = [], None
    for r in rows:
        if r["macro"] != "BLEND" or r["state_in"] != "running":
            cur = None
            continue
        if cur is None or r["n"] == 1:
            cur = {"f0": r["f"], "rows": []}
            eps.append(cur)
        cur["rows"].append(r)
    out = []
    for e in eps:
        rs = e["rows"]
        phases = [r.get("phase_in") for r in rs]
        last = rs[-1]
        turn_rows = [r for r in rs if r.get("phase_in") == "turn"]
        turned_seen = any((r["motion"] or {}).get("effect") == "turned" for r in turn_rows)
        ft = turn_rows[0] if turn_rows else None
        ftidx = rs.index(ft) if ft else None
        prev = rs[ftidx - 1] if ftidx else None
        first_block = next((r for r in rs if r.get("phase_in") == "walk" and r.get("phase_out") != "walk"), None)
        steps = sum(1 for r in rs if r["out"] in ("STEP_LEFT", "STEP_RIGHT"))
        out.append({"f0": e["f0"], "decisions": len(rs), "end": last["state_out"], "reason": last["reason"],
                    "steps": steps, "turn_decisions": len(turn_rows), "turned_effect_seen": turned_seen,
                    "reached_turn": bool(turn_rows),
                    "turn_rows_last_result_turned": sum(1 for r in turn_rows if r.get("last_result") == "turned"),
                    "turn_rows_facing_flips": sum(1 for a, b in zip(turn_rows, turn_rows[1:]) if a["me"][3] != b["me"][3]),
                    "blocked_tile": None if first_block is None else first_block["walk_test"].get("tile"),
                    "blocked_flags": None if first_block is None else
                    {k: first_block["walk_test"].get(k) for k in ("in_bounds", "walkable", "barred", "supported", "body")},
                    "blocked_at_n": None if first_block is None else first_block["n"],
                    "blocked_cell": None if first_block is None else first_block["pose"],
                    "room": rs[0]["me"][0],
                    "turn_first": None if ft is None else {
                        "f": ft["f"], "effect": (ft["motion"] or {}).get("effect"), "mframe": (ft["motion"] or {}).get("frame"),
                        "prev_out": None if prev is None else prev["out"],
                        "prev_effect": None if prev is None else (prev["motion"] or {}).get("effect"),
                        "prev_mframe": None if prev is None else (prev["motion"] or {}).get("frame"),
                        "out": ft["out"], "facing": ft["me"][3], "phase_in": ft.get("phase_in"),
                        "next_effect": None if ftidx + 1 >= len(rs) else (rs[ftidx + 1]["motion"] or {}).get("effect"),
                        "next_phase_in": None if ftidx + 1 >= len(rs) else rs[ftidx + 1].get("phase_in")}})
    return out


def main():
    warnings.simplefilter("ignore")
    outp = sys.argv[1]
    assert file_sha256(R.RUN2) == R.RUN2_SHA
    base = load_net(R.RUN2, R.RUN2_SHA)
    conds, sc = R.plan()
    orig_init = R.RecPolicy.__init__

    def init(s, net, clock):
        T._CLOCK = clock
        orig_init(s, net, clock)
    R.RecPolicy.__init__ = init
    M.MacroExecutor.step, M.MacroExecutor._do_blend = T._step, T._blend
    t0 = time.perf_counter()
    games = []
    for c in conds:
        T.LOG.clear()
        res, pols, ctrls, samples = R.play(c, sc, base)
        reason = res["outcome"]["reason"]
        g = {"id": c["id"], "opp": c["opp"], "set": c["set"], "seat": c["seat"], "result": R.result_of(reason, c["seat"]),
             "frames": res["frames"], "state_hash": res["final_snapshot_sha256"], "trace_hash": R.trace_hash(res),
             "seats": {}}
        for s_ in ("A", "B"):
            ex = ctrls[s_].executor
            rows = [dict(r) for r in T.LOG if r["ex"] == id(ex)]
            g["seats"][s_] = {"role": "learner" if s_ == c["seat"] or c["opp"] == "self" else "scripted",
                              "episodes": episodes_of(rows)}
        games.append(g)
    total = round(time.perf_counter() - t0, 1)
    json.dump({"checkpoint_sha256": R.RUN2_SHA, "seed": R.SEED, "total_seconds": total, "games": games},
              open(outp, "w"), separators=(",", ":"))
    # pooled print
    pool = Counter()
    for g in games:
        for s_, d in g["seats"].items():
            if d["role"] != "learner":
                continue
            for e in d["episodes"]:
                pool[(e["end"], e["reason"], e["reached_turn"], e["turned_effect_seen"])] += 1
    for k, v in sorted(pool.items(), key=lambda kv: -kv[1]):
        print(v, k)
    print("games", len(games), "seconds", total)


if __name__ == "__main__":
    main()
