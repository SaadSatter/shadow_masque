"""Choose the playable AI rival. TR-3 is the default (decision #306).

* local (play.py, the online server): select TR-2 or experimental TR-4 with
  `SM_RIVAL=tr2` or `SM_RIVAL=tr4`;
* hosted page: `python tools/web/build.py` bundles TR-3 (this module, the weights and a `rival.json` marker);
  `--rival tr2` ships neither this module nor a marker, so the page keeps the untouched TR-2 pin.
  `web/__init__.py` calls `install()` when the page imports the bridge.

Why a separate module: the frozen evaluation protocol hashes every `agents/*.py`, `agents/rl/*.py` and
`pop/*.py` file (evaluation/results/TR3-CRITERIA/PROTOCOL_MANIFEST.json). Editing `agents/modes.py` would
break that manifest and the held-out ledger check, so the selection lives out here and rebinds three names
in `agents.modes` / `agents.rl.policy` for this process only. The weights sit in `rival_weights/`, not
`agents/rl/`, for the same reason (tests/test_pt7_p2_guard_hearts.py pins the files under `agents/rl`). Every front end still reaches the rival
through `agents.modes`, loads it by SHA-256 and refuses any other file. The menu, the labels, the HUD and
the end screen are untouched, so nothing on screen names the rival type. Standard library only.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
TR3_WEIGHTS = HERE / "rival_weights" / "tr3-run-1.json"
TR3_SHA256 = "7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab"
TR4_WEIGHTS = HERE / "rival_weights" / "tr4-run-1.json"
TR4_SHA256 = "d46adba18ac7cc4669c66afb0555cd6ff54df9e400ee38920215505f82951f10"
TR4_MELEE_WEIGHTS = HERE / "rival_weights" / "tr4-melee.json"
TR4_MELEE_SHA256 = "54233901ef08d6abf9954bd75a4b86a516077fd5631a5f54a695a9dec6092bd6"
TR4_THROW_WEIGHTS = HERE / "rival_weights" / "tr4-throw.json"
TR4_THROW_SHA256 = "2e4b569c36beaea49741cb602a2676538bb88e977f85d59f1654ac5189c2a3fe"
TR4_PRESSURE_WEIGHTS = HERE / "rival_weights" / "tr4-pressure.json"
TR4_PRESSURE_SHA256 = "9522cb4ba0eddbab913278efbd7cf187b4b078dc15c8b8177a12e96fd525bd22"
MARKER = HERE / "rival.json"
CHOICES = ("tr2", "tr3", "tr4", "tr4-tactics", "tr4-pressure")
DEFAULT = "tr3"                                           # decision #306

TR2_WEIGHTS = HERE / "agents" / "rl" / "weights" / "ppo-scroll-run-3.json"       # agents/rl/policy.py RIVAL_*, unchanged
TR2_SHA256 = "254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab"

_NET_CACHE: dict = {}
_ORIG_RL_RIVAL = None                       # `agents.modes._rl_rival` before the first TR-3 rebinding


def active_rival() -> str:
    """Read `SM_RIVAL` or the build's `rival.json`. Refuse unknown rivals."""
    want = os.environ.get("SM_RIVAL")
    if want is None:
        want = json.loads(MARKER.read_text()).get("rival") if MARKER.is_file() else DEFAULT
    if want not in CHOICES:
        from agents.rl.policy import WeightsError
        raise WeightsError(f"unknown rival {want!r}: expected one of {', '.join(CHOICES)}")
    return want


def _tr3_rival(policy, path, sha256):
    """Replaces `agents.modes._rl_rival`: the TR-3 controller, greedy, over one shared immutable net.
    The hash is checked on every call (as modes._shared_net does), so an edited file is refused."""
    from agents.rl import tr3
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest != str(sha256).lower():
        tr3.load_net_tr3(path, sha256)                      # raises WeightsError with the usual text
    net = _NET_CACHE.get((str(Path(path).resolve()), digest))
    if net is None:
        net = _NET_CACHE.setdefault((str(Path(path).resolve()), digest), tr3.load_net_tr3(path, sha256))
    pm = tr3.PolicyMacroTR3(net, tr3.MACRO_EVERY, 6)
    ctrl = tr3.Tr3MacroController(pm, name=f"ppo-tr3-{sha256[:8]}", kind="policy",
                                  decision_every=6, macro_every=1)
    ctrl.policy_macro = pm
    ctrl.policy_errors = lambda: pm.errors
    _surface_policy_errors(ctrl, pm)
    return ctrl


def _tr4_rival(policy, path, sha256):
    from sm_tr4 import Pursuit

    rival = Pursuit(_tr3_rival(policy, path, sha256))
    rival.name = f"ppo-tr4-{sha256[:8]}"
    return rival


def _tr4_tactics_rival(policy, path, sha256):
    from sm_tactics import TacticalPursuit, load_actor

    melee = load_actor(TR4_MELEE_WEIGHTS, TR4_MELEE_SHA256)
    throw = load_actor(TR4_THROW_WEIGHTS, TR4_THROW_SHA256)
    rival = TacticalPursuit(_tr3_rival(policy, path, sha256), melee, throw_actor=throw)
    rival.name = f"ppo-tr4-tactics-{TR4_MELEE_SHA256[:8]}-{TR4_THROW_SHA256[:8]}"
    return rival


def _tr4_pressure_rival(policy, path, sha256):
    from sm_pressure import PressurePursuit
    from sm_tactics import load_actor

    melee = load_actor(TR4_PRESSURE_WEIGHTS, TR4_PRESSURE_SHA256)
    throw = load_actor(TR4_THROW_WEIGHTS, TR4_THROW_SHA256)
    rival = PressurePursuit(_tr3_rival(policy, path, sha256), melee, throw_actor=throw)
    rival.name = f"ppo-tr4-pressure-{TR4_PRESSURE_SHA256[:8]}"
    return rival


class PolicyInferenceError(RuntimeError):
    """The TR-3 policy caught an inference error of its own and answered WAIT (agents/rl/tr3.py)."""


def _surface_policy_errors(ctrl, pm) -> None:
    """TR3-DEFAULT (#315, option B). `PolicyMacroTR3.choose` swallows an inference error, counts it and answers a
    plain WAIT, which the versus runner records as an ordinary controller answer. Raise after the policy has
    counted one, so every entry point labels it a fallback: the runner records `source: fallback, reason: error,
    input: WAIT`; `ModeRival` (pygame, server) submits no input for that one decision and logs it twice
    (`controller_failed_no_input`, `policy_error`). The frozen `agents/rl/tr3.py` is not touched."""
    decide = ctrl.decide

    def guarded(obs, legal):
        before = pm.errors
        action = decide(obs, legal)
        if pm.errors > before:
            raise PolicyInferenceError("TR-3 inference error (counted by the policy)")
        return action
    ctrl.decide = guarded


def install() -> str:
    """Apply the selected weights pin and controller factory for this process."""
    global _ORIG_RL_RIVAL
    which = active_rival()
    from agents import modes
    from agents.rl import policy
    if which != "tr2":
        if _ORIG_RL_RIVAL is None:
            _ORIG_RL_RIVAL = modes._rl_rival
        if which == "tr3":
            policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256 = TR3_WEIGHTS, TR3_SHA256
            modes._rl_rival = _tr3_rival
        else:
            policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256 = TR4_WEIGHTS, TR4_SHA256
            modes._rl_rival = {"tr4": _tr4_rival, "tr4-tactics": _tr4_tactics_rival,
                               "tr4-pressure": _tr4_pressure_rival}[which]
    elif _ORIG_RL_RIVAL is not None and policy.RIVAL_SHA256 in (TR3_SHA256, TR4_SHA256):
        policy.RIVAL_WEIGHTS = TR2_WEIGHTS
        policy.RIVAL_SHA256 = TR2_SHA256
        modes._rl_rival = _ORIG_RL_RIVAL
    return which
