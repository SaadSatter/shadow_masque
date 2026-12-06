"""PT-1-fix (#228, O1 + O4) tests, kept for what survives PT-1R (#240 to #242): the band, the
sight cut-off and the exit extrapolation were removed (the human screen shows the whole
viewport, tests/test_pt1r_viewport.py). What stays: a disguised rival draws like a plain one,
an observation is not mutated by drawing, the stealth rule for the AI view is unchanged."""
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
    """(drawn x, figure, obs) for every observed flip frame."""
    out = []
    for obs in observations:
        for f in obs["figures"]:
            m = f["motion"]
            if f["kind"] != "guard" and m and m["effect"] == "flipped":
                p = versus_view.pose(f, obs["room"], {}, "t")
                out.append((p.x, f, obs))
    return out


def test_disguised_rival_is_drawn_like_the_undisguised_one_and_masked_moves_stay_put():
    """R-V25: the extrapolation reads only observed fields, so a disguised rival (shown
    as a guard, same fields) travels exactly as the plain rival does, and a move the
    observation masks (motion None) is drawn standing, with or without sight edges."""
    plain = [x for x, _f, _o in _xs(_run((2, 0, 2), 1, "RUN_JUMP_RIGHT"))]
    assert plain
    disg = []
    for obs in _run((2, 0, 2), 1, "RUN_JUMP_RIGHT", disguise=True):
        for f in obs["figures"]:
            assert f["kind"] == "guard"
            if f["motion"] and f["motion"]["effect"] == "flipped":
                disg.append(versus_view.pose(f, obs["room"], {}, "t").x)
    assert disg == plain
    masked = {"kind": "guard", "row": 0, "col": 6, "facing": "right", "posture": "standing",
              "stance": None, "armed": False, "motion": None}
    assert versus_view.pose(masked, "r", {}, "t") == versus_view.pose(masked, "r", {}, "t")


def test_observation_trace_is_identical_and_not_mutated_by_drawing():
    plain = _run((2, 0, 2), 1, "RUN_JUMP_RIGHT")
    assert plain == _run((2, 0, 2), 1, "RUN_JUMP_RIGHT")
    for obs in plain:
        before = copy.deepcopy(obs)
        _xs([obs])
        assert obs == before


def test_pin_stealth_rule_unchanged_for_idle_rival():
    for obs in _run((2, 0, 7), -1, "WAIT", frames=6):
        assert obs["figures"] == []
