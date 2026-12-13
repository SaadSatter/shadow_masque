"""Lunge-a-rising-guard scripted weapon bot, version 4 (SPK4, decision #282; evidence #281, QA-PT7p2-1).

Why this file exists. Since PT-7 part 2 a guard has two hearts and a sweep costs none (#254). The
spk2 and spk3 sword bots only sweep a guard that stands armed and facing them, so a guard they have
swept rises with its heart, lunges, and is swept again: 16 of 936 QA runs became 1800-frame draws.
A lunge costs the guard a heart and the second one downs it for good.

This is `baseline-weapon-spk3` plus only this: against a guard that is rising or standing after a
knockdown it saw, LUNGE instead of sweep. The hold-back of spk3 still applies first (it waits
`HOLD_FRAMES` after the rise). "A guard it saw knocked down" is the same per-cell memory spk3 keeps
(`_down_seen`), built from this seat's own observation only; nothing about hearts is read.
Nothing else differs. spk2, spk3, the locked files and agents/rl/** do not import this file.

    baseline-weapon-spk3 (agents/hold_aware.py)  ->  baseline-weapon-spk4 (this file)
"""

from __future__ import annotations

from agents.hold_aware import HoldAwareWeaponBaseline, HoldAwareWeaponExecutor
from agents.macros import MacroController

VERSION = "spk4"
NAME = "baseline-weapon-spk4"
NAMES = (NAME,)


class LungeAwareWeaponBaseline(HoldAwareWeaponBaseline):
    """The spk3 policy, unchanged: the lunge choice is made by the executor."""


class LungeAwareWeaponExecutor(HoldAwareWeaponExecutor):
    """spk3 executor that lunges, not sweeps, a guard that has been knocked down and got up."""

    def _risen_guard(self, ctx, t: dict) -> bool:
        return (t.get("kind") == "guard" and t.get("posture") != "knocked_down"
                and (ctx.obs["room"], t["row"], t["col"]) in self._down_seen)

    def _attack(self, ctx, t: dict) -> str:
        a = super()._attack(ctx, t)                 # spk3: WAIT during the hold, else the spk2 choice
        if a == "SWEEP" and ctx.me["armed"] and self._risen_guard(ctx, t) and "LUNGE" in ctx.legal:
            # The base's own lunge path (agents/macros.py `_attack`, after its sweep branch): a guard
            # mirrors my stance after a reaction delay and blocks a lunge at the same height (R-V05,
            # R-V15), so change height first when the stances match, then lunge.
            if ctx.me["stance"] == t["stance"]:
                return "STANCE_UP" if "STANCE_UP" in ctx.legal and t["stance"] != "high" \
                    else ("STANCE_DOWN" if "STANCE_DOWN" in ctx.legal else "LUNGE")
            return "LUNGE"
        return a


def make_lunge_aware_weapon(name: str = NAME, decision_every: int = 6) -> MacroController:
    ctrl = MacroController(LungeAwareWeaponBaseline(decision_every), name=name,
                           kind="scripted", decision_every=decision_every)
    ctrl.executor = LungeAwareWeaponExecutor(decision_every)
    return ctrl


FACTORIES = {NAME: make_lunge_aware_weapon}
