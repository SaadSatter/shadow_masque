"""RC4-THROW-eval: the standard tuning set (tuning, tuning_ledge, validation_b dev starts; NOT H7, NOT
heldout) under the code of the checkout it runs in. Run once in the base worktree (25f7f06) and once on
the branch (bde708a); compare the two JSON files. No patching: real code on both sides.

  python -m evaluation.rc4_throw.tuning_deltas OUT.json bot[,bot...] [seed]
"""
from __future__ import annotations

import hashlib
import json
import sys

from agents import modes
from agents.rl import policy
from agents.versus_baseline import make_baseline
from evaluation.controllers import DecoyController
from evaluation.spec import episode_factory, load_scenario_file
from pop.seats import WaitController
from pop.versus_runner import VersusLimits, VersusRunner

FILES = ("tuning", "tuning_ledge", "validation_b")


def opp(st, kind):
    if kind == "b4":
        return make_baseline()
    return {"decoy": DecoyController}.get(st.other_controller, WaitController)()


def main(out, bots, seed):
    sha = hashlib.sha256(open(policy.RIVAL_WEIGHTS, "rb").read()).hexdigest()
    rows = []
    for fn in FILES:
        for scn, sc in load_scenario_file(f"evaluation/scenarios/{fn}.json").items():
            for st in sc.starts:
                for bot in bots:
                    for seat in "AB":
                        other = "B" if seat == "A" else "A"
                        for kind in ("standin", "b4"):
                            ctl = modes.make_controller("ai" if bot == "tr2" else bot)
                            r = VersusRunner(episode_factory(sc, st.id), {seat: ctl, other: opp(st, kind)},
                                             limits=VersusLimits(), threaded=False).run(seed)
                            o = r.get("outcome") or {}
                            ins = [str(x["input"]) for x in r["traces"][seat] if "input" in x]
                            rows.append({"file": fn, "scn": scn, "start": st.id, "bot": bot, "seat": seat,
                                         "opp": kind, "reason": o.get("reason"), "frames": o.get("frames"),
                                         "throws": ins.count("THROW"),
                                         "fallbacks": r["seats"][seat].get("fallbacks") if "seats" in r else None,
                                         "snap": r.get("final_snapshot_sha256")})
    json.dump({"weights_sha256": sha, "rows": rows}, open(out, "w"))
    print(out, len(rows), sha)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2].split(","), int(sys.argv[3]) if len(sys.argv) > 3 else 0)
