"""GUARD-DISARM (decision #351, R-V07): "a guard never disarms". A guard's automatic
stance copy (R-V15) landing in a rival's lunge windup must not drop the rival's sword.
Written before the engine change (failing first)."""

from __future__ import annotations

from pop import arena
from pop import versus as V
from tests.test_pt7_p1_protected_body import duel, rival, run


def test_guard_stance_landing_in_windup_does_not_disarm_the_rival():
    ep = duel(a=(4, 2, 3, +1), b=(3, 2, 7, -1), posts=arena.GUARD_POSTS)
    d = ep._duel
    g = d.guards["barracks"]
    g.col, g.facing, g.sword, g.stance = 4, -1, "drawn", "mid"
    a = rival(ep, "A")
    a.sword, a.stance = "drawn", "mid"
    ep.step("A", "LUNGE")
    ep.tick()
    assert a.attack and a.attack["phase"] == "windup"
    g.stance, g.stance_change, g.stance_landed = a.attack["height"], None, d.frames + 1
    ep.tick()                                             # the guard's stance lands in the windup
    assert a.armed and a.sword != "none"


def test_rival_stance_landing_in_windup_still_disarms():
    ep = duel()
    d = ep._duel
    a, b = rival(ep, "A"), rival(ep, "B")
    ep.step("A", "LUNGE")
    ep.tick()
    assert a.attack and a.attack["phase"] == "windup"
    b.stance, b.stance_change, b.stance_landed = a.attack["height"], None, d.frames + 1
    ep.tick()
    assert not a.armed
