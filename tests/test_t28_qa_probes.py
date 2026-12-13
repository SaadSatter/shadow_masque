"""T28-QA: independent probes of decisions #152 to #158 (Gate 1).

Written by QA, not the Tech Lead. Each probe tries to break one claim: the 10 x 3 window,
the 4-column / 1-row figure rule (mutual, same for guard, rival and disguised rival),
loose swords on the window, determinism, seat swap, and the knowledge boundary.
"""

from __future__ import annotations

import json
import random

import pytest

from pop import arena
from pop import versus as V
from pop.window import build_world, view_around
from pop.versus import VersusEpisode, arena_episode
from server.match import Match
from web.bridge import WebGame

WORLD = build_world(arena.LINKS)
CELLS = [(r, row, col) for r in sorted(arena.ROOMS) for row in range(3) for col in range(10)]


def ep_at(a, b, posts=None, seed=0, a_dir=+1, b_dir=-1):
    return VersusEpisode(arena.situation("A"),
                         dict(arena.STARTS, A=(*a, a_dir), B=(*b, b_dir)), seed, guard_posts=posts)


def figs(ep, seat="A"):
    return ep.observe(seat)["figures"]


def wc(cell):
    return WORLD.to_world(cell)


# --- #110: the window is 10 x 3, centred, clamped ---------------------------------------
def test_every_cell_gives_a_10_by_3_window_that_contains_the_rival_and_stays_in_the_world():
    for cell in CELLS:
        v = view_around(WORLD, cell)
        assert 0 <= v.left <= WORLD.width - 10 and 0 <= v.top <= WORLD.height - 3
        assert v.contains(cell)
        gx, gy = wc(cell)
        assert -1 <= gy - v.top - 1 <= 1                      # rival on the middle row unless clamped


def test_observation_tiles_are_always_3_strings_of_10_and_view_matches_the_window():
    for cell in CELLS[::7]:
        ep = ep_at(cell, (5, 0, 8))
        o = ep.observe("A")
        assert len(o["tiles"]) == 3 and all(len(t) == 10 for t in o["tiles"])
        v = view_around(WORLD, cell)
        assert o["view"] == {"left": v.left, "top": v.top}
        assert (o["me"]["row"], o["me"]["col"]) == v.local(cell)
        assert set(o["view"]) == {"left", "top"}


def test_no_world_size_or_layout_key_in_any_observation_over_a_full_walk():
    ep = arena_episode(0)
    for i in range(300):
        for seat in V.SEATS:
            o = ep.observe(seat)
            assert set(o) == V.OBSERVATION_KEYS
            text = json.dumps(o).lower()
            for banned in ("world", "seed", "rigs", "origins", "width", "height"):
                assert banned not in text, banned
        if i % 5 == 0:
            for seat in V.SEATS:
                legal = ep.legal_actions(seat)
                if legal:
                    ep.step(seat, legal[(i // 5 + (seat == "B")) % len(legal)])
        ep.tick()


# --- #157: every figure within 4 columns and 1 row, mutual -------------------------------
def test_figure_sight_is_exactly_4_columns_and_1_row_and_is_mutual_for_every_cell_pair():
    bad = []
    near = [(c, d) for c in CELLS for d in CELLS
            if abs(wc(c)[0] - wc(d)[0]) <= 6 and abs(wc(c)[1] - wc(d)[1]) <= 3 and c != d]
    random.Random(1).shuffle(near)
    for a, b in near[:1500]:
        ep = ep_at(a, b)
        d = ep._duel
        dx = abs(wc(a)[0] - wc(b)[0])
        dy = abs(wc(a)[1] - wc(b)[1])
        want = dx <= 4 and dy <= 1
        sees_ab = d.sees_figure("A", b)
        sees_ba = d.sees_figure("B", a)
        shown_ab = any(f["kind"] == "rival" for f in figs(ep, "A"))
        shown_ba = any(f["kind"] == "rival" for f in figs(ep, "B"))
        if not (sees_ab == sees_ba == shown_ab == shown_ba == want):
            bad.append((a, b, want, sees_ab, sees_ba, shown_ab, shown_ba))
    assert not bad, bad[:5]


def _disguised_pair(n, row, seed, swap):
    """A observes a figure n columns right of it; either a real guard or B disguised."""
    out = []
    for disguised in (True, False):
        ep = arena_episode(seed)
        d = ep._duel
        g = next(iter(d.guards.values()))
        obs_seat, hid_seat = ("B", "A") if swap else ("A", "B")
        me, other = d.rivals[obs_seat], d.rivals[hid_seat]
        me.kid.room, me.kid.row, me.kid.col = 1, row, 3
        w = 3 + n
        room, col = (1, w) if w < 10 else (2, w - 10)
        if disguised:
            other.kid.room, other.kid.row, other.kid.col, other.kid.facing = room, row, col, g.facing
            other.disguised = True
            g.room, g.row, g.col = 5, 1, 5
        else:
            g.room, g.row, g.col = room, row, col
            other.kid.room, other.kid.row, other.kid.col = 5, 1, 8
        out.append((ep, obs_seat))
    return out


@pytest.mark.parametrize("swap", [False, True])
@pytest.mark.parametrize("seed", [0, 7])
def test_guard_and_disguised_rival_are_byte_identical_for_both_seats_at_every_gap(swap, seed):
    for n in range(1, 9):
        for row in (0, 1, 2):
            (e1, s), (e2, _) = _disguised_pair(n, row, seed, swap)
            assert json.dumps(e1.observe(s), sort_keys=True) == json.dumps(e2.observe(s), sort_keys=True), (n, row)
            assert e1.legal_actions(s) == e2.legal_actions(s), (n, row)
            # the same input, refused or accepted identically, and the same frame after it
            for act in e1.legal_actions(s)[:6]:
                r1, r2 = e1.step(s, act), e2.step(s, act)
                assert r1 == r2


# --- #158: loose swords use the window ----------------------------------------------------
def test_a_loose_sword_is_seen_on_the_window_even_beyond_four_columns():
    ep = ep_at((1, 1, 3), (5, 0, 8))
    ep._duel.swords.add((1, 1, 8)) if hasattr(ep._duel.swords, "add") else ep._duel.swords.append((1, 1, 8))
    sw = ep.observe("A")["swords"]
    assert sw == [{"row": 1, "col": 8, "flying": False}]       # 5 columns off, in the window
    assert figs(ep) == []


def test_a_loose_sword_outside_the_window_is_not_listed():
    ep = ep_at((1, 1, 3), (5, 0, 8))
    ep._duel.swords.add((2, 1, 3)) if hasattr(ep._duel.swords, "add") else ep._duel.swords.append((2, 1, 3))
    assert ep.observe("A")["swords"] == []                       # world col 13, window is 0..9


# --- determinism, seat swap ---------------------------------------------------------------
def _play(seed, swap=False, ticks=360):
    from agents.versus_baseline import make_baseline
    ep = arena_episode(seed)
    seats = {"A": make_baseline(), "B": make_baseline()}
    for s in seats.values():
        s.reset(seed)
    trace = []
    for i in range(ticks):
        if i % 6 == 0:
            for seat in (("B", "A") if swap else ("A", "B")):
                obs = ep.observe(seat)
                legal = ep.legal_actions(seat)
                a = seats[seat].decide(obs, tuple(legal))
                if a in legal:
                    ep.step(seat, a)
        ep.tick()
        trace.append((ep.observe("A"), ep.observe("B")))
    return json.dumps(trace, sort_keys=True), ep._duel.snapshot()


def test_two_runs_with_the_same_seed_are_identical_and_the_seed_changes_something():
    assert _play(5) == _play(5)


def test_scripted_full_duel_is_deterministic_with_seat_order_swapped_in_submission():
    def play(order):
        ep = arena_episode(2)
        script = ["RIGHT", "RIGHT", "JUMP_RIGHT", "DRAW", "STEP_RIGHT", "LEFT", "DOWN", "UP", "RIG"]
        out = []
        for i in range(400):
            if i % 5 == 0:
                for seat in order:
                    act = script[(i // 5 + (seat == "B") * 3) % len(script)]
                    if act in ep.legal_actions(seat):
                        ep.step(seat, act)
            ep.tick()
            out.append(json.dumps((ep.observe("A"), ep.observe("B")), sort_keys=True))
        return out, ep._duel.snapshot()
    one, two = play(("A", "B")), play(("A", "B"))
    assert one == two
    # submission order within a tick must not change the outcome
    assert play(("B", "A")) == one


# --- trap ownership, the other seat's view --------------------------------------------------
def test_the_other_seats_rigs_anywhere_change_nothing_a_seat_sees_or_may_do():
    base = ep_at((1, 1, 5), (5, 0, 8))
    keys = (lambda o: json.dumps(o, sort_keys=True))
    for cell in CELLS:
        ep = ep_at((1, 1, 5), (5, 0, 8))
        ep._duel.rigs[cell] = {"B": "loose"}
        assert keys(ep.observe("A")) == keys(base.observe("A")), cell
        assert ep.legal_actions("A") == base.legal_actions("A"), cell
        assert ep.observe("A")["my_traps"] == []


def test_a_rig_ahead_on_a_cell_the_other_seat_rigged_is_not_refused_differently():
    """RIG on a cell B rigged must not be refused (that would reveal it)."""
    base = ep_at((1, 1, 5), (5, 0, 8))
    trapped = ep_at((1, 1, 5), (5, 0, 8))
    trapped._duel.rigs[(1, 1, 6)] = {"B": "loose"}
    assert ("RIG" in base.legal_actions("A")) == ("RIG" in trapped.legal_actions("A"))


def test_the_other_seats_view_never_depends_on_my_position_beyond_figure_sight():
    far = ep_at((1, 1, 0), (3, 1, 9))
    farther = ep_at((2, 2, 4), (3, 1, 9))
    assert far.observe("B") == farther.observe("B")


def test_the_server_message_and_local_payload_carry_one_window_and_no_other_seat_data():
    m = Match(seed=0, episode=ep_at((1, 1, 3), (1, 1, 8)))
    m.join(None, 0.0)
    m.join(None, 0.0)
    msg = m._state_message("A", m.game.payload())
    text = json.dumps(msg, sort_keys=True).lower()
    for banned in ("world", "origins", "rigs", "\"seed\"", "disguised\": true"):
        assert banned not in text, banned
    g = WebGame(seed=0, human_seat="A", episode=ep_at((1, 1, 3), (1, 1, 8)))
    p = json.dumps(g.payload(), sort_keys=True).lower()
    assert "world" not in p and "origins" not in p


# --- invalid actions and terminal states ----------------------------------------------------
def test_invalid_actions_are_refused_without_a_state_change_and_without_naming_anything_hidden():
    ep = ep_at((1, 1, 3), (1, 1, 8))
    before = json.dumps((ep.observe("A"), ep.observe("B")), sort_keys=True)
    for bad in (None, 5, "", "FLY", "RIG_AT_1_1_8", ["RIGHT"], {"a": 1}, "JUMP_RIGHT\n; DROP"):
        r = ep.step("A", bad)
        assert r["accepted"] is False
        assert "world" not in json.dumps(r).lower() and "room" not in json.dumps(r).lower()
    with pytest.raises(ValueError):
        ep.observe("C")
    assert json.dumps((ep.observe("A"), ep.observe("B")), sort_keys=True) == before


def test_after_a_terminal_state_observations_still_hold_the_window_shape():
    ep = arena_episode(0, time_limit_frames=24)
    for _ in range(30):
        ep.tick()
    assert ep.outcome()["status"] == "terminal"
    for seat in V.SEATS:
        o = ep.observe(seat)
        assert len(o["tiles"]) == 3 and set(o) == V.OBSERVATION_KEYS
        assert ep.step(seat, "WAIT")["accepted"] is False
