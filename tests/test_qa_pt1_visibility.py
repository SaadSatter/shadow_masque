"""QA for PT-1 (independent of the Tech Lead's seeds and cells). Reproductions of the
two defects as strict xfails, plus pins for the root-cause claims and the stealth rule.
Run `pytest --runxfail tests/test_qa_pt1_visibility.py` to see the real failures."""
from __future__ import annotations

import os

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from pop.display_view import display_observation
from pop.versus import arena_episode
from render import versus_view
from render.anim import COL_W


def _run(seed, a_cell, a_face, b_cell, b_face, key, frames, observer="A"):
    """The observer stands still; the other seat holds `key`."""
    mover = "B" if observer == "A" else "A"
    ep = arena_episode(seed)
    duel = ep._duel
    for who, cell, face in ((observer, a_cell, a_face), (mover, b_cell, b_face)):
        k = duel.rivals[who].kid
        k.room, k.row, k.col = cell
        k.facing = face
    for i in range(frames):
        if key in ep.legal_actions(mover):
            ep.step(mover, key)
        else:
            ep.release(mover)
        ep.tick()
        yield i, ep.observe(observer), duel.motion(mover), duel.rivals[mover].kid.cell


# --- root cause pins -------------------------------------------------------
@pytest.mark.parametrize("seed", [11, 29])
def test_origin_cell_is_constant_during_a_flip(seed):
    """Root cause (3): kid.cell changes only when the move ends."""
    cells = [c for _i, _o, m, c in _run(seed, (2, 0, 1), 1, (2, 0, 8), -1, "RUN_JUMP_LEFT", 14)
             if m and m["effect"] == "flipped"]
    assert len(cells) >= 6
    assert len(set(cells)) == 1


@pytest.mark.parametrize("seed", [11, 29])
def test_exit_motion_to_is_none_when_landing_out_of_sight(seed):
    """Root cause (5): a flip leaving sight reports to=None to the viewer."""
    seen = [o["figures"][0]["motion"] for _i, o, m, _c in
            _run(seed, (2, 0, 1), 1, (2, 0, 4), 1, "RUN_JUMP_RIGHT", 8)
            if m and m["effect"] == "flipped" and o["figures"]]
    assert seen and all(mo["to"] is None for mo in seen)


def test_window_is_wider_than_figure_sight_on_the_right():
    """Root cause (6): at distance 5 a standing rival is on a drawn tile, unobserved."""
    for _i, o, _m, _c in _run(5, (2, 0, 2), 1, (2, 0, 7), -1, "WAIT", 4):
        assert o["figures"] == []
    for _i, o, _m, _c in _run(5, (2, 0, 2), 1, (2, 0, 6), -1, "WAIT", 4):
        assert len(o["figures"]) == 1


# --- both seats / other seeds -------------------------------------------------
@pytest.mark.xfail(strict=True, reason="PT-1-QA-1: entry flight invisible (observer seat B)")
def test_entry_flight_seen_for_observer_seat_b():
    seen = False
    for _i, o, m, _c in _run(41, (2, 0, 2), 1, (2, 0, 9), -1, "RUN_JUMP_LEFT", 12, observer="B"):
        if m and m["effect"] == "flipped":
            seen |= any(f["motion"] and f["motion"]["effect"] == "flipped" for f in o["figures"])
    assert seen


def test_exit_flight_travels_leftward_in_the_human_view_pt1r():
    """PT-1-QA-2, repointed by PT-1R (#242): in the human view (display observation) the flight
    travels west along its arc (observer col 8, flipper col 7), where it was once drawn in
    place."""
    ep = arena_episode(41)
    duel = ep._duel
    for who, cell, face in (("A", (2, 0, 8), -1), ("B", (2, 0, 7), -1)):
        k = duel.rivals[who].kid
        k.room, k.row, k.col = cell
        k.facing = face
    xs = []
    for _ in range(12):
        if "RUN_JUMP_LEFT" in ep.legal_actions("B"):
            ep.step("B", "RUN_JUMP_LEFT")
        else:
            ep.release("B")
        ep.tick()
        m = duel.motion("B")
        if m and m["effect"] == "flipped":
            o = display_observation(duel, "A")
            for f in o["figures"]:
                xs.append(versus_view.pose(f, o["room"], {}, "qa").x)
    assert len(xs) >= 2
    assert xs == sorted(xs, reverse=True) and xs[0] - xs[-1] > 0


# --- stealth pins any fix must keep -----------------------------------------
@pytest.mark.parametrize("seed", [11, 29, 41])
def test_pin_idle_rival_beyond_4_columns_never_observed(seed):
    for col in (7, 8, 9):
        for _i, o, _m, _c in _run(seed, (2, 0, 2), 1, (2, 0, col), -1, "WAIT", 5):
            assert o["figures"] == []


@pytest.mark.parametrize("seed", [11, 41])
def test_pin_deterministic_observation_trace(seed):
    def trace():
        return [repr(o["figures"]) for _i, o, _m, _c in
                _run(seed, (2, 0, 1), 1, (2, 0, 8), -1, "RUN_JUMP_LEFT", 14)]
    assert trace() == trace()


def test_pin_observation_leaks_no_engine_fields():
    for _i, o, _m, _c in _run(11, (2, 0, 2), 1, (2, 0, 5), -1, "RUN_JUMP_LEFT", 10):
        for f in o["figures"]:
            assert not {"owner", "seed", "identity", "disguised_as"} & set(f)
        assert "seed" not in o
