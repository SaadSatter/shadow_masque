"""PT-2 (playtest 2026-12-05, issue #53, decision #226): a jump over the rival is cancelled by a lunge.

Saad: "When I attempt to jump over the rival, the rival strikes me midway through the jump, and
I appear back in front of them." "A correctly timed jump should provide a meaningful opportunity
to evade an attack and cross over an opponent." "Do not introduce unconditional jump
invulnerability. Legitimate airborne hits should remain possible where attack geometry and
timing justify them."

Root cause (see docs/final/orchestration/reports/PT-2-tech-lead.md): a jumper keeps its
take-off cell for all 12 frames of a standing flip (`engine._jump` places it only at the end),
and `Duel._contacts` resolves a lunge against whoever stands in the cell ahead of the attacker
without asking whether that body is in flight. `Duel._hit` then cancels the jump and pushes the
jumper back. The sweep (R-V11) and the kick block (R-V10) already read `_airborne`; the lunge
(R-V06) does not.

The "must not hit" tests below FAIL on the base commit and are the acceptance tests for a fix.
They use the engine's own airborne definition, the one that already opens the KICK window
(`Duel.airborne_jump`: from move frame 7 of a 12-frame standing jump, `P.JUMP_DEPART` = 6), so
they do not decide where the real safe window starts: that is a design call (report, options).
The "control" tests PASS today and must keep passing after any fix (no blanket invulnerability).
"""

from __future__ import annotations

import pytest

from agents import modes
from pop import arena
from pop import physics as P
from pop import versus as V
from pop.versus import VersusEpisode
from tests.test_swordplay import duel, rival, run

# Jumper and opponent adjacent and facing each other, in the Gatehouse top row (open floor).
# Seat A jumps right over a seat B standing at col 3: lands at col 5. Seat B jumps left over a
# seat A at col 2: lands at col 0. (Seats are mirrored: same distances, opposite direction.)
LAYOUT = {
    "A": dict(a=(2, 0, 2, +1), b=(2, 0, 3, -1), act="JUMP_RIGHT", land=5, origin=2),
    "B": dict(a=(2, 0, 2, +1), b=(2, 0, 3, -1), act="JUMP_LEFT", land=0, origin=3),
}
JUMP_FRAMES = P.JUMP                     # 12 (standing flip)
FIRST_AIRBORNE_FRAME = P.JUMP_DEPART + 1  # move frame 7: `_airborne` is first True


def other(seat: str) -> str:
    return "B" if seat == "A" else "A"


def jump_vs_lunge(jumper: str, delay: int, jumper_armed: bool = False):
    """The jumper flips over an adjacent rival that LUNGEs `delay` ticks after the jump input.
    The opponent holds a high stance and the jumper is unarmed by default, so a clean hit is
    possible (a mid-for-mid block is a different rule, R-V05). Returns (hp before, jumper, trace)."""
    lay = LAYOUT[jumper]
    ep = duel(a=lay["a"], b=lay["b"], armed=True)
    foe = other(jumper)
    rival(ep, foe).stance = "high"
    if not jumper_armed:
        rival(ep, jumper).sword, rival(ep, jumper).stance = "none", None
    d, j, o = ep._duel, rival(ep, jumper), rival(ep, foe)
    hp0 = j.kid.hp
    assert ep.step(jumper, lay["act"])["accepted"]
    trace = []
    for t in range(JUMP_FRAMES + 4):
        if t == delay:
            assert ep.step(foe, "LUNGE")["accepted"]
        pre_frame = d._move_frame[jumper]      # frames of the jump already run before this tick
        ep.tick()
        trace.append({"t": t, "jump_frame": pre_frame + 1,
                      "cell_col": j.kid.cell[2], "hp": j.kid.hp,
                      "foe_phase": o.attack["phase"] if o.attack else None,
                      "knocked_down": j.knocked_down})
    return hp0, j, trace


# --- tests that must FAIL on the base commit (acceptance tests for a fix) -----------------
@pytest.mark.parametrize("jumper", ["A", "B"])
@pytest.mark.parametrize("delay", [4, 5, 6, 7])
def test_a_lunge_that_goes_active_while_the_jumper_is_airborne_does_not_hit_it(jumper, delay):
    """Delays 4..7: both active lunge ticks fall on jump frames 7..11, the frames the engine
    itself calls airborne (the KICK window). Same rule the sweep already follows (R-V11)."""
    hp0, j, trace = jump_vs_lunge(jumper, delay)
    assert j.kid.hp == hp0, f"hit mid-flight: {trace}"
    assert j.kid.cell[2] == LAYOUT[jumper]["land"], f"jump was cancelled: {trace}"
    # Setup check, after the behaviour asserts (a cancelled jump resets its frame counter, so the
    # check is only meaningful when the jump ran on): the lunge really was active in flight.
    active = [r for r in trace if r["foe_phase"] == "active"]
    assert active and all(r["jump_frame"] >= FIRST_AIRBORNE_FRAME for r in active), active


@pytest.mark.parametrize("jumper", ["A", "B"])
def test_an_airborne_flip_is_not_pushed_back_in_front_of_the_rival(jumper):
    """The symptom in Saad's words: the jumper must not end where it started (or behind)."""
    lay = LAYOUT[jumper]
    _, j, _ = jump_vs_lunge(jumper, 5)
    crossed = j.kid.cell[2] > lay["origin"] if jumper == "A" else j.kid.cell[2] < lay["origin"]
    assert crossed, f"jumper ended at col {j.kid.cell[2]}, take-off col {lay['origin']}"


def test_seats_are_symmetric_for_a_jump_over_a_lunge():
    """Same distances, mirrored: the hit/no-hit outcome per delay must be identical for A and B,
    and the airborne-window delays must not hit."""
    outcome = {s: [jump_vs_lunge(s, dl)[1].kid.hp for dl in range(0, 10)] for s in "AB"}
    assert outcome["A"] == outcome["B"]
    assert all(hp == 3 for hp in outcome["A"][4:8]), outcome


@pytest.mark.parametrize("mode", ["baseline", "ai"])
@pytest.mark.parametrize("human", ["A", "B"])
def test_scripted_baseline_and_tr2_cannot_cancel_an_airborne_jump(mode, human):
    """Reproduction against the shipped opponents (`baseline`: scripted baseline; `ai`: TR-2,
    scroll-run-3 weights through `agents.modes`). A human seat flips over the adjacent AI seat
    at many offsets; no hit may land on a tick that started with the jump in engine-airborne
    frames (move frame >= 7). Fails today."""
    bad = []
    n = 0
    for seed in (0, 1):
        for gap in (1, 2):
            for start in range(4, 44, 4):
                r = _ai_jump_trial(mode, human, seed, gap, start)
                if r is None:
                    continue
                n += 1
                if r["airborne_hit"]:
                    bad.append((seed, gap, start, r))
    assert n >= 30, f"too few jump trials ran ({n})"
    assert not bad, f"{len(bad)} of {n} jumps hit while airborne; first: {bad[0]}"


def _ai_jump_trial(mode: str, human: str, seed: int, gap: int, start_tick: int):
    ai = other(human)
    d = 1 if human == "A" else -1
    hc = 2 if human == "A" else 7
    starts = dict(arena.STARTS, **{human: (2, 0, hc, d), ai: (2, 0, hc + d * gap, -d)})
    ep = VersusEpisode(arena.situation("A"), starts, seed)
    rv = modes.make_seat_rival(mode)
    act = "JUMP_RIGHT" if human == "A" else "JUMP_LEFT"
    h, duel_ = rival(ep, human), ep._duel
    jumped = False
    for t in range(start_tick + 36):
        modes.step_ai_seat(ep, rv, ai)
        if t == start_tick and act in ep.legal_actions(human):
            ep.step(human, act)
            jumped = True
        frame, effect, hp = duel_._move_frame[human], (h.plan or {}).get("effect"), h.kid.hp
        ep.tick()
        if jumped and effect in V.JUMPS and frame >= P.JUMP_DEPART and hp > h.kid.hp:
            return {"airborne_hit": True, "frame": frame + 1, "tick": t}
        if duel_.terminal:
            break
    return {"airborne_hit": False} if jumped else None


# --- controls: PASS today and must keep passing (no unconditional invulnerability) --------
@pytest.mark.parametrize("jumper", ["A", "B"])
def test_control_a_lunge_that_lands_on_the_take_off_frames_still_hits(jumper):
    """Delay 0: the lunge goes active on jump frames 3-4, before the engine's take-off. The
    fix must not make the whole jump safe (Saad: no unconditional jump invulnerability). Where
    the safe window really starts (frame 3, 5, 7?) is a design decision for Saad; if it moves
    earlier than frame 5, change this control with his decision, not before."""
    hp0, j, trace = jump_vs_lunge(jumper, 0)
    assert j.kid.hp == hp0 - 1, trace


@pytest.mark.parametrize("jumper", ["A", "B"])
def test_control_a_grounded_rival_in_front_is_hit_without_a_jump(jumper):
    lay = LAYOUT[jumper]
    ep = duel(a=lay["a"], b=lay["b"], armed=True)
    foe = other(jumper)
    rival(ep, foe).stance = "high"
    rival(ep, jumper).sword, rival(ep, jumper).stance = "none", None
    hp0 = rival(ep, jumper).kid.hp
    ep.step(foe, "LUNGE")
    run(ep, V.LUNGE_WINDUP + V.LUNGE_ACTIVE + 1)
    assert rival(ep, jumper).kid.hp == hp0 - 1


@pytest.mark.parametrize("jumper", ["A", "B"])
def test_control_the_sweep_already_misses_an_airborne_jumper(jumper):
    """R-V11 precedent: 'avoided by a low stance or being airborne'. The lunge is the odd one out."""
    lay = LAYOUT[jumper]
    ep = duel(a=lay["a"], b=lay["b"], armed=True)
    foe = other(jumper)
    ep.step(jumper, lay["act"])
    run(ep, 4)
    ep.step(foe, "SWEEP")                       # active 2 ticks later: jump frames 7-8
    run(ep, JUMP_FRAMES)
    assert not rival(ep, jumper).knocked_down
    assert rival(ep, jumper).kid.cell[2] == lay["land"]


def test_control_engine_cell_stays_at_take_off_while_the_sprite_is_in_the_air():
    """Why the lunge connects: engine position is the take-off cell for all 11 frames of the
    flip, while the observed motion already reports a landing 3 cells away."""
    lay = LAYOUT["A"]
    ep = duel(a=lay["a"], b=lay["b"], armed=True)
    ep.step("A", lay["act"])
    run(ep, 9)
    j = rival(ep, "A")
    assert j.kid.cell[2] == lay["origin"]
    assert j.plan["to"][2] == lay["land"]
    assert ep._duel.airborne_jump("A")
