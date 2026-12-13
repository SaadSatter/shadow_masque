"""T28-fix1: rival sight is mutual (decision #155).

The window stays 10 x 3 for tiles and drawing, but the other rival (figure, sword,
disguise tells, a move's end) is visible only within 4 columns either way and the
window's rows. Written before the engine change.
"""

from __future__ import annotations

import json

from pop.versus import OBSERVATION_KEYS

from tests.test_t28_window import episode, figs


def cols_apart(n):
    """A at world column 3, B `n` columns to its right on the same row (rooms 1 and 2)."""
    w = 3 + n
    room, col = (1, w) if w < 10 else (2, w - 10)
    return episode(a=(1, 1, 3, +1), b=(room, 1, col, -1))


def test_rivals_four_columns_apart_see_each_other():
    ep = cols_apart(4)
    assert len(figs(ep, "A")) == 1 and len(figs(ep, "B")) == 1


def test_rivals_five_columns_apart_see_neither_the_other():
    ep = cols_apart(5)
    assert figs(ep, "A") == [] and figs(ep, "B") == []


def test_five_apart_across_a_room_boundary_is_mutual_too():
    ep = episode(a=(1, 1, 7, +1), b=(2, 1, 2, -1))            # world 7 and 12
    assert figs(ep, "A") == [] and figs(ep, "B") == []
    near = episode(a=(1, 1, 7, +1), b=(2, 1, 1, -1))          # world 7 and 11
    assert len(figs(near, "A")) == 1 and len(figs(near, "B")) == 1


def test_sight_is_the_same_both_ways_for_every_gap_and_the_row_edges():
    for row_a, row_b in ((1, 1), (0, 2), (2, 0)):
        for gap in range(0, 8):
            ep = episode(a=(1, row_a, 1, +1), b=(1, row_b, 1 + gap, -1))
            assert (figs(ep, "A") != []) == (figs(ep, "B") != []), (row_a, row_b, gap)


def test_rows_stay_inside_the_window_rows():
    far = episode(a=(1, 0, 3, +1), b=(4, 0, 4, -1))     # world rows 0 and 3
    assert figs(far, "A") == [] and figs(far, "B") == []
    near = episode(a=(1, 2, 3, +1), b=(4, 0, 4, -1))    # world rows 2 and 3
    assert len(figs(near, "A")) == 1 and len(figs(near, "B")) == 1


def test_an_unseen_rival_changes_nothing_i_observe_or_may_do():
    base = cols_apart(5)
    moved = cols_apart(5)
    moved._duel.rivals["B"].disguised = True
    moved._duel.rivals["B"].sword = "drawn"
    assert base.observe("A") == moved.observe("A")
    assert base.legal_actions("A") == moved.legal_actions("A")


def test_an_unseen_rivals_sword_is_not_shown():
    ep = cols_apart(5)
    ep._duel.rivals["B"].sword = "drawn"
    assert ep.observe("A")["figures"] == [] and ep.observe("A")["swords"] == []


def test_a_rival_five_away_does_not_block_my_move_but_one_four_away_does():
    far = episode(a=(1, 1, 3, +1), b=(1, 1, 8, -1))
    assert far._duel.rivals["A"].blocks((1, 1, 8)) is False
    near = episode(a=(1, 1, 3, +1), b=(1, 1, 7, -1))
    assert near._duel.rivals["A"].blocks((1, 1, 7)) is True
    # T28-QA (#157, #159): a guard is a figure like a rival: 5 columns away it does not block
    # (the old line asserted the window rule, True); 4 away it does.
    g = episode(a=(1, 1, 3, +1), posts={"w": (1, 1, (1, 8), -1)})
    assert g._duel.rivals["A"].blocks((1, 1, 8)) is False
    g4 = episode(a=(1, 1, 3, +1), posts={"w": (1, 1, (1, 7), -1)})
    assert g4._duel.rivals["A"].blocks((1, 1, 7)) is True


def test_a_rivals_move_ending_five_columns_off_is_not_shown_as_a_cell():
    ep = episode(a=(1, 1, 3, +1), b=(1, 1, 7, +1))       # B 4 away, steps to 5 away
    ep.step("B", "STEP_RIGHT")
    ep.tick()
    moves = [f["motion"] for f in figs(ep, "A") if f["motion"]]
    assert moves and all(m["to"] is None for m in moves)


def test_the_server_and_local_payloads_carry_no_rival_beyond_four_columns():
    from server.match import Match
    from web.bridge import WebGame
    g = WebGame(seed=0, human_seat="A")
    d = g.episode._duel
    d.rivals["A"].kid.room, d.rivals["A"].kid.row, d.rivals["A"].kid.col = 1, 1, 1
    d.rivals["B"].kid.room, d.rivals["B"].kid.row, d.rivals["B"].kid.col = 1, 1, 6   # 5 apart
    p = g.payload()
    assert p["seat_view"]["figures"] == []
    assert set(p["seat_view"]) == OBSERVATION_KEYS
    m = Match()
    m.join(None, 0.0)
    m.join(None, 0.0)
    dm = m.episode._duel
    dm.rivals["A"].kid.room, dm.rivals["A"].kid.row, dm.rivals["A"].kid.col = 1, 1, 1
    dm.rivals["B"].kid.room, dm.rivals["B"].kid.row, dm.rivals["B"].kid.col = 1, 1, 6
    for seat in "AB":
        msg = m._state_message(seat, m.game.payload())
        assert msg["seat_view"]["figures"] == []
    dm.rivals["B"].kid.col = 5                               # 4 apart: both see
    for seat in "AB":
        view = m._state_message(seat, m.game.payload())["seat_view"]
        assert len(view["figures"]) == 1
        assert '"kind": "rival"' in json.dumps(view)
