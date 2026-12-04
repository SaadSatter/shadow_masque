"""SD-1 controls: who causes a never-sighted stalemate? Scripted controls only, no checkpoint, no inference.

On each start where the checkpoint (greedy) timed out against baseline-4, run
  C1: baseline-4 in both seats (the scripted baseline against itself), and
  C2: a seat that only ever answers WAIT, against baseline-4 (does the baseline find a stationary rival?).
These are diagnostic controls on development starts. They are not policy variants and change nothing shipped.

    python docs/final/orchestration/reports/sd1/sd1_controls.py OUT.json
"""
import json
import sys
import time
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sd1_replay as R  # noqa: E402
from agents.macros import MacroController  # noqa: E402
from agents.versus_baseline import make_baseline  # noqa: E402
from pop.versus_runner import VersusRunner  # noqa: E402

DRAWS = ["T:p04f:A:b4", "T:p04f:B:b4", "T:p11l:A:b4", "T:p11l:B:b4", "V:V7-1:B:b4", "V:V7-5:A:b4"]


class WaitOnly:
    def choose(self, obs, legal, status):
        return "WAIT"


def run(c, sc, kind):
    other = "B" if c["seat"] == "A" else "A"
    dist = []

    def on_frame(frame, view):
        if frame % R.EVERY:
            return
        s = view.snapshot()
        a, b = s["rivals"]["A"]["kid"], s["rivals"]["B"]["kid"]
        wa, wb = R.world_xy(a), R.world_xy(b)
        if wa[0] is not None and wb[0] is not None:
            dist.append(abs(wa[0] - wb[0]) + 4 * abs(wa[1] - wb[1]))

    mine = (make_baseline("c1-me") if kind == "C1_baseline_vs_baseline"
            else MacroController(WaitOnly(), name="wait-only", kind="scripted", decision_every=R.EVERY, macro_every=1))
    runner = VersusRunner(R.factory_for(c, sc), {c["seat"]: mine, other: make_baseline("opp")}, decision_every=R.EVERY,
                          copy_mode="json", threaded=False, on_frame=on_frame, clock=lambda: 0.0)
    res = runner.run(R.SEED)
    return {"id": c["id"], "control": kind, "result": R.result_of(res["outcome"]["reason"], c["seat"]),
            "reason": res["outcome"]["reason"], "frames": res["frames"], "min_dist": min(dist) if dist else None,
            "state_hash": res["final_snapshot_sha256"]}


def main(out):
    warnings.simplefilter("ignore")
    t0 = time.perf_counter()
    conds, sc = R.plan()
    rows = []
    for cid in DRAWS:
        c = next(x for x in conds if x["id"] == cid)
        for kind in ("C1_baseline_vs_baseline", "C2_waitonly_vs_baseline"):
            rows.append(run(c, sc, kind))
            print(rows[-1], flush=True)
    Path(out).write_text(json.dumps({"seconds": round(time.perf_counter() - t0, 1), "rows": rows}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
