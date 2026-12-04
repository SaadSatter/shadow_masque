"""Independent QA recomputation of TR-1A report numbers from log.jsonl.
Read-only; standard library; run: python3 -I verify_log.py <log.jsonl>"""
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
print("rows", len(rows), "updates", rows[0]["update"], rows[-1]["update"])
print("episodes", sum(r["episodes"] for r in rows), "steps", sum(r["steps"] for r in rows))
print("fallbacks", sum(r["fallbacks"] for r in rows), "policy_errors",
      sum(r["policy_errors"] + r["eval_policy_errors"] for r in rows))
for key in ("opponent_sampled", "opponent_mix"):
    t = {}
    for r in rows:
        for k, v in r[key].items():
            t[k] = t.get(k, 0) + v
    print(key, dict(sorted(t.items())), sum(t.values()))
sub = {}
for r in rows:
    for k, v in r["opponent_substituted"].items():
        sub[k] = sub.get(k, 0) + v
print("substituted", sub, "updates with sub", [r["update"] for r in rows if r["opponent_substituted"]])
print("pool sizes first nonzero update", next(r["update"] for r in rows if r["snapshot_pool_size"] > 0),
      "max pool", max(r["snapshot_pool_size"] for r in rows))
first5 = {}
for r in rows[:5]:
    for k, v in r["opponent_mix"].items():
        first5[k] = first5.get(k, 0) + v
print("played mix updates 1-5", first5)
after = {}
for r in rows[5:]:
    for k, v in r["opponent_mix"].items():
        after[k] = after.get(k, 0) + v
print("played mix updates 6+", after, sum(after.values()))
# per-opponent W/D/L, whole run
po = {}
for r in rows:
    for k, v in r["diag"]["stochastic_train"]["by_opponent"].items():
        d = po.setdefault(k, [0, 0, 0, 0])
        d[0] += v["n"]; d[1] += v["wins"]; d[2] += v["draws"]; d[3] += v["losses"]
print("per-opponent n,W,D,L", po)
ends = {}
for r in rows:
    for k, v in r["diag"]["stochastic_train"]["all"]["ends"].items():
        ends[k] = ends.get(k, 0) + v
print("ends", ends)
# snapshot sight split
ns = sum(r["diag"]["stochastic_train"]["all"]["no_rival_sight_time_up"] for r in rows)
ts = sum(r["diag"]["stochastic_train"]["all"]["time_up_after_sight"] for r in rows)
print("all-opponent no_rival_sight_time_up", ns, "time_up_after_sight", ts)
# windows
def tw(a, b):
    xs = [r["train_win_rate_vs_baseline"] for r in rows[a:b]]
    return sum(xs) / len(xs)
print("first20", tw(0, 20), "last20", tw(-20, None))
# broad checks
for r in rows:
    b = r["diag"].get("broad_greedy_eval")
    if b:
        a = b["all"]
        print("broad", r["update"], a["wins"], a["draws"], a["losses"], "stale", a["stalemates"],
              "nosight", a["no_rival_sight_time_up"], "after", a["time_up_after_sight"], "aborts", a["aborts"])
# slow updates
prev = 0.0
slow = []
for r in rows:
    dt = round(r["elapsed_s"] - prev, 1); prev = r["elapsed_s"]
    if dt > 40:
        slow.append((r["update"], dt))
print("slow >40s", len(slow), slow, "sum", round(sum(d for _, d in slow), 1))
print("final elapsed", rows[-1]["elapsed_s"])
rest = [d for u, d in [(r["update"], 0) for r in rows]]
tot = rows[-1]["elapsed_s"]
print("others mean", round((tot - sum(d for _, d in slow)) / (len(rows) - len(slow)), 2))
