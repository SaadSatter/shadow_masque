"""At each rival knockdown by the kick bot (5 opponents x 32 combos x 1 seed), was the victim holding a drawn sword
one frame before? (Disarm opportunities for the 25 percent roll; KickMeter does not record this.)"""
import json
from collections import Counter

from agents.rl.tr3 import KickMeter
from evaluation.tr3_act_eval import LEGACY, combos, make, play


class Armed(KickMeter):
    def __init__(self):
        super().__init__()
        self.armed_at = Counter()
        self._swords = {}
        self._kick_prev = {}

    def update(self, duel):
        before = {s: self._swords.get(s) for s in "AB"}
        pre = {s: sum(v for v in self.counts[s].values()) for s in "AB"}
        kd_before = {s: self.counts[s]["kick_knockdowns"] for s in "AB"}
        super().update(duel)
        for s in "AB":
            if self.counts[s]["kick_knockdowns"] > kd_before[s]:
                o = "B" if s == "A" else "A"
                self.armed_at["victim_sword_drawn" if before[o] == "drawn" else f"victim_sword_{before[o]}"] += 1
        for s in "AB":
            o = "B" if s == "A" else "A"
            kicking = bool(duel.rivals[s].attack and duel.rivals[s].attack.get("kind") == "kick") or self._kick_prev.get(s)
            if before[o] == "drawn" and duel.rivals[o].sword != "drawn" and kicking:
                self.armed_at["DISARMED_during_kick"] += 1
        self._kick_prev = {s: bool(duel.rivals[s].attack and duel.rivals[s].attack.get("kind") == "kick") for s in "AB"}
        self._swords = {s: duel.rivals[s].sword for s in "AB"}


tot = Counter()
for seed in range(10_000, 10_005):
  for o in ("tr2", "spk4", "b4", "dis", "lurk"):
    for (p, seat, first) in combos():
        m = Armed()
        play(make("baseline-kick-v1"), make(LEGACY[o]), p, seat, first, seed, meter=m)
        for k, v in m.armed_at.items():
            tot[k] += v
print(json.dumps(dict(tot)))
