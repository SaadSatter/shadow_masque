"""TR3-FT-EVAL search share (Gate 2 finding F1). Read-only replay of the greedy game keys of chosen cells with a
macro-counting subclass of the evaluation probe (swapped in after `use_vocab`, nothing in evaluation/*.py is edited).
A game counts only if its final state hash, result and reason equal the stored row, which shows the counter changes
nothing. Counts are the policy's own macro picks (one per decision at which the policy chose).

    PYTHONPATH=. python evaluation/results/TR3-FT-EVAL/macro_share.py LABEL VOCAB WEIGHTS SHA ROWS.jsonl[,ROWS2.jsonl] OPPS > out.json
"""
import json
import sys
from collections import Counter

from evaluation import tr2_eval as T
from evaluation import tr3_criteria as C

label, vocab, weights, sha, rowfiles, opps = sys.argv[1:7]
rows = {r["gid"]: r for r in C.load(rowfiles.split(","))}
net, sha = C.load_checkpoint(weights, sha, vocab)
C.use_vocab(vocab)
keys = opps.split(",")
for k in keys:
    T.OPPONENTS[k] = C.factory(k)
_Base = T._Probe
CUR = {"c": None}


class _Counting(_Base):
    def choose(self, obs, legal, status):
        n = len(self.picks)
        out = super().choose(obs, legal, status)
        if len(self.picks) > n:
            CUR["c"][self.picks[-1]["macro"]] += 1
        return out


T._Probe = _Counting
res = {}
for k in keys:
    tot, per, bad, played = Counter(), [], 0, 0
    for g in C.games([k]):
        if g.arm != "G":
            continue
        CUR["c"] = Counter()
        r = T.play_game(g, net, sha)
        old = rows[g.gid]
        if (r["state_hash"], r["result"], r["reason"]) != (old["state_hash"], old["result"], old["reason"]):
            bad += 1
            continue
        played += 1
        tot.update(CUR["c"])
        per.append(dict(CUR["c"]))
    n = sum(tot.values())
    res[k] = {"games_matched": played, "games_mismatched": bad, "decisions": n,
              "share": {m: round(v / n, 4) for m, v in sorted(tot.items())} if n else {}}
print(json.dumps({"label": label, "cells": res}, indent=1))
