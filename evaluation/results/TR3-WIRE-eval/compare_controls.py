"""Compare the stale (25f7f06/dd54d63 engine) TR-2 control with the RC4-engine control. Read-only analysis."""
import json, sys, hashlib
sys.path.insert(0, ".")
from collections import Counter
from evaluation import tr3_thresholds as T
D = "evaluation/results/TR3-CRITERIA/"
old = [json.loads(l) for l in open(D + "tr2_control.jsonl")]
new = [json.loads(l) for l in open(D + "tr2_control_rc4.jsonl")]
print("rows", len(old), len(new), "same gids", [r["gid"] for r in old] == [r["gid"] for r in new])
print("new file sha256", hashlib.sha256(open(D + "tr2_control_rc4.jsonl", "rb").read()).hexdigest())
print("labels", Counter(r.get("policy_label") for r in new), Counter(r.get("engine") for r in new), "vocab", Counter(r.get("vocab") for r in new))
print("fallbacks", sum(r["fallback_total"] for r in new), "policy_errors", sum(r.get("policy_errors", 0) for r in new))
print("results new", Counter(r["result"] for r in new), "old", Counter(r["result"] for r in old))
nb = {r["gid"]: r for r in new}
print("state_hash equal", sum(nb[r["gid"]]["state_hash"] == r["state_hash"] for r in old),
      "result equal", sum(nb[r["gid"]]["result"] == r["result"] for r in old))
print("reason changed", Counter((r["reason"], nb[r["gid"]]["reason"]) for r in old if nb[r["gid"]]["reason"] != r["reason"]).most_common(8))
for name, rows in (("OLD", old), ("RC4", new)):
    print(name, json.dumps(T.derive(rows)))
print("per cell: greedy wins / sampled wins / spike deaths G / time_up G / loops G")
for k in T.C.MEASURED_NOW:
    for name, rows in (("old", old), ("rc4", new)):
        g = T._sel(rows, "G", (k,)); s = T._sel(rows, "S1", (k,))
        print(f"{k:8s} {name} G {T._wins(g)}/{len(g)} S {T._wins(s)}/{len(s)} spk {sum(r['learner_cause']=='died:spikes' for r in g)} "
              f"tu {sum(r['reason']=='draw:time_up' for r in g)} loops {sum(T._loop(r) for r in g)}")
sw = T.sweep_report(new)
print("sweep", json.dumps({a: {k: v for k, v in d.items() if k != 'by_cell'} for a, d in sw.items()}), sw["G"]["by_cell"])
