"""PT-5 (QA, investigation): a rival crosses a gate that closed during its move.

Saad's observation (2026-12-09): the trained AI "sometimes appears to flip through
a closed gate". Cause reproduced here: `Game._jump`, `_run` and `_step`
(pop/engine.py) test `blocks()` (walls and `gate_bars`) once, when the move is
planned. The rival then keeps its cell for the whole move and `_enter` places it
at the target without testing the cells in between or the target again
(R-C28 says a gate bars a character while it is down). A drop plate slams a gate
within 1 frame (`GATE_FAST` 63, pop/mechanics.py), so a rival that plans a move
across an open gate on the same frame that it (or the other rival) presses a
plate is carried through the closed gate.

Arena A room 2, row 1: plate col 3, gate col 5 (starts open), plate col 7.
The tests marked `xfail(strict=True)` capture the defect; when it is fixed they
must be un-xfailed. The rest pin behaviour that is already correct, so a fix
cannot over-reach. Deterministic, offline, engine only (no draw, no seats).
"""

from __future__ import annotations

import pytest

from pop import arena
from pop.mechanics import GATE_BARS_BELOW
from pop.versus import VersusEpisode

GATE = (2, 1, 5)
FAR = (2, 0, 0, +1)          # the idle rival, on the upper walk


def episode(a, b) -> VersusEpisode:
    return VersusEpisode(arena.situation("A"), {"A": a, "B": b}, 0, guard_posts={})


def cells_while_gate_barred(ep, seat, frames):
    """Tick `frames` frames; return every (frame, rival cell, gate pos) in which the
    rival is on the gate's cell, or the move's target lies beyond a barred gate."""
    d = ep._duel
    bad, log = [], []
    for i in range(frames):
        ep.tick()
        g = d.mech.gates[GATE]
        cell = d.rivals[seat].kid.cell
        mo = d.motion(seat)
        log.append((i + 1, cell, g.pos, g.state, mo and (mo["effect"], mo["frame"], mo["to"])))
        if cell == GATE and g.bars:
            bad.append(("standing in a barred gate", i + 1, g.pos))
    return bad, log


def crossed_barred_gate(start_col, end_col, gate_col, gate_bars_at_landing_frame):
    return (min(start_col, end_col) < gate_col < max(start_col, end_col)
            and gate_bars_at_landing_frame)


# --- the defect (strict xfail) -----------------------------------------------------

def test_running_flip_from_a_plate_does_not_cross_the_gate_it_slams():
    """A runs 2 -> 3 (the plate) and flips right. The plate is pressed on the first
    flight frame; the gate is barred from then on (pos 125, then 0), yet A lands at
    col 7, two cells beyond it."""
    ep = episode((2, 1, 2, +1), (2, 0, 0, +1))
    assert ep.step("A", "RUN_JUMP_RIGHT")["accepted"]
    d = ep._duel
    for _ in range(4 + 1):
        ep.tick()
    assert d.motion("A")["effect"] == "flipped" and d.motion("A")["to"] == (2, 1, 7)
    assert d.mech.gates[GATE].pos == GATE_BARS_BELOW + 52   # 188: open at take-off plan
    for _ in range(8):
        ep.tick()
    assert d.mech.gates[GATE].bars
    assert d.rivals["A"].kid.cell[2] <= 4, "flew through a closed gate"


def test_running_flip_seat_b_mirror():
    ep = episode((2, 0, 0, +1), (2, 1, 8, -1))
    assert ep.step("B", "RUN_JUMP_LEFT")["accepted"]
    d = ep._duel
    for _ in range(4 + 8 + 1):
        ep.tick()
    assert d.mech.gates[GATE].bars
    assert d.rivals["B"].kid.cell[2] >= 6, "flew through a closed gate"


def test_a_run_planned_before_the_slam_does_not_end_inside_the_closed_gate():
    """B runs onto the right plate (col 7); A starts a run 4 -> 5 two frames after B
    started. The gate slams on the tick after B arrives; A, planned earlier, is placed
    in the barred gate cell."""
    ep = episode((2, 1, 4, +1), (2, 1, 6, +1))
    d = ep._duel
    ep.step("B", "RIGHT")
    for i in range(10):
        if i == 2:
            ep.step("A", "RIGHT")
        ep.tick()
    assert d.mech.gates[GATE].bars
    assert d.rivals["A"].kid.cell != GATE, "standing inside a closed gate"


def test_a_slowly_closing_gate_also_stops_a_flip_in_flight():
    """No plate involved: the gate is lowering at pos 140 (bars below 136) when A plans
    a standing flip from col 3 over it; it bars 5 frames into the flight."""
    ep = episode((2, 1, 4, +1), FAR)
    d = ep._duel
    g = d.mech.gates[GATE]
    g.pos, g.state = 140, "lowering"
    # col 4 is next to the gate: a standing flip from col 4 spans 5, 6, 7.
    assert ep.step("A", "JUMP_RIGHT")["accepted"]
    ep.tick()
    assert d.motion("A")["to"] == (2, 1, 7)
    for _ in range(12):
        ep.tick()
    assert g.bars
    assert d.rivals["A"].kid.cell[2] <= 4, "flew through a gate that closed mid-flight"


# --- behaviour that is already right (must stay right) -----------------------------

def test_standing_flip_from_the_plate_is_stopped_by_the_gate_it_slams():
    """The plate is pressed on tick 1, before the move is planned: the gate already
    bars, so the flip lands on col 4 (no crossing)."""
    ep = episode((2, 1, 3, +1), FAR)
    assert ep.step("A", "JUMP_RIGHT")["accepted"]
    ep.tick()
    assert ep._duel.motion("A")["to"] == (2, 1, 4)
    for _ in range(12):
        ep.tick()
    assert ep._duel.rivals["A"].kid.cell == (2, 1, 4)


def test_a_flip_from_beyond_a_closed_gate_is_stopped_at_planning_time():
    ep = episode((2, 1, 4, +1), FAR)
    ep._duel.mech.gates[GATE].pos = 0
    assert ep.step("A", "JUMP_RIGHT")["accepted"]
    ep.tick()
    assert ep._duel.motion("A")["effect"] == "bumped"


def test_an_open_gate_does_not_stop_a_flip():
    """Control: with the gate open and no plate pressed, the flip crosses; so the
    xfail tests above fail for the gate closing, not because flips never cross."""
    ep = episode((2, 1, 4, +1), FAR)
    assert ep.step("A", "JUMP_RIGHT")["accepted"]
    for _ in range(13):
        ep.tick()
    assert ep._duel.rivals["A"].kid.cell == (2, 1, 7)
    assert not ep._duel.mech.gates[GATE].bars


def test_gate_bars_threshold_is_the_documented_one():
    """R-C28: bars while pos < 136; the closing curve from a plate is 188, 125, 62, 0."""
    ep = episode((2, 1, 3, +1), FAR)
    ep.tick()                                    # A stands on the plate: pressed
    g = ep._duel.mech.gates[GATE]
    seen = []
    for _ in range(4):
        ep.tick()
        seen.append(g.pos)
    assert GATE_BARS_BELOW == 136
    assert seen[:3] == [62, 0, 0] and g.bars


# --- PT-5-impl additions (R-V-PT5): the cut stops at the last open cell -------------

def test_a_run_into_a_gate_that_slams_stops_on_the_last_open_cell_without_damage():
    ep = episode((2, 1, 4, +1), (2, 1, 6, +1))
    d = ep._duel
    ep.step("B", "RIGHT")
    for i in range(12):
        if i == 2:
            ep.step("A", "RIGHT")
        ep.tick()
    assert d.mech.gates[GATE].bars
    a = d.rivals["A"]
    assert a.kid.cell == (2, 1, 4) and a.kid.hp == 3 and a.terminal is None


def test_a_gate_that_bars_for_one_frame_and_rises_again_still_cuts_the_flip():
    ep = episode((2, 1, 4, +1), FAR)
    d = ep._duel
    g = d.mech.gates[GATE]
    g.pos, g.state = 140, "lowering"
    assert ep.step("A", "JUMP_RIGHT")["accepted"]
    ep.tick()
    for _ in range(3):
        ep.tick()
    g.pos, g.state = 100, "lowering"                 # bars for this frame
    ep.tick()
    g.pos, g.state = 300, "open"                     # then open again
    for _ in range(12):
        ep.tick()
    assert not g.bars
    assert d.rivals["A"].kid.cell == (2, 1, 4)


def test_determinism_of_the_cut():
    def run():
        ep = episode((2, 1, 2, +1), FAR)
        ep.step("A", "RUN_JUMP_RIGHT")
        out = []
        for _ in range(15):
            ep.tick()
            out.append(ep._duel.rivals["A"].kid.cell)
        return out
    assert run() == run()
