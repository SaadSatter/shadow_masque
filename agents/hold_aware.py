"""Hold-back-on-rising scripted weapon bot, version 3 (PT-7 part 1 r2, decisions #275, #276).

Why this file exists. `baseline-weapon-spk2` (agents/protected_aware.py, unchanged, its results kept)
never strikes a knocked-down body, but the unarmed bot sweeps its opponent again the moment it rises,
so at V7-2 seat B the duel became a sweep chain (194 sweeps; the bound is 150).

This is `baseline-weapon-spk2` plus one rule: after a figure it saw knocked down is seen standing
again, it does not LUNGE or SWEEP it for `HOLD_FRAMES`. Nothing else differs. It is a new, separately
named and versioned bot in this new file only; spk1, spk2 and the locked files do not import it.

    baseline-weapon-spk2 (agents/protected_aware.py)  ->  baseline-weapon-spk3 (this file)

Why HOLD_FRAMES = 6. It is derived from the engine's timing, not tuned on results. A lunge or sweep
takes 6 frames to throw (`SWEEP_FRAMES`), the bot decides every 6 frames, and the engine gives a risen
body no invulnerability (R-V06's 12 frames follow a hit, not a knockdown). So one decision interval,
6 frames, is the smallest non-zero hold: the risen rival gets one full interval to act before the next
strike is queued, which breaks the fall-rise-fall cycle (a strike queued at the instant of the rise
lands on the frame it stands up). It must stay at most `INVULNERABLE_FRAMES`, the engine's own recovery
window.
"""

from __future__ import annotations

from agents.macros import MacroController
from agents.protected_aware import (ProtectedAwareWeaponBaseline, ProtectedAwareWeaponExecutor,
                                    _protected)
from pop.seats import WAIT

VERSION = "spk3"
NAME = "baseline-weapon-spk3"
NAMES = (NAME,)
HOLD_FRAMES = 6


class HoldAwareWeaponBaseline(ProtectedAwareWeaponBaseline):
    """The spk2 policy, unchanged: the hold is applied by the executor."""


class HoldAwareWeaponExecutor(ProtectedAwareWeaponExecutor):
    """spk2 executor that also waits while the target has only just risen."""

    def reset(self) -> None:
        super().reset()
        self._down_seen: dict[tuple, int] = {}      # (room, row, col) -> decision it was last seen down

    def step(self, obs: dict, legal: tuple) -> str:
        # Noted every decision before the macro runs, so a rise is seen whatever macro is active.
        for f in obs["figures"]:
            if _protected(f):
                self._down_seen[(obs["room"], f["row"], f["col"])] = self.decisions + 1
        return super().step(obs, legal)

    def _just_risen(self, ctx, t: dict) -> bool:
        """Seen down at this cell, up now, and fewer than HOLD_FRAMES can have passed since it rose.
        The rise falls between two decisions, so k decisions later at least (k - 1) * every frames
        have passed; a strike is allowed once that reaches HOLD_FRAMES."""
        d = self._down_seen.get((ctx.obs["room"], t["row"], t["col"]))
        return d is not None and (self.decisions - d - 1) * self.every < HOLD_FRAMES

    def _attack(self, ctx, t: dict) -> str:
        if self._just_risen(ctx, t):
            return WAIT
        return super()._attack(ctx, t)


def make_hold_aware_weapon(name: str = NAME, decision_every: int = 6) -> MacroController:
    ctrl = MacroController(HoldAwareWeaponBaseline(decision_every), name=name,
                           kind="scripted", decision_every=decision_every)
    ctrl.executor = HoldAwareWeaponExecutor(decision_every)
    return ctrl


FACTORIES = {NAME: make_hold_aware_weapon}
