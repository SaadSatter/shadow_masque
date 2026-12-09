"""PT-6 QA reproduction (issue #65, decision #247): "the trained AI sometimes appears to stand or
walk over spikes without suffering the expected consequences".

Investigation only. These tests pin what the engine does today on every route onto, over and off a
spike cell, for both seats, and capture the one route that is not covered by any rule row (a hit's
push-back onto sprung spikes) as a strict xfail.

Arena A (pop/arena.py): room 2 row 2 has spikes at cols 2 and 7 (a hole at cols 4-5); room 4 row 2
has spikes at col 6. Deterministic, offline, no weights.
"""

from __future__ import annotations

import pytest

from pop import arena
from pop import tiles as T
from pop.versus import VersusEpisode

PARKED = {"A": (3, 2, 7, -1), "B": (3, 2, 7, -1)}       # room 3, out of everyone's way


def episode(seat, start, other=None):
    """`seat` starts at `start`; the other rival is parked far away in room 3."""
    other_seat = "B" if seat == "A" else "A"
    starts = {seat: start, other_seat: other or PARKED[other_seat]}
    return VersusEpisode(arena.situation("A"), starts, 0, guard_posts={})


def body(ep, seat):
    return ep._duel.rivals[seat]


def do(ep, seat, action, frames=16):
    """Submit `action`, tick `frames`. Returns the per-frame list of (cell, posture, spike timer)."""
    assert ep.step(seat, action)["accepted"], action
    trace = []
    for _ in range(frames):
        ep.tick()
        k = body(ep, seat).kid
        trace.append((k.cell, k.posture, ep._duel.mech.spikes.get(k.cell)))
    return trace


def tile(ep, cell):
    return ep._duel.geom.tile(cell)


# ---- PT-6 (#258, #259): every grounded arrival on a spike cell kills, sprung or not ----------
# CHANGED (PT-6-impl, #258/#259/#264.6), old -> new:
#   test_careful_step_onto_spikes_is_safe_and_the_rival_can_stand_there: a careful step onto
#     spikes left the rival standing, alive -> it kills on the arrival frame (R-V-PT6a).
#   test_a_run_off_a_spike_cell_is_safe: the rival stood on spikes by a careful step, then ran off
#     -> no rival can stand on a spike cell now; replaced by "a rival placed on one dies on the
#     first frame" (the end-of-tick occupancy check).

@pytest.mark.parametrize("seat", ["A", "B"])
def test_a_careful_step_onto_spikes_kills_on_the_arrival_frame(seat):
    ep = episode(seat, (2, 2, 1, +1))
    assert tile(ep, (2, 2, 2)) == T.SPIKES
    trace = do(ep, seat, "STEP_RIGHT", 12)
    first_dead = next(i for i, (_, posture, _) in enumerate(trace) if posture == "dead")
    assert all(c == (2, 2, 1) for c, _, _ in trace[:first_dead])
    assert body(ep, seat).kid.hp == 0 and body(ep, seat).terminal == "died:spikes"
    assert ep._duel.terminal == "won:" + ("B" if seat == "A" else "A")


@pytest.mark.parametrize("seat", ["A", "B"])
def test_a_rival_placed_on_a_spike_cell_dies_on_the_first_frame(seat):
    ep = episode(seat, (2, 2, 2, +1))
    assert tile(ep, (2, 2, 2)) == T.SPIKES
    ep.tick()
    assert body(ep, seat).kid.posture == "dead" and body(ep, seat).terminal == "died:spikes"
    assert ep._duel.terminal == "won:" + ("B" if seat == "A" else "A")


@pytest.mark.parametrize("seat", ["A", "B"])
def test_a_run_onto_spikes_kills_on_the_arrival_frame(seat):
    ep = episode(seat, (2, 2, 1, +1))
    trace = do(ep, seat, "RIGHT", 8)
    first_dead = next(i for i, (_, posture, _) in enumerate(trace) if posture == "dead")
    assert first_dead == 4                      # P.RUN = 4 frames: dies on arrival, not before
    assert all(c == (2, 2, 1) for c, _, _ in trace[:first_dead])      # still on the old cell until then
    assert ep._duel.terminal == "won:" + ("B" if seat == "A" else "A")
    assert body(ep, seat).kid.hp == 0


@pytest.mark.parametrize("seat", ["A", "B"])
def test_a_flip_over_spikes_is_safe_and_a_flip_landing_on_them_kills(seat):
    ep = episode(seat, (2, 2, 0, +1))
    trace = do(ep, seat, "JUMP_RIGHT", 14)             # lands col 3, past the spikes at col 2
    assert trace[-1][0] == (2, 2, 3) and trace[-1][1] == "standing"
    assert all(cell != (2, 2, 2) for cell, _, _ in trace)         # never "on" the spike cell
    ep = episode(seat, (4, 2, 9, -1))                  # room 4 spikes at col 6: a 3-cell flip lands on them
    assert tile(ep, (4, 2, 6)) == T.SPIKES
    trace = do(ep, seat, "JUMP_LEFT", 14)
    assert trace[-1][0] == (4, 2, 6) and trace[-1][1] == "dead"
    assert ep._duel.terminal == "won:" + ("B" if seat == "A" else "A")


def test_a_flip_landing_on_spikes_kills_even_when_they_were_retracted_at_take_off():
    """Characterisation: `_enter` never consults the spike timer, so a landing is lethal whether
    or not the spikes were sprung at take-off (VERSUS_SPEC wording: 'while lethal')."""
    ep = episode("A", (4, 2, 9, -1))
    assert ep._duel.mech.spikes[(4, 2, 6)] == 0                      # retracted when the jump starts
    trace = do(ep, "A", "JUMP_LEFT", 14)
    assert trace[-1][1] == "dead"


def test_a_dive_kick_that_lands_on_spikes_kills():
    # RC4-DK-r1 (#290.2): the kick now starts where the flip has got to (col 5) and lands one cell
    # on (col 4), never past the flip's landing; the arena's spikes at col 6 are flown over. So the
    # spikes move to the landing cell (this engine instance only), and a kick landing on them still
    # kills. The flight over the old spike cell is checked in test_a_dive_kick_flies_over_spikes...
    ep = episode("A", (4, 2, 7, -1))
    ep._duel.geom.set_tile((4, 2, 4), T.SPIKES)
    do(ep, "A", "JUMP_LEFT", 8)
    assert "KICK" in ep.legal_actions("A")
    assert ep.step("A", "KICK")["accepted"]
    for _ in range(12):
        ep.tick()
    assert body(ep, "A").kid.cell == (4, 2, 4) and body(ep, "A").kid.posture == "dead"


def test_a_dive_kick_flies_over_spikes_that_it_does_not_land_on():
    ep = episode("A", (4, 2, 7, -1))
    assert tile(ep, (4, 2, 6)) == T.SPIKES
    do(ep, "A", "JUMP_LEFT", 8)
    assert ep.step("A", "KICK")["accepted"]
    for _ in range(12):
        ep.tick()
    assert body(ep, "A").kid.cell == (4, 2, 4) and body(ep, "A").kid.posture == "standing"


@pytest.mark.parametrize("seat", ["A", "B"])
def test_falling_onto_spikes_kills(seat):
    # No shaft sits over a spike cell in arena A, so open one by hand: floor at (2,1,1), a gap at
    # (2,1,2) directly above the spikes at (2,2,2). A runs into the gap and falls one row onto them.
    ep = episode(seat, (2, 1, 1, +1))
    ep._duel.geom.set_tile((2, 1, 1), T.FLOOR)
    ep._duel.geom.set_tile((2, 1, 2), T.SPACE)
    assert ep.step(seat, "RIGHT")["accepted"]
    for _ in range(24):
        ep.tick()
    assert body(ep, seat).kid.cell == (2, 2, 2) and body(ep, seat).kid.posture == "dead"


def test_same_seed_same_inputs_same_trace_on_the_spike_routes():
    def play():
        ep = episode("A", (2, 2, 1, +1))
        out = []
        for a in ("STEP_RIGHT",):                            # CHANGED: the careful step now kills
            out.append(do(ep, "A", a, 20))
        return out
    assert play() == play()


# ---- a hit's push-back onto spikes (#264.1): lethal at any hearts -------------------------------

def _lunge_pushes_b_onto_spikes():
    """A (armed) at col 0 lunges at B at col 1; B is pushed 1 cell back onto the spikes at col 2."""
    ep = VersusEpisode(arena.situation("A"), {"A": (2, 2, 0, +1), "B": (2, 2, 1, -1)}, 0, guard_posts={})
    do(ep, "A", "DRAW", 8)
    assert ep.step("A", "LUNGE")["accepted"]
    for _ in range(12):
        ep.tick()
    return ep


# CHANGED (PT-6-impl, #264.1/#266 D4), old -> new. Was
# test_a_lunge_hit_does_push_the_defender_onto_the_spike_cell_today, which asserted the
# survive-the-push outcome (hp 2, standing). The push still happens; B no longer survives it.
def test_a_lunge_hit_pushes_the_defender_onto_the_spike_cell_and_kills_it_at_full_hearts():
    ep = _lunge_pushes_b_onto_spikes()
    b = body(ep, "B")
    assert b.kid.cell == (2, 2, 2) and tile(ep, b.kid.cell) == T.SPIKES
    assert b.kid.hp == 0 and b.terminal == "died:spikes"


# CHANGED: the strict xfail marker is removed; PT6-F1 is now the approved rule (#264.1).
def test_a_defender_pushed_onto_sprung_spikes_is_impaled():
    ep = _lunge_pushes_b_onto_spikes()
    assert body(ep, "B").kid.posture == "dead"
    assert ep._duel.terminal == "won:A"
