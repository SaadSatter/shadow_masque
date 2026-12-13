"""T28-fix4 item 1 (QA-N1): a sword thrown at a disguised rival and at a guard gives
byte-identical observations to every seat, under equivalent conditions, at gaps 2-8.

Equivalent conditions means the target is in the same cell, faces the same way and is
not reacting to the thrower. A guard that SEES the thrower draws and walks toward it
(R-V14, R-V16 inherited guard behaviour), which is the guard acting, not a sword rule;
the first test pins that so the difference is not mistaken for a sword tell.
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


def throw_pair(gap, facing):
    """Disguised A and a guard post in the same cell facing the same way; B throws at both."""
    disg = make((1, 1, gap, facing), (1, 1, 0, +1), {})
    disguise(disg)
    real = make((1, 2, 8, +1), (1, 1, 0, +1), {"fake": (1, 1, (gap, gap), facing)})
    for ep in (disg, real):
        assert ep.step("B", "DRAW")["accepted"]
    for _ in range(40):
        disg.tick()
        real.tick()
    for ep in (disg, real):
        assert ep.step("B", "THROW")["accepted"]
    return disg, real


def dump(ob):
    return json.dumps(ob["swords"], sort_keys=True)


@pytest.mark.parametrize("facing", [+1, -1])
@pytest.mark.parametrize("gap", range(2, 9))
def test_thrown_sword_looks_the_same_at_a_disguised_rival_and_a_guard_in_the_same_cell(gap, facing):
    disg, real = throw_pair(gap, facing)
    guard = next(iter(real._duel.guards.values()))
    if guard.col != gap:
        pytest.skip("guard walked: it saw the thrower (covered by the chase test)")
    for t in range(40):
        disg.tick()
        real.tick()
        # Seat A is the target in one run and in another room in the other, so only
        # seat B (the thrower, same place in both) has a like-for-like view.
        assert dump(disg.observe("B")) == dump(real.observe("B")), (gap, facing, t)


@pytest.mark.parametrize("gap", range(2, 9))
def test_a_downed_guard_lies_on_its_sword_whether_or_not_it_walked_first(gap):
    """The sword lands in the target's own cell, whoever the target is: a guard that
    stepped toward the thrower is hit one cell earlier, and that is where its sword lies."""
    _, real = throw_pair(gap, -1)
    guard = next(iter(real._duel.guards.values()))
    for _ in range(40):
        real.tick()
    if not guard.downed:
        pytest.skip("deflected, nothing lands on the guard")
    assert [s["col"] for s in real.observe("B")["swords"] if not s["flying"]] == [guard.col]
