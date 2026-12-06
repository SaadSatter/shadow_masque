"""PT-7-TL: knockdown combat, today's behaviour and the proposed rule (docs/final/orchestration/reports/PT-7-TL-tech-lead.md).

The `test_today_*` tests pin what the engine does at experiment/scroll 4568dbf.
They pass now and must be flipped by whoever implements the rule (listed in the
report, "Existing-test impact"). The `test_proposed_*` tests state the proposed rule and are
strict xfail: they fail today, and XPASS (an error) once the engine implements it,
which is the cue to drop the marker. Nothing here changes the engine.
"""

from __future__ import annotations

import random

import pytest

from pop import versus as V
from tests.test_swordplay import duel, me, rival, run, set_stance

PROPOSED = pytest.mark.xfail(strict=True, reason="PT-7 proposed rule, not implemented (proposal only)")

# The lunge's first active contact is the 3rd tick after the press, so a knockdown
# counter of 4 reads 1 (still down) there and a counter of 3 reads 0 (recovered).
LAST_DOWN, FIRST_UP = 4, 3


def lunge_at_down(kd: int, *, seed: int = 0, sword: str = "drawn"):
    """A (mid, armed) lunges at an adjacent B whose knockdown counter is `kd` now."""
    ep = duel(seed=seed)
    b = rival(ep, "B")
    b.knocked_down = kd
    b.sword = sword
    if sword != "drawn":
        b.stance = None
    ep.step("A", "LUNGE")
    run(ep, V.LUNGE_WINDUP + 1)               # through the first active contact
    return ep


def first_rolls(seed: int, n: int) -> list[bool]:
    """The proposed roll: one `randrange(4) == 0` per attempt from the engine's rng."""
    rng = random.Random(seed)
    return [rng.randrange(4) == 0 for _ in range(n)]


# --- today ---------------------------------------------------------------
def test_today_sweep_then_lunge_hits_the_downed_rival_and_never_disarms_it():
    ep = duel()
    ep.step("A", "SWEEP")
    run(ep, V.SWEEP_FRAMES + 1)
    assert me(ep, "B")["knocked_down_frames"] > 0 and me(ep, "B")["armed"] is True
    ep.step("A", "LUNGE")
    run(ep, V.LUNGE_WINDUP + V.LUNGE_ACTIVE + 1)
    assert me(ep, "B")["hp"] == 2 and me(ep, "B")["armed"] is True       # R-V12 hit, no disarm


def test_today_the_last_knocked_down_contact_frame_is_still_a_hit():
    assert me(lunge_at_down(LAST_DOWN, sword="none"), "B")["hp"] == 2


def test_today_the_first_recovered_contact_frame_is_normal_combat():
    assert me(lunge_at_down(FIRST_UP, sword="none"), "B")["hp"] == 2     # unarmed: hit by R-V06
    assert me(lunge_at_down(FIRST_UP), "B")["hp"] == 3                   # armed, same stance: R-V05 block


def test_today_a_second_sweep_restarts_the_knockdown():
    ep = duel()
    rival(ep, "B").knocked_down = 9
    ep.step("A", "SWEEP")
    run(ep, 4)                                  # the sweep connects on its 3rd frame
    assert rival(ep, "B").knocked_down > 9 - 4  # counted down to 5 if left alone; restarted to 10 instead


def test_today_a_lunge_on_a_downed_rival_draws_nothing_from_the_engine_rng():
    ep = duel(seed=3)
    state = ep._duel.rng.getstate()
    ep2 = lunge_at_down(LAST_DOWN, seed=3)
    assert ep2._duel.rng.getstate() == state


def test_today_a_thrown_sword_hits_a_knocked_down_unarmed_rival():
    ep = duel(a=(2, 0, 2, +1), b=(2, 0, 6, -1))
    b = rival(ep, "B")
    b.sword, b.stance, b.knocked_down = "none", None, 9
    ep.step("A", "THROW")
    run(ep, V.THROW_FRAMES)
    assert me(ep, "B")["hp"] == 2


# --- proposed (strict xfail) ---------------------------------------------
@PROPOSED
@pytest.mark.parametrize("sword", ["drawn", "none"])
def test_proposed_a_lunge_on_a_knocked_down_rival_deals_no_damage(sword):
    ep = lunge_at_down(LAST_DOWN, sword=sword)
    assert me(ep, "B")["hp"] == 3


@PROPOSED
def test_proposed_a_lunge_on_a_downed_rival_does_not_push_it():
    ep = lunge_at_down(LAST_DOWN, sword="none")
    assert me(ep, "B")["col"] == 4


@PROPOSED
def test_proposed_the_disarm_roll_is_the_engines_first_draw_one_in_four():
    seeds = range(24)
    expected = {s: first_rolls(s, 1)[0] for s in seeds}
    assert any(expected.values()) and not all(expected.values())
    for s in seeds:
        ep = lunge_at_down(LAST_DOWN, seed=s)
        b = me(ep, "B")
        assert b["hp"] == 3
        assert (b["armed"] is False) == expected[s], f"seed {s}"


@PROPOSED
def test_proposed_only_one_attempt_per_knockdown():
    # A seed whose first roll fails and second would succeed: a second attempt would show.
    seed = next(s for s in range(200) if first_rolls(s, 2) == [False, True])
    ep = duel(seed=seed)
    rival(ep, "B").knocked_down = 40                  # long enough for two lunges
    for _ in range(2):
        ep.step("A", "LUNGE")
        run(ep, V.LUNGE_WINDUP + V.LUNGE_ACTIVE + V.LUNGE_RECOVERY + 1)
    assert me(ep, "B")["armed"] is True and me(ep, "B")["hp"] == 3


@PROPOSED
def test_proposed_a_sweep_on_a_downed_rival_does_not_extend_the_knockdown():
    ep = duel()
    rival(ep, "B").knocked_down = 9
    ep.step("A", "SWEEP")
    run(ep, 4)
    assert rival(ep, "B").knocked_down <= 9 - 4


@PROPOSED
def test_proposed_a_thrown_sword_does_not_hurt_a_knocked_down_rival():
    ep = duel(a=(2, 0, 2, +1), b=(2, 0, 6, -1))
    b = rival(ep, "B")
    b.sword, b.stance, b.knocked_down = "none", None, 9
    ep.step("A", "THROW")
    run(ep, V.THROW_FRAMES)
    assert me(ep, "B")["hp"] == 3
