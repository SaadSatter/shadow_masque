"""ML-SD1-3: what the first turn-phase decision looks like in legs that finish vs legs that loop.

    python3 sd13_analyze2.py sd13_episodes.json
"""
import json
import sys
from collections import Counter, defaultdict

d = json.load(open(sys.argv[1]))
tab = defaultdict(Counter)
loop_first = Counter()
for g in d["games"]:
    for s, x in g["seats"].items():
        if x["role"] != "learner":
            continue
        for e in x["episodes"]:
            t = e["turn_first"]
            if t is None:
                continue
            end = e["reason"] if e["end"] != "running" else "replaced"
            key = (t["prev_out"], t["prev_effect"], t["prev_mframe"], t["effect"], t["mframe"])
            tab[end][key] += 1
            loop_first[(end, t["next_effect"], t["next_phase_in"])] += 1
for end, c in tab.items():
    print("==", end, sum(c.values()))
    for k, v in c.most_common(12):
        print("  prev_out, prev_effect, prev_mframe, effect_now, mframe_now =", k, v)
print("== what the NEXT decision sees (effect, phase) by end")
for k, v in sorted(loop_first.items(), key=lambda kv: -kv[1]):
    print(" ", k, v)

print("== leg outcome by steps taken in the walk phase, mod 3 (3 careful steps = 24 frames = 4 decisions)")
c = Counter()
for g in d["games"]:
    for s, x in g["seats"].items():
        if x["role"] != "learner":
            continue
        for e in x["episodes"]:
            if e["reached_turn"]:
                c[(e["steps"] % 3, e["reason"] if e["end"] != "running" else "replaced")] += 1
for k in sorted(c):
    print(" ", k, c[k])
