"""P02-TR3-BUILD-eval: the SHIPPED TR-3 rival (sm_playtest + agents.modes.make_controller("ai"), SM_RIVAL=tr3) against
the stored TR3-EVAL greedy rows (gate/TR3-EVAL f511ea5). Same games (development starts only), same opponents, same
runner. Compares state hash, result, reason and frames with the stored row, and the macro pick sequence and state hash
with a fresh evaluated-path replay in the same process.

    SM_RIVAL=tr3 PYTHONPATH=. python evaluation/results/P02-TR3-BUILD-eval/shipped_vs_evaluated.py N ROWS.jsonl [KICK.jsonl]
N = games per opponent (greedy arm, first N in protocol order); use 64 for all.
"""
import json
import os
import sys

assert os.environ.get("SM_RIVAL") == "tr3"
import sm_playtest

assert sm_playtest.install() == "tr3"
from agents import modes
from agents.rl import policy, tr3
from evaluation import tr2_eval as T
from evaluation import tr3_criteria as C

lim = int(sys.argv[1])
rows = {r["gid"]: r for r in C.load(sys.argv[2:])}
assert policy.RIVAL_SHA256 == sm_playtest.TR3_SHA256
modes.verify_shipped()
keys = list(C.MEASURED_NOW) + (["kick"] if any(r["opp_key"] == "kick" for r in rows.values()) else [])
for k in keys:
    T.OPPONENTS[k] = C.factory(k)
net, sha = C.load_checkpoint(str(sm_playtest.TR3_WEIGHTS), sm_playtest.TR3_SHA256, "tr3")
used = []


class Shim:
    errors = 0
    first_sight = None

    def __init__(self, *a, **k):
        pass


def shipped_ctrl(probe, **k):
    c = modes.make_controller("ai")
    assert type(c) is tr3.Tr3MacroController and c.name == "ppo-tr3-7723bcee", (type(c), c.name)
    assert c.policy_macro.sampler is None
    used.append(c.policy_macro)
    return c


def run_shipped(g):
    C.use_vocab("tr3")
    T.MacroController, T._Probe = shipped_ctrl, Shim
    r = T.play_game(g, net, sha)
    r["picks"] = [p["macro"] for p in used[-1].picks]
    r["policy_errors"] = used[-1].errors
    return r


def run_eval(g):
    C.use_vocab("tr3")
    holder = []
    orig = T._Probe

    class P(orig):
        def __init__(s, *a, **k):
            super().__init__(*a, **k)
            holder.append(s)
    T._Probe = P
    r = T.play_game(g, net, sha)
    r["picks"] = [p["macro"] for p in holder[-1].picks]
    return r


taken = {}
n = bad_row = bad_eval = errs = fb = aborted = maxf = npicks = 0
bad = []
for g in C.games(keys):
    if g.arm != "G" or g.gid not in rows or taken.get(g.opp, 0) >= lim:
        continue
    taken[g.opp] = taken.get(g.opp, 0) + 1
    s = run_shipped(g)
    old = rows[g.gid]
    same_row = (s["state_hash"], s["result"], s["reason"], s["frames"]) == (
        old["state_hash"], old["result"], old["reason"], old["frames"])
    e = run_eval(g)
    same_eval = e["picks"] == s["picks"] and e["state_hash"] == s["state_hash"]
    n += 1
    bad_row += not same_row
    bad_eval += not same_eval
    npicks += len(s["picks"])
    errs += s["policy_errors"]
    fb += sum(s["fallbacks"].values())
    aborted += s["result"] == "aborted"
    maxf = max(maxf, s["frames"])
    if not (same_row and same_eval):
        bad.append(g.gid)
        print("MISMATCH", g.gid, same_row, same_eval, flush=True)
print(json.dumps({"games": n, "per_opp": taken, "macro_picks_compared": npicks, "mismatch_vs_stored_row": bad_row,
                  "mismatch_vs_fresh_evaluated_path_or_picks": bad_eval, "policy_errors": errs, "fallbacks": fb,
                  "aborted": aborted, "max_frames": maxf, "mismatched": bad[:10]}))
sys.exit(1 if bad else 0)
