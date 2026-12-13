"""Gate 2 (evaluation) probes for TR3-DEFAULT. Local, no network, no training, no held-out data.

The shipped default rival (sm_playtest TR-3, with the #315 error guard) must make the same decisions as the
frozen evaluated controller (agents.rl.tr3.make_tr3_rival, the one the evaluation harnesses build) and be
deterministic. These are plumbing checks, not strength evidence."""
from __future__ import annotations

import pytest

import sm_playtest
from agents import modes
from agents.rl import policy, tr3

TR3_SHA = "7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab"


@pytest.fixture
def default_rival(monkeypatch):
    for obj, name in ((policy, "RIVAL_WEIGHTS"), (policy, "RIVAL_SHA256"), (modes, "_rl_rival")):
        monkeypatch.setattr(obj, name, getattr(obj, name))
    monkeypatch.delenv("SM_RIVAL", raising=False)
    assert sm_playtest.install() == "tr3"


def _duel(rival_factory, seed, seat, frames=900):
    from agents.modes import make_controller
    from pop.versus import arena_episode
    from pop.versus_runner import VersusLimits, VersusRunner
    other = "A" if seat == "B" else "B"
    res = VersusRunner(lambda: arena_episode(0), {other: make_controller("baseline"), seat: rival_factory()},
                       limits=VersusLimits(max_frames=frames)).run(seed)
    tr = [(r["input"], r["source"]) for r in res["traces"][seat]]
    return tr, res["seats"][seat]["fallbacks"], res["outcome"] if "outcome" in res else None


@pytest.mark.parametrize("seed", [0, 1, 2])
@pytest.mark.parametrize("seat", ["A", "B"])
def test_shipped_default_decides_exactly_like_the_frozen_evaluated_controller(default_rival, seed, seat):
    assert policy.RIVAL_SHA256 == TR3_SHA
    shipped = _duel(lambda: modes.make_controller("ai"), seed, seat)
    frozen = _duel(lambda: tr3.make_tr3_rival(sm_playtest.TR3_WEIGHTS, TR3_SHA), seed, seat)
    assert shipped == frozen
    assert shipped[1] == 0 and all(s == "controller" for _, s in shipped[0])
    assert len(shipped[0]) >= 10


def test_default_is_deterministic_run_to_run(default_rival):
    a = _duel(lambda: modes.make_controller("ai"), 5, "B")
    b = _duel(lambda: modes.make_controller("ai"), 5, "B")
    assert a == b
