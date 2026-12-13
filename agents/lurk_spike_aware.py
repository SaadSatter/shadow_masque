"""`baseline-lurk-spk1`: the TR-2 lurk opponent with the spike-aware planner (LURK-SPK1, #268, #280, #281).

Historical `baseline-lurk` (agents/lurk_baseline.py, unchanged, byte-identical) is baseline-4 with its
no-information SEARCH answered by WAIT. Like every scripted bot it plans with `FieldView`, which still
predicts a careful step or a climb onto a spike cell as safe although any grounded rival on a spike
dies (R-V-PT6a). This file is the Option C copy (#268): the same `LurkBaseline` policy, with an executor
whose planning view is `agents.spike_aware.SpikeAwareFieldView`. Nothing else differs: no new strategy,
macro, target, cost or timing.

    baseline-lurk (agents/lurk_baseline.py)  ->  baseline-lurk-spk1 (this file)

It is a training and evaluation opponent only. Nothing historical, no trainer and no `agents/rl` module
imports it; it is reached only by its own name through `evaluation.controllers.make_scripted`.
"""

from __future__ import annotations

from agents.lurk_baseline import LurkBaseline
from agents.macros import MacroController
from agents.spike_aware import SpikeAwareExecutor

VERSION = "spk1"
NAME = "baseline-lurk-spk1"
NAMES = (NAME,)


def make_lurk_spike_aware(name: str = NAME, decision_every: int = 6) -> MacroController:
    """`make_lurk_baseline` (agents/lurk_baseline.py) with the spike-aware executor."""
    ctrl = MacroController(LurkBaseline(decision_every), name=name, kind="scripted",
                           decision_every=decision_every)
    ctrl.executor = SpikeAwareExecutor(decision_every)
    return ctrl


FACTORIES = {NAME: make_lurk_spike_aware}
