"""PT-2-fix (Saad #228, #229, issue #53): a rival's lunge misses a jumping rival from move frame 7.

Design (R-V22, amended; docs/RULE_SOURCE_MAP.md): while a rival is in flight of a flip and its
move frame is 7 or later (the engine's own `_airborne`; a running flip is counted from the start
of its move, run-up included), a lunge by the OTHER RIVAL does not hit it. Earlier frames
(take-off, run-up) still hit, an armed jumper may still parry in the air (R-V05), and guards keep
their stab rule. No unconditional invulnerability.

The "missed from frame 7" tests fail on the base commit c8dddc7 and were written before the change.
"""

from __future__ import annotations

import pytest

from pop import physics as P
from pop.versus import VersusEpisode
from tests.test_flip_review import PARKED, episode, me, where
from tests.test_pt2_jump_over_opponent import LAYOUT, other
from tests.test_swordplay import duel, rival

WINDOW_FROM = 7                  # first move frame the lunge misses (Saad #228, #229)

RUNNING = {                      # gap 2 so the run-up cell is free and the flip clears the foe
    "A": dict(a=(2, 0, 2, +1), b=(2, 0, 4, -1), act="RUN_JUMP_RIGHT", land=7),
    "B": dict(a=(2, 0, 4, +1), b=(2, 0, 6, -1), act="RUN_JUMP_LEFT", land=1),
}
STANDING = {s: dict(LAYOUT[s]) for s in "AB"}


def _fly(lay, jumper, delay, stance=None, foe_stance="high"):
    """The jumper flips; the foe LUNGEs `delay` ticks later. Returns (hp lost, final col,
    move frame of the first tick on which the lunge was active, or None)."""
    ep = duel(a=lay["a"], b=lay["b"], armed=True)
    foe = other(jumper)
    j, o = rival(ep, jumper), rival(ep, foe)
    o.stance = foe_stance
    if stance is None:
        j.sword, j.stance = "none", None
    else:
        j.stance = stance
    hp0, d, first = j.kid.hp, ep._duel, None
    assert ep.step(jumper, lay["act"])["accepted"]
    for t in range(28):
        if t == delay:
            assert ep.step(foe, "LUNGE")["accepted"]
        pre = d._move_frame[jumper]          # a hit cancels the move and zeroes its counter
        ep.tick()
        if first is None and o.attack and o.attack["phase"] == "active":
            first = pre + 1
    return hp0 - j.kid.hp, j.kid.cell[2], first


@pytest.mark.parametrize("jumper", ["A", "B"])
@pytest.mark.parametrize("delay", range(0, 10))
def test_standing_flip_is_hit_before_frame_7_and_missed_from_frame_7(jumper, delay):
    lost, col, first = _fly(STANDING[jumper], jumper, delay)
    assert first is not None
    if first < WINDOW_FROM:
        assert lost == 1 and col != STANDING[jumper]["land"], (first, lost, col)
    else:
        assert lost == 0 and col == STANDING[jumper]["land"], (first, lost, col)


@pytest.mark.parametrize("jumper", ["A", "B"])
@pytest.mark.parametrize("delay", range(0, 10))
def test_running_flip_misses_from_move_frame_7(jumper, delay):
    lost, col, first = _fly(RUNNING[jumper], jumper, delay)
    assert first is not None
    if first >= WINDOW_FROM:
        assert lost == 0 and col == RUNNING[jumper]["land"], (first, lost, col)


@pytest.mark.parametrize("jumper", ["A", "B"])
def test_a_running_flip_can_still_be_hit_on_an_early_frame(jumper):
    """Not blanket invulnerability: some delay must still land a hit, and only before frame 7."""
    runs = {dl: _fly(RUNNING[jumper], jumper, dl) for dl in range(0, 10)}
    hits = [dl for dl, r in runs.items() if r[0] == 1]
    assert hits, "no early lunge ever hits a running flip"
    assert all(runs[dl][2] < WINDOW_FROM for dl in hits)


@pytest.mark.parametrize("jumper", ["A", "B"])
def test_armed_jumper_in_a_different_stance_is_missed_in_the_window(jumper):
    lost, col, first = _fly(STANDING[jumper], jumper, 5, stance="low")
    assert first >= WINDOW_FROM and lost == 0 and col == STANDING[jumper]["land"]


@pytest.mark.parametrize("jumper", ["A", "B"])
def test_armed_same_stance_parry_in_the_air_is_kept(jumper):
    """#229: the in-air parry stays (a block, not a hit)."""
    for delay in range(0, 10):
        lost, col, _ = _fly(STANDING[jumper], jumper, delay, stance="high")
        assert lost == 0 and col == STANDING[jumper]["land"], delay


def test_a_guard_stab_is_unchanged():
    """Guards keep their stab rule (#228): the existing guard test (stab on frame 6) still holds."""
    ep = episode((2, 0, 3, +1), PARKED, posts={"g": (2, 0, (4, 4), -1)})
    ep.step("A", "JUMP_RIGHT")
    d, stab = ep._duel, []
    for _ in range(P.JUMP + 2):
        hp = me(ep, "A")["hp"]
        ep.tick()
        if me(ep, "A")["hp"] < hp:
            stab.append(d._move_frame["A"])
    assert me(ep, "A")["hp"] == 2 and where(ep, "A") != (2, 0, 6)
    assert stab, "the guard never stabbed"


def test_the_fix_changes_no_observation_keys():
    ep = duel(a=(2, 0, 2, +1), b=(2, 0, 3, -1), armed=True)
    keys = {s: sorted(ep.observe(s)) for s in "AB"}
    ep.step("A", "JUMP_RIGHT")
    for _ in range(8):
        ep.tick()
        for s in "AB":
            assert sorted(ep.observe(s)) == keys[s]
    assert isinstance(ep, VersusEpisode)


def test_the_encoded_observation_keeps_its_shape_through_a_flip():
    from agents.rl.encoder import N_FEATURES, Encoder
    ep = duel(a=(2, 0, 2, +1), b=(2, 0, 3, -1), armed=True)
    enc = Encoder()
    ep.step("A", "JUMP_RIGHT")
    for _ in range(10):
        ep.tick()
        assert len(enc.encode(ep.observe("B"), tuple(ep.legal_actions("B")))) == N_FEATURES
