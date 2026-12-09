"""PT-4-impl-qa (Gate 1): independent probes of the thrown sword crossing rooms (#249, #266 D3).

Adds what the implementer's tests do not cover: a throw that ends at the void, seat B crossing
leftwards from column 0, a guard in the next room, the sword's resting place being the last
open cell, a sword beyond both seats' window in every observation, and the online messages.
Tests only; no production code is touched.
"""

from __future__ import annotations

import dataclasses
import json

import pytest

from pop import arena
from pop import versus as V
from pop.display_view import display_observation
from pop.versus import VersusEpisode
from server.match import TICK_S, Match
from tests.test_pt4_throw_qa import duel, flight


def arena_duel(a, b, seed=0) -> VersusEpisode:
    """Like `duel` but with the arena's guards."""
    starts = dict(arena.STARTS, A=a, B=b)
    ep = VersusEpisode(arena.situation("A"), starts, seed, guard_posts=arena.GUARD_POSTS)
    for seat in ("A", "B"):
        ep.step(seat, "DRAW")
    for _ in range(V.DRAW_FRAMES + 1):
        ep.tick()
    return ep


def void_duel(links_patch, a, b=(1, 2, 2, +1)):
    """The arena with some room links cut (the arena's own edges are all walls)."""
    sit = arena.situation("A")
    sit = dataclasses.replace(sit, links={**sit.links, **links_patch})
    ep = VersusEpisode(sit, dict(arena.STARTS, A=a, B=b), 0)
    for seat in ("A", "B"):
        ep.step(seat, "DRAW")
    for _ in range(V.DRAW_FRAMES + 1):
        ep.tick()
    return ep


def test_a_throw_from_the_last_column_into_the_void_drops_at_the_feet():
    ep = void_duel({2: (1, 0, 0, 6)}, a=(2, 0, 9, +1))
    t = flight(ep, n=6)
    assert t[3] == ((2, 0, 9), [], [(2, 0, 9)])  # RC4-THROW-r1: release on tick 4 (was t[2])


def test_a_flight_that_runs_into_the_void_rests_on_the_last_open_cell():
    ep = void_duel({3: (2, 0, 0, 5)}, a=(2, 0, 9, +1))
    ep._duel.geom.grid[3][0][9] = "_"          # test setup: open the east tower's edge cell
    t = flight(ep, n=14)
    assert t[-1][1] == [] and t[-1][2] == [(3, 0, 9)]


def test_seat_b_crosses_leftwards_from_the_first_column_of_a_room():
    ep = duel(a=(1, 2, 2, +1), b=(2, 0, 0, -1))
    t = flight(ep, seat="B")
    assert t[3] == ((2, 0, 0), [(1, 0, 7)], [])  # RC4-THROW-r1: release on tick 4 (was t[2])


def test_seat_b_throw_hits_seat_a_in_the_previous_room():
    ep = duel(a=(1, 0, 8, -1), b=(2, 0, 2, -1))   # A faces away: no deflection
    flight(ep, seat="B", n=6)
    assert ep._duel.rivals["A"].kid.hp == 2


def test_a_throw_into_the_next_room_hits_a_guard_there_for_one_heart():
    # PT-7 p2 (#264.3, #264.6): was "knocks out"; a guard now has two hearts, so the throw
    # still reaches it and costs one, and the sword rests in that room.
    ep = arena_duel(a=(6, 2, 9, +1), b=(1, 2, 2, +1))
    g = ep._duel.guards["pit_hall"]
    assert g.cell[0] == 5 and not g.downed
    flight(ep, n=14)
    assert not g.downed and g._hearts == 1
    assert ep._duel.flying == [] and len(ep._duel.swords) == 1 and ep._duel.swords[0][0] == 5


def test_a_second_throw_into_the_next_room_knocks_out_a_guard_there():
    ep = arena_duel(a=(6, 2, 9, +1), b=(1, 2, 2, +1))
    g = ep._duel.guards["pit_hall"]
    g._hearts = 1                                    # the earlier hit, without the second throw
    flight(ep, n=14)
    assert g.downed and ep._duel.flying == []


def test_the_sword_rests_on_the_cell_before_a_wall_not_on_it():
    ep = duel(a=(2, 0, 9, +1))
    flight(ep, n=14)
    (room, row, col), = ep._duel.swords
    assert ep._duel.geom.tile((room, row, col)) != "#"
    assert ep._duel.geom.tile((room, row, col + 1)) == "#"


@pytest.mark.parametrize("seed", [0, 1, 7])
def test_same_seed_same_throw_across_the_edge_gives_identical_snapshots(seed):
    def run():
        ep = duel(a=(2, 0, 9, +1), seed=seed)
        out = flight(ep, n=12)
        return out, json.dumps(ep._duel.snapshot(), sort_keys=True, default=str)
    assert run() == run()


def test_a_sword_in_flight_or_resting_beyond_both_windows_is_in_no_observation():
    """A throws from room 2 col 9 into room 3; B is two rooms away in room 1 the whole time."""
    ep = duel(a=(2, 0, 9, +1), b=(1, 2, 2, +1))
    d = ep._duel
    assert ep.step("A", "THROW")["accepted"]
    for _ in range(14):
        ep.tick()
        for seat in ("A", "B"):
            if seat == "B":
                assert ep.observe("B")["swords"] == []
                assert display_observation(d, "B")["swords"] == []
            for o in (ep.observe(seat), display_observation(d, seat)):
                for s in o["swords"]:
                    assert set(s) == {"row", "col", "flying"}
    assert d.swords and d.swords[0][0] == 3


def test_online_messages_for_a_far_seat_carry_no_sword_while_the_other_throws_across_rooms():
    ep = duel(a=(2, 0, 9, +1), b=(1, 2, 2, +1))
    m = Match(seed=1, episode=ep)
    m.join(None, 0.0)
    m.join(None, 0.0)
    m.receive("A", json.dumps({"type": "keys", "keys": ["f", "w"]}), 0.0)
    now, sent = 0.0, {"A": [], "B": []}
    for i in range(14):
        now += TICK_S
        m.advance(now)
        if i == 2:
            m.receive("A", json.dumps({"type": "keys", "keys": []}), now)
        for seat in sent:
            sent[seat] += [x for x in m.drain(seat) if x["type"] == "state"]
    assert ep._duel.swords == [(3, 0, 8)], "the throw did not happen; the test would be vacuous"
    assert all(msg["seat_view"]["swords"] == [] for msg in sent["B"])
    for msg in sent["B"]:
        text = json.dumps(msg)
        assert "(3, 0" not in text and '"owner"' not in text
    for msg in sent["A"] + sent["B"]:
        assert set(msg) <= {"type", "seat", "rival", "seat_view", "draw", "hud", "outcome"}
