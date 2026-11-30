"""T28: the scrolling view window over the joined arena (decisions #108 to #111).

A seat sees a 10 x 3 window centred on its own rival, clamped at the world edges,
instead of its own room. One predicate (`Duel.sees`) decides what every seat-facing
output shows. These tests were written before the engine change.
"""

from __future__ import annotations

import copy
import json

from pop import arena
from pop import versus as V
from pop.versus import VersusEpisode

ROOMS = arena.ROOMS


def episode(a=(1, 1, 5, +1), b=(3, 2, 7, -1), posts=None, seed=0) -> VersusEpisode:
    return VersusEpisode(arena.situation("A"), dict(arena.STARTS, A=a, B=b), seed,
                         guard_posts=posts)


def run(ep, n):
    for _ in range(n):
        ep.tick()


def figs(ep, seat="A"):
    return ep.observe(seat)["figures"]


# --- the world grid and the window ---------------------------------------------------
def test_world_places_the_six_rooms_on_a_3x2_grid():
    from pop.window import build_world
    w = build_world(arena.LINKS)
    assert (w.width, w.height) == (30, 6)
    assert dict(w.origins) == {1: (0, 0), 2: (10, 0), 3: (20, 0),
                               4: (0, 3), 6: (10, 3), 5: (20, 3)}


def test_the_window_is_10_columns_by_3_rows_centred_on_the_own_rival_and_clamped():
    from pop.window import build_world, view_around
    w = build_world(arena.LINKS)
    v = view_around(w, (2, 1, 5))                      # world (15, 1)
    assert (v.left, v.top) == (11, 0)                  # 4 left of it, 5 right of it
    assert (view_around(w, (1, 0, 0)).left, view_around(w, (1, 0, 0)).top) == (0, 0)
    assert (view_around(w, (5, 2, 9)).left, view_around(w, (5, 2, 9)).top) == (20, 3)
    assert view_around(w, (6, 0, 4)).top == 2          # rows 2..4: the middle of the shaft


def test_observed_tiles_are_the_windows_tiles_across_the_room_below():
    ep = episode(a=(1, 2, 3, +1))                      # world (3, 2): rows 1..3
    obs = ep.observe("A")
    assert obs["tiles"] == [ROOMS[1][1], ROOMS[1][2], ROOMS[4][0]]
    assert all(len(r) == 10 for r in obs["tiles"])
    assert (obs["me"]["row"], obs["me"]["col"]) == (1, 3)      # window-relative
    assert obs["view"] == {"left": 0, "top": 1}


def test_the_window_scrolls_across_a_doorway():
    ep = episode(a=(1, 1, 9, +1))                      # world (9, 1): columns 5..14
    obs = ep.observe("A")
    assert obs["tiles"][0] == ROOMS[1][0][5:] + ROOMS[2][0][:5]
    assert obs["me"]["col"] == 4


def test_the_observation_keys_are_the_approved_set_plus_the_scroll_origin():
    assert "view" in V.OBSERVATION_KEYS
    assert set(episode().observe("A")) == V.OBSERVATION_KEYS


def test_the_window_depends_only_on_the_own_rival():
    ep, other = episode(), episode(b=(5, 0, 1, +1))
    for k in ("tiles", "view", "edges"):
        assert ep.observe("A")[k] == other.observe("A")[k]


# --- one predicate: figures, swords, rigs, meters ---------------------------------------
def test_a_rival_in_the_next_room_is_seen_inside_the_window_and_not_outside_it():
    # T28-QA (#157, #159): was 4 left / 5 right; now a figure is seen only within 4 columns.
    # A at world (6, 1): window 2..11; B at 10 is 4 away (window col 8); B at 11 is 5 away: unseen.
    inside = episode(a=(1, 1, 6, +1), b=(2, 1, 0, -1))
    outside = episode(a=(1, 1, 6, +1), b=(2, 1, 1, -1))
    assert [f["col"] for f in figs(inside)] == [8]     # window-relative
    assert figs(outside) == []


def test_a_rival_a_row_down_in_the_room_below_is_seen_only_inside_the_rows():
    near = episode(a=(1, 2, 3, +1), b=(4, 0, 5, -1))   # world row 3: inside rows 1..3
    far = episode(a=(1, 2, 3, +1), b=(4, 1, 5, -1))    # world row 4: outside
    assert len(figs(near)) == 1 and figs(far) == []


def test_nothing_outside_the_window_changes_what_a_seat_observes():
    base = episode(b=(2, 1, 5, -1))                    # one column outside
    for far in ((2, 1, 8, +1), (3, 0, 0, -1), (5, 2, 9, +1), (6, 1, 3, -1)):
        moved = episode(b=far)
        assert moved.observe("A") == base.observe("A")
        assert moved.legal_actions("A") == base.legal_actions("A")


def test_swords_rigs_and_guard_meters_follow_the_same_window():
    posts = {"watch": (2, 0, (1, 1), -1)}               # world (11, 0)
    ep = episode(a=(1, 0, 9, +1), posts=posts)           # window 5..14
    d = ep._duel
    d.swords.append((2, 0, 2))                           # world 12: inside
    d.swords.append((2, 0, 7))                           # world 17: outside
    d.rigs[(2, 0, 3)] = {"A": "loose"}                   # inside
    d.rigs[(2, 0, 8)] = {"A": "loose"}                   # outside
    d.suspicion[("watch", "A")] = 40
    obs = ep.observe("A")
    assert obs["swords"] == [{"row": 0, "col": 7, "flying": False}]
    assert obs["my_traps"] == [{"row": 0, "col": 8, "kind": "loose"}]
    assert obs["suspicion"] == [{"row": 0, "col": 6, "level": 40}]
    far = episode(a=(1, 0, 2, +1), posts=posts)          # window 0..9: all outside
    far._duel.swords.append((2, 0, 2))
    far._duel.rigs[(2, 0, 3)] = {"A": "loose"}
    far._duel.suspicion[("watch", "A")] = 40
    o = far.observe("A")
    assert o["swords"] == [] and o["my_traps"] == [] and o["suspicion"] == []
    assert far.observe("B")["my_traps"] == []


def test_a_guard_is_seen_across_the_doorway_inside_the_window():
    posts = {"watch": (2, 0, (1, 1), -1)}
    ep = episode(a=(1, 0, 9, +1), posts=posts)
    assert [(f["kind"], f["col"]) for f in figs(ep)] == [("guard", 6)]
    assert figs(episode(a=(1, 0, 2, +1), posts=posts)) == []


# --- legal actions use the window ------------------------------------------------------
def test_rig_needs_the_floor_it_would_fall_to_to_be_inside_the_window():
    # Rival on the bottom row of room 1: the room below is now visible in the window.
    seen = episode(a=(1, 2, 3, +1))                      # ahead (1,2,4); room 4 row 0 col 4 is floor
    assert "RIG" in seen.legal_actions("A")
    hidden = episode(a=(1, 2, 3, +1))
    hidden._duel.geom.set_tile((4, 0, 4), ".")           # air there; the floor is a row further down
    hidden._duel.geom.set_tile((4, 1, 4), "_")
    assert "RIG" not in hidden.legal_actions("A")


# --- a body in the window blocks, one outside does not --------------------------------
def test_a_rival_in_the_next_room_inside_the_window_stops_a_move_into_its_cell():
    ep = episode(a=(1, 1, 9, +1), b=(2, 1, 0, -1))
    ep.step("A", "RIGHT")
    run(ep, 12)
    k = ep._duel.rivals["A"].kid
    assert k.room == 1                                   # did not step through B


# --- R-V25: a disguised rival and a guard look the same at the window edge --------------
def test_a_disguised_rival_stepping_out_of_the_window_is_shown_as_a_guard_would_be():
    # T28-QA (#157, #159): A at world 6 (was 5): B at 10 is 4 away; 11 is 5 away, out of sight.
    ep = episode(a=(1, 0, 6, +1), b=(2, 0, 0, +1))
    r = ep._duel.rivals["B"]
    r.disguised, r.sword, r.stance = True, "sheathed", None
    # B steps right to world 11, out of sight: a guard's step would show `to: None`.
    ep.step("B", "STEP_RIGHT")
    run(ep, 1)
    f = figs(ep)[0]
    assert f["kind"] == "guard"
    assert f["motion"] is not None and f["motion"]["to"] is None   # ends outside, like a guard's


# --- leaks at the window edge ------------------------------------------------------------
def test_a_rival_is_seen_only_on_arriving_inside_the_window():
    # T28-QA (#157, #159): A at world 6; B at 11 is 5 away (unseen), at 10 is 4 away (seen).
    ep = episode(a=(1, 1, 6, +1), b=(2, 1, 1, -1))
    quiet = episode(a=(1, 1, 6, +1), b=(5, 2, 9, -1))
    assert ep.observe("A") == quiet.observe("A")
    ep.step("B", "LEFT")
    run(ep, 3)                                           # mid-run: still on its old cell
    assert figs(ep) == []
    run(ep, 2)                                           # arrived at world 10
    assert [f["col"] for f in figs(ep)] == [8]


def test_the_seat_payload_carries_only_the_window():
    from web.bridge import WebGame
    g = WebGame(seed=0, human_seat="A")
    d = g.episode._duel
    d.geom.set_tile((3, 2, 5), "E")                      # a marker far outside A's window
    d.geom.set_tile((1, 1, 3), "E")                      # inside it
    p = g.payload()
    tiles = p["seat_view"]["tiles"]
    assert len(tiles) == 3 and all(len(r) == 10 for r in tiles)
    assert sum(r.count("E") for r in tiles) == 1
    text = json.dumps(p)
    assert "width" not in text and "world" not in text
    assert set(p["seat_view"]) == V.OBSERVATION_KEYS


def test_the_server_message_is_one_seats_window_only():
    from server.match import Match
    m = Match()
    m.join(None, 0.0)
    m.join(None, 0.0)
    m.episode._duel.geom.set_tile((3, 2, 5), "E")
    msg = m._state_message("A", m.game.payload())
    assert sum(r.count("E") for r in msg["seat_view"]["tiles"]) == 0
    msg_b = m._state_message("B", m.game.payload())          # inside B's own window
    assert sum(r.count("E") for r in msg_b["seat_view"]["tiles"]) == 1


# --- determinism ----------------------------------------------------------------------------
def test_same_seed_and_inputs_give_identical_traces():
    def play(seed):
        ep = episode(a=arena.STARTS["A"], b=arena.STARTS["B"], seed=seed,
                     posts=arena.GUARD_POSTS)
        seen = []
        script = ["RIGHT", "RIGHT", "JUMP_RIGHT", "DRAW", "STEP_RIGHT", "LEFT", "DOWN", "UP"]
        for i in range(240):
            if i % 6 == 0:
                for seat, act in (("A", script[(i // 6) % len(script)]),
                                  ("B", script[(i // 6 + 3) % len(script)])):
                    if act in ep.legal_actions(seat):
                        ep.step(seat, act)
            ep.tick()
            seen.append((ep.observe("A"), ep.observe("B")))
        return seen, ep._duel.snapshot()
    assert play(3) == play(3)


# --- the encoder and the baseline run on the window -------------------------------------------
def test_the_baseline_and_the_encoder_run_a_duel_on_the_window():
    from agents.rl.encoder import Encoder, N_FEATURES
    from agents.versus_baseline import make_baseline
    ep = episode(a=arena.STARTS["A"], b=arena.STARTS["B"], posts=arena.GUARD_POSTS)
    ctl, enc = make_baseline(), Encoder()
    for i in range(300):
        if i % 6 == 0:
            for seat in V.SEATS:
                legal = tuple(ep.legal_actions(seat))
                act = ctl.decide(ep.observe(seat), legal) if seat == "B" else None
                if act and act in legal:
                    ep.step(seat, act)
            x = enc.encode(ep.observe("A"), tuple(ep.legal_actions("A")))
            assert len(x) == N_FEATURES
        ep.tick()


# --- the scrolling display (render/draw_list.py), display only ---------------------------------------
def test_the_scroller_eases_a_window_shift_to_zero():
    from render.draw_list import Scroller
    s = Scroller()
    assert s.offset({"left": 0, "top": 0}) == (0.0, 0.0)
    dx, dy = s.offset({"left": 1, "top": 0})
    assert 0 < dx < 32 and dy == 0                       # content still near its old spot
    for _ in range(20):
        dx, dy = s.offset({"left": 1, "top": 0})
    assert (dx, dy) == (0.0, 0.0)


def test_shifted_draws_never_move_the_background_or_hud_and_stay_one_cell_wide():
    from render.draw_list import L
    from render.draw_list import shift_draws
    draws = [{"layer": L["back"], "rect": [0, 0, 320, 200], "color": "#000000"},
             {"layer": L["walls"], "rect": [10, 10, 5, 5], "color": "#111111"},
             {"layer": L["figures"], "img": "x", "x": 4, "y": 6, "w": 8, "h": 8},
             {"layer": L["swords"], "line": [1, 2, 3, 4], "color": "#ffffff"},
             {"layer": L["hud"], "rect": [2, 190, 4, 4], "color": "#ff0000"}]
    out = shift_draws(draws, 7, 0)
    assert out[0] == draws[0] and out[4] == draws[4]
    assert out[1]["rect"] == [17, 10, 5, 5] and out[2]["x"] == 11
    assert out[3]["line"] == [8, 2, 10, 4]
    assert draws[1]["rect"] == [10, 10, 5, 5]            # the input is untouched
