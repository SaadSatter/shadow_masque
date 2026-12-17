"""GH1 (#346, Saad: "Guards only get 1 heart."): any standing hit downs a guard for good (R-V16, R-V59)."""

from __future__ import annotations

from pop import guards as G
from pop import versus as V
from pop import arena
from pop.versus import VersusEpisode

AWAY = {"A": (1, 2, 2, +1), "B": (3, 2, 7, -1)}


def episode(a=None, posts=None) -> VersusEpisode:
    starts = dict(AWAY)
    if a:
        starts["A"] = a
    return VersusEpisode(arena.situation("A"), starts, 0,
                         guard_posts=arena.GUARD_POSTS if posts is None else posts)


def run(ep, n):
    for _ in range(n):
        ep.tick()


def lunge_from_behind():
    ep = episode(posts={"g": (2, 0, (5, 5))}, a=(2, 0, 4, +1))
    ep.step("A", "DRAW")
    run(ep, V.DRAW_FRAMES + 1)
    ep.step("A", "LUNGE")
    run(ep, V.LUNGE_WINDUP + 2)
    return ep, ep._duel.guards["g"]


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
