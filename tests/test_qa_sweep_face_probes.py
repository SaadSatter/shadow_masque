"""SWEEP-FACE Gate 1 QA probes (decision #347). Independent of tests/test_sweep_face.py."""

from __future__ import annotations

import pytest

from pop import arena
from pop import versus as V
from tests.test_pt7_p1_protected_body import ScriptedRng, duel, rival, run, sweep


def test_seat_swap_b_sweeps_a_from_behind_is_swept_and_rolls():
    ep = duel(a=(2, 0, 3, -1), b=(2, 0, 4, -1))          # A turned away from B (B faces left, A faces left)
    ep._duel.rng = ScriptedRng([0])
    rival(ep, "A").stance = "low"
    sweep(ep, "B")
    assert rival(ep, "A").knocked_down > 0
    assert ep._duel.rng.log[0] == ("randrange", 4) and rival(ep, "A").sword == "none"


def test_seat_swap_b_sweeps_a_facing_low_is_blocked():
    ep = duel()
    ep._duel.rng = ScriptedRng([0])
    rival(ep, "A").stance = "low"
    sweep(ep, "B")
    assert rival(ep, "A").knocked_down == 0 and ep._duel.rng.log == []


@pytest.mark.parametrize("stance", ["mid", "high"])
def test_non_low_stance_facing_is_swept_as_before(stance):
    ep = duel()
    ep._duel.rng = ScriptedRng([1])
    rival(ep, "B").stance = stance
    sweep(ep)
    assert rival(ep, "B").knocked_down > 0


def test_back_turned_low_is_swept_even_without_a_draw_when_roll_fails():
    ep = duel(b=(2, 0, 4, +1))
    ep._duel.rng = ScriptedRng([1])
    rival(ep, "B").stance = "low"
    sweep(ep, "A")
    assert rival(ep, "B").knocked_down > 0 and rival(ep, "B").sword == "drawn"


def test_knocked_down_back_turned_low_is_spent_not_reswept():
    ep = duel(b=(2, 0, 4, +1))
    rival(ep, "B").stance = "low"
    rival(ep, "B").knocked_down = 8
    ep._duel.rng = ScriptedRng([0])
    sweep(ep)
    assert ep._duel.rng.log == []                      # R-V12: no roll on a downed body
    assert rival(ep, "B").knocked_down <= 8


def test_back_turned_unarmed_is_swept_no_roll():
    ep = duel(b=(2, 0, 4, +1), armed=False)
    ep._duel.rng = ScriptedRng([0])
    sweep(ep)
    assert rival(ep, "B").knocked_down > 0 and ep._duel.rng.log == []


def test_guard_swept_from_behind_takes_no_disarm_roll():
    ep = duel(a=(4, 2, 3, +1), b=(3, 2, 7, -1), posts=arena.GUARD_POSTS)
    g = ep._duel.guards["barracks"]
    g.col, g.facing, g.sword, g.stance = 4, +1, "drawn", "low"
    ep._duel.rng = ScriptedRng([0])
    sweep(ep)
    assert g.knocked_down > 0 and ep._duel.rng.log == []     # R-V55: no draw for a guard


def test_airborne_back_turned_low_avoids_and_no_roll():
    ep = duel(b=(2, 0, 4, +1))
    ep._duel.rng = ScriptedRng([0])
    rival(ep, "B").stance = "low"
    rival(ep, "B")._airborne = True
    sweep(ep)
    assert rival(ep, "B").knocked_down == 0 and ep._duel.rng.log == []


def _trace(ep):
    out = []
    for _ in range(V.SWEEP_FRAMES + 3):
        ep.tick()
        out.append((rival(ep, "B").knocked_down, rival(ep, "B").sword))
    return out


def test_same_seed_same_actions_identical():
    res = []
    for _ in range(2):
        ep = duel(b=(2, 0, 4, +1), seed=7)
        rival(ep, "B").stance = "low"
        ep.step("A", "SWEEP")
        res.append(_trace(ep))
    assert res[0] == res[1]
