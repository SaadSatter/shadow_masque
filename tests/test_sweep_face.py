"""SWEEP-FACE (decision #347, Saad: "direction should matter"): a low stance blocks a sweep
only when the defender faces the sweeper. Written before the engine change (failing first)."""

from __future__ import annotations

from pop import arena
from tests.test_pt7_p1_protected_body import ScriptedRng, duel, rival, run, sweep
from pop import versus as V


def test_low_stance_facing_the_sweeper_blocks():
    ep = duel()
    ep._duel.rng = ScriptedRng([0])
    rival(ep, "B").stance = "low"                       # B faces A (-1 vs +1)
    sweep(ep)
    assert rival(ep, "B").knocked_down == 0 and ep._duel.rng.log == []


def test_low_stance_with_back_turned_is_swept_and_rolls_disarm():
    ep = duel(b=(2, 0, 4, +1))                          # B faces away from A
    ep._duel.rng = ScriptedRng([0])
    rival(ep, "B").stance = "low"
    sweep(ep)
    assert rival(ep, "B").knocked_down > 0
    assert ep._duel.rng.log[0] == ("randrange", 4) and rival(ep, "B").sword == "none"


def test_airborne_from_behind_still_avoids():
    ep = duel(b=(2, 0, 4, +1))
    rival(ep, "B")._airborne = True
    ep.step("A", "SWEEP")
    run(ep, V.SWEEP_FRAMES + 1)
    assert rival(ep, "B").knocked_down == 0


def _guard_duel(guard_facing):
    ep = duel(a=(4, 2, 3, +1), b=(3, 2, 7, -1), posts=arena.GUARD_POSTS)
    g = ep._duel.guards["barracks"]
    g.col, g.facing, g.sword, g.stance = 4, guard_facing, "drawn", "low"
    return ep, g


def test_guard_low_stance_facing_sweeper_blocks():
    ep, g = _guard_duel(-1)
    sweep(ep)
    assert g.knocked_down == 0


def test_guard_low_stance_with_back_turned_is_swept():
    ep, g = _guard_duel(+1)
    sweep(ep)
    assert g.knocked_down > 0
