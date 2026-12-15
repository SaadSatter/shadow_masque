"""SPK-DEATH: the playable spike-aware baseline must not walk or drop into a spot with a guard
beside it and spikes at its back.

Why. A clean hit pushes the victim one cell away from the attacker (R-V06), and a grounded rival on
a spike cell dies (R-V-PT6a). `baseline-4-spk1` (agents/spike_aware.py) plans its own moves around
spikes, but its planner does not know that a guard's hit moves it. In Saad's trace the bot's search
walked off a ledge in the Pit Hall and landed at (row 2, col 2) with the guard on col 1 and spikes on
col 3; the guard's first hit pushed it onto them (frame 86). Once adjacent nothing saves it (every
input tried from that cell dies, see the report), so the fix is in the choice of where to go.

What. The same revision spike_aware.py made for the planner, one rule further: `GuardWaryFieldView`
predicts `dead` for a move that ENDS (by step, run, jump, climb or fall) on a cell where a standing
guard is within `NEAR` columns on the same row and the cell behind it, away from the guard, is a spike
cell or lies just outside the window (unseen: in the trace the spikes were one column past the
window's edge when the bot chose the jump that dropped it there). `plan_path` then routes around it exactly as it does for spikes. No new strategy, macro, cost
or timing. Only the playable default (web/bridge.py) uses it (this file lives in web/ because the TR-3 code
manifest hashes every file in agents/): agents/spike_aware.py, the historical
bots and the TR-3 opponent `baseline-4-spk1` (tools/rl/env.py) are untouched. The controller is named
`default` (SPK-DEATH-c1) and keeps the `SpikeAwareExecutor` class of baseline-4-spk1; only the planning view differs, as in
spike_aware.py. It reads only the seat's own observation.
"""

from __future__ import annotations

from agents.baseline import DEAD, SPIKES, Pose
from agents.macros import MacroController
from agents.spike_aware import SpikeAwareExecutor, SpikeAwareFieldView
from agents.versus_baseline import VersusBaseline

DEFAULT_NAME = "default"        # SPK-DEATH-c1 (Saad, 2026-12-15): the playable baseline is called Default;
                                 # `baseline-4-spk1` now means only the TR-3 / evaluation opponent

NEAR = 2                         # a guard this many columns away reaches me before I can leave


class GuardWaryFieldView(SpikeAwareFieldView):
    """`SpikeAwareFieldView` that also refuses a cell a guard's hit would push onto spikes."""

    guards: tuple = ()           # (row, col) of every standing guard in the window

    def _perilous(self, res) -> bool:
        if not isinstance(res, Pose):
            return False
        for r, c in self.guards:
            if r == res.row and 0 < abs(c - res.col) <= NEAR:
                behind = res.col + (1 if res.col > c else -1)
                if self.tile(res.row, behind) in (SPIKES, "edge"):   # an unseen cell may be spikes
                    return True
        return False

    def _enter(self, r, c, facing, how):
        res, cost = super()._enter(r, c, facing, how)
        return (DEAD, 0) if self._perilous(res) else (res, cost)

    def _fall_from(self, r, c, facing, hang):
        res, cost = super()._fall_from(r, c, facing, hang)
        return (DEAD, 0) if self._perilous(res) else (res, cost)


def _wary_context(executor):
    stock = executor._context

    def context(obs: dict, legal: tuple):
        ctx = stock(obs, legal)
        if type(ctx.view) is not SpikeAwareFieldView:       # a different view: do not guess
            raise TypeError(f"unexpected planning view {type(ctx.view).__name__}")
        ctx.view.__class__ = GuardWaryFieldView
        ctx.view.guards = tuple((f["row"], f["col"]) for f in obs["figures"]
                                if f["kind"] == "guard" and f["posture"] == "standing")
        return ctx
    return context


def make_spike_backed_baseline(name: str = DEFAULT_NAME, decision_every: int = 6) -> MacroController:
    """The playable "Default" bot: baseline-4-spk1's executor class planning with `GuardWaryFieldView`."""
    ctrl = MacroController(VersusBaseline(decision_every), name=name, kind="scripted",
                           decision_every=decision_every)
    ctrl.executor = SpikeAwareExecutor(decision_every)
    ctrl.executor._context = _wary_context(ctrl.executor)
    return ctrl
