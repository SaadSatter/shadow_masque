"""RC4-DK-qa (Gate 1): independent checks of the diagonal dive kick (R-V10, #290).
Guards, downed bodies, both facings and seats, running reach, edges, hidden facts."""

from __future__ import annotations

import json

import pytest

from pop import arena
from pop import versus as V
from pop.versus import VersusEpisode

PARK = (3, 2, 7, -1)


def mk(a, b=PARK, posts=None, seed=0, roll=None):
    ep = VersusEpisode(arena.situation("A"), {"A": a, "B": b}, seed, guard_posts=posts or {})
    if roll is not None:
        class _R:
            def randrange(self, _):
                return roll

            def choice(self, s):
                return s[0]
        ep._duel.rng = _R()
    return ep


def rv(ep, s="A"):
    return ep._duel.rivals[s]


def to_kick_window(ep, seat, action):
    ep.step(seat, action)
    for _ in range(60):
        ep.tick()
        if "KICK" in ep.legal_actions(seat):
            return
    raise AssertionError("no KICK window")


def kick_and_watch(ep, seat, action, watch, late=0):
    """Flip, kick `late` ticks after the first legal tick; return (landing cell, max watch())."""
    to_kick_window(ep, seat, action)
    for _ in range(late):
        ep.tick()
    assert ep.step(seat, "KICK")["accepted"]
    peak = 0
    for _ in range(V.KICK_FRAMES + 6):
        ep.tick()
        peak = max(peak, watch())
    return rv(ep, seat).kid.cell, peak


def guard_ep(gcol, roll=1):
    ep = mk((2, 0, 2, +1), posts={"g": (2, 0, (0, gcol), -1)}, roll=roll)
    g = ep._duel.guards["g"]
    g.pause = 10_000
    return ep, g


# --- guards in the hit cell ---------------------------------------------------
def test_a_guard_exactly_beyond_the_landing_is_knocked_down():
    # take-off 2, standing flip lands col 5; kick lands col 5; hit cell col 6
    ep, g = guard_ep(6)
    land, peak = kick_and_watch(ep, "A", "JUMP_RIGHT", lambda: g.knocked_down)
    assert land[2] == 5 and peak > 0


@pytest.mark.parametrize("gcol", [8, 9])
def test_a_guard_further_than_the_hit_cell_is_not_hit(gcol):
    ep, g = guard_ep(gcol)
    _, peak = kick_and_watch(ep, "A", "JUMP_RIGHT", lambda: g.knocked_down)
    assert peak == 0


def test_a_guard_on_the_landing_cell_is_never_stood_on():
    ep, g = guard_ep(5)
    land, _ = kick_and_watch(ep, "A", "JUMP_RIGHT", lambda: g.knocked_down)
    assert land[2] != 5 or not g.alive if hasattr(g, "alive") else land[2] != 5


def test_a_guard_already_knocked_down_is_not_knocked_again():
    ep, g = guard_ep(6)
    g.knocked_down = 30
    _, peak = kick_and_watch(ep, "A", "JUMP_RIGHT", lambda: g.knocked_down)
    assert peak <= 30                  # never reset up to KNOCKDOWN_FRAMES... then 10 < 30 anyway
    assert g.knocked_down < 30


# --- both seats and both facings ----------------------------------------------
@pytest.mark.parametrize("seat", ["A", "B"])
@pytest.mark.parametrize("start,other,action,sign", [
    ((2, 0, 2, +1), (2, 0, 6, -1), "JUMP_RIGHT", +1),
    ((2, 0, 8, -1), (2, 0, 4, +1), "JUMP_LEFT", -1),
])
def test_the_hit_cell_is_beyond_the_landing_for_both_seats_and_facings(seat, start, other,
                                                                        action, sign):
    o = "B" if seat == "A" else "A"
    kw = {"a": start, "b": other} if seat == "A" else {"a": other, "b": start}
    ep = mk(roll=1, **kw)
    land, peak = kick_and_watch(ep, seat, action, lambda: rv(ep, o).knocked_down)
    assert land[2] == start[2] + 3 * sign          # the flip's landing, not past it
    assert peak > 0


def test_a_rival_one_cell_further_than_the_hit_cell_is_missed():
    ep = mk((2, 0, 2, +1), (2, 0, 7, -1), roll=1)
    _, peak = kick_and_watch(ep, "A", "JUMP_RIGHT", lambda: rv(ep, "B").knocked_down)
    assert peak == 0


def test_running_flip_late_kick_reaches_five_cells_from_take_off_and_no_further():
    # the run-up moves the take-off cell to col 2; the flip lands col 6 (4 cells); a late kick lands
    # there and hits col 7 = take-off + 5 (#290.1); col 8 is out of reach.
    for bcol, hit in [(7, True), (8, False)]:
        ep = mk((2, 0, 1, +1), (2, 0, bcol, -1), roll=1)
        land, peak = kick_and_watch(ep, "A", "RUN_JUMP_RIGHT", lambda: rv(ep, "B").knocked_down,
                                    late=4)
        assert land[2] == 6 and (peak > 0) == hit


def test_standing_flip_late_kick_reaches_four_cells_from_take_off_and_no_further():
    for bcol, hit in [(6, True), (7, False)]:
        ep = mk((2, 0, 2, +1), (2, 0, bcol, -1), roll=1)
        land, peak = kick_and_watch(ep, "A", "JUMP_RIGHT", lambda: rv(ep, "B").knocked_down,
                                    late=4)
        assert land[2] == 5 and (peak > 0) == hit


# --- edges --------------------------------------------------------------------
@pytest.mark.parametrize("start,action", [((2, 0, 9, +1), "JUMP_RIGHT"), ((2, 0, 0, -1), "JUMP_LEFT"),
                                          ((2, 0, 8, +1), "RUN_JUMP_RIGHT")])
def test_a_kick_at_a_room_or_world_edge_neither_crashes_nor_leaves_the_grid(start, action):
    ep = mk(start)
    ep.step("A", action)
    for _ in range(40):
        ep.tick()
        if "KICK" in ep.legal_actions("A") and ep.step("A", "KICK")["accepted"]:
            break
    for _ in range(12):
        ep.tick()
    assert 0 <= rv(ep).kid.col <= 9 and rv(ep).kid.hp >= 0


# --- hidden facts and determinism ---------------------------------------------
def _run(seed):
    ep = mk((2, 0, 2, +1), seed=seed)
    out = []
    ep.step("A", "JUMP_RIGHT")
    for i in range(30):
        ep.tick()
        if i == 8 and "KICK" in ep.legal_actions("A"):
            ep.step("A", "KICK")
        out.append(json.dumps([ep.observe("A"), ep.legal_actions("A")], sort_keys=True))
    return out


def test_the_seats_view_has_no_flip_key_and_does_not_depend_on_the_seed():
    a = _run(0)
    assert all('"flip"' not in s for s in a)
    assert _run(7) == a
    assert _run(0) == a
