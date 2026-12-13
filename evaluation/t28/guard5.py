import json
from pop import versus
from pop.versus_runner import VersusRunner
from evaluation import t19_compare

C = {"seen": 0, "unseen": 0}
orig = versus.Duel.guard_sees


def patched(self, g):
    seat = orig(self, g)
    if seat is not None:
        C["seen"] += 1
        if not self.sees_figure(seat, g.cell):
            C["unseen"] += 1
    return seat


versus.Duel.guard_sees = patched
ep = {"n": 0, "with_unseen": 0, "with_guard": 0}
orun = VersusRunner.run


def run(self, *a, **k):
    b = dict(C)
    r = orun(self, *a, **k)
    ep["n"] += 1
    ep["with_guard"] += C["seen"] > b["seen"]
    ep["with_unseen"] += C["unseen"] > b["unseen"]
    return r


VersusRunner.run = run
t19_compare.VARY = True
out = {}
for kind in ("mirror", "base_rand"):
    C.update(seen=0, unseen=0)
    ep.update(n=0, with_unseen=0, with_guard=0)
    r = t19_compare.run(kind, 10)
    out[kind] = {"counters": dict(C), "episodes": dict(ep), "wdl": [r["wins"], r["draws"], r["losses"]]}
print(json.dumps(out))
