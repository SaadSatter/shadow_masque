"""ML-SD1-3: frame-by-frame trace of the BLEND executor on the SD-1 replays (read-only diagnosis).

Wraps MacroExecutor.step and _do_blend at CLASS level inside this script only (each wrapper calls the
original and returns its answer unchanged; production files are untouched). Records, for every executor
decision of the learner seat, the observation's pose, executor phase before/after, the 'ahead' cell tests
the walk phase makes, the legal list, and the input returned. Greedy, seed 10,000, as SD-1.

    uv run --frozen --extra play --extra train python docs/final/orchestration/reports/sd13/sd13_trace.py CONDITION_ID OUT.json [FROM TO]
"""
from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sd1_replay as R  # noqa: E402
from agents import macros as M  # noqa: E402
from agents.rl.policy import file_sha256, load_net  # noqa: E402

LOG: list[dict] = []
_orig_step, _orig_blend = M.MacroExecutor.step, M.MacroExecutor._do_blend
_CUR: dict = {}
_CLOCK: dict = {"f": 0}


def _ahead(ctx):
    pose, v = ctx.pose, ctx.view
    a = (pose.row, pose.col + pose.facing)
    inb = 0 <= a[1] < M.COLS
    t = v.tile(*a) if inb else None
    return {"ahead": list(a), "in_bounds": inb, "tile": t, "walkable": (t in M.WALKABLE) if inb else False,
            "barred": a in v.barring, "supported": bool(inb and v.supported(*a)), "body": a in v.bodies}


def _blend(self, ctx):
    ph0 = self._phase
    info = _ahead(ctx) if ph0 == "walk" else {}
    out = _orig_blend(self, ctx)
    _CUR.update({"phase_in": ph0, "phase_out": self._phase, "walk_test": info,
                 "pose": [ctx.pose.row, ctx.pose.col, ctx.pose.facing],
                 "cur": [ctx.cur.row, ctx.cur.col, ctx.cur.facing], "waits": self._waits, "blend_out": out})
    return out


def _step(self, obs, legal):
    _CUR.clear()
    st0, mac0 = self.state, self.macro
    out = _orig_step(self, obs, legal)
    me = obs["me"]
    m = me.get("motion")
    LOG.append({"f": _CLOCK["f"], "ex": id(self), "macro": mac0, "state_in": st0, "state_out": self.state,
                "reason": self.reason, "n": self.n, "same": self._same,
                "me": [obs["room"], me["row"], me["col"], me["facing"], me["posture"], me["stance"]],
                "motion": None if m is None else {"effect": m.get("effect"), "frame": m.get("frame"), "to": m.get("to")},
                "last_result": (obs.get("last_result") or {}).get("effect") if isinstance(obs.get("last_result"), dict) else None,
                "legal": list(legal), "out": out, **dict(_CUR)})
    return out


def main():
    warnings.simplefilter("ignore")
    cid, outp = sys.argv[1], sys.argv[2]
    lo, hi = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (None, None)
    assert file_sha256(R.RUN2) == R.RUN2_SHA
    base = load_net(R.RUN2, R.RUN2_SHA)
    conds, sc = R.plan()
    c = next(x for x in conds if x["id"] == cid)
    orig_init = R.RecPolicy.__init__

    def init(s, net, clock):
        global _CLOCK
        _CLOCK = clock
        orig_init(s, net, clock)
    R.RecPolicy.__init__ = init
    M.MacroExecutor.step, M.MacroExecutor._do_blend = _step, _blend
    res, pols, ctrls, samples = R.play(c, sc, base)
    g = R.analyse_game(c, res, pols, samples, ctrls)
    me_id = id(ctrls[c["seat"]].executor)
    rows = [r for r in LOG if r["ex"] == me_id]
    for r in rows:
        del r["ex"]
    json.dump({"id": cid, "result": g["result"], "frames": g["frames"], "state_hash": g["state_hash"],
               "trace_hash": g["trace_hash"], "rows": rows}, open(outp, "w"))
    print(json.dumps({k: g[k] for k in ("id", "result", "frames", "state_hash", "trace_hash")}))
    for r in rows:
        if lo is not None and not (lo <= r["f"] <= hi):
            continue
        wt = r.get("walk_test", {})
        print(r["f"], r["macro"], r["state_in"], "->", r["state_out"], r["reason"], "n", r["n"], "me", r["me"][1:4],
              "ph", r.get("phase_in"), ">", r.get("phase_out"), "ahead", wt.get("tile"), "barr" if wt.get("barred") else "",
              "sup" if wt.get("supported") else "nosup", "eff", (r["motion"] or {}).get("effect"), "last", r.get("last_result"), "mf", (r["motion"] or {}).get("frame"), "->", r["out"], len(r["legal"]))


if __name__ == "__main__":
    main()
