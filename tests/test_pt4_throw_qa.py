"""PT-4-qa (issue #63): "my thrown sword drops directly in front of me". Reproduction tests.

Investigation only. The passing tests pin down what the engine does today (R-V08, R-V44,
R-V48); the strict xfail captures the one suspected defect (PT4-F1). No production code
is touched. Rivals stand in room 2 row 0 (open floor, cols 0-9) unless a test says so.
"""

from __future__ import annotations

import pytest

from pop import arena
from pop import versus as V
from pop.display_view import display_observation
from pop.versus import VersusEpisode


def duel(a=(2, 0, 2, +1), b=(1, 2, 2, +1), seed=0) -> VersusEpisode:
    starts = dict(arena.STARTS, A=a, B=b)
    ep = VersusEpisode(arena.situation("A"), starts, seed)
    for seat in ("A", "B"):
        ep.step(seat, "DRAW")
    for _ in range(V.DRAW_FRAMES + 1):
        ep.tick()
    return ep


def flight(ep, seat="A", n=10):
    """Per tick after a THROW input: (thrower cell, flying cells, resting sword cells)."""
    d = ep._duel
    assert ep.step(seat, "THROW")["accepted"]
    out = []
    for _ in range(n):
        ep.tick()
        out.append((d.rivals[seat].kid.cell, [s["cell"] for s in d.flying], list(d.swords)))
    return out


# --- what the engine does (legitimate under R-V08) ----------------------------------------
def test_throw_releases_on_the_third_tick_one_cell_ahead_then_two_cells_a_tick():
    t = flight(duel(a=(2, 0, 2, +1)))
    assert t[0][1] == [] and t[1][1] == []                    # wind-up: sword still in hand
    assert t[2][1] == [(2, 0, 5)]                             # released at +1, moved +2 in the same tick
    assert t[3][1] == [(2, 0, 7)] and t[4][1] == [(2, 0, 9)]  # 2 cells per tick (R-V08)
    assert t[5] == ((2, 0, 2), [], [(2, 0, 9)])               # lands at the room's last column


def test_throw_is_mirrored_for_seat_b_facing_left():
    t = flight(duel(a=(1, 2, 2, +1), b=(2, 0, 7, -1)), seat="B")
    assert [x[1] for x in t[2:6]] == [[(2, 0, 4)], [(2, 0, 2)], [(2, 0, 0)], []]
    assert t[5][2] == [(2, 0, 0)]


@pytest.mark.parametrize("col, lands", [(7, 9), (8, 9)])
def test_a_throw_within_three_cells_of_the_room_edge_lands_at_the_edge_in_the_release_tick(col, lands):
    """The room edge stops a flight (R-V08), so a throw near it lands 1 or 2 cells ahead at once."""
    t = flight(duel(a=(2, 0, col, +1)))
    assert t[2] == ((2, 0, col), [], [(2, 0, lands)])


def test_a_throw_from_the_last_column_drops_at_the_throwers_own_cell():
    t = flight(duel(a=(2, 0, 9, +1)))
    assert t[2] == ((2, 0, 9), [], [(2, 0, 9)])


def test_a_closed_gate_adjacent_drops_the_sword_at_the_throwers_feet():
    ep = duel(a=(2, 1, 4, +1))
    ep._duel.mech.gates[(2, 1, 5)].pos = 0                    # test setup: close the gate
    assert ep._duel.mech.gate_bars((2, 1, 5))
    t = flight(ep)
    assert t[2] == ((2, 1, 4), [], [(2, 1, 4)])


def test_a_closed_gate_three_cells_ahead_stops_the_sword_before_it():
    ep = duel(a=(2, 1, 2, +1))
    ep._duel.mech.gates[(2, 1, 5)].pos = 0
    t = flight(ep)
    assert t[2][2] == [(2, 1, 4)] and t[2][1] == []


def test_a_deflected_throw_rests_in_the_cell_ahead_of_the_thrower():
    """A defender in the thrower's stance deflects it: the sword lies on the defender's cell."""
    ep = duel(a=(2, 0, 2, +1), b=(2, 0, 3, -1))
    t = flight(ep)
    assert ep._duel.rivals["B"].kid.hp == 3
    assert t[2][2] == [(2, 0, 3)]


def test_throwing_straight_after_a_turn_flies_the_way_the_rival_ended_up_facing():
    ep = duel(a=(2, 0, 4, -1))
    ep.step("A", "RIGHT")
    ep.tick()
    t = flight(ep, n=12)
    assert all(x[0] == (2, 0, 4) for x in t)
    assert any(x[1] and x[1][0][2] > 4 for x in t) or t[-1][2] == [(2, 0, 9)]
    assert ep._duel.rivals["A"].kid.facing == +1


def test_throw_is_deterministic_for_the_same_seed():
    assert flight(duel(seed=5)) == flight(duel(seed=5))


# --- what a seat is shown of the flight (R-V44, R-V48) ------------------------------------
def test_the_ai_observation_shows_the_flight_for_one_tick_only():
    """R-V44: a flying sword is listed only within 4 columns of the own rival."""
    ep = duel(a=(2, 0, 1, +1))
    ep.step("A", "THROW")
    seen = []
    for _ in range(8):
        ep.tick()
        seen.append(sum(1 for s in ep.observe("A")["swords"] if s["flying"]))
    assert seen[:5] == [0, 0, 1, 0, 0]


def test_the_human_viewport_shows_the_flight_for_two_ticks_of_a_seven_cell_throw():
    ep = duel(a=(2, 0, 1, +1))
    ep.step("A", "THROW")
    flying = []
    for _ in range(6):
        ep.tick()
        flying.append(sum(1 for s in display_observation(ep._duel, "A")["swords"] if s["flying"]))
    assert flying[:5] == [0, 0, 1, 1, 0]                      # 2 of 12 ticks per second


# --- suspected defect PT4-F1 ---------------------------------------------------------------
@pytest.mark.xfail(strict=True, reason="PT4-F1: the sword stops at the room edge though the "
                   "continuous viewport (R-V48) shows the next room; design decision needed")
def test_a_throw_crossing_a_room_edge_the_screen_shows_keeps_flying():
    """Rooms 2 and 3 are linked. The human screen (11 columns, R-V48) shows room 3 beyond col 9,
    yet a throw from col 7 lands at col 9, 2 cells ahead, in the release tick."""
    t = flight(duel(a=(2, 0, 7, +1)))
    assert t[2][2] != [(2, 0, 9)]
