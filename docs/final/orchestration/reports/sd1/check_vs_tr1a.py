"""SD-1: the instrumented replays must reproduce TR-1A's greedy outcomes and final-state hashes.

    python docs/final/orchestration/reports/sd1/check_vs_tr1a.py TR1A_dev_compare_results.json sd1_games.json

TR-1A's file: `git show d007e7c:docs/final/orchestration/reports/tr1a/dev_compare_results.json`.
"""
import json
import sys

t = json.load(open(sys.argv[1]))
g = json.load(open(sys.argv[2]))["games"]
ref = {}
for setname, cells in t["sets"].items():
    for r in cells["scroll-run-2"]["rows"]:
        ref[(setname, r["start"], r["seat"])] = r
n = ok = 0
for x in g:
    if x["opp"] != "b4":
        continue
    key = ("training_tuning_starts" if x["set"] == "train" else "V7_validation_duels", x["start"], x["seat"])
    r = ref[key]
    n += 1
    ok += (r["state_hash"] == x["state_hash"] and r["result"] == x["result"] and r["frames"] == x["frames"])
print({"compared": n, "identical_state_hash_result_frames": ok, "different": n - ok})
