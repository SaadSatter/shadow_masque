"""ML-SD1-3: pooled tables over sd13_episodes.json, and a hash-identity check against SD-1's sd1_games.json.

    python3 sd13_analyze1.py sd13_episodes.json sd1_games.json   (sd1_games.json: git show ef65746:docs/final/orchestration/reports/sd1/sd1_games.json)
"""
import json
import sys
from collections import Counter, defaultdict

d = json.load(open(sys.argv[1]))
ref = {g["id"]: g for g in json.load(open(sys.argv[2]))["games"]}
same = sum(1 for g in d["games"] if ref[g["id"]]["state_hash"] == g["state_hash"] and ref[g["id"]]["trace_hash"] == g["trace_hash"])
print("hash identical to SD-1:", same, "of", len(d["games"]))
roles = Counter()
for g in d["games"]:
    for s, x in g["seats"].items():
        roles[x["role"]] += len(x["episodes"])
print("BLEND episodes by seat role:", dict(roles))
tab = defaultdict(Counter)
bt = defaultdict(Counter)
for g in d["games"]:
    for s, x in g["seats"].items():
        if x["role"] != "learner":
            continue
        for e in x["episodes"]:
            end = e["reason"] if e["end"] != "running" else "replaced"
            if not e["reached_turn"]:
                tab["never reached turn phase"][end] += 1
                continue
            tab["steps==0" if e["steps"] == 0 else "steps>0"][(end, "turned_seen" if e["turned_effect_seen"] else "turned_not_seen")] += 1
            f = e["blocked_flags"] or {}
            why = "oob" if not f.get("in_bounds", True) else ("barred" if f.get("barred") else ("unsupported" if not f.get("supported") else "walkable-but-?"))
            bt[(e["blocked_tile"], why)][end] += 1
for k, v in tab.items():
    print(k, dict(v))
print("first blocking cell (tile, why) -> episode end")
for k, v in sorted(bt.items(), key=lambda kv: -sum(kv[1].values())):
    print(" ", k, dict(v))
