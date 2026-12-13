"""Which macro causes the stock executor's illegal-now to WAIT substitutions of a TR-3 seat (Gate 2 note)."""
import json
import sys
import tempfile
from collections import Counter

from agents.macros import MacroExecutor
from agents.rl import tr3
from evaluation.tr3_act_eval import combos, make, play
from evaluation.tr3_act_phases import _net

orig = MacroExecutor._valid
cnt = Counter()


def spy(self, action, ctx):
    before = self.substituted
    r = orig(self, action, ctx)
    if self.substituted > before:
        cnt[f"{self.macro}:{action}->{r}"] += 1
    return r


MacroExecutor._valid = spy
names = {"kick": "baseline-kick-v1", "spk4": "baseline-weapon-spk4", "tr2": "ai"}
with tempfile.TemporaryDirectory() as d:
    for seed in range(4):
        path, sha = _net(d, seed, 3.0)
        for o in names:
            for (p, seat, first) in combos():
                play(tr3.make_tr3_rival(path, sha), make(names[o]), p, seat, first, 10_000 + seed)
json.dump(dict(cnt), sys.stdout, indent=1)
