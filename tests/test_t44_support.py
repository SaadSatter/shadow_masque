"""T44 helpers: synthetic one-room weapon starts (no held-out files) played through `VersusRunner`.

A start places both rivals and, optionally, takes seat A's sword away and lays loose swords on the
floor. The set-up edits only the duel's starting state (`ScenarioEpisode.reset`), as the T43
helper does for hearts and disguise; the engine is untouched.
"""

from __future__ import annotations

import hashlib
import json

from evaluation.spec import ScenarioEpisode, Start, validate_start
from pop.seats import WaitController
from pop.versus_runner import VersusLimits, VersusRunner

TOP_BRIDGE = 2          # room 2, row 0: a torch-lit bridge of plain floor, ten columns


class WeaponEpisode(ScenarioEpisode):
    """A start where A may begin disarmed and loose swords lie on the floor."""

    def __init__(self, start: Start, duration_frames: int, disarmed=(), swords=()):
        self._disarmed, self._swords = tuple(disarmed), tuple(swords)
        super().__init__(start, duration_frames)

    def reset(self, seed: int) -> None:
        super().reset(seed)
        duel = self._duel
        for seat in self._disarmed:
            duel.rivals[seat].sword = "none"
        duel.swords.extend(self._swords)


def start(a=(2, 0, 1, 1), b=(2, 0, 7, -1), sid="T44") -> Start:
    st = Start(id=sid, rivals={"A": a, "B": b}, hearts={"A": 3, "B": 3},
               disguised={"A": False, "B": False}, guards={}, other_controller="wait")
    validate_start(st)
    return st


def episode(st: Start, frames: int, disarmed=(), swords=()):
    return lambda: WeaponEpisode(st, frames, disarmed, swords)


def run(factory, ep_factory, frames: int, opponent=None, seed: int = 0, subject: str = "A") -> dict:
    """Run `subject` with `factory()` against `opponent` (WAIT by default); return what happened."""
    other = "B" if subject == "A" else "A"
    ctrls = {subject: factory(), other: opponent if opponent is not None else WaitController()}
    seen = {"armed": [], "hp": [], "sword_cells": []}

    def hook(frame, view):
        o = view.observe(subject)
        seen["armed"].append(bool(o["me"]["armed"]))
        seen["hp"].append((o["me"]["hp"], view.observe(other)["me"]["hp"]))
        seen["sword_cells"].append(len(o["swords"]))

    runner = VersusRunner(ep_factory, ctrls, limits=VersusLimits(max_frames=frames),
                          threaded=False, on_frame=hook)
    res = runner.run(seed)
    inputs = [(r["frame"], r["input"]) for r in res["traces"][subject] if "input" in r]
    return {"inputs": inputs, "outcome": res["outcome"]["reason"], "seen": seen,
            "trace_sha": hashlib.sha256(json.dumps(inputs).encode()).hexdigest(),
            "final_sha": res["final_snapshot_sha256"], "result": res}


def first(inputs, action):
    return next((f for f, a in inputs if a == action), None)
