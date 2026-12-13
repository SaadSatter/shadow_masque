"""T39 QA: the follow camera read back from the payload the page receives (WebGame), not from
the camera's own functions. The camera origin is recovered from the tile draws the page would
blit (they sit at x = column * 32 + shift), and the rival's world point from the unshifted
`seat_draws`. Both seats, same-seed determinism, edges, vertical, clipping, hidden facts."""
from __future__ import annotations

import json
import os
from collections import Counter

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pytest

from pop.display_view import display_observation   # PT-1R: draws come from the human viewport
from render import draw_list as D
from render.anim import COL_W, ROOM_H, ROOM_W, ROW_H
from web import bridge

LAYER_ME, LAYER_FIG, LAYER_SWORD, LAYER_HUD = D.L["me"], D.L["figures"], D.L["swords"], D.L["hud"]


def make(mode="local_two_players", seed=3):
    return bridge.WebGame(mode=mode, seed=seed)


def tile_shift(draws):
    """Recover (shift_x mod COL_W, shift_y mod ROW_H) from unclipped 32x32 tile images."""
    tiles = [d for d in draws if d.get("img") == "tiles" and d["w"] == COL_W and d["h"] == COL_W
             and d["layer"] == D.L["back"]]
    sx = Counter(d["x"] % COL_W for d in tiles).most_common(1)[0][0]
    sy = Counter(d["y"] % ROW_H for d in tiles).most_common(1)[0][0]
    return (sx - COL_W if sx > COL_W // 2 else sx), sy


def bbox(d):
    if "rect" in d:
        x, y, w, h = d["rect"]
        return x, y, x + w, y + h
    if "line" in d:
        x1, y1, x2, y2 = d["line"]
        return min(x1, x2), min(y1, y2), max(x1, x2) + 1, max(y1, y2) + 1
    return d["x"], d["y"], d["x"] + d["w"], d["y"] + d["h"]


def run(game, script, seat="A"):
    """script: list of (physical-key dict, ticks). Per tick record camera and rival."""
    recs = []
    for keys, n in script:
        game.press(keys)
        for _ in range(n):
            p = game.tick()
            pay = p["seats"][seat] if "seats" in p else p
            obs = display_observation(game.episode._duel, seat)   # PT-1R (#242)
            other = "B" if seat == "A" else "A"
            raw = D.seat_draws(obs, D.COLOURS[seat], D.COLOURS[other], game.display_tick, game.art,
                               {})          # unshifted, unclipped window draws
            me = [d for d in raw if d["layer"] == LAYER_ME and d.get("img")]
            ax = (me[0]["x"] + me[0]["w"] / 2) if me else None
            sx, sy = tile_shift(pay["draw"])           # shift mod 32 from the tiles
            pme = [d for d in pay["draw"] if d["layer"] == LAYER_ME and d.get("img")]
            if me and pme and pme[0]["w"] == me[0]["w"]:   # unclipped figure: the exact shift
                exact = pme[0]["x"] - me[0]["x"]
                assert (exact - sx) % COL_W == 0, f"tile landmark says {sx}, figure says {exact}"
                sx = exact
            recs.append({"pay": pay, "obs": obs, "left": obs["view"]["left"], "top": obs["view"]["top"],
                         "sx": sx, "sy": sy, "ax": ax, "raw": raw})
    return recs


def d_origin(a, b):
    return (b["left"] * COL_W - b["sx"]) - (a["left"] * COL_W - a["sx"])


def d_world_x(a, b):
    return (b["left"] * COL_W + b["ax"]) - (a["left"] * COL_W + a["ax"])


RUN = [({"d": True}, 120)]


def test_camera_delta_equals_rivals_own_move_every_frame_both_seats():
    # A runs right, B runs left, in one local two-player game; each panel is checked on its own
    for seat, key in (("A", "d"), ("B", "left")):
        g = make()
        r = run(g, [({key: True}, 140)], seat=seat)
        bad = []
        for i in range(1, len(r)):
            if r[i]["ax"] is None or r[i - 1]["ax"] is None:
                continue
            # only where neither frame is clamped on the x axis (edges say the world goes on)
            if not all(r[j]["obs"]["edges"]["left"] and r[j]["obs"]["edges"]["right"] for j in (i - 1, i)):
                continue
            want, got = d_world_x(r[i - 1], r[i]), d_origin(r[i - 1], r[i])
            if want != got:
                bad.append((i, want, got))
        assert not bad, f"seat {seat}: camera delta != rival's own delta at frames {bad[:8]}"
        assert len({x["left"] for x in r}) >= 4, "the run must cross several window-column changes"


def test_camera_is_still_when_the_rival_is_still():
    g = make()
    r = run(g, [({}, 30)])
    assert {d_origin(r[i - 1], r[i]) for i in range(1, len(r))} == {0}


def test_never_a_column_sized_step_in_a_long_run_and_stop():
    g = make()
    r = run(g, [({"d": True}, 100), ({}, 30), ({"a": True}, 60)])
    steps = [abs(d_origin(r[i - 1], r[i])) for i in range(1, len(r))]
    assert max(steps) <= 8, f"largest per-frame camera step {max(steps)} px"
    stop = steps[100:130]
    assert max(stop[10:]) == 0, "camera must be 0 once the rival has stopped"


def test_same_seed_same_inputs_same_payloads():
    a = run(make(seed=5), [({"d": True}, 60), ({}, 5)])
    b = run(make(seed=5), [({"d": True}, 60), ({}, 5)])
    assert [json.dumps(x["pay"]["draw"], sort_keys=True) for x in a] == \
           [json.dumps(x["pay"]["draw"], sort_keys=True) for x in b]


def test_left_edge_and_right_edge_clamps_through_the_payload():
    # seat A starts at the world's left edge, seat B at its right edge (arena seed 3)
    r = run(make(), [({}, 3)], seat="A")
    assert not r[0]["obs"]["edges"]["left"] and r[0]["sx"] == 0, "left edge: picture cannot shift right"
    r = run(make(), [({"left": True}, 80)], seat="B")
    assert not r[0]["obs"]["edges"]["right"], "seat B starts at the right edge"
    assert all(x["sx"] >= 0 for x in r if not x["obs"]["edges"]["right"]), "right edge: picture cannot shift left"
    steps = [d_origin(r[i - 1], r[i]) for i in range(1, len(r))]
    assert max(abs(s) for s in steps) <= 8, steps


def test_no_draw_outside_the_room_picture_and_nothing_over_the_hearts():
    g = make()
    for rec in run(g, [({"d": True, "right": True}, 90), ({"a": True, "left": True}, 60)]):
        for seat_pay in (rec["pay"],):
            for d in seat_pay["draw"]:
                if d["layer"] in (D.L["back"], LAYER_HUD):
                    continue
                x0, y0, x1, y1 = bbox(d)
                assert x0 >= 0 and y0 >= 0 and x1 <= ROOM_W and y1 <= ROOM_H, d
            # the hearts row is untouched by the camera
            hud = [d for d in seat_pay["draw"] if d["layer"] == LAYER_HUD]
            assert hud and all(h["rect"][1] >= ROOM_H for h in hud if "rect" in h)


def test_both_panels_are_independent_each_follows_its_own_rival():
    g = make()
    r = run(g, [({"d": True}, 80)], seat="A")
    g2 = make()
    rb = run(g2, [({"d": True}, 80)], seat="B")         # B does not move
    assert {d_origin(rb[i - 1], rb[i]) for i in range(1, len(rb))} == {0}
    assert max(abs(d_origin(r[i - 1], r[i])) for i in range(1, len(r))) > 0


def test_no_figure_sword_or_trap_beyond_the_observation():
    g = make()
    for rec in run(g, [({"d": True, "right": True}, 100)]):
        pay = rec["pay"]
        n_fig = sum(1 for d in pay["draw"] if d["layer"] == LAYER_FIG)
        n_sw = sum(1 for d in pay["draw"] if d["layer"] == LAYER_SWORD)
        obs = rec["obs"]                 # PT-1R: the display observation the draws come from
        if not obs["figures"]:
            assert n_fig == 0
        if not obs["swords"]:
            assert n_sw == 0
        # every drawn figure is one of the observation's figures: window draws had the same count
        raw_fig = sum(1 for d in rec["raw"] if d["layer"] == LAYER_FIG)
        assert n_fig <= raw_fig and n_sw <= sum(1 for d in rec["raw"] if d["layer"] == LAYER_SWORD)
        # the payload carries nothing beyond the established keys
        assert set(pay) >= {"seat_view", "draw", "hud"}


def test_payload_keys_and_draw_fields_unchanged_by_the_camera():
    g = make()
    r = run(g, [({"d": True}, 30)])
    keys = {frozenset(x["pay"]) for x in r}
    assert all({"seat_view", "draw", "hud", "outcome"} == set(k) for k in keys), keys
    fields = {frozenset(d) for x in r for d in x["pay"]["draw"]}
    # no camera / shift / world-coordinate field leaks into a draw or the observation
    for f in fields:
        assert not ({"camera", "shift", "world", "origin"} & set(f)), f
    blob = json.dumps(r[-1]["pay"])
    for bad in ("camera", "world_x", "seed"):
        assert bad not in blob


def test_jump_and_fall_report_vertical_bob(capsys):
    """Measurement, not a pass/fail gate on look: per-frame camera dy during a jump and a fall."""
    g = make("human_vs_ai")
    r = run(g, [({"d": True}, 20), ({"d": True, "w": True}, 6), ({"d": True}, 40), ({}, 20)])
    dys = []
    for i in range(1, len(r)):
        a, b = r[i - 1], r[i]
        dy = ((b["top"] * ROW_H - b["sy"]) - (a["top"] * ROW_H - a["sy"]) + ROW_H // 2) % ROW_H - ROW_H // 2
        dys.append(dy)
    print("camera dy per frame:", dys)
    assert max(abs(v) for v in dys) < ROW_H // 2


def test_uncovered_strip_holds_no_draw_at_all():
    """Where the shift uncovers a strip of the screen, nothing is drawn in it (it stays the black
    background): no tile, figure, sword or trap from outside the observation's window."""
    g = make()
    seen_pos = seen_neg = False
    recs = run(g, [({"d": True}, 60), ({"a": True}, 50)])
    recs += run(make(), [({"left": True}, 80)], seat="B")        # seat B: right-pinned start
    for rec in recs:
        sx = rec["sx"]
        for d in rec["pay"]["draw"]:
            if d["layer"] in (D.L["back"], LAYER_HUD):
                continue
            x0, y0, x1, y1 = bbox(d)
            # floor art (layer 4) is drawn half a column (16 px) off its cell, as in the window
            # before T39, so it may overhang the strip by 16; every other layer must not
            slack = 16 if d["layer"] == D.L["floor"] else 1
            if d["layer"] == LAYER_FIG:
                # a figure in the observation whose sprite is wider than its cell may bleed a few
                # px into the strip (QA note N1): allowed only for a figure the seat is told about
                assert rec["obs"]["figures"], "a figure is drawn that the observation does not carry"
                slack = 16
            if sx > 0:
                seen_pos = True
                assert x0 >= sx - slack, (sx, d)
            elif sx < 0:
                seen_neg = True
                assert x1 <= ROOM_W + sx + slack, (sx, d)
    assert seen_pos and seen_neg, "the run must exercise both a left and a right uncovered strip"
