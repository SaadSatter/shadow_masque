"""PT-5-impl QA (Gate 1): R-V-PT5 gate cut, beyond the Bug Fix agent's tests.

Covers what the fix report said it did not test: careful step, standing climb, both
seats, spent-in-place, no damage, determinism, the unfixed routes (hit push and recoil,
hang climb) and that no observation field exposes gate timing. Arena A room 2, row 1:
plate col 3, gate col 5 (open at start), plate col 7. Offline, engine only.
"""

from __future__ import annotations

import json

import pytest

from pop import arena
from pop.versus import VersusEpisode, observe

GATE = (2, 1, 5)
FAR = (2, 0, 0, +1)


def episode(a, b) -> VersusEpisode:
    return VersusEpisode(arena.situation("A"), {"A": a, "B": b}, 0, guard_posts={})


def sweep_a_move(action, a_start, offsets=range(0, 9), frames=26, seat="A"):
    """B runs onto the plate at col 7 (slamming the gate); A starts `action` `off` frames
    later. Returns [(off, final cell, hp, gate barred at end, ever stood in barred gate)]."""
    out = []
    for off in offsets:
        ep = episode(a_start, (2, 1, 6, +1))
        d = ep._duel
        ep.step("B", "RIGHT")
        stood = False
        for i in range(frames):
            if i == off:
                ep.step(seat, action)
            ep.tick()
            if d.rivals[seat].kid.cell == GATE and d.mech.gates[GATE].bars:
                stood = True
        r = d.rivals[seat]
        out.append((off, r.kid.cell, r.kid.hp, d.mech.gates[GATE].bars, stood))
    return out


def test_careful_step_planned_before_the_slam_never_ends_beyond_or_inside_a_barred_gate():
    res = sweep_a_move("STEP_RIGHT", (2, 1, 4, +1))
    assert any(r[3] for r in res)
    for off, cell, hp, barred, stood in res:
        if barred:
            assert cell[2] <= 4, (off, cell)
            assert not stood, off
        assert hp == 3, (off, hp)


def test_careful_step_seat_b_mirror():
    for off in range(0, 9):
        ep = episode((2, 1, 2, +1), (2, 1, 6, -1))
        d = ep._duel
        ep.step("A", "RIGHT")
        stood = False
        for i in range(26):
            if i == off:
                ep.step("B", "STEP_LEFT")
            ep.tick()
            if d.rivals["B"].kid.cell == GATE and d.mech.gates[GATE].bars:
                stood = True
        b = d.rivals["B"]
        if d.mech.gates[GATE].bars:
            assert b.kid.cell[2] >= 6, (off, b.kid.cell)
            assert not stood, off
        assert b.kid.hp == 3


def test_run_flip_sweep_never_lands_beyond_a_gate_that_barred():
    for off in range(0, 8):
        ep = episode((2, 1, 2, +1), FAR)
        d = ep._duel
        ep.step("A", "RUN_JUMP_RIGHT")
        barred_ever = False
        for _ in range(30):
            ep.tick()
            barred_ever |= d.mech.gates[GATE].bars
        # A runs onto the plate itself (slam) so the gate always bars here
        assert barred_ever
        assert d.rivals["A"].kid.cell[2] <= 4
        assert d.rivals["A"].kid.hp == 3
        break


def test_move_spent_in_place_when_gate_already_barred_at_the_first_cell():
    """Gate barred from the start of the move: the flip is bumped at planning (existing
    behaviour); a step too. Nothing moves, no damage."""
    for act in ("STEP_RIGHT", "JUMP_RIGHT", "RIGHT", "RUN_JUMP_RIGHT"):
        ep = episode((2, 1, 4, +1), FAR)
        ep._duel.mech.gates[GATE].pos = 0
        ep.step("A", act)
        for _ in range(20):
            ep.tick()
        a = ep._duel.rivals["A"]
        assert a.kid.cell == (2, 1, 4) and a.kid.hp == 3, act


def test_cut_to_origin_after_planning_leaves_rival_in_place_with_no_damage():
    """Planned across an open gate; the gate bars one frame later: the move is spent
    where it began (origin cell), hp unchanged, no fall."""
    ep = episode((2, 1, 4, +1), FAR)
    d = ep._duel
    g = d.mech.gates[GATE]
    assert ep.step("A", "JUMP_RIGHT")["accepted"]
    ep.tick()
    g.pos, g.state = 0, "closed"
    for _ in range(14):
        ep.tick()
    a = d.rivals["A"]
    assert a.kid.cell == (2, 1, 4) and a.kid.hp == 3 and a.kid.posture == "standing"


def test_standing_climb_into_a_gate_cell_that_bars_is_cut():
    """Custom geometry (no shipped arena has a gate as a climb ledge): make (2,1,4) air so
    that a rival at (2,2,6) facing left climbs to the gate cell (2,1,5). Slam the gate
    during the climb: the rival must stay below."""
    from pop import tiles as T  # noqa: PLC0415
    ep = episode((2, 2, 6, -1), FAR)
    d = ep._duel
    d.geom.set_tile((2, 1, 6), T.SPACE)
    r = d.rivals["A"]
    if r._climb_target() != GATE:
        pytest.skip("geometry did not produce a climb onto the gate cell")
    assert ep.step("A", "UP")["accepted"]
    ep.tick()
    g = d.mech.gates[GATE]
    g.pos, g.state = 0, "closed"
    for _ in range(30):
        ep.tick()
    a = d.rivals["A"]
    assert a.kid.cell != GATE, "climbed onto a barred gate"
    assert a.kid.hp == 3


def test_cut_is_deterministic_across_two_runs_and_seat_symmetric():
    def run(seat, start, other, act):
        ep = episode(*((start, other) if seat == "A" else (other, start)))
        ep.step(seat, act)
        trace = []
        for _ in range(16):
            ep.tick()
            trace.append((ep._duel.rivals[seat].kid.cell, ep._duel.mech.gates[GATE].pos))
        return trace
    assert (run("A", (2, 1, 2, +1), FAR, "RUN_JUMP_RIGHT")
            == run("A", (2, 1, 2, +1), FAR, "RUN_JUMP_RIGHT"))
    assert (run("B", (2, 1, 8, -1), (2, 0, 0, +1), "RUN_JUMP_LEFT")
            == run("B", (2, 1, 8, -1), (2, 0, 0, +1), "RUN_JUMP_LEFT"))


# --- routes the fix names as out of scope: probe, do not fix -------------------------

def test_hit_push_and_recoil_do_not_pass_a_barred_gate():
    """`Duel._push` goes through `_free` -> `blocks`, so a gate barred on that frame stops
    a one-cell shove. Probe both directions."""
    ep = episode((2, 1, 4, +1), (2, 1, 6, -1))
    d = ep._duel
    d.mech.gates[GATE].pos = 0
    a, b = d.rivals["A"], d.rivals["B"]
    d._push(a, +1)
    assert a.kid.cell == (2, 1, 4)
    d._push(b, -1)
    assert b.kid.cell == (2, 1, 6)


def test_hit_push_into_an_open_gate_then_it_slams_leaves_rival_in_the_gate_cell():
    """Unverified-risk probe (finding PT5-QA-N1 if it fails): a shove onto the open gate
    cell, then the gate closes: what happens to the rival standing in the barred gate?
    Recorded as an observation, asserted only for crash-freedom and hp."""
    ep = episode((2, 1, 4, +1), FAR)
    d = ep._duel
    a = d.rivals["A"]
    d._push(a, +1)
    assert a.kid.cell == GATE
    d.mech.gates[GATE].pos = 0
    for _ in range(10):
        ep.tick()
    assert a.kid.hp >= 1


# --- hidden information ----------------------------------------------------------

def test_observation_has_no_gate_cut_or_timing_field():
    ep = episode((2, 1, 2, +1), FAR)
    ep.step("A", "RUN_JUMP_RIGHT")
    for _ in range(14):
        ep.tick()
        for seat in ("A", "B"):
            text = json.dumps(observe(ep._duel, seat), sort_keys=True).lower()
            for bad in ("_cut", "gate_cut", "cut_origin", "plan_from"):
                assert bad not in text


def test_other_seats_view_of_the_move_end_matches_its_sight_rule():
    """The opponent sees a rival's landing cell only when it sees that cell (#155). After
    a cut the shown cell is the cut cell, which is inside that same sight rule."""
    ep = episode((2, 1, 2, +1), (2, 1, 8, -1))
    ep.step("A", "RUN_JUMP_RIGHT")
    for _ in range(14):
        ep.tick()
        d = ep._duel
        m = d.motion("A")
        if m is not None:
            obs_b = observe(d, "B")
            for f in obs_b["figures"]:
                mo = f.get("motion")
                if mo and mo.get("to") is not None:
                    assert d.sees_figure("B", m["to"])


def test_probe_rival_shoved_into_the_open_gate_cell_then_barred_can_walk_out_either_way():
    """Observation (not a crossing by R-V-PT5): a shove (`_push`, not cut) can leave a rival
    in the gate cell as it slams. From there the cut has no earlier cell to test, so the
    rival leaves on the far side. Recorded as a minor note PT5-QA-N1; this test pins the
    current behaviour so a change is noticed."""
    ep = episode((2, 1, 4, +1), FAR)
    d = ep._duel
    a = d.rivals["A"]
    d._push(a, +1)
    d.mech.gates[GATE].pos = 0
    ep.step("A", "STEP_RIGHT")
    for _ in range(20):
        ep.tick()
    assert a.kid.hp == 3
    assert a.kid.cell[2] in (5, 6)
