"""PT-1-fix (#228, O1 + O4): render-only exit extrapolation and the unseen-column cue.

Everything here reads one seat's observation; none of it changes what a seat observes."""
from __future__ import annotations

import copy
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from pop.versus import arena_episode
from render import draw_list, versus_view
from render.anim import COL_W, stand_point

OBSERVER = (2, 0, 1)


def _run(b_cell, b_facing, key, frames=14, disguise=False):
    ep = arena_episode(3)
    duel = ep._duel
    for who, cell, face in (("A", OBSERVER, 1), ("B", b_cell, b_facing)):
        k = duel.rivals[who].kid
        k.room, k.row, k.col = cell
        k.facing = face
    duel.rivals["B"].disguised = disguise
    out = []
    for _ in range(frames):
        if key in ep.legal_actions("B"):
            ep.step("B", key)
        else:
            ep.release("B")
        ep.tick()
        out.append(ep.observe("A"))
    return out


def _xs(observations):
    """(drawn x or None if cut off, figure, obs) for every observed flip frame."""
    out = []
    for obs in observations:
        for f in obs["figures"]:
            m = f["motion"]
            if f["kind"] != "guard" and m and m["effect"] == "flipped":
                p = versus_view.pose(f, obs["room"], {}, "t", versus_view.sight_edges(obs))
                out.append((None if p is None else p.x, f, obs))
    return out


def test_exit_flight_travels_right_and_never_backwards():
    xs = [x for x, _f, _o in _xs(_run((2, 0, 2), 1, "RUN_JUMP_RIGHT")) if x is not None]
    assert len(xs) >= 3
    assert xs == sorted(xs) and xs[-1] - xs[0] >= COL_W


def test_exit_flight_travels_left_and_never_forwards():
    # B flips left from the east edge of A's window; while it is drawn it moves west.
    seen = _xs(_run((2, 0, 8), -1, "RUN_JUMP_LEFT"))
    xs = [x for x, f, _o in seen if x is not None and f["motion"]["to"] is None]
    assert xs == sorted(xs, reverse=True)


def test_exit_flight_is_cut_at_the_sight_edge_and_then_not_drawn():
    seen = _xs(_run((2, 0, 2), 1, "RUN_JUMP_RIGHT"))
    drawn = [x for x, _f, _o in seen if x is not None]
    assert drawn and len(drawn) < len(seen), "it must leave the picture before the landing"
    obs = seen[0][2]
    last_col_right_edge = (versus_view.sight_edges(obs)[1] + 1) * COL_W
    assert all(x < last_col_right_edge for x in drawn)
    flags = [x is None for x, _f, _o in seen]
    assert flags == sorted(flags)          # once cut off it stays cut off


def test_exit_flight_does_not_overshoot_its_span():
    seen = _xs(_run((2, 0, 2), 1, "RUN_JUMP_RIGHT"))
    start_col = seen[0][1]["col"]
    end = stand_point(0, start_col + 5)[0]               # a running flip crosses 5 cells
    assert all(x <= end for x, _f, _o in seen if x is not None)


def test_pose_without_sight_is_unchanged():
    """Callers that give no sight edges (the old call) still draw the old picture."""
    for obs in _run((2, 0, 2), 1, "RUN_JUMP_RIGHT"):
        for f in obs["figures"]:
            if f["motion"] and f["motion"]["effect"] == "flipped":
                a = versus_view.pose(f, obs["room"], {}, "t")
                assert a.x == stand_point(f["row"], f["col"])[0]


def test_disguised_rival_is_drawn_like_the_undisguised_one_and_masked_moves_stay_put():
    """R-V25: the extrapolation reads only observed fields, so a disguised rival (shown
    as a guard, same fields) travels exactly as the plain rival does, and a move the
    observation masks (motion None) is drawn standing, with or without sight edges."""
    plain = [x for x, _f, _o in _xs(_run((2, 0, 2), 1, "RUN_JUMP_RIGHT"))]
    disg = []
    for obs in _run((2, 0, 2), 1, "RUN_JUMP_RIGHT", disguise=True):
        for f in obs["figures"]:
            assert f["kind"] == "guard"
            if f["motion"] and f["motion"]["effect"] == "flipped":
                p = versus_view.pose(f, obs["room"], {}, "t", versus_view.sight_edges(obs))
                disg.append(None if p is None else p.x)
    assert disg == plain
    masked = {"kind": "guard", "row": 0, "col": 6, "facing": "right", "posture": "standing",
              "stance": None, "armed": False, "motion": None}
    assert (versus_view.pose(masked, "r", {}, "t", (0, 8))
            == versus_view.pose(masked, "r", {}, "t"))


def test_observation_trace_is_identical_and_not_mutated_by_drawing():
    plain = _run((2, 0, 2), 1, "RUN_JUMP_RIGHT")
    assert plain == _run((2, 0, 2), 1, "RUN_JUMP_RIGHT")
    for obs in plain:
        before = copy.deepcopy(obs)
        draw_list.unseen_draws(obs)
        _xs([obs])
        assert obs == before


def test_unseen_column_is_the_fifth_to_the_right_and_reveals_nothing():
    obs = _run((2, 0, 9), -1, "WAIT", frames=2)[-1]
    c = obs["me"]["col"]
    cols = draw_list.unseen_columns(obs)
    assert c + 5 in cols and c + 4 not in cols
    draws = draw_list.unseen_draws(obs)
    assert len(draws) == len(cols)
    assert all(d["color"].startswith("#000000") and len(d["color"]) == 9
               and d["rect"][2] == COL_W for d in draws)
    # a function of the seat's own column alone: moving the rival changes nothing
    other = _run((2, 0, 6), -1, "WAIT", frames=2)[-1]
    assert draw_list.unseen_draws(other) == draws


def test_pin_stealth_rule_unchanged_for_idle_rival():
    for obs in _run((2, 0, 7), -1, "WAIT", frames=6):
        assert obs["figures"] == []
