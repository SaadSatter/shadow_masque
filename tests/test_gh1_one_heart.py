"""GH1 (#346, Saad: "Guards only get 1 heart."): any standing hit downs a guard for good (R-V16, R-V59)."""

from __future__ import annotations

from pop import guards as G
from pop import versus as V
from test_pt7_p2_guard_hearts import episode, lunge_from_behind, run


def test_one_heart_by_default():
    assert G.GUARD_HEARTS == 1
    assert all(g._hearts == 1 for g in episode()._duel.guards.values())


def test_one_lunge_downs_a_standing_guard():
    ep, g = lunge_from_behind()
    assert g.downed


def test_one_thrown_sword_downs_a_standing_guard():
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 2, +1))
    ep.step("A", "DRAW")
    run(ep, V.DRAW_FRAMES + 1)
    g = ep._duel.guards["g"]
    ep._duel._sword_meets({"cell": g.cell, "dir": +1, "height": "high", "owner": "A"})
    assert g.downed


def test_knocked_down_guard_still_protected():
    ep = episode(posts={"g": (2, 0, (5, 5))})
    g = ep._duel.guards["g"]
    g.knocked_down = 20
    ep._duel._sword_meets({"cell": g.cell, "dir": +1, "height": "high", "owner": "A"})
    assert not g.downed
