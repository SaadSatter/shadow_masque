"""ML-SD1-3: loop signature, cost, and matched populations (same 248 games, same seed; no counterfactual).

    python3 sd13_analyze3.py sd13_episodes.json
"""
import json
import sys
from collections import Counter, defaultdict

d = json.load(open(sys.argv[1]))
EVERY = 6
to = [(g, e) for g in d["games"] for s, x in g["seats"].items() if x["role"] == "learner"
      for e in x["episodes"] if e["end"] == "failed"]
print("timeout episodes:", len(to), "decisions inside them:", sum(e["decisions"] for _, e in to))
print("in timeout episodes, turn-phase decisions:", sum(e["turn_decisions"] for _, e in to),
      "of which the observation's last_result said 'turned':", sum(e["turn_rows_last_result_turned"] for _, e in to),
      "facing flips between consecutive turn decisions:", sum(e["turn_rows_facing_flips"] for _, e in to))
ok = [(g, e) for g in d["games"] for s, x in g["seats"].items() if x["role"] == "learner"
      for e in x["episodes"] if e["end"] == "done"]
print("leg_done episodes:", len(ok), "turn decisions:", sum(e["turn_decisions"] for _, e in ok))
print("all timeouts: steps histogram", sorted(Counter(e["steps"] for _, e in to).items()),
      "turn_decisions histogram", sorted(Counter(e["turn_decisions"] for _, e in to).items()))
print("timeouts located in roles:", Counter(g["seats"][s]["role"] for g in d["games"] for s in g["seats"]
                                           for e in g["seats"][s]["episodes"] if e["end"] == "failed"))
# matched populations: the same 248 games, split by condition set and opponent; per-game and per-start
tab = defaultdict(lambda: Counter())
for g in d["games"]:
    key = (g["set"], g["opp"])
    tab[key]["games"] += 1
    n_to = sum(1 for s, x in g["seats"].items() if x["role"] == "learner" for e in x["episodes"] if e["end"] == "failed")
    n_ep = sum(len(x["episodes"]) for s, x in g["seats"].items() if x["role"] == "learner")
    tab[key]["episodes"] += n_ep
    tab[key]["timeouts"] += n_to
    tab[key]["games_with_timeout"] += n_to > 0
    tab[key]["frames_in_timeout_episodes"] += EVERY * sum(e["decisions"] for s, x in g["seats"].items()
                                                         if x["role"] == "learner" for e in x["episodes"] if e["end"] == "failed")
    tab[key]["frames"] += g["frames"] * (2 if g["opp"] == "self" else 1)
for k, v in sorted(tab.items()):
    print(k, dict(v))
# draws vs wins, learner seat only, non-self
print("per result (non-self games): games, games with timeout, share of frames in timeout episodes")
agg = defaultdict(Counter)
for g in d["games"]:
    if g["opp"] == "self":
        continue
    x = g["seats"][g["seat"]]
    f = EVERY * sum(e["decisions"] for e in x["episodes"] if e["end"] == "failed")
    agg[g["result"]]["games"] += 1
    agg[g["result"]]["with_timeout"] += f > 0
    agg[g["result"]]["frames_in_timeout"] += f
    agg[g["result"]]["frames"] += g["frames"]
for k, v in agg.items():
    print(" ", k, dict(v))
print("draw games detail (non-self):")
for g in d["games"]:
    if g["opp"] == "self" or g["result"] != "draw":
        continue
    x = g["seats"][g["seat"]]
    t = [e for e in x["episodes"] if e["end"] == "failed"]
    print(" ", g["id"], "BLEND episodes", len(x["episodes"]), "timeouts", len(t), "frames in timeouts", EVERY * sum(e["decisions"] for e in t),
          "of", g["frames"])
