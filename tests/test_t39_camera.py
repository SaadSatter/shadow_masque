"""T39 (decision #173): the smooth follow camera. Display only.

Every frame the picture is shifted so the seat's own rival is drawn at the spot a
resting rival has in an unclamped window (4 columns from the left, the middle row),
whatever fraction of a cell it has moved. The shift is a function of that one seat's
observation (its own window, its own rival's drawn point and the `edges` flags it already
carries): the camera moves exactly as the rival is drawn to move, and an edge stops it.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import re

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from pop import versus as V
from pop.display_view import display_observation   # PT-1R: the camera follows the human viewport
from pop.versus import arena_episode
from render import draw_list as D
from render.anim import COL_W, ROOM_H, ROOM_W, ROW_H, stand_point
from web import bridge

ART = bridge.load_art()
ROOT = pathlib.Path(__file__).resolve().parent.parent


def hold(ep, seat, key):
    if key in ep.legal_actions(seat):
        ep.step(seat, key)
    else:
        ep.release(seat)


def trace(frames, key="RIGHT", seed=3, seat="A", setup=None):
    """Per frame: window left/top, the rival's drawn point in the world, and the camera's
    origin in the world (window origin minus the picture's shift)."""
    ep = arena_episode(seed)
    if setup:
        setup(ep)
    cache: dict = {}
    out = []
    for _ in range(frames):
        hold(ep, seat, key(_) if callable(key) else key)
        ep.tick()
        obs = display_observation(ep._duel, seat)
        ax, ay = D.me_anchor(obs, ART["sprites"], cache)
        dx, dy = D.follow_shift(obs, (ax, ay))
        left, top = obs["view"]["left"], obs["view"]["top"]
        out.append({"obs": obs, "wx": left * COL_W + ax, "wy": top * ROW_H + ay,
                    "cx": left * COL_W - dx, "cy": top * ROW_H - dy,
                    "dx": dx, "dy": dy})
    return out


def test_camera_never_steps_further_than_the_rival_is_drawn_to_move_across_seams():
    t = trace(130)                    # run right from the West Cells through the Gatehouse
    seams = [i for i in range(1, len(t)) if t[i]["obs"]["view"]["left"] != t[i - 1]["obs"]["view"]["left"]]
    assert len(seams) >= 4            # the old window origin moved a column at least four times
    for i in range(1, len(t)):
        rival = abs(t[i]["wx"] - t[i - 1]["wx"])
        cam = abs(t[i]["cx"] - t[i - 1]["cx"])
        assert cam <= rival + 1e-9, (i, cam, rival)


def test_camera_moves_every_frame_the_rival_moves_with_no_easing_lag():
    t = trace(130)
    moving = [i for i in range(40, 100) if abs(t[i]["wx"] - t[i - 1]["wx"]) > 0]
    assert len(moving) > 40
    for i in moving:
        assert abs(abs(t[i]["cx"] - t[i - 1]["cx"]) - abs(t[i]["wx"] - t[i - 1]["wx"])) < 1e-9


def test_rival_stays_where_a_resting_rival_is_drawn_while_the_window_follows():
    t = trace(130)
    sx, sy = stand_point(1, 5)       # PT-1R: 5 columns left of the rival (11 columns)
    for f in t[40:100]:              # mid run, window neither at the world's edge nor changing rows
        assert abs((f["wx"] - f["cx"]) - sx) < 1e-9
        assert f["obs"]["edges"] == {"left": True, "right": True}


def test_no_shift_for_a_resting_rival_in_an_unclamped_window():
    t = trace(60, key=None)
    assert all(f["dx"] == 0 and f["dy"] == 0 for f in t[-5:])


def test_edge_clamp_the_picture_never_slides_past_the_worlds_left_edge():
    # At the start the window is clamped at the world's left edge (edges.left False):
    # the rival walks to the right of its resting spot without the picture moving left of it
    # on the world's own side. The picture only shifts when it can reveal the window's own
    # tiles; it never shifts right (which would show before the world's first column).
    t = trace(12)
    for f in t:
        if not f["obs"]["edges"]["left"]:
            assert f["dx"] <= 0
            assert f["cx"] >= 0           # camera origin never before the world's left edge


def test_edge_clamp_right_edge_and_top_edge():
    # Walk to the world's right end of its row, then the camera is pinned (no shift).
    ep = arena_episode(3)
    obs = display_observation(ep._duel, "A")
    clamped = dict(obs, edges={"left": True, "right": False})
    sx, sy = stand_point(1, 5)
    assert D.follow_shift(clamped, (sx + 20, sy))[0] == 0     # right edge: never reveals past it
    assert D.follow_shift(clamped, (sx - 20, sy))[0] == 20    # (it may still follow back left)
    both = dict(obs, edges={"left": False, "right": True})     # left edge pinned
    assert D.follow_shift(both, (sx - 20, sy))[0] == 0
    assert D.follow_shift(both, (sx + 20, sy))[0] == -20      # can reveal the right side
    top = dict(obs, view={"left": 0, "top": 0})
    assert D.follow_shift(top, (sx, sy + 30))[1] == -30
    assert D.follow_shift(top, (sx, sy - 30))[1] == 0
    bottom = dict(obs, me=dict(obs["me"], row=2))
    assert D.follow_shift(bottom, (sx, sy + 30))[1] == 0
    assert D.follow_shift(bottom, (sx, sy - 30))[1] == 30


def test_vertical_follow_is_continuous_through_a_row_change():
    # Fall from the middle floor of the West Cells' gap to the row below.
    def key(i):
        return "RIGHT" if i < 40 else None
    t = trace(120, key=key)
    for i in range(1, len(t)):
        rival = abs(t[i]["wy"] - t[i - 1]["wy"])
        cam = abs(t[i]["cy"] - t[i - 1]["cy"])
        assert cam <= rival + 1e-9, (i, cam, rival)


def test_payload_is_the_observation_windows_own_draws_only_translated():
    ep = arena_episode(3)
    cam = D.FollowCamera()
    for i in range(40):
        hold(ep, "A", "RIGHT")
        ep.tick()
        obs = ep.observe("A")
        base = D.seat_draws(obs, "indigo", "crimson", i, ART, {})
        p = D.seat_payload(obs, "indigo", "crimson", i, ART, {}, cam)
        shift = D.follow_shift(obs, D.me_anchor(obs, ART["sprites"], {}))
        assert p["draw"] == D.follow_draws(base, *shift)
        assert p["seat_view"] == obs
        # only the observation's own figures are drawn: never more figure draws than unshifted
        count = lambda draws, name: sum(1 for d in draws if d["layer"] == D.L[name])
        assert count(p["draw"], "figures") <= count(base, "figures")
        assert count(p["draw"], "me") == count(base, "me") or count(p["draw"], "me") == 0


def test_nothing_is_drawn_outside_the_room_picture_except_the_hud():
    ep = arena_episode(3)
    cam = D.FollowCamera()
    for i in range(50):
        hold(ep, "A", "RIGHT")
        ep.tick()
        obs = ep.observe("A")
        for d in D.seat_payload(obs, "indigo", "crimson", i, ART, {}, cam)["draw"]:
            if D.fixed_draw(d):
                continue
            if "rect" in d:
                x, y, w, h = d["rect"]
            elif "line" in d:
                x1, y1, x2, y2 = d["line"]
                x, y, w, h = min(x1, x2), min(y1, y2), abs(x2 - x1) + 1, abs(y2 - y1) + 1
            else:
                if d["rot"]:
                    continue                    # a turning figure: whole-figure cull only
                x, y, w, h = d["x"], d["y"], d["w"], d["h"]
            assert x >= 0 and y >= 0 and x + w <= ROOM_W and y + h <= ROOM_H, d


def test_clip_keeps_the_visible_part_of_an_image_in_step_with_the_picture():
    img = {"layer": 3, "img": "tiles", "src": [0, 0, 32, 32], "x": -10, "y": 5, "w": 32, "h": 32,
           "flip": False, "tint": None, "rot": 0.0, "ox": 0, "oy": 0}
    (out,) = D.clip_draws([img], ROOM_W, ROOM_H)
    assert out["x"] == 0 and out["w"] == 22 and out["src"] == [10, 0, 22, 32]
    flipped = dict(img, flip=True)
    (out,) = D.clip_draws([flipped], ROOM_W, ROOM_H)
    assert out["x"] == 0 and out["w"] == 22 and out["src"] == [0, 0, 22, 32]
    assert D.clip_draws([dict(img, x=-40)], ROOM_W, ROOM_H) == []


def test_hosted_and_online_path_use_the_same_camera_as_the_bridge():
    g = bridge.WebGame(mode="human_vs_ai", seed=3, human_seat="A",
                       rival=bridge.IdleRival(), art=bridge.load_art())
    assert all(isinstance(c, D.FollowCamera) for c in g._scrollers.values())
    g.press({"d": True})
    for _ in range(40):
        p = json.loads(g.tick_json())
        obs = g.episode.observe("A")
        expect = D.seat_payload(obs, "indigo", "crimson", g.display_tick, g.art,
                                cache=None, scroller=g._scrollers["A"],
                                display=display_observation(g.episode._duel, "A"))
        expect = D.with_opponent_hearts(expect, D.episode_hearts(g.episode, "B"))   # PT-3 (#227)
        assert p["draw"] == json.loads(json.dumps(expect["draw"]))
    # the online server's match runs this same WebGame: it adds no camera of its own
    src = (ROOT / "server" / "match.py").read_text()
    assert "Scroller" not in src and "FollowCamera" not in src
    assert "WebGame" in src


def test_pygame_front_end_uses_the_follow_camera_not_the_stepped_scroller():
    src = (ROOT / "play.py").read_text()
    assert "FollowCamera" in src
    assert not re.search(r"\bScroller\(", src)
    assert "follow_shift" in src or "FollowCamera" in src


def test_camera_shift_is_a_pure_function_of_one_seats_observation():
    ep = arena_episode(3)
    for _ in range(25):
        hold(ep, "A", "RIGHT")
        ep.tick()
    obs = ep.observe("A")
    a = D.follow_shift(obs, (150.0, 118.0))
    ep.observe("B")
    assert D.follow_shift(json.loads(json.dumps(obs)), (150.0, 118.0)) == a
    assert math.isfinite(a[0]) and math.isfinite(a[1])
    assert V is not None
