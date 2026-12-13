"""Spike-aware scripted bots, version 1 (PT-6b, decisions #258, #262, #267, #268 Option C).

Why this file exists. In a duel, any grounded rival on a spike cell dies (R-V-PT6a), including after a
careful step or a climb. The planner every scripted bot shares (`agents/baseline.py` `RoomView._enter`,
inherited by `agents/macros.py` `FieldView`) still predicts those two moves as safe, so a scripted
opponent steps onto spikes and dies. That planner is also the one TR-2's macro layer uses, and the
files are locked (#268): TR-2's complete action selection and execution pipeline stays exactly as it
was trained, and the historical bots keep their implementations and names so their results can be
reproduced.

So nothing here edits those files. Each revised bot is a separately named, versioned copy of a
historical bot whose executor builds a `FieldView` subclass with the one obsolete assumption
corrected. Nothing else differs: no new strategy, no new macro, no change of targets, costs or
timing. A careful step or a climb that would end on a spike cell is predicted `dead`, the way a run
or a jump onto one already was, so `plan_path` skips it and routes around (usually by a jump).

The engine still executes and kills on a spike move; this only changes what these scripted bots
choose to plan. The language-model player's prompt is corrected separately (agents/model_player.py).

Historical            Spike-aware v1
versus-baseline       baseline-4-spk1        (mode id `baseline-4-spk1`)
baseline-disguise     baseline-disguise-spk1
baseline-weapon       baseline-weapon-spk1
"""

from __future__ import annotations

from agents.baseline import DEAD, SPIKES
from agents.disguise_baseline import DisguiseBaseline, DisguiseExecutor
from agents.macros import FieldView, MacroController, MacroExecutor
from agents.versus_baseline import VersusBaseline
from agents.weapon_baseline import WeaponBaseline, WeaponExecutor

VERSION = "spk1"
BASELINE_4 = "baseline-4-spk1"
DISGUISE = "baseline-disguise-spk1"
WEAPON = "baseline-weapon-spk1"
NAMES = (BASELINE_4, DISGUISE, WEAPON)


class SpikeAwareFieldView(FieldView):
    """`FieldView` with the one obsolete spike assumption corrected: a careful step or a climb onto a
    spike cell is a death, not a safe move (R-V-PT6a). Runs and jumps already were."""

    def _enter(self, r, c, facing, how):
        if self.tile(r, c) == SPIKES and how in ("step", "climb"):
            return DEAD, 0
        return super()._enter(r, c, facing, how)


class _SpikeAware:
    """Mixin for an executor: its planning view is the spike-aware one. `_context` builds a stock
    `FieldView` and nothing else reads it before this point, so the class swap changes only what
    `predict` answers; every other part of `_context` is the historical code."""

    def _context(self, obs: dict, legal: tuple):
        ctx = super()._context(obs, legal)
        if type(ctx.view) is not FieldView:                     # a different view: do not guess
            raise TypeError(f"unexpected planning view {type(ctx.view).__name__}")
        ctx.view.__class__ = SpikeAwareFieldView
        return ctx


class SpikeAwareExecutor(_SpikeAware, MacroExecutor):
    pass


class SpikeAwareDisguiseExecutor(_SpikeAware, DisguiseExecutor):
    pass


class SpikeAwareWeaponExecutor(_SpikeAware, WeaponExecutor):
    pass


def make_spike_aware_baseline(name: str = BASELINE_4, decision_every: int = 6) -> MacroController:
    """baseline-4 (agents/versus_baseline.py) with the revised planner."""
    ctrl = MacroController(VersusBaseline(decision_every), name=name, kind="scripted",
                           decision_every=decision_every)
    ctrl.executor = SpikeAwareExecutor(decision_every)
    return ctrl


def make_spike_aware_disguise(name: str = DISGUISE, decision_every: int = 6) -> MacroController:
    """baseline-disguise (agents/disguise_baseline.py) with the revised planner."""
    ctrl = MacroController(DisguiseBaseline(decision_every), name=name, kind="scripted",
                           decision_every=decision_every)
    ctrl.executor = SpikeAwareDisguiseExecutor(decision_every)
    return ctrl


def make_spike_aware_weapon(name: str = WEAPON, decision_every: int = 6) -> MacroController:
    """baseline-weapon (agents/weapon_baseline.py) with the revised planner. Its strategy is the
    historical one: stopping a strike on a protected body belongs to PT-7 (#266 D1b), not here."""
    ctrl = MacroController(WeaponBaseline(decision_every), name=name, kind="scripted",
                           decision_every=decision_every)
    ctrl.executor = SpikeAwareWeaponExecutor(decision_every)
    return ctrl


FACTORIES = {BASELINE_4: make_spike_aware_baseline, DISGUISE: make_spike_aware_disguise,
             WEAPON: make_spike_aware_weapon}
