"""T28-fix2: one figure-sight rule for every figure (decision #157).

A guard, the other rival and a disguised rival are all visible only within 4 columns
either way and 1 row of the seat's own rival, through one predicate. Tiles and traps
keep the 10 x 3 window. Written before the engine change.
"""

from __future__ import annotations

import json

from pop.versus import arena_episode
from server.match import Match
from web.bridge import WebGame

from tests.test_t28_window import episode, figs


def _guard(ep):
    return next(iter(ep._duel.guards.values()))


def scene(n, disguised, row=1):
    """Seat A at world column 3; one figure n columns to its right: a real guard, or
    seat B disguised (the real guard then stands far away in room 5)."""
    ep = arena_episode(0)
    d = ep._duel
    a, b = d.rivals["A"], d.rivals["B"]
    g = _guard(ep)
    a.kid.room, a.kid.row, a.kid.col = 1, row, 3
    w = 3 + n
    room, col = (1, w) if w < 10 else (2, w - 10)
    if disguised:
        b.kid.room, b.kid.row, b.kid.col, b.kid.facing = room, row, col, g.facing
        b.disguised = True
        g.room, g.row, g.col = 5, 1, 5
    else:
        g.room, g.row, g.col = room, row, col
        b.kid.room, b.kid.row, b.kid.col = 5, 1, 8
    return ep


def test_a_guard_five_columns_away_is_not_seen_but_four_is():
    assert figs(scene(5, False), "A") == []
    four = figs(scene(4, False), "A")
    assert len(four) == 1 and four[0]["kind"] == "guard"


def test_a_guard_and_a_disguised_rival_give_the_same_observation_at_4_and_5():
    for n in (4, 5, 6, 3):
        a = scene(n, True).observe("A")
        b = scene(n, False).observe("A")
        assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True), n


def test_the_same_holds_one_row_off_and_two_rows_off():
    for row_n in (0, 2):
        for n in (4, 5):
            a = scene(n, True, row=row_n).observe("A")
            b = scene(n, False, row=row_n).observe("A")
            assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True), (row_n, n)


def test_the_local_payload_is_identical_for_guard_and_disguised_rival_at_4_and_5():
    for n in (4, 5):
        out = []
        for disguised in (True, False):
            g = WebGame(seed=0, human_seat="A", episode=scene(n, disguised))
            out.append(json.dumps(g.payload(), sort_keys=True))
        assert out[0] == out[1], n


def test_the_server_message_is_identical_for_guard_and_disguised_rival_at_4_and_5():
    for n in (4, 5):
        out = []
        for disguised in (True, False):
            m = Match(seed=0, episode=scene(n, disguised))
            m.join(None, 0.0)
            m.join(None, 0.0)
            out.append(json.dumps(m._state_message("A", m.game.payload()), sort_keys=True))
        assert out[0] == out[1], n


def test_a_guard_beyond_four_columns_has_no_meter_and_does_not_block():
    ep = scene(5, False)
    d = ep._duel
    name = next(iter(d.guards))
    d.suspicion[(name, "A")] = 60
    assert ep.observe("A")["suspicion"] == []
    assert d.rivals["A"].blocks((1, 1, 8)) is False
    d.guards[name].col = 7                                   # 4 away
    assert [s["level"] for s in ep.observe("A")["suspicion"]] == [60]
    assert d.rivals["A"].blocks((1, 1, 7)) is True


def test_an_unseen_guard_changes_nothing_i_observe():
    base = scene(5, False)
    other = scene(5, False)
    g = _guard(other)
    g.armed, g.stance = True, "drawn"
    assert base.observe("A") == other.observe("A")
    assert base.legal_actions("A") == other.legal_actions("A")


def test_guard_sight_is_a_function_of_distance_alone():
    for gap in range(0, 8):
        ep = episode(a=(1, 0, 1, +1), posts={"w": (1, 1, (1 + gap, 1 + gap), -1)})
        shown = any(f["kind"] == "guard" for f in figs(ep, "A"))
        assert shown == (gap <= 4), gap
