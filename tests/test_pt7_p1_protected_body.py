"""PT-7 part 1 (decisions #248, #250, #251, #254, #259, #264, #273): a downed body is protected,
a kick or sweep on a drawn rival disarms 25 percent of the time, a downed rival cannot
counter-disarm. Written before the engine change (failing first)."""

from __future__ import annotations

import json
import random

import pytest

from pop import arena
from pop import versus as V
from pop.versus import VersusEpisode
from tests.t28_view import room_me

AWAY = {"A": (1, 2, 2, +1), "B": (3, 2, 7, -1)}


def duel(a=(2, 0, 3, +1), b=(2, 0, 4, -1), seed=0, armed=True, posts=None) -> VersusEpisode:
    starts = dict(arena.STARTS, A=a, B=b)
    kw = {} if posts is None else {"guard_posts": posts}
    ep = VersusEpisode(arena.situation("A"), starts, seed, **kw)
    if armed:
        for seat in ("A", "B"):
            ep.step(seat, "DRAW")
        run(ep, V.DRAW_FRAMES + 1)
    return ep


def run(ep, n):
    for _ in range(n):
        ep.tick()


def rival(ep, seat):
    return ep._duel.rivals[seat]


def me(ep, seat):
    return room_me(ep, seat)


class ScriptedRng:
    """Records every call; randrange answers from a queue, choice picks the first item."""

    def __init__(self, rolls=()):
        self.rolls, self.log = list(rolls), []

    def randrange(self, n):
        self.log.append(("randrange", n))
        return self.rolls.pop(0) if self.rolls else 1

    def choice(self, seq):
        self.log.append(("choice", tuple(seq)))
        return seq[0]


def lunge(ep, seat="A"):
    ep.step(seat, "LUNGE")
    run(ep, V.LUNGE_WINDUP + V.LUNGE_ACTIVE + 1)


def sweep(ep, seat="A"):
    ep.step(seat, "SWEEP")
    run(ep, V.SWEEP_FRAMES + 1)


def jump_kick(ep, seat="A"):
    ep.step(seat, "JUMP_RIGHT")
    run(ep, 7)
    ep.step(seat, "KICK")
    run(ep, V.KICK_FRAMES + 2)


def guard_duel(downed=30):
    ep = duel(a=(4, 2, 3, +1), b=AWAY["B"], posts=arena.GUARD_POSTS)
    g = ep._duel.guards["barracks"]
    g.col, g.facing, g.sword, g.knocked_down, g.stance = 4, -1, "drawn", downed, "mid"
    return ep, g


# (a) protected body ------------------------------------------------------
def test_lunge_on_a_downed_rival_is_spent():
    ep = duel()
    rival(ep, "B").knocked_down = 8
    lunge(ep)
    assert me(ep, "B")["hp"] == 3 and rival(ep, "B").invulnerable == 0
    assert rival(ep, "B").kid.cell == (2, 0, 4)                 # not pushed


def test_lunge_spent_means_no_block_pushback_on_the_attacker():
    ep = duel()
    rival(ep, "B").knocked_down = 8
    rival(ep, "B").stance = rival(ep, "A").stance               # would block if standing
    lunge(ep)
    assert rival(ep, "A").kid.cell == (2, 0, 3)


def test_second_sweep_on_a_downed_rival_does_nothing():
    ep = duel()
    ep._duel.rng = ScriptedRng()
    rival(ep, "B").knocked_down = 8
    sweep(ep)
    assert rival(ep, "B").knocked_down < 8                      # kept counting down, never refreshed to 10
    assert ep._duel.rng.log == []                               # no roll
    assert rival(ep, "B").sword == "drawn"


def test_second_kick_on_a_downed_rival_does_nothing():
    ep = duel(a=(2, 0, 2, +1), b=(2, 0, 4, -1))
    ep._duel.rng = ScriptedRng()
    rival(ep, "B").knocked_down = 40
    jump_kick(ep)
    assert 0 < rival(ep, "B").knocked_down < 40 and ep._duel.rng.log == []
    assert rival(ep, "B").sword == "drawn"


def test_thrown_sword_is_harmless_to_a_downed_rival():
    ep = duel(a=(2, 0, 1, +1), b=(2, 0, 5, -1))
    rival(ep, "B").stance = "low"
    rival(ep, "B").knocked_down = 30
    ep.step("A", "THROW")
    run(ep, V.THROW_RELEASE + 4)
    assert me(ep, "B")["hp"] == 3 and rival(ep, "B").invulnerable == 0
    assert ep._duel.flying == [] and len(ep._duel.swords) == 1  # rests where it met the body


def test_guard_stab_on_a_downed_rival_does_nothing():
    ep = duel(a=(4, 2, 3, +1), b=AWAY["B"], posts=arena.GUARD_POSTS, armed=False)
    g = ep._duel.guards["barracks"]
    rival(ep, "A").knocked_down = 60
    g.col, g.facing, g.sword, g.stance, g.knocked_down = 4, -1, "drawn", "mid", 0
    g.attack = {"kind": "lunge", "phase": "active", "frame": 0, "total": 9, "resolved": False,
                "height": "mid"}
    ep._duel._contacts()
    assert me(ep, "A")["hp"] == 3 and rival(ep, "A").kid.posture != "dead"
    assert rival(ep, "A").invulnerable == 0


def test_lunge_on_a_downed_guard_is_spent_and_the_guard_is_not_downed():
    ep, g = guard_duel()
    lunge(ep)
    assert g.downed is False


def test_thrown_sword_does_not_knock_out_a_downed_guard():
    ep, g = guard_duel()
    g.stance = "low"                                            # A throws mid: not deflected
    ep.step("A", "THROW")
    run(ep, V.THROW_RELEASE + 4)
    assert g.downed is False


def test_a_lunge_on_a_body_whose_protection_ended_hits():
    ep = duel()
    rival(ep, "B").sword, rival(ep, "B").stance = "none", None
    lunge(ep)
    assert me(ep, "B")["hp"] == 2


def test_protection_covers_nine_contact_frames_after_the_knockdown():
    ep = duel()
    d = ep._duel
    seen = []
    real = d._contacts

    def spy():
        seen.append(rival(ep, "B").knocked_down)
        real()
    d._contacts = spy
    ep.step("A", "SWEEP")
    while rival(ep, "B").knocked_down == 0:
        ep.tick()
    start = len(seen)
    run(ep, 14)
    after = seen[start:]
    assert V.KNOCKDOWN_FRAMES == 10
    assert all(x > 0 for x in after[:9]) and after[9] == 0       # 9 contact frames


def test_hazards_still_act_on_a_downed_body():
    ep = duel()
    r = rival(ep, "B")
    r.knocked_down = 30
    r._hurt(1, "died:trap")                                     # environmental path unchanged (#248)
    assert me(ep, "B")["hp"] == 2


# (b) 25 percent disarm roll ----------------------------------------------
@pytest.mark.parametrize("how", ["sweep", "kick"])
def test_roll_success_disarms_with_draw_order(how):
    ep = duel(a=(2, 0, 2 if how == "kick" else 3, +1), b=(2, 0, 4, -1))
    ep._duel.rng = ScriptedRng([0])
    (sweep if how == "sweep" else jump_kick)(ep)
    assert ep._duel.rng.log == [("randrange", 4), ("choice", (1, 2))]
    assert rival(ep, "B").sword == "none" and rival(ep, "B").knocked_down > 0
    assert me(ep, "B")["hp"] == 3


@pytest.mark.parametrize("how", ["sweep", "kick"])
def test_roll_failure_keeps_the_sword(how):
    ep = duel(a=(2, 0, 2 if how == "kick" else 3, +1), b=(2, 0, 4, -1))
    ep._duel.rng = ScriptedRng([1])
    (sweep if how == "sweep" else jump_kick)(ep)
    assert ep._duel.rng.log == [("randrange", 4)]
    assert rival(ep, "B").sword == "drawn" and rival(ep, "B").knocked_down > 0


@pytest.mark.parametrize("sword", ["sheathed", "none"])
def test_no_roll_for_a_sheathed_or_unarmed_rival(sword):
    ep = duel(armed=False)
    ep._duel.rng = ScriptedRng([0])
    rival(ep, "B").sword = sword
    sweep(ep)
    assert ep._duel.rng.log == [] and rival(ep, "B").knocked_down > 0


def test_no_roll_for_a_blocked_sweep():
    ep = duel()
    ep._duel.rng = ScriptedRng([0])
    rival(ep, "B").stance = "low"
    sweep(ep)
    assert ep._duel.rng.log == [] and rival(ep, "B").knocked_down == 0


def test_no_roll_for_a_guard():
    ep = duel(a=(4, 2, 3, +1), b=AWAY["B"], posts=arena.GUARD_POSTS)
    g = ep._duel.guards["barracks"]
    g.col, g.facing, g.sword, g.stance = 4, -1, "drawn", "mid"
    ep._duel.rng = ScriptedRng([0])
    sweep(ep)
    assert ep._duel.rng.log == [] and g.sword == "drawn" and g.knocked_down > 0


def test_roll_is_deterministic_for_a_seed():
    def trace():
        ep = duel(seed=7)
        sweep(ep)
        return json.dumps(ep._duel.snapshot(), sort_keys=True, default=str)
    assert trace() == trace()


def test_real_rng_uses_one_randrange_four_draw():
    ep = duel(seed=3)
    first = random.Random(3).randrange(4)
    sweep(ep)
    assert (rival(ep, "B").sword == "none") == (first == 0)


# (d) counter-disarm ------------------------------------------------------
def _counter_disarm(downed: bool, k: int) -> bool:
    ep = duel()
    a, b = rival(ep, "A"), rival(ep, "B")
    a.stance = "high"
    b.stance, b.stance_change = "mid", ("high", k)
    if downed:
        b.knocked_down = 30
    ep.step("A", "LUNGE")
    run(ep, V.LUNGE_WINDUP + 1)
    return a.sword != "drawn"


def test_a_standing_defender_can_still_counter_disarm_control():
    assert any(_counter_disarm(False, k) for k in range(1, 4))


def test_a_downed_defender_cannot_counter_disarm():
    assert not any(_counter_disarm(True, k) for k in range(1, 4))


# simultaneous attackers (#273: keep today's order) -----------------------
def test_kick_and_lunge_on_one_body_is_deterministic():
    def go():
        ep = duel(a=(2, 0, 2, +1), b=(2, 0, 4, -1))
        ep.step("A", "JUMP_RIGHT")
        ep.step("B", "LUNGE")
        run(ep, 14)
        return json.dumps(ep._duel.snapshot(), sort_keys=True, default=str)
    assert go() == go()


# leaks: nothing new is observable ----------------------------------------
def test_observation_keys_do_not_change_after_a_knockdown_roll():
    base = set(duel().observe("A"))
    ep = duel()
    ep._duel.rng = ScriptedRng([0])
    sweep(ep)
    assert set(ep.observe("A")) == base
    assert set(ep.observe("B")) == base


def test_a_downed_guard_reads_as_knocked_down_after_a_lunge():
    ep, g = guard_duel()
    lunge(ep)
    figs = ep.observe("A")["figures"]
    assert any(f["posture"] == "knocked_down" for f in figs)
