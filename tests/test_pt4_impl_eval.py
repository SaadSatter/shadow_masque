"""PT-4-impl-eval (Gate 2): hidden information and checkpoint checks for the thrown sword crossing rooms.

Evaluation only. Development starts only; no held-out file is read; no training; no network.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from agents.rl import encoder as enc
from agents.rl.policy import WeightsError, load_net
from pop import versus as V
from tests.test_pt4_throw_qa import duel

ROOT = Path(__file__).resolve().parent.parent
WEIGHTS = ROOT / "agents" / "rl" / "weights" / "ppo-scroll-run-3.json"
TR2_SHA = "254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab"


def test_tr2_checkpoint_loads_with_its_recorded_sha_and_refuses_another():
    net = load_net(WEIGHTS, TR2_SHA)
    assert net is not None
    with pytest.raises(WeightsError):
        load_net(WEIGHTS, "0" * 64)
    with pytest.raises(WeightsError):
        load_net(WEIGHTS, None)


def _run(a_throws: bool, b=(1, 2, 2, +1), n=16):
    """B's observation, legal actions and encoding on every tick of A's room-crossing throw (or of nothing)."""
    ep = duel(a=(2, 0, 9, +1), b=b)
    if a_throws:
        assert ep.step("A", "THROW")["accepted"]
    out, e = [], enc.Encoder()
    for _ in range(n):
        ep.tick()
        o = ep.observe("B")
        legal = tuple(ep.legal_actions("B"))
        out.append((json.dumps(o, sort_keys=True, default=str), legal, tuple(e.encode(o, legal))))
    return ep, out


def test_a_seat_two_rooms_away_gets_the_same_observation_legal_actions_and_encoding_with_or_without_the_throw():
    ep, thrown = _run(True)
    assert ep._duel.swords == [(3, 0, 8)], "the throw did not cross; the test would be vacuous"
    _, control = _run(False)
    assert thrown == control


def test_a_resting_sword_seen_for_the_first_time_is_just_a_loose_sword_with_no_trace_of_the_flight():
    """B stands where it can see the landing cell; the entry equals the one a hand-placed loose sword gives."""
    ep, _ = _run(True, b=(3, 1, 5, -1), n=16)
    assert ep._duel.swords == [(3, 0, 8)]
    seen = ep.observe("B")["swords"]
    ref = duel(a=(2, 0, 9, +1), b=(3, 1, 5, -1))
    ref._duel.swords.append((3, 0, 8))
    assert seen == ref.observe("B")["swords"]
    assert seen and all(set(s) == {"row", "col", "flying"} and s["flying"] is False for s in seen)


def test_the_observation_vocabulary_is_unchanged_by_the_crossing():
    ep, _ = _run(True)
    for seat in "AB":
        assert set(ep.observe(seat)) <= V.OBSERVATION_KEYS


def test_the_encoder_keeps_no_sword_memory():
    assert enc.Encoder().tracks == []
    src = (ROOT / "agents" / "rl" / "encoder.py").read_text()
    assert src.count('obs.get("swords"') == 1
