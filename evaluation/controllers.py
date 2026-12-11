"""Controller registry for the suite: fresh instances per trial (decision #24).

Letters of a configuration (SvS, MvS, SvM, MvM), one per seat (A then B): `S`
is the scripted baseline (`agents/versus_baseline.py`), `M` is the PPO rival
built from the shipped weights (`agents.rl.policy.SHIPPED_WEIGHTS`, hash
checked at load through `SHIPPED_SHA256`). This module never imports a
provider SDK and never makes a network call; the PPO rival's provider, token
and cost fields are N/A (as in PR #64).

Stand-ins, forced by a scenario start's `other_controller` so the other seat
cannot confound the measurement:
  wait   always WAIT (pop/seats.py WaitController), labelled kind "fallback"
  decoy  a disguised rival that paces its stretch with careful steps

Scripted opponents by name (E1-I, decision #202 D3): `versus-baseline` (baseline-4, the primary and
the only H7 opponent), and the specialists `baseline-disguise` (T43) and `baseline-weapon` (T44),
which are development and validation opponents only. `check_h7_opponent` refuses everything but
baseline-4 for H7.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from pop.seats import WAIT, RandomController, WaitController

ROOT = Path(__file__).resolve().parent.parent
SCRIPTED_SOURCES = ("agents/versus_baseline.py", "agents/macros.py", "agents/baseline.py")
PACE = ("STEP_RIGHT", "STEP_RIGHT", WAIT, WAIT, "STEP_LEFT", "STEP_LEFT", WAIT, WAIT)
H7_OPPONENT = "versus-baseline"       # baseline-4, path margin 1: the only H7 opponent (E1-D3)
SPIKE_AWARE = ("baseline-4-spk1", "baseline-disguise-spk1", "baseline-weapon-spk1")   # PT-6b; not in SPECIALISTS
PROTECTED_AWARE = ("baseline-weapon-spk2",)    # PT-7 p1 (#273); not in SPECIALISTS or SPIKE_AWARE
HOLD_AWARE = ("baseline-weapon-spk3",)         # PT-7 p1 r2 (#276); spk2 plus a hold-back after a rise
LUNGE_AWARE = ("baseline-weapon-spk4",)        # SPK4 (#282); spk3 plus a lunge at a risen guard
LURK_AWARE = ("baseline-lurk-spk1",)           # LURK-SPK1 (#281): TR-3 training opponent; not in SPIKE_AWARE
SPECIALISTS = ("baseline-disguise", "baseline-weapon")          # dev and validation only (E1-D3)
SPECIALIST_SOURCES = {"baseline-disguise": "agents/disguise_baseline.py",
                      "baseline-weapon": "agents/weapon_baseline.py"}
POLICY_VERSION = "ppo-run-1"          # decision #51; docs/final/RL_POLICY.md


class DecoyController:
    """Paces back and forth with careful steps and short pauses, the way a
    patrolling guard looks from a distance. A scripted stand-in for the other
    rival in I3: it never attacks, never runs, never jumps. It is not
    calibrated to a guard's real stride, which is a stated confound of I3."""

    kind = "scripted"

    def __init__(self, name: str = "decoy") -> None:
        self.name = name
        self._i = 0

    def reset(self, seed: int) -> None:
        self._i = 0

    def decide(self, observation: dict, legal: tuple[str, ...]) -> str:
        want = PACE[self._i % len(PACE)]
        self._i += 1
        return want if want in legal else WAIT


def source_sha256(paths=SCRIPTED_SOURCES) -> str:
    h = hashlib.sha256()
    for rel in paths:
        h.update(rel.encode() + b"\0" + (ROOT / rel).read_bytes())
    return h.hexdigest()


class H7OpponentError(ValueError):
    """An opponent that is not allowed on H7."""


def check_h7_opponent(name: str) -> str:
    """H7 is played against baseline-4 only (E1-D3). The specialists and any noise wrapper are
    development and validation opponents; this refuses them by name."""
    if name != H7_OPPONENT:
        raise H7OpponentError(f"H7 is played against baseline-4 only ({H7_OPPONENT!r}); {name!r} is a "
                              "development or validation opponent (E1-D3, decision #202)")
    return name


def check_dev_opponent(name: str) -> str:
    """A specialist the development and validation harness may use."""
    if name not in SPECIALISTS:
        raise ValueError(f"not a registered specialist: {name!r}; known: {SPECIALISTS}")
    return name


def make_scripted(name: str = "versus-baseline"):
    if name == "baseline-disguise":
        from agents.disguise_baseline import make_disguise_baseline
        return make_disguise_baseline()
    if name == "baseline-weapon":
        from agents.weapon_baseline import make_weapon_baseline
        return make_weapon_baseline()
    if name in SPIKE_AWARE:
        # PT-6-impl-r2 (#268, #270): the revised bots are reachable only by their own versioned names.
        from agents.spike_aware import FACTORIES, VERSION
        ctrl = FACTORIES[name]()
        ctrl.version, ctrl.bot_module = VERSION, "agents.spike_aware"      # written into artifacts by describe()
        return ctrl
    if name in PROTECTED_AWARE:
        # PT-7 p1 (#273): the sword bot that never strikes a protected body, by its own versioned name.
        from agents.protected_aware import FACTORIES, VERSION
        ctrl = FACTORIES[name]()
        ctrl.version, ctrl.bot_module = VERSION, "agents.protected_aware"
        return ctrl
    if name in HOLD_AWARE:
        from agents.hold_aware import FACTORIES, VERSION
        ctrl = FACTORIES[name]()
        ctrl.version, ctrl.bot_module = VERSION, "agents.hold_aware"
        return ctrl
    if name in LUNGE_AWARE:
        from agents.lunge_aware import FACTORIES, VERSION
        ctrl = FACTORIES[name]()
        ctrl.version, ctrl.bot_module = VERSION, "agents.lunge_aware"
        return ctrl
    if name in LURK_AWARE:
        from agents.lurk_spike_aware import FACTORIES, VERSION
        ctrl = FACTORIES[name]()
        ctrl.version, ctrl.bot_module = VERSION, "agents.lurk_spike_aware"
        return ctrl
    if name == H7_OPPONENT:
        from agents.versus_baseline import make_baseline
        return make_baseline(name)
    raise ValueError(f"unknown scripted opponent {name!r}; known: "
                     f"{(H7_OPPONENT, *SPECIALISTS, *SPIKE_AWARE, *PROTECTED_AWARE, *HOLD_AWARE, *LUNGE_AWARE, *LURK_AWARE)}")


def build_noisy(inner, seed: int):
    """The R3 wrapper (E1-D4): `inner` with decision noise at the fixed e = 0.05. Validation only."""
    from evaluation.e1_variants import NoisyController
    return NoisyController(inner, seed=seed)


def make_shipped_policy():
    """A fresh PPO rival from the shipped weights. Loading checks the hash."""
    from agents.rl.policy import SHIPPED_SHA256, SHIPPED_WEIGHTS, make_rl_rival
    ctrl = make_rl_rival(SHIPPED_WEIGHTS, SHIPPED_SHA256)
    ctrl.weights_sha256 = SHIPPED_SHA256
    ctrl.version = POLICY_VERSION
    return ctrl


def build(kind: str, policy_factory=None, name: str | None = None):
    """A fresh controller. `kind`: scripted, policy, wait, decoy, random.
    `policy_factory` builds a policy seat (default: the shipped weights)."""
    if kind == "scripted":
        return make_scripted(name or "versus-baseline")
    if kind == "policy":
        return (policy_factory or make_shipped_policy)()
    if kind == "wait":
        return WaitController(name or "wait")
    if kind == "decoy":
        return DecoyController(name or "decoy")
    if kind == "random":
        return RandomController(name or "random")
    raise ValueError(f"unknown controller kind {kind!r}")


def policy_errors_of(ctrl) -> int | None:
    """Inference errors a policy seat swallowed into WAIT (T08-fix2, decision #84).
    An integer for a policy seat that exposes `policy_errors()`, else None (not a policy seat,
    or no counter, which a reader must not mistake for zero)."""
    fn = getattr(ctrl, "policy_errors", None)
    if getattr(ctrl, "kind", None) != "policy" or not callable(fn):
        return None
    return int(fn())


def describe(ctrl) -> dict:
    """What a result row records about a controller. Provider, token and cost
    fields are N/A for scripted and PPO controllers."""
    kind = getattr(ctrl, "kind", "?")
    out = {"name": getattr(ctrl, "name", "?"), "kind": kind,
           "version": getattr(ctrl, "version", None),
           "weights_sha256": getattr(ctrl, "weights_sha256", None),
           "bot_module": getattr(ctrl, "bot_module", None),
           "provider": "N/A", "tokens": "N/A", "cost_usd": "N/A"}
    if out["version"] is None and kind == "scripted" and out["name"].startswith("versus-baseline"):
        out["version"] = "source:" + source_sha256()[:16]
    elif out["version"] is None and kind == "scripted" and out["name"] in SPECIALIST_SOURCES:
        out["version"] = "source:" + source_sha256(SCRIPTED_SOURCES + (SPECIALIST_SOURCES[out["name"]],))[:16]
    return out
