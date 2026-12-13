"""QA tests for PT-2-fix (#228, #229): both readings of the running-flip window, determinism,
seat swap, hidden-state shape, scope. Production code untouched."""

from __future__ import annotations

import pytest

from pop.versus import Duel
from tests.test_pt2_fix_window import RUNNING, STANDING, _fly
from tests.test_swordplay import duel, rival

DELAYS = range(0, 11)


def _profile(lay, jumper, delays=DELAYS):
    """{first active move frame: hit?} over the delays."""
    out = {}
    for dl in delays:
        lost, _col, first = _fly(lay[jumper], jumper, dl)
        if first is not None:
            out.setdefault(first, set()).add(lost == 1)
    return out


def _judge(prof, k, tag):
    """From frame k every lunge misses; before k an overlapping lunge hits (one that never reaches
    the jumper's cell, e.g. a run-up lunge, may miss: geometry, not the window)."""
    for first, hits in prof.items():
        if first >= k:
            assert hits == {False}, (tag, first, hits)
    assert any(True in h for f, h in prof.items() if f < k), (tag, prof)


@pytest.mark.parametrize("kind", ["standing", "running"])
@pytest.mark.parametrize("jumper", ["A", "B"])
def test_the_window_edge_is_exactly_the_constant(kind, jumper):
    lay = STANDING if kind == "standing" else RUNNING
    prof = _profile(lay, jumper)
    k = Duel.FLIP_CLEAR_FROM
    assert any(f < k for f in prof) and any(f >= k for f in prof)
    _judge(prof, k, (kind, jumper))


@pytest.mark.parametrize("const", [7, 9, 11])
@pytest.mark.parametrize("jumper", ["A", "B"])
def test_running_window_moves_with_the_single_constant(monkeypatch, const, jumper):
    """Alternative reading (flight frame 7 of the flight) is one constant: lunges active before
    `const` hit, from `const` miss. Running flight starts at move frame 3 (airborne), cell changes at 5."""
    monkeypatch.setattr(Duel, "FLIP_CLEAR_FROM", const)
    prof = _profile(RUNNING, jumper)
    assert any(f < const for f in prof) and any(f >= const for f in prof), prof
    _judge(prof, const, (const, jumper))


@pytest.mark.parametrize("jumper", ["A", "B"])
def test_the_standing_window_ignores_a_constant_below_7(monkeypatch, jumper):
    """Standing flip airborne starts at frame 7, so a lower constant cannot widen it
    (take-off frames still hit): the constant only narrows a standing flip when raised."""
    monkeypatch.setattr(Duel, "FLIP_CLEAR_FROM", 3)
    for first, hits in _profile(STANDING, jumper).items():
        assert hits == ({True} if first < 7 else {False}), (first, hits)


@pytest.mark.parametrize("jumper", ["A", "B"])
def test_same_inputs_same_trace(jumper):
    for lay in (STANDING, RUNNING):
        assert [_fly(lay[jumper], jumper, d) for d in DELAYS] == [_fly(lay[jumper], jumper, d) for d in DELAYS]


@pytest.mark.parametrize("jumper", ["A", "B"])
def test_a_missed_lunge_is_not_a_block_or_a_disarm(jumper):
    """In the window the unarmed jumper keeps hp, position, and is not knocked down or disarmed."""
    lay = STANDING[jumper]
    ep = duel(a=lay["a"], b=lay["b"], armed=True)
    foe = "B" if jumper == "A" else "A"
    j, o = rival(ep, jumper), rival(ep, foe)
    j.sword, j.stance = "none", None
    ep.step(jumper, lay["act"])
    for t in range(26):
        if t == 5:
            ep.step(foe, "LUNGE")
        ep.tick()
    assert j.kid.hp == 3 and not j.knocked_down and o.sword == "drawn"


def test_only_rival_vs_rival_the_helper_is_gated_on_both_being_rivals():
    from pop.versus import Guard, Rival
    class G(Guard):
        def __init__(self): pass
    d = Duel.__new__(Duel)
    assert not Duel._flier_clears_lunge(d, G.__new__(G), object())
