"""TR3-FT-EVAL C8: same-seed replay of the TR-3-FT net. For every cell, the first 5 greedy games (and the first 5 sampled
games, an extra) are replayed with the same checkpoint, label-free, and compared with the stored row on state hash,
result and reason. Development starts only.

    PYTHONPATH=. python evaluation/results/TR3-FT-EVAL/replay_check.py WEIGHTS SHA CANDIDATE.jsonl KICK.jsonl
"""
import sys
from collections import defaultdict

from evaluation import tr2_eval as T
from evaluation import tr3_criteria as C

weights, sha, cand, kick = sys.argv[1:5]
rows = {r["gid"]: r for r in C.load([cand, kick])}
net, sha = C.load_checkpoint(weights, sha, "tr3")
C.use_vocab("tr3")
keys = list(C.MEASURED_NOW) + ["kick"]
for k in keys:
    T.OPPONENTS[k] = C.factory(k)
taken = defaultdict(int)
total = bad = 0
for g in C.games(keys):
    if taken[(g.opp, g.arm)] >= 5:
        continue
    taken[(g.opp, g.arm)] += 1
    r = T.play_game(g, net, sha)
    old = rows[g.gid]
    same = (r["state_hash"], r["result"], r["reason"]) == (old["state_hash"], old["result"], old["reason"])
    total += 1
    bad += not same
    if not same:
        print("MISMATCH", g.gid)
print(f"replayed {total} games ({len(keys)} cells x 5 greedy + 5 sampled), mismatches {bad}")
sys.exit(1 if bad else 0)
