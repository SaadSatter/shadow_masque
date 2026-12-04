"""SD-1: logged self-play and per-opponent stalemate statistics from the run's own log (read-only).

    python docs/final/orchestration/reports/sd1/sd1_logstats.py LOG.jsonl OUT.json

Reads `diag.stochastic_train.by_opponent[...]` of every update (the trainer's own counters; stochastic
training games, not greedy replays). Sums counts; reports window shares. Nothing is re-run.
"""
import json
import sys

rows = [json.loads(l) for l in open(sys.argv[1])]
opps = ("baseline", "baseline-disguise", "baseline-weapon", "snapshot")
keys = ("n", "wins", "draws", "losses", "no_rival_sight_time_up", "time_up_after_sight", "stalemates", "aborts")
tot = {o: {k: 0 for k in keys} for o in opps}
win = {}
for r in rows:
    bo = r["diag"]["stochastic_train"]["by_opponent"]
    w = (r["update"] - 1) // 50
    for o in opps:
        c = bo.get(o)
        if not c:
            continue
        for k in keys:
            tot[o][k] += c.get(k, 0) or 0
        cell = win.setdefault(w, {}).setdefault(o, {k: 0 for k in keys + ("wait_x_n", "ent_x_n", "seen_x_n")})
        for k in keys:
            cell[k] += c.get(k, 0) or 0
        n = c.get("n", 0) or 0
        cell["wait_x_n"] += (c.get("wait_share") or 0) * n
        cell["ent_x_n"] += (c.get("mean_entropy") or 0) * n
        cell["seen_x_n"] += (c.get("seen_rival_episodes") or 0)
out = {"updates": len(rows), "totals_by_opponent": tot, "windows_of_50_updates": {}}
for w, cells in sorted(win.items()):
    out["windows_of_50_updates"][f"{w*50+1}-{w*50+50}"] = {
        o: {"n": c["n"], "draws": c["draws"], "draw_share": round(c["draws"] / c["n"], 3) if c["n"] else None,
            "no_rival_sight_time_up": c["no_rival_sight_time_up"], "time_up_after_sight": c["time_up_after_sight"],
            "wait_share_mean": round(c["wait_x_n"] / c["n"], 3) if c["n"] else None,
            "entropy_mean": round(c["ent_x_n"] / c["n"], 3) if c["n"] else None,
            "episodes_with_rival_seen": c["seen_x_n"]} for o, c in cells.items()}
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(json.dumps(out["totals_by_opponent"], indent=1))
print(json.dumps(out["windows_of_50_updates"]["1-50"]["snapshot"]), json.dumps(out["windows_of_50_updates"]["251-300"]["snapshot"]))
print(json.dumps(out["windows_of_50_updates"]["301-350"]["snapshot"]))
