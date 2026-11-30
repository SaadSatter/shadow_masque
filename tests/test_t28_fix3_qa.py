"""T28-fix3-QA probes: #160 (flying swords follow the figure rule) and #161 (guard sight 4).

A disguised rival and a guard must look the same to the other seat while a sword is in
flight, and the other seat's swords list must not differ.
"""

from __future__ import annotations

import json

import pytest

from pop import arena
from pop.versus import VersusEpisode


def make(a, b, posts):
    ep = VersusEpisode(arena.situation("A"), dict(arena.STARTS, A=a, B=b), 0, guard_posts=posts)
    for g in ep._duel.guards.values():
        g.pause = 10_000
    return ep


def disguise(ep):
    r = ep._duel.rivals["A"]
    r.disguised, r.sword, r.stance = True, "sheathed", None


@pytest.mark.parametrize("gap", [
    3,
    pytest.param(4, marks=pytest.mark.xfail(
        strict=True, reason="QA-N1: pre-existing at 19b3c6f; a thrown sword settles one cell "
                            "differently for a hit rival and a downed guard (not #160)")),
    5, 6, 7])
def test_thrown_sword_toward_disguised_rival_looks_the_same_as_toward_a_guard(gap):
    """B throws at a disguised A; B's swords equal the run where a guard stands there."""
    disg = make((1, 1, gap, -1), (1, 1, 0, +1), {})
    disguise(disg)
    real = make((1, 2, 8, +1), (1, 1, 0, +1), {"fake": (1, 1, (gap, gap), -1)})
    for ep in (disg, real):
        ep.step("B", "DRAW")
    for _ in range(40):
        disg.tick()
        real.tick()
    for ep in (disg, real):
        assert ep.step("B", "THROW")["accepted"]
    for _ in range(40):
        disg.tick()
        real.tick()
        ob, og = disg.observe("B"), real.observe("B")
        assert json.dumps(ob["swords"], sort_keys=True) == json.dumps(og["swords"], sort_keys=True)
        mine = ob["kid"]["col"]
        for s in ob["swords"]:
            if s["flying"]:
                assert abs(s["col"] - mine) <= 4 and abs(s["row"] - ob["kid"]["row"]) <= 1


@pytest.mark.parametrize("gap", [4, 5, 6, 7])
def test_flying_sword_visibility_follows_figure_sight_for_both_seats(gap):
    """B throws; each seat's list shows a flying sword exactly when sees_figure holds."""
    ep = make((1, 1, gap, -1), (1, 1, 0, +1), {})
    r = ep._duel.rivals["B"]
    r.sword, r.stance = "drawn", "high"
    ep.step("B", "THROW")
    for _ in range(30):
        ep.tick()
        d = ep._duel
        for seat in ("A", "B"):
            n = sum(s["flying"] for s in ep.observe(seat)["swords"])
            assert n == sum(d.sees_figure(seat, f["cell"]) for f in d.flying)


def test_flying_entries_carry_no_owner_or_height():
    ep = make((1, 1, 3, -1), (1, 1, 0, +1), {})
    ep._duel.flying.append({"cell": (1, 1, 2), "dir": 1, "height": "high", "owner": "B"})
    s = [x for x in ep.observe("A")["swords"] if x["flying"]]
    assert s and set(s[0]) == {"row", "col", "flying"}


@pytest.mark.parametrize("seat", ["A", "B"])
@pytest.mark.parametrize("dist,seen", [(1, True), (4, True), (5, False), (6, False)])
def test_guard_sight_is_4_for_either_seat_and_suspicion_uses_it(seat, dist, seen):
    """#161: a rival `dist` cells in front of a guard is targeted/in sight only up to 4 cells."""
    other = "B" if seat == "A" else "A"
    starts = {seat: (1, 0, 1 + dist, -1), other: (4, 2, 9, -1)}
    ep = VersusEpisode(arena.situation("A"), dict(arena.STARTS, **starts), 0,
                       guard_posts={"watch": (1, 0, (1, 1), +1)})
    d = ep._duel
    g = d.guards["watch"]
    g.pause = 10_000
    assert d.in_sight(g, d.rivals[seat]) is seen
    ep.tick()
    assert (g.target == seat) is seen


def test_guard_does_not_see_behind_at_any_distance():
    ep = VersusEpisode(arena.situation("A"), dict(arena.STARTS, A=(1, 0, 0, -1), B=(4, 2, 9, -1)),
                       0, guard_posts={"watch": (1, 0, (2, 2), +1)})
    g = ep._duel.guards["watch"]
    g.pause = 10_000
    assert not ep._duel.in_sight(g, ep._duel.rivals["A"])
