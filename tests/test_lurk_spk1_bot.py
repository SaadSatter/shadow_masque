"""LURK-SPK1 (#268, #280, #281): `baseline-lurk-spk1` = the TR-2 lurk opponent plus only the spike-aware
planner correction of agents/spike_aware.py. Written before the code. No training, no learning."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

import pytest

from agents.baseline import DEAD, SPIKES
from evaluation import controllers as C
from pop import arena
from pop.seats import WaitController
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner

ROOT = Path(__file__).resolve().parent.parent
BASE = "8babd41"
NAME = "baseline-lurk-spk1"
LOCKED = ("agents/baseline.py", "agents/macros.py", "agents/versus_baseline.py", "agents/lurk_baseline.py",
          "agents/spike_aware.py", "agents/disguise_baseline.py", "agents/weapon_baseline.py",
          "agents/protected_aware.py", "agents/hold_aware.py", "tools/rl/env.py", "tools/rl/train.py")
# TR3-D6-r2 (#286, #264.6): the two trainer files changed ONLY by the approved TR-3 wiring (spk kinds in env.py,
# the redistribution rule and the snapshot integrity gate in train.py; both off for a TR-2 config, proved by
# tests/test_TR3_D6_wiring.py and tests/test_TR3_D6_r2_gate.py). They are pinned to the approved wiring
# instead of to the base; every other locked file stays byte-identical to the base.
# TR3-WIRE (#287, #291, #292; #264.6 re-pin): env.py and train.py carry the TR-3 vocabulary switch and the kicker kind
# on top of that wiring; the TR-2 path is proved byte-identical in behaviour by tests/test_TR3_WIRE.py.
APPROVED_WIRING = {
    "tools/rl/env.py": "31a9bb3e14c90e9f5792a44bfd69e1356bfb17c1dae2f9f741acff327b051f30",
    "tools/rl/train.py": "bb640013141c8daf67872e3bd9cfc3d51dc22196599c969bfbe58c3863b1331a",
}
LOCKED_UNCHANGED = tuple(r for r in LOCKED if r not in APPROVED_WIRING)


def _base_blob(rel):
    try:
        return subprocess.run(["git", "show", f"{BASE}:{rel}"], cwd=ROOT, check=True, capture_output=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        pytest.skip("base commit not available")


@pytest.mark.parametrize("rel", LOCKED_UNCHANGED)
def test_historical_files_are_byte_identical_to_the_base(rel):
    assert hashlib.sha256((ROOT / rel).read_bytes()).digest() == hashlib.sha256(_base_blob(rel)).digest()


@pytest.mark.parametrize("rel", sorted(APPROVED_WIRING))
def test_trainer_files_equal_the_approved_tr3_wiring(rel):
    # was: byte-identical to the base. Now: exactly the approved wiring (#286); any further edit fails.
    assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == APPROVED_WIRING[rel]


def test_nothing_historical_or_trained_imports_the_new_bot():
    for rel in LOCKED:
        if rel in APPROVED_WIRING:
            continue
        assert "lurk_spike_aware" not in (ROOT / rel).read_text(), rel
    # was: no file under agents/rl or tools/rl names it. Now: only the approved env.py wiring, one lazy import.
    named = [p.relative_to(ROOT).as_posix()
             for p in list((ROOT / "agents" / "rl").glob("*.py")) + list((ROOT / "tools" / "rl").glob("*.py"))
             if "lurk_spike_aware" in p.read_text()]
    assert named == ["tools/rl/env.py"]
    lines = [x for x in (ROOT / "tools/rl/env.py").read_text().splitlines() if "lurk_spike_aware" in x]
    assert lines == ["            from agents.lurk_spike_aware import make_lurk_spike_aware as make"]


def test_registered_resolved_and_recorded():
    ctrl = C.make_scripted(NAME)
    assert ctrl.name == NAME and ctrl.kind == "scripted"
    d = C.describe(ctrl)
    assert d["version"] == "spk1" and d["bot_module"] == "agents.lurk_spike_aware"
    assert C.make_scripted(NAME) is not ctrl                       # fresh per call
    assert NAME in C.LURK_AWARE
    assert NAME not in C.SPIKE_AWARE and NAME not in C.SPECIALISTS
    with pytest.raises(ValueError):
        C.check_dev_opponent(NAME)
    with pytest.raises(C.H7OpponentError):
        C.check_h7_opponent(NAME)


@pytest.mark.parametrize("name", ["baseline-lurk-spk2", "baseline-lurk"])
def test_other_names_do_not_resolve_through_make_scripted(name):
    with pytest.raises(ValueError):
        C.make_scripted(name)


def test_the_policy_is_the_historical_lurk_and_only_the_executor_differs():
    from agents.lurk_baseline import LurkBaseline, make_lurk_baseline
    from agents.macros import MacroExecutor
    from agents.spike_aware import SpikeAwareExecutor
    new, old = C.make_scripted(NAME), make_lurk_baseline()
    assert type(new.policy) is type(old.policy) is LurkBaseline
    assert type(old.executor) is MacroExecutor and type(new.executor) is SpikeAwareExecutor
    for attr in ("macro_every", "kind"):
        assert getattr(new, attr) == getattr(old, attr)


def test_the_new_bot_plans_with_the_spike_aware_view_and_the_historical_one_does_not():
    from agents.lurk_baseline import make_lurk_baseline
    from agents.spike_aware import SpikeAwareFieldView

    def views(ctrl):
        seen, orig = [], ctrl.executor._context

        def spy(obs, legal):
            c = orig(obs, legal)
            seen.append(c.view)
            return c
        ctrl.executor._context = spy
        _inputs(ctrl, frames=24)
        return seen

    new_views, old_views = views(C.make_scripted(NAME)), views(make_lurk_baseline())
    assert new_views and all(type(v) is SpikeAwareFieldView for v in new_views)
    assert old_views and all(type(v) is not SpikeAwareFieldView for v in old_views)
    v = new_views[0]
    v.tile = lambda r, c: SPIKES
    assert v._enter(2, 4, 1, "step")[0] == DEAD and v._enter(2, 4, 1, "climb")[0] == DEAD
    o = old_views[0]
    o.tile = lambda r, c: SPIKES
    assert o._enter(2, 4, 1, "step")[0] != DEAD


def _inputs(ctrl, frames=240):
    def factory():
        return VersusEpisode(arena.situation("A"), {"A": (6, 2, 1, +1), "B": (6, 2, 8, -1)}, 0,
                             guard_posts={})
    r = VersusRunner(factory, {"A": ctrl, "B": WaitController()},
                     limits=VersusLimits(max_frames=frames), threaded=False).run(0)
    return [(x["frame"], x["input"]) for x in r["traces"]["A"] if "input" in x]


def test_with_no_information_it_still_waits_as_the_historical_lurk_does():
    """The lurk rule is unchanged: a seat that has never seen a rival does not search."""
    from agents.lurk_baseline import make_lurk_baseline
    assert _inputs(C.make_scripted(NAME)) == _inputs(make_lurk_baseline())
