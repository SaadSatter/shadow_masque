"""Protected-body-aware scripted weapon bot, version 2 (PT-7 part 1, decisions #266 D1b, #273).

Why this file exists. From PT-7 part 1 a knocked-down body (rival or guard) is protected for its
whole knockdown (R-V12): a lunge on it is spent, a second kick or sweep does nothing. The historical
weapon bot (`agents/weapon_baseline.py`) and its spike-aware v1 copy still strike a felled body
(baseline-4's `felled` rule, `MacroExecutor._attack`, the sweep-when-unarmed rule) and, once the
rule lands, can sweep a protected body for hundreds of frames at some starts.

This is `baseline-weapon-spk1` plus one rule: never LUNGE or SWEEP at a figure whose posture is
`knocked_down`; wait for it to rise. Nothing else differs. It is a new, separately named and
versioned bot, in this new file only (#268, #273): the locked files, the historical bots and the
spk1 module are unchanged and do not import this one. Only the weapon bot gets the correction
(#273: "Sword bot only").

    baseline-weapon-spk1 (agents/spike_aware.py)  ->  baseline-weapon-spk2 (this file)
"""

from __future__ import annotations

from agents.macros import MacroController
from agents.spike_aware import SpikeAwareWeaponExecutor
from agents.weapon_baseline import WeaponBaseline
from pop.seats import WAIT

VERSION = "spk2"
NAME = "baseline-weapon-spk2"
NAMES = (NAME,)


def _protected(f: dict) -> bool:
    return f.get("posture") == "knocked_down"


class ProtectedAwareWeaponBaseline(WeaponBaseline):
    """The weapon policy that does not choose a strike at a protected body."""

    @staticmethod
    def _favours(me: dict, g: dict) -> bool:
        """A lone guard worth fighting. A knocked-down guard is no longer one (it is protected)."""
        if _protected(g):
            return False
        return WeaponBaseline._favours(me, g)

    def choose(self, obs: dict, legal: tuple, status: dict):
        out = super().choose(obs, legal, status)
        if isinstance(out, tuple) and out[0] == "STRIKE":
            spots = {(f["row"], f["col"]) for f in obs["figures"] if _protected(f)}
            sus = out[1].get("suspects", []) if len(out) > 1 and isinstance(out[1], dict) else []
            if sus and all(tuple(s) in spots for s in sus):
                return WAIT                     # the only target is protected: let it rise
        return out


class ProtectedAwareWeaponExecutor(SpikeAwareWeaponExecutor):
    """Spike-aware weapon executor that waits instead of striking a protected target."""

    def _attack(self, ctx, t: dict) -> str:
        if _protected(t):
            return WAIT                          # R-V12: a lunge or sweep on it is spent
        return super()._attack(ctx, t)


def make_protected_aware_weapon(name: str = NAME, decision_every: int = 6) -> MacroController:
    ctrl = MacroController(ProtectedAwareWeaponBaseline(decision_every), name=name,
                           kind="scripted", decision_every=decision_every)
    ctrl.executor = ProtectedAwareWeaponExecutor(decision_every)
    return ctrl


FACTORIES = {NAME: make_protected_aware_weapon}
