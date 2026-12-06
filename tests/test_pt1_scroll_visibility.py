"""PT-1 (decision #226, playtest 2026-12-05): a rival jumping into or out of sight.

Saad: the world should read as one continuous side-scroller, also while the observer
stands still; a rival "appears or disappears suddenly rather than visibly jumping into or
out of view". Hidden information must stay hidden and no seat may be given more.

PT-1-fix (#228, O1 + O4, render only): the exit test now passes (a flight leaving sight is
drawn travelling on, tests/test_pt1_fix_render.py); the entry xfail stays, accepted by
#228 (a jump into sight appears at its landing).

Originally two defects were captured here as strict xfails (they FAIL today; run
`pytest --runxfail tests/test_pt1_scroll_visibility.py` to see the real failures). When a
fix lands, strict xfail turns the unexpected pass into an error, so the marker is removed
with the fix.

Both are rooted in the figure-sight rule (R-V43, `Duel.sees_figure`, `_motion_view`),
which tests the figure's *origin cell*, not its flight. That is an observation rule, so
PT-1 classifies them (b) design questions, not render bugs
(docs/final/orchestration/reports/PT-1-tech-lead.md).

The last tests pin what any fix must preserve (the stealth rule itself).
"""
from __future__ import annotations

import os

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

from pop.versus import arena_episode
from render import versus_view
from render.anim import COL_W

OBSERVER = (2, 0, 1)          # Gatehouse upper bridge, west end: A stands still all test


def _scenario(b_cell, b_facing, key, frames=24):
    """A stands still; B (seeded engine, scripted input through the real legal-action
    path) holds `key`. Yields (frame, A's observation, B's engine-side move or None).
    Positions are set on the engine the way the T28/T39 tests do."""
    ep = arena_episode(3)
    duel = ep._duel
    for who, cell, face in (("A", OBSERVER, 1), ("B", b_cell, b_facing)):
        k = duel.rivals[who].kid
        k.room, k.row, k.col = cell
        k.facing = face
    for i in range(frames):
        if key in ep.legal_actions("B"):
            ep.step("B", key)
        else:
            ep.release("B")
        ep.tick()
        yield i, ep.observe("A"), duel.motion("B")


@pytest.mark.xfail(strict=True, reason="PT-1 (b): a jump that starts outside figure sight and "
                   "lands inside it is invisible for the whole flight (R-V43 tests the "
                   "origin cell); the rival pops in at the landing")
def test_rival_jumping_into_sight_is_seen_in_flight():
    """B starts 7 columns from stationary A (outside the 4-column figure sight) and
    runs right-to-left; its flip crosses 4 cells and lands 2 columns from A."""
    seen_in_flight = False
    for _i, obs, move in _scenario((2, 0, 8), -1, "RUN_JUMP_LEFT", frames=12):
        if move and move["effect"] == "flipped":
            seen_in_flight |= any(f["kind"] == "rival" and f["motion"]
                                  and f["motion"]["effect"] == "flipped" for f in obs["figures"])
    assert seen_in_flight


def test_rival_jumping_out_of_sight_is_drawn_travelling():
    """B starts 2 columns from A and runs a flip away. PT-1R (#242): the human view (display
    observation) draws it along its arc, so its drawn x moves across the cells it crosses."""
    from pop.display_view import display_observation
    xs = []
    ep = arena_episode(3)
    duel = ep._duel
    for who, cell, face in (("A", OBSERVER, 1), ("B", (2, 0, 2), 1)):
        k = duel.rivals[who].kid
        k.room, k.row, k.col = cell
        k.facing = face
    for _ in range(12):
        if "RUN_JUMP_RIGHT" in ep.legal_actions("B"):
            ep.step("B", "RUN_JUMP_RIGHT")
        else:
            ep.release("B")
        ep.tick()
        move = duel.motion("B")
        if move and move["effect"] == "flipped":
            obs = display_observation(duel, "A")
            for f in obs["figures"]:
                if f["kind"] == "rival":
                    xs.append(versus_view.pose(f, obs["room"], {}, "pt1").x)
    assert len(xs) >= 3, "the flight should be visible while it leaves"
    assert max(xs) - min(xs) >= COL_W, f"drawn x stays in one cell: {min(xs)}..{max(xs)}"


def test_pin_standing_rival_outside_figure_sight_is_not_observed():
    """Must keep passing after any fix: stealth rule R-V43 (4 columns, 1 row)."""
    for _i, obs, _move in _scenario((2, 0, 7), -1, "WAIT", frames=6):
        assert obs["figures"] == []


def test_pin_observer_stationary_window_does_not_move():
    """The window is a function of the observer's own cell only (#110): a rival's
    flight never moves the observer's window or picture."""
    views = {tuple(obs["view"].items())
             for _i, obs, _m in _scenario((2, 0, 8), -1, "RUN_JUMP_LEFT")}
    assert len(views) == 1
