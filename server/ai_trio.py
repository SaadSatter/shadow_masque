"""Three selectable AI difficulty levels under the AI button (task AI3, Saad 2026-12-16).

    ai-aggressive  "Aggressive"  TR-4 Pressure: tr4-run-1.json (navigation) + tr4-pressure.json (learned
                                 close combat) + tr4-throw.json (learned sword throw), sm_pressure.py
    ai-average     "Average"     TR-4 Tactics: tr4-run-1.json + tr4-melee.json + tr4-throw.json, sm_tactics.py
    ai-easy        "Easy"        TR-3: tr3-run-1.json, agents/rl/tr3.py

Like server/baseline_trio.py this lives in server/, not agents/ (the frozen TR-3 protocol manifest hashes
every agents/ and pop/ file). It adds no weights, no rule and no macro. The server builds the chosen policy
for seat B per room, from explicit paths and pins, so the process-wide choice (sm_playtest / SM_RIVAL, which
keeps serving the plain `ai` mode) is neither read nor changed here.

Every file is loaded only after its SHA-256 matches the pin (a wrong or missing file raises, never a
substitute). Inference is pure Python. Each controller sees one seat's observation and legal list; the
wrapper is the same `ModeRival` the other AI modes use, behind the server's 0.04 s `TimeLimitedRival`, so a
failed, illegal or slow answer is no input for that decision and is logged as `"source": "fallback"`.
The hosted Pages build does not ship this module: the picker is online-server only.
"""

from __future__ import annotations

import sm_playtest as _pin

AGGRESSIVE = "ai-aggressive"
AVERAGE = "ai-average"
EASY = "ai-easy"
CHOICES: tuple[str, ...] = (AGGRESSIVE, AVERAGE, EASY)       # the fixed allow-list a client may ask for
PICKER_LABELS = {AGGRESSIVE: "Aggressive", AVERAGE: "Average", EASY: "Easy"}
LABELS = {c: f"AI Model ({PICKER_LABELS[c]})" for c in CHOICES}      # the honest in-game name

# (path, SHA-256) of every file a choice loads: navigation first, then the combat file(s).
WEIGHTS: dict[str, tuple[tuple, ...]] = {
    AGGRESSIVE: ((_pin.TR4_WEIGHTS, _pin.TR4_SHA256),
                 (_pin.TR4_PRESSURE_WEIGHTS, _pin.TR4_PRESSURE_SHA256),
                 (_pin.TR4_THROW_WEIGHTS, _pin.TR4_THROW_SHA256)),
    AVERAGE: ((_pin.TR4_WEIGHTS, _pin.TR4_SHA256),
              (_pin.TR4_MELEE_WEIGHTS, _pin.TR4_MELEE_SHA256),
              (_pin.TR4_THROW_WEIGHTS, _pin.TR4_THROW_SHA256)),
    EASY: ((_pin.TR3_WEIGHTS, _pin.TR3_SHA256),),
}


def make_controller(choice: str):
    """A fresh controller for one of the three ids; any other id is an error (no fallback)."""
    if choice not in CHOICES:
        raise ValueError(f"unknown AI choice {choice!r}; choose one of {', '.join(CHOICES)}")
    files = WEIGHTS[choice]
    (nav, nav_sha) = files[0]
    base = _pin._tr3_rival(None, nav, nav_sha)                 # hash-checked, shared immutable net
    if choice == EASY:
        return base
    from sm_tactics import load_actor
    combat = load_actor(files[1][0], files[1][1])               # hash-checked, cached
    throw = load_actor(files[2][0], files[2][1])
    if choice == AVERAGE:
        from sm_tactics import TacticalPursuit
        rival = TacticalPursuit(base, combat, throw_actor=throw)
        rival.name = f"ppo-tr4-tactics-{files[1][1][:8]}-{files[2][1][:8]}"
    else:
        from sm_pressure import PressurePursuit
        rival = PressurePursuit(base, combat, throw_actor=throw)
        rival.name = f"ppo-tr4-pressure-{files[1][1][:8]}"
    return rival


def wrap(controller, choice: str):
    """The seat hook (`rival(observation, legal)`), as `agents.modes.make_seat_rival` builds it: same
    cadence, WAIT handling and labelled-fallback log, with this choice's honest label."""
    from agents import modes
    rival = modes._rival_class()(controller, "ai")

    class Labelled(type(rival)):
        @property
        def mode_label(self) -> str:
            return LABELS[choice]

    rival.__class__ = Labelled
    return rival


def make_seat_rival(choice: str):
    return wrap(make_controller(choice), choice)
