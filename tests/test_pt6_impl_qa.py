"""PT-6-impl QA (Gate 1): independent probes of the lethal-spike rule. Added by QA; production untouched."""

from __future__ import annotations

import pytest

from pop import arena
from pop import tiles as T
from pop.versus import VersusEpisode

SPIKE = (2, 2, 2)


def ep_at(seat, start):
    other = "B" if seat == "A" else "A"
    return VersusEpisode(arena.situation("A"), {seat: start, other: (3, 2, 7, -1)}, 0, guard_posts={})


def rival(ep, seat):
    return ep._duel.rivals[seat]


@pytest.mark.parametrize("seat", ["A", "B"])
@pytest.mark.parametrize("timer", [0, 9])
@pytest.mark.parametrize("hp", [1, 3])
@pytest.mark.parametrize("side,d", [(1, -1), (3, +1)])
def test_a_direct_hit_push_onto_spikes_kills_at_any_hearts_and_timer(seat, timer, hp, side, d):
    """The guard-hit route (Duel._hit is what a guard stab calls): the push lands on spikes."""
    ep = ep_at(seat, (2, 2, side, d))
    duel = ep._duel
    duel.mech.spikes[SPIKE] = timer
    r = rival(ep, seat)
    r.kid.hp = hp
    duel._hit(r, -d, "guard")                       # pushed toward the spike cell
    for _ in range(3):
        ep.tick()
    assert r.kid.cell == SPIKE or r.kid.posture == "dead"
    assert r.kid.posture == "dead"
    if hp > 1:                                      # at 1 heart the hit itself kills first
        assert r.terminal == "died:spikes" and r.kid.cell == SPIKE


def test_a_pushed_but_downed_body_next_to_spikes_survives():
    ep = ep_at("A", (2, 2, 1, +1))
    duel = ep._duel
    r = rival(ep, "A")
    r.knocked_down = 40
    duel._hit(r, +1, "guard")
    for _ in range(3):
        ep.tick()
    assert r.kid.cell == (2, 2, 1) and r.kid.posture != "dead"


def test_legal_actions_do_not_read_the_spike_tile():
    """Same cell, same facing: the legal list is identical whether the next cell is spikes or floor."""
    a = ep_at("A", (2, 2, 1, +1))
    b = ep_at("A", (2, 2, 1, +1))
    b._duel.geom.set_tile(SPIKE, T.FLOOR)
    # RIG (R-V27, pre-existing) reads the rigged tile type, so it is the one action that may differ.
    assert [x for x in a.legal_actions("A") if x != "RIG"] == [x for x in b.legal_actions("A") if x != "RIG"]
    assert "STEP_RIGHT" in a.legal_actions("A") and "RIGHT" in a.legal_actions("A")


@pytest.mark.parametrize("seat", ["A", "B"])
def test_a_standing_jump_that_lands_on_a_spike_cell_kills(seat):
    """Landing (not passage) is lethal: a short hop from col 1 landing on col 2 is not a flip over it."""
    ep = ep_at(seat, (2, 2, 1, +1))
    ep.step(seat, "JUMP_RIGHT")
    for _ in range(24):
        ep.tick()
    r = rival(ep, seat)
    # A flip from col 1 must not end grounded on the spike cell alive.
    assert not (r.kid.cell == SPIKE and r.kid.posture == "standing")


def test_observation_and_result_expose_no_spike_ownership_or_seed():
    ep = ep_at("A", (2, 2, 1, +1))
    blob = repr(ep.observe("A")) + repr(ep.observe("B"))
    for word in ("seed", "owner", "died:spikes"):
        assert word not in blob
