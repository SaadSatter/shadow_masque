"""QA tests for PT-2 (independent of tests/test_pt2_jump_over_opponent.py; decision #226).

Reproductions that the Tech Lead's tests do not cover (running jump, armed jumper, other seeds,
determinism) and controls for the "no unconditional invulnerability" requirement. Tests marked
`xfail(strict=True, reason="QA-PT2-n")` assert the behaviour Saad asked for and fail on the base;
a fix must make them pass (the strict xfail then forces whoever fixes it to remove the marker).
No production code is touched. Airborne means the engine's own notion (`Rival._airborne`, set from
move frame 7 of a 12-frame flip), the same one the sweep reads; where the safe window starts is
Saad's decision and these tests do not pick it.
"""

from __future__ import annotations

import pytest

from agents import modes
from pop import arena
from pop import physics as P
from pop import versus as V
from pop.versus import VersusEpisode
from tests.test_pt2_jump_over_opponent import LAYOUT, JUMP_FRAMES, jump_vs_lunge, other
from tests.test_swordplay import duel, rival


def _flight_vs_lunge(act, a, b, jumper, delay, jumper_stance, foe_stance="high", ticks=26):
    """The jumper flies with `act`; the opponent LUNGEs `delay` ticks later. Returns
    (hp lost, final col, list of ticks on which a lunge was active while the jumper was airborne)."""
    ep = duel(a=a, b=b, armed=True)
    foe = other(jumper)
    j = rival(ep, jumper)
    rival(ep, foe).stance = foe_stance
    if jumper_stance is None:
        j.sword, j.stance = "none", None
    else:
        j.stance = jumper_stance
    hp0 = j.kid.hp
    assert ep.step(jumper, act)["accepted"]
    o = rival(ep, foe)
    air_active = []
    for t in range(ticks):
        if t == delay:
            assert ep.step(foe, "LUNGE")["accepted"]
        airborne = j._airborne
        active_before = bool(o.attack and o.attack["phase"] == "active")
        ep.tick()
        if airborne and (active_before or (o.attack and o.attack["phase"] == "active")):
            air_active.append(t)
    return hp0 - j.kid.hp, j.kid.cell[2], air_active


# --- QA-PT2-1: the defect is not limited to the standing flip -------------------------------
@pytest.mark.xfail(strict=True, reason="QA-PT2-1: a running flip is hit and cancelled in flight too")
@pytest.mark.parametrize("delay", range(3, 9))
def test_running_flip_is_not_cancelled_by_a_lunge_active_while_airborne(delay):
    lost, col, air = _flight_vs_lunge("RUN_JUMP_RIGHT", (2, 0, 2, +1), (2, 0, 4, -1), "A", delay, None)
    if air:                                   # only judge delays where the lunge really overlapped flight
        assert lost == 0 and col == 7, (delay, lost, col, air)
    else:
        pytest.fail(f"setup: delay {delay} never overlapped the flight")


# (A running flip leaves the floor on its first frame, so there is no grounded hit window to use as a control;
# the standing-flip delay-0 control in test_pt2_jump_over_opponent.py covers the take-off frames.)


# --- QA-PT2-2: armed jumper (the brief's block-branch question) -----------------------------
@pytest.mark.parametrize("jumper", ["A", "B"])
def test_armed_same_stance_jumper_blocks_a_lunge_even_in_flight(jumper):
    """Characterisation (passes today): `_contacts` does not check airborne in the block branch,
    so an armed jumper holding the attacker's height is never hit at ANY delay, including frames
    7 to 11. Today it is the only way a lunge fails to land on a flier; after a fix that only
    touches the hit branch this must still hold (a block is not a hit). Minor finding QA-PT2-3:
    a flier can parry in the air."""
    lay = LAYOUT[jumper]
    for delay in range(0, 10):
        lost, col, _ = _flight_vs_lunge(lay["act"], lay["a"], lay["b"], jumper, delay, "high")
        assert lost == 0 and col == lay["land"], (delay, lost, col)


@pytest.mark.xfail(strict=True, reason="QA-PT2-4: an armed jumper holding a different stance is hit mid-flight")
@pytest.mark.parametrize("jumper", ["A", "B"])
def test_armed_jumper_in_a_different_stance_is_not_hit_while_airborne(jumper):
    lay = LAYOUT[jumper]
    for delay in (5, 6, 7):
        lost, col, air = _flight_vs_lunge(lay["act"], lay["a"], lay["b"], jumper, delay, "low")
        assert air, f"setup: delay {delay} did not overlap flight"
        assert lost == 0 and col == lay["land"], (delay, lost, col)


# --- QA-PT2-5: own seeds against the shipped opponents (swap seats) --------------------------
def _trial(mode, human, seed, gap, start_tick):
    ai = other(human)
    d = 1 if human == "A" else -1
    hc = 2 if human == "A" else 7
    starts = dict(arena.STARTS, **{human: (2, 0, hc, d), ai: (2, 0, hc + d * gap, -d)})
    ep = VersusEpisode(arena.situation("A"), starts, seed)
    rv = modes.make_seat_rival(mode)
    act = "JUMP_RIGHT" if human == "A" else "JUMP_LEFT"
    h, du = rival(ep, human), ep._duel
    jumped = False
    for t in range(start_tick + 36):
        modes.step_ai_seat(ep, rv, ai)
        if t == start_tick and act in ep.legal_actions(human):
            ep.step(human, act)
            jumped = True
        was_air, hp = h._airborne, h.kid.hp
        ep.tick()
        if jumped and was_air and hp > h.kid.hp:
            return True
        if du.terminal:
            break
    return False


@pytest.mark.xfail(strict=True, reason="QA-PT2-5: shipped opponents cancel airborne jumps (seeds 2-5)")
@pytest.mark.parametrize("mode", ["baseline", "ai"])
@pytest.mark.parametrize("human", ["A", "B"])
def test_shipped_opponents_cannot_hit_an_airborne_jumper_other_seeds(mode, human):
    hits = [(s, g, st) for s in (2, 3, 4, 5) for g in (1, 2) for st in range(6, 46, 6)
            if _trial(mode, human, s, g, st)]
    assert not hits, f"{len(hits)} airborne hits; first {hits[:3]}"


# --- determinism and boundaries --------------------------------------------------------------
@pytest.mark.parametrize("jumper", ["A", "B"])
def test_same_inputs_give_an_identical_trace(jumper):
    assert jump_vs_lunge(jumper, 5)[2] == jump_vs_lunge(jumper, 5)[2]


@pytest.mark.parametrize("jumper", ["A", "B"])
def test_control_a_lunge_after_the_flip_has_landed_misses_the_vacated_cell(jumper):
    """Delay 10+: the lunge goes active as the jumper lands 3 cells away; no hit, no cancel.
    Passes today and after any fix (the take-off cell is empty)."""
    lay = LAYOUT[jumper]
    for delay in (10, 11, 12):
        hp0, j, trace = jump_vs_lunge(jumper, delay)
        assert j.kid.hp == hp0 and j.kid.cell[2] == lay["land"], (delay, trace)


@pytest.mark.parametrize("jumper", ["A", "B"])
def test_control_a_cancelled_flip_releases_its_landing_claim(jumper):
    """After the base's hit-and-cancel, nothing is left claiming the landing cell (no ghost claim
    that would stop the other rival stepping there). Passes today; guards a fix against leaking claims."""
    lay = LAYOUT[jumper]
    ep = duel(a=lay["a"], b=lay["b"], armed=True)
    foe = other(jumper)
    rival(ep, foe).stance = "high"
    j = rival(ep, jumper)
    j.sword, j.stance = "none", None
    ep.step(jumper, lay["act"])
    for t in range(JUMP_FRAMES + 6):
        if t == 0:
            ep.step(foe, "LUNGE")
        ep.tick()
    assert j.plan is None
    assert not [c for c in ep._duel.claims(foe)] or lay["land"] not in [c[2] for c in ep._duel.claims(foe)]
