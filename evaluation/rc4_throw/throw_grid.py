"""RC4-THROW-eval (Gate 2): targeted throw scenarios. Evaluation only; dev geometry on the arena, no
held-out data, no training. Both seats play controllers through the real VersusRunner.

  python -m evaluation.rc4_throw.throw_grid REL OUT.json [n_seeds]

REL is the release frame (3 = base rule, 4 = branch rule); it patches V.THROW_RELEASE/RECOVERY at run
time (the only rule difference between base 25f7f06 and bde708a; see the report)."""
from __future__ import annotations

import json
import sys
from collections import Counter

from agents import modes
from agents.versus_baseline import make_baseline
from pop import arena
from pop import versus as V
from pop.seats import WaitController
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner

# geometry: (thrower start, target start), each (room, row, col, facing)
GEOMS = {
    "short3": ((1, 2, 1, +1), (1, 2, 4, -1)),
    "short5": ((1, 2, 1, +1), (1, 2, 6, -1)),
    "cross": ((1, 2, 6, +1), (2, 2, 1, -1)),          # room 1 -> room 2
    "cross_far": ((2, 2, 9, +1), (3, 2, 4, -1)),       # room 2 -> room 3
    "spikes": ((2, 2, 0, +1), (2, 2, 5, -1)),          # spike cell (2,2,2) between
}
GEOMS.update({
    "short2": ((1, 2, 1, +1), (1, 2, 3, -1)),
    "short4": ((1, 2, 1, +1), (1, 2, 5, -1)),
    "short6": ((1, 2, 1, +1), (1, 2, 7, -1)),
    "cross3": ((1, 2, 8, +1), (2, 2, 1, -1)),
    "cross7": ((1, 2, 4, +1), (2, 2, 1, -1)),
})
OPP = ("wait", "baseline", "tr2")
FORCED_GEOMS = ("short2", "short3", "short4", "short5", "short6", "cross3", "cross", "cross7", "cross_far", "spikes")
FORCED_TARGETS = ("wait", "baseline", "baseline-weapon-spk1", "baseline-weapon-spk2", "baseline-weapon-spk3",
                  "baseline-weapon-spk4", "tr2")


class ForcedThrower:
    """Test fixture, not a product controller: waits `delay` decisions, throws once, then waits.
    It sees only its own observation and legal tuple like every seat."""
    kind = "scripted"

    def __init__(self, delay):
        self.delay, self.name, self.n, self.fired = delay, f"forced-thrower-{delay}", 0, False

    def reset(self, seed):
        self.n, self.fired = 0, False

    def decide(self, observation, legal):
        self.n += 1
        if not self.fired and self.n > self.delay and "THROW" in legal:
            self.fired = True
            return "THROW"
        return "WAIT"
THROWERS = ("baseline-weapon-spk1", "baseline-weapon-spk2", "baseline-weapon-spk3",
            "baseline-weapon-spk4", "baseline-weapon", "tr2")


def ctl(name):
    if name.startswith("forced:"):
        return ForcedThrower(int(name.split(":")[1]))
    if name == "wait":
        return WaitController()
    if name == "baseline":
        return make_baseline()
    if name == "tr2":
        return modes.make_controller("ai")
    return modes.make_controller(name)


class Ep(VersusEpisode):
    """Pre-armed duel at chosen starts and hearts (both rivals draw first)."""

    def __init__(self, starts, hearts):
        self._start_hp = hearts
        super().__init__(arena.situation("A"), dict(arena.STARTS, **starts), 0)

    def reset(self, seed):
        super().reset(seed)
        for s in ("A", "B"):
            self.step(s, "DRAW")
        for _ in range(V.DRAW_FRAMES + 1):
            self.tick()
        for s in ("A", "B"):
            self._duel.rivals[s].kid.hp = self._start_hp[s]


def run(rel, thrower, target, geom, seat, hp_target, seed, cap=900):
    V.THROW_RELEASE = rel
    V.THROW_RECOVERY = V.THROW_FRAMES - rel
    other = "B" if seat == "A" else "A"
    ts, os_ = GEOMS[geom]
    ep = Ep({seat: ts, other: os_}, {seat: 3, other: hp_target})
    hits = Counter()
    orig = V.Duel._hit

    def spy(self, r, d, reason):
        before = r.kid.hp
        orig(self, r, d, reason)
        if reason == "died:thrown_sword":
            hits[r.seat] += before - r.kid.hp
    V.Duel._hit = spy
    try:
        r = VersusRunner(lambda: ep, {seat: ctl(thrower), other: ctl(target)},
                         limits=VersusLimits(max_frames=cap), threaded=False).run(seed)
    finally:
        V.Duel._hit = orig
    d = ep._duel
    mine = [str(x["input"]) for x in r["traces"][seat] if "input" in x]
    theirs = [str(x["input"]) for x in r["traces"][other] if "input" in x]
    out = r.get("outcome") or {}
    return {"rel": rel, "thrower": thrower, "target": target, "geom": geom, "seat": seat,
            "hp_target": hp_target, "seed": seed, "throws": mine.count("THROW"),
            "throws_by_target": theirs.count("THROW"), "hits_on_target": hits[other],
            "hits_on_thrower": hits[seat], "impact_frames": [i["frame"] for i in d.impacts],
            "throw_frames": [x["frame"] for x in r["traces"][seat] if str(x.get("input")) == "THROW"], "impacts": len(d.impacts), "reason": out.get("reason"),
            "status": out.get("status"), "frames": out.get("frames"),
            "hearts": {s: d.rivals[s].kid.hp for s in "AB"},
            "stats": {s: {k: r["seats"][s][k] for k in ("decisions", "fallbacks", "errors", "timeouts")}
                      for s in "AB"},
            "runner_terminal": r.get("runner_terminal")}


if __name__ == "__main__":
    rel, out = int(sys.argv[1]), sys.argv[2]
    seeds = range(int(sys.argv[3])) if len(sys.argv) > 3 else range(3)
    rows = []
    if len(sys.argv) > 4 and sys.argv[4] == "forced":
        for g in FORCED_GEOMS:
            for target in FORCED_TARGETS:
                for seat in "AB":
                    for hp_t in (1, 3):
                        for delay in (0, 1, 2, 3):
                            rows.append(run(rel, f"forced:{delay}", target, g, seat, hp_t, 0))
            print(g, len(rows), flush=True)
        json.dump(rows, open(out, "w"))
        sys.exit(0)
    for g in GEOMS:
        for thrower in THROWERS:
            for target in OPP:
                for seat in "AB":
                    for hp_t in (1, 3):
                        for seed in seeds:
                            rows.append(run(rel, thrower, target, g, seat, hp_t, seed))
        print(g, len(rows), flush=True)
    json.dump(rows, open(out, "w"))
