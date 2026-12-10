"""Gate 2 TR3-WIRE-eval: exercise tr3_thresholds.mix_check on a SYNTHETIC log (no training, no real run)."""
import json, random, sys
sys.path.insert(0, ".")
from agents.rl.tr3 import TR3_MIX
from evaluation.tr3_thresholds import mix_check, expected_shares
rng = random.Random(7)
def draw(shares, n):
    ks = list(shares); out = {k: 0 for k in ks}
    for _ in range(n):
        out[rng.choices(ks, [shares[k] for k in ks])[0]] += 1
    return out
def log(kick_scale=1.0):
    rows = []
    for u in range(1, 61):
        empty = u <= 5
        sh = expected_shares(TR3_MIX, empty)
        if kick_scale != 1.0:
            sh = dict(sh); sh["baseline-kick-v1"] *= kick_scale
        s = draw(sh, 64)
        rows.append({"update": u, "opponent_sampled": s, "opponent_substituted": {},
                     "snapshot_pool_size": 0 if empty else 3,
                     "opponent_redistributed": 64 if empty else 0})
    return rows
good = mix_check(log()); bad = mix_check(log(0.0))
bad2 = log(); bad2[10]["opponent_substituted"] = {"snapshot": 2}
bad3 = log(); bad3[0]["opponent_redistributed"] = 0
res = {"good_ok": good["ok"], "good_problems": good["problems"],
       "kick_absent_ok": bad["ok"], "kick_absent_problems": bad["problems"][:2],
       "substituted_ok": mix_check(bad2)["ok"], "redistributed_wrong_ok": mix_check(bad3)["ok"],
       "phase_kick_pre": good["phases"]["pool_empty"]["kinds"]["baseline-kick-v1"],
       "phase_kick_post": good["phases"]["pool_nonempty"]["kinds"]["baseline-kick-v1"]}
print(json.dumps(res, indent=1))
