"""PT-1R (decisions #240 to #242): the human screen shows the whole camera viewport.

11 columns, 5 either side of the own rival (clamped at the world), 3 rows. DISPLAY ONLY:
`pop/display_view.py display_observation(duel, seat)` is built beside `observe()` and read
by the three front ends for drawing; the AI seat, `observe()`, the encoder and the wire key
set keep their 10 x 3, R-V43 meaning. Saad's validation list is covered here: stationary;
both world boundaries; rivals running and jumping in and out; vertical movement; the camera
across former room boundaries; no off-screen information; AI observation identical with and
without the human view. Written before the module exists.
"""
from __future__ import annotations

import inspect
import json
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pytest

from pop import versus as V
from pop.display_view import DISPLAY_COLS, display_observation, display_view_around
from pop.versus import arena_episode
from render import draw_list as D
from render import versus_view
from render.anim import COL_W, ROOM_H, ROOM_W
from web import bridge

ART = bridge.load_art()
OBSERVER = (2, 0, 1)            # room 2, world column 11, row 0


def put(duel, seat, cell, facing=1):
    k = duel.rivals[seat].kid
    k.room, k.row, k.col = cell
    k.facing = facing


def at_world(ep, seat, gx, gy, facing=1):
    put(ep._duel, seat, ep._duel.world.cell_at(gx, gy), facing)


def hold(ep, seat, key):
    if key in ep.legal_actions(seat):
        ep.step(seat, key)
    else:
        ep.release(seat)


def rivals(obs):
    return [f for f in obs["figures"] if f["kind"] == "rival"]


# --- the numbers ----------------------------------------------------------------------
def test_eleven_columns_five_either_side_and_the_resting_spot_is_the_panel_centre():
    assert DISPLAY_COLS == 11
    assert ROOM_W == 11 * COL_W == 352 and D.SCREEN_W == 352
    assert D.REST_X == ROOM_W / 2
    ep = arena_episode(1)
    at_world(ep, "A", 15, 2)
    dobs = display_observation(ep._duel, "A")
    assert len(dobs["tiles"]) == 3 and all(len(r) == 11 for r in dobs["tiles"])
    assert dobs["me"]["col"] == 5 and dobs["view"] == {"left": 10, "top": 1}


def test_the_observation_window_is_still_ten_wide_for_the_ai_and_the_wire():
    ep = arena_episode(1)
    at_world(ep, "A", 15, 2)
    obs = ep.observe("A")
    assert all(len(r) == 10 for r in obs["tiles"]) and obs["me"]["col"] == 4
    pay = bridge.make_game("local_two_players").payload()
    assert all(len(r) == 10 for r in pay["seats"]["A"]["seat_view"]["tiles"])


# --- stationary observer: five columns each side, none beyond ----------------------------
@pytest.mark.parametrize("d", [-7, -6, -5, -4, -3, 0, 3, 4, 5, 6, 7])
def test_stationary_observer_sees_a_standing_rival_exactly_within_five_columns(d):
    ep = arena_episode(1)
    at_world(ep, "A", 15, 2)
    at_world(ep, "B", 15 + d, 2)
    ep.tick()
    figs = rivals(display_observation(ep._duel, "A"))
    if abs(d) <= 5:
        assert len(figs) == 1 and figs[0]["col"] == 5 + d and figs[0]["row"] == 1
    else:
        assert figs == []
    if abs(d) > 4:
        assert rivals(ep.observe("A")) == []           # the AI still sees 4 only (R-V43)


# --- both world boundaries ---------------------------------------------------------------
@pytest.mark.parametrize("gx, tx, seen", [(0, 10, True), (0, 11, False), (0, 5, True),
                                          (29, 19, True), (29, 18, False), (29, 24, True)])
def test_world_boundary_viewport_is_clamped_and_complete(gx, tx, seen):
    ep = arena_episode(1)
    at_world(ep, "A", gx, 2)
    at_world(ep, "B", tx, 2)
    ep.tick()
    d = display_observation(ep._duel, "A")
    assert d["view"]["left"] == (0 if gx == 0 else 19)
    assert d["edges"] == {"left": False, "right": True} if gx == 0 else \
        d["edges"] == {"left": True, "right": False}
    assert bool(rivals(d)) is seen


@pytest.mark.parametrize("gy, ty, seen", [(0, 2, True), (0, 3, False), (5, 3, True), (5, 2, False)])
def test_top_and_bottom_rows_show_everything_the_camera_shows(gy, ty, seen):
    ep = arena_episode(1)
    at_world(ep, "A", 15, gy)
    at_world(ep, "B", 15, ty)
    ep.tick()
    d = display_observation(ep._duel, "A")
    assert bool(rivals(d)) is seen
    if seen:
        assert 0 <= rivals(d)[0]["row"] <= 2


# --- rivals running and jumping in and out of the viewport ---------------------------------
def _flight(b_cell, b_face, key, frames=14):
    ep = arena_episode(3)
    put(ep._duel, "A", OBSERVER, 1)
    put(ep._duel, "B", b_cell, b_face)
    for _ in range(frames):
        hold(ep, "B", key)
        ep.tick()
        yield ep, display_observation(ep._duel, "A"), ep._duel.motion("B")


def test_a_flip_into_the_viewport_is_seen_travelling_for_its_whole_arc():
    xs, seen = [], 0
    for _ep, d, move in _flight((2, 0, 8), -1, "RUN_JUMP_LEFT"):       # starts 7 columns away
        if move and move["effect"] == "flipped":
            for f in rivals(d):
                seen += 1
                xs.append(versus_view.pose(f, d["room"], {}, "k").x)
    assert seen >= 4 and max(xs) - min(xs) >= 2 * COL_W, (seen, xs)


def test_a_flip_out_of_the_viewport_is_drawn_travelling_and_nothing_after_it_leaves():
    xs = []
    for _ep, d, move in _flight((2, 0, 4), 1, "RUN_JUMP_RIGHT", 40):
        figs = rivals(d)
        if move and move["effect"] == "flipped":
            assert figs, "a flip is drawn along its whole arc"
            xs.append(versus_view.pose(figs[0], d["room"], {}, "k").x)
    assert xs and max(xs) - min(xs) >= 2 * COL_W
    assert rivals(d) == []          # B landed outside the 5-column viewport: nothing remains


def test_a_running_rival_is_seen_from_the_fifth_column_and_never_in_place():
    ep = arena_episode(3)
    put(ep._duel, "A", OBSERVER, 1)
    put(ep._duel, "B", (2, 0, 6), -1)           # 5 columns away (viewport edge)
    cols = []
    for _ in range(30):
        hold(ep, "B", "LEFT")
        ep.tick()
        cols.append([f["col"] for f in rivals(display_observation(ep._duel, "A"))])
    assert cols[0] and cols[0][0] == 10         # drawn in the last column, no shading
    assert any(c and c[0] <= 7 for c in cols)


def test_vertical_movement_stays_in_view_with_the_cameras_rows():
    ep = arena_episode(3)
    at_world(ep, "A", 15, 2)
    at_world(ep, "B", 15, 1)
    for _ in range(24):
        hold(ep, "B", "UP")
        ep.tick()
        d = display_observation(ep._duel, "A")
        assert rivals(d) and 0 <= rivals(d)[0]["row"] <= 2


# --- the camera across former room boundaries -------------------------------------------------
def test_follow_camera_is_continuous_on_the_display_view_across_room_seams():
    ep = arena_episode(3)
    cam = D.FollowCamera()
    prev, seams = None, 0
    for _ in range(130):
        hold(ep, "A", "RIGHT")
        ep.tick()
        d = display_observation(ep._duel, "A")
        ax, _ay = D.me_anchor(d, ART["sprites"], {})
        dx, _dy = cam.shift(d, ART["sprites"], {})
        world_x = d["view"]["left"] * COL_W + ax          # the rival's drawn point in the world
        cam_x = d["view"]["left"] * COL_W - dx            # the picture's left edge in the world
        if prev is not None:
            assert abs(world_x - prev[0]) <= 8 * COL_W
            assert abs(cam_x - prev[1]) <= 8 * COL_W      # no jump across a window change
            seams += d["view"]["left"] != prev[2]
        if d["edges"]["left"] and d["edges"]["right"]:
            assert abs((ax + dx) - D.REST_X) < 0.51, "an unclamped rival is held at the centre"
        prev = (world_x, cam_x, d["view"]["left"])
    assert seams >= 4


def test_world_boundary_clamp_keeps_the_picture_inside_the_world():
    ep = arena_episode(1)
    at_world(ep, "A", 0, 2)
    d = display_observation(ep._duel, "A")
    assert D.follow_shift(d, D.me_anchor(d, ART["sprites"], {}))[0] <= 0
    at_world(ep, "A", 29, 2)
    d = display_observation(ep._duel, "A")
    assert D.follow_shift(d, D.me_anchor(d, ART["sprites"], {}))[0] >= 0


# --- no off-screen information ----------------------------------------------------------------
def _draws_for(b_gx):
    g = bridge.make_game("local_two_players")
    at_world(g.episode, "A", 15, 2)
    at_world(g.episode, "B", b_gx, 2)
    return json.dumps(g._seat_payload("A")["draw"], sort_keys=True)


def test_a_rival_beyond_the_viewport_changes_nothing_on_the_wire():
    assert _draws_for(21) == _draws_for(24) == _draws_for(28)
    assert _draws_for(20) != _draws_for(21)                 # inside the viewport it is drawn


def test_no_primitive_lies_outside_the_picture():
    g = bridge.make_game("local_two_players")
    at_world(g.episode, "A", 15, 2)
    at_world(g.episode, "B", 20, 2)
    for seat in "AB":
        for d in g._seat_payload(seat)["draw"]:
            if d["layer"] == D.L["hud"]:
                continue
            if "rect" in d:
                x, y, w, h = d["rect"]
            elif "line" in d:
                x, y, w, h = d["line"][0], d["line"][1], 0, 0
            else:
                x, y, w, h = d["x"], d["y"], d["w"], d["h"]
            assert x >= 0 and y >= 0 and x + w <= ROOM_W + 1 and y + h <= ROOM_H + 1, d


def _guard_figure_keys():
    ep = arena_episode(1)
    g = next(iter(ep._duel.guards.values()))
    put(ep._duel, "A", g.cell)
    k = ep._duel.rivals["A"].kid
    k.col = max(0, k.col - 1) if k.col > 0 else k.col + 1
    figs = [f for f in display_observation(ep._duel, "A")["figures"] if f["kind"] == "guard"]
    assert figs
    return set(figs[0])


def test_a_disguised_rival_has_a_guards_keys_and_no_identity_at_every_distance():
    keys = _guard_figure_keys()
    for d in range(0, 6):
        ep = arena_episode(1)
        at_world(ep, "A", 15, 2)
        at_world(ep, "B", 15 + d, 2)
        ep._duel.rivals["B"].disguised = True
        figs = display_observation(ep._duel, "A")["figures"]
        mine = [f for f in figs if f["col"] == 5 + d]
        assert mine and mine[0]["kind"] == "guard" and set(mine[0]) == keys
        assert "disguised" not in json.dumps(figs)


def test_other_seats_traps_never_appear_in_my_display():
    ep = arena_episode(1)
    at_world(ep, "A", 15, 2)
    cell = ep._duel.world.cell_at(17, 2)
    ep._duel.rigs.setdefault(cell, {})["B"] = V.RIG_KIND
    assert display_observation(ep._duel, "A")["my_traps"] == []
    ep._duel.rigs[cell]["A"] = V.RIG_KIND
    assert display_observation(ep._duel, "A")["my_traps"] == [
        {"row": 1, "col": 7, "kind": V.RIG_KIND}]


# --- the AI is unaffected ------------------------------------------------------------------------
def _run(seed, schedule, with_display):
    ep = arena_episode(seed)
    obs_log = []
    for i in range(160):
        for seat in "AB":
            hold(ep, seat, schedule[(i // 7 + (seat == "B")) % len(schedule)])
        ep.tick()
        for seat in "AB":
            if with_display:
                display_observation(ep._duel, seat)
            obs_log.append(json.dumps(ep.observe(seat), sort_keys=True))
    return obs_log, list(ep.log), ep._duel.frames


@pytest.mark.parametrize("seed, sched", [(1, ["RIGHT", "RUN_JUMP_RIGHT", "LEFT", "UP"]),
                                         (3, ["LEFT", "RIGHT", "JUMP_RIGHT", "DOWN", "RUN_JUMP_LEFT"]),
                                         (7, ["RIGHT", "RIGHT", "UP", "LEFT"])])
def test_ai_observation_and_trace_are_identical_with_and_without_the_human_view(seed, sched):
    assert _run(seed, sched, True) == _run(seed, sched, False)


def test_the_display_view_does_not_mutate_the_duel():
    ep = arena_episode(2)
    for _ in range(30):
        hold(ep, "A", "RIGHT")
        ep.tick()
    before = repr(sorted(ep._duel.__dict__.items(), key=lambda kv: kv[0]))
    display_observation(ep._duel, "A")
    display_observation(ep._duel, "B")
    assert before == repr(sorted(ep._duel.__dict__.items(), key=lambda kv: kv[0]))


def _world_figs(obs):
    return {(f["kind"], obs["view"]["left"] + f["col"], obs["view"]["top"] + f["row"])
            for f in obs["figures"]}


@pytest.mark.parametrize("seed", [1, 2, 3, 4])
def test_everything_the_ai_view_observes_is_in_the_human_view(seed):
    ep = arena_episode(seed)
    for i in range(120):
        hold(ep, "A", ["RIGHT", "RIGHT", "UP", "LEFT"][i // 9 % 4])
        hold(ep, "B", ["LEFT", "LEFT", "JUMP_LEFT", "RIGHT"][i // 11 % 4])
        ep.tick()
        for seat in "AB":
            assert _world_figs(ep.observe(seat)) <= _world_figs(display_observation(ep._duel, seat))


def test_mirrored_seats_see_mirrored_figures():
    ep = arena_episode(1)
    at_world(ep, "A", 12, 2)
    at_world(ep, "B", 17, 2)
    a = display_observation(ep._duel, "A")
    at_world(ep, "A", 17, 2)
    at_world(ep, "B", 12, 2)
    b = display_observation(ep._duel, "B")
    assert [f["col"] for f in rivals(a)] == [f["col"] for f in rivals(b)] == [10]
    assert a["view"] == b["view"] == {"left": 7, "top": 1}


def test_clamped_viewport_one_way_pairs_are_the_known_916_of_5196():
    """Wall asymmetry O1 (#242), documented in the GDD: counted over the arena."""
    ep = arena_episode(1)
    duel = ep._duel
    w = duel.world
    cells = [(gx, gy) for gy in range(w.height) for gx in range(w.width)
             if duel.geom.tile(w.cell_at(gx, gy)) != "#"]
    seen = one_way = 0
    for a in cells:
        va = display_view_around(w, w.cell_at(*a))
        for b in cells:
            if a == b:
                continue
            ab = va.contains(w.cell_at(*b))
            ba = display_view_around(w, w.cell_at(*b)).contains(w.cell_at(*a))
            seen += ab
            one_way += ab and not ba
    assert (seen, one_way) == (5196, 916)


# --- PT-1 removed, PT-2 and PT-3 kept ------------------------------------------------------------
def test_pt1_band_and_sight_cutoff_are_gone_and_pt3_hearts_remain():
    assert not hasattr(D, "unseen_columns") and not hasattr(D, "unseen_draws")
    assert not hasattr(versus_view, "sight_edges")
    assert hasattr(D, "opponent_heart_draws") and hasattr(D, "episode_hearts")
    assert "sight" not in inspect.signature(versus_view.pose).parameters


def test_auto_fit_scale_for_the_desktop_split_screen():
    from render.layout import fit_scale
    assert fit_scale(2, 1920) == 2 and fit_scale(2, 2560) == 3 and fit_scale(1, 1920) == 3
    assert fit_scale(2, 600) == 1


def test_rule_source_map_has_the_pt1r_row():
    text = open("docs/RULE_SOURCE_MAP.md").read()
    assert "PT-1R" in text and "#242" in text
