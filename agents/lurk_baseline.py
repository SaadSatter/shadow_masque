"""`baseline-lurk` and the WAIT-only seat (task TR-2-I; proposals/TR-2-intervention.md, #210, #211).

`baseline-lurk` is baseline-4 (`agents/versus_baseline.py`, left untouched) with exactly one change:
its last rule, the fallback `SEARCH` when it has no information about a rival, answers `WAIT`
instead. Everything else is baseline-4's rule list: it keeps FOLLOW of tracked maybes, the STRIKE
chase of a last-seen rival and CLIMB toward an off-floor rival, and it fights as baseline-4 does
once a rival is in view or has been seen. It does not go looking for a rival it has never found,
so the other seat must initiate first contact. After first contact it can approach and chase.

It is a training and evaluation opponent only. It is not offered in `agents.modes`, the server or
the web build, and it changes no shipped behaviour. It reads one seat's observation and legal list,
like baseline-4; nothing here imports the engine or the duel.

`make_wait_only()` is the stationary evaluation probe: a seat that answers `WAIT` to every
decision. It is not a baseline and not a strength claim; baseline-4 does not find it on some starts
(SD-1: 6 of 6 draws on the four problem starts), so a sighting or a win against it is the other
seat's own initiative.
"""

from __future__ import annotations

from agents.macros import MacroController
from agents.versus_baseline import VersusBaseline

LURK_NAME = "baseline-lurk"
WAIT_ONLY_NAME = "wait-only"


class LurkBaseline(VersusBaseline):
    """baseline-4 with the final no-information SEARCH replaced by WAIT."""

    def choose(self, obs: dict, legal: tuple, status: dict):
        out = super().choose(obs, legal, status)         # baseline-4's rules and bookkeeping
        if isinstance(out, tuple) and out[0] == "SEARCH":
            return "WAIT"
        return out


class WaitOnly:
    """A seat that only ever answers WAIT."""

    def choose(self, obs: dict, legal: tuple, status: dict):
        return "WAIT"


def make_lurk_baseline(name: str = LURK_NAME, decision_every: int = 6) -> MacroController:
    return MacroController(LurkBaseline(decision_every), name=name, kind="scripted",
                           decision_every=decision_every)


def make_wait_only(name: str = WAIT_ONLY_NAME, decision_every: int = 6) -> MacroController:
    return MacroController(WaitOnly(), name=name, kind="scripted", decision_every=decision_every,
                           macro_every=1)
