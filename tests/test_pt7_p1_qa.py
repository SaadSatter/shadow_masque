"""PT-7-p1-qa (Gate 1): independent checks of PT-7 part 1, written by QA, not by the Tech Lead.
Helpers are reused from the Tech Lead's test module; every assertion here is new."""

from __future__ import annotations

import json

import pytest

from pop import arena
from pop import versus as V
from tests.test_pt7_p1_protected_body import (ScriptedRng, duel, guard_duel, jump_kick, lunge,
                                              me, rival, run, sweep)


# --- disarm roll: rate, draw count, order, determinism --------------------------------
def _disarmed_after(how, seed):
    ep = duel(seed=seed, a=(2, 0, 2 if how == "kick" else 3, +1), b=(2, 0, 4, -1))
    (sweep if how == "sweep" else jump_kick)(ep)
    return rival(ep, "B").sword == "none"


@pytest.mark.parametrize("how", ["sweep", "kick"])
def test_disarm_rate_is_about_a_quarter_over_many_seeds(how):
    n = 400
    k = sum(_disarmed_after(how, s) for s in range(n))
    assert 0.18 * n < k < 0.32 * n, k            # 25 percent, binomial sigma about 2 percent of n


def test_the_real_stream_one_randrange_per_applied_knockdown_none_for_a_spent_one():
    calls = []
    ep = duel(seed=5)
    real = ep._duel.rng.randrange
    ep._duel.rng.randrange = lambda *a, **k: (calls.append(a), real(*a, **k))[1]
    sweep(ep)
    assert calls == [(4,)]
    sweep(ep)                                    # spent on the downed body: no further draw
    assert calls == [(4,)]


def test_order_is_cancel_then_roll_then_drop_then_knockdown():
    ep = duel()
    d = ep._duel
    log = []
    d.rng = ScriptedRng([0])
    rr = d.rng.randrange
    d.rng.randrange = lambda n: (log.append(("roll", rival(ep, "B").knocked_down)), rr(n))[1]
    real_cancel, real_drop = d.cancel, d.drop_sword
    d.cancel = lambda seat: (log.append(("cancel", rival(ep, "B").knocked_down)), real_cancel(seat))[1]
    d.drop_sword = lambda r, behind: (log.append(("drop", r.knocked_down)), real_drop(r, behind))[1]
    sweep(ep)
    names = [x[0] for x in log if x[0] in ("cancel", "roll", "drop")]
    assert names[-3:] == ["cancel", "roll", "drop"], names
    assert [x[1] for x in log if x[0] in ("roll", "drop")] == [0, 0]   # knockdown comes after the drop
    assert rival(ep, "B").knocked_down > 0 and rival(ep, "B").sword == "none"


def test_no_draw_for_a_spent_hit_on_a_downed_rival_or_guard():
    ep = duel()
    ep._duel.rng = ScriptedRng([0])
    rival(ep, "B").knocked_down = 40
    for _ in range(2):
        sweep(ep)
    assert ep._duel.rng.log == []
    ep2, g = guard_duel()
    ep2._duel.rng = ScriptedRng([0])
    sweep(ep2)
    assert ep2._duel.rng.log == []


def test_guaranteed_dive_kick_disarm_is_gone():
    assert {_disarmed_after("kick", s) for s in range(40)} == {True, False}


def test_same_seed_same_actions_identical_trace_with_a_roll():
    def go():
        ep = duel(seed=11, a=(2, 0, 2, +1))
        jump_kick(ep)
        sweep(ep)
        return json.dumps(ep._duel.snapshot(), sort_keys=True, default=str)
    assert go() == go()


# --- protected body ---------------------------------------------------------------------
def test_downed_rival_takes_no_damage_from_repeated_lunges():
    ep = duel()
    rival(ep, "B").knocked_down = 60
    for _ in range(3):
        lunge(ep)
    assert me(ep, "B")["hp"] == 3 and rival(ep, "B").kid.cell == (2, 0, 4)
    assert rival(ep, "A").sword == "drawn" and rival(ep, "A").kid.cell == (2, 0, 3)


def test_thrown_sword_does_not_hurt_a_downed_rival():
    ep = duel(a=(2, 0, 2, +1), b=(2, 0, 5, -1))
    rival(ep, "B").knocked_down = 60
    ep.step("A", "THROW")
    run(ep, 30)
    assert me(ep, "B")["hp"] == 3 and rival(ep, "B").alive


# --- counter-disarm gate ----------------------------------------------------------------
def _cd(downed: bool, k: int):
    ep = duel()
    a, b = rival(ep, "A"), rival(ep, "B")
    a.stance = "high"
    b.stance, b.stance_change = "mid", ("high", k)
    if downed:
        b.knocked_down = 30
    ep.step("A", "LUNGE")
    run(ep, V.LUNGE_WINDUP + 1)
    return a, b


def test_downed_defender_queued_stance_change_is_otherwise_untouched():
    for k in range(1, 4):
        _, bs = _cd(False, k)
        _, bd = _cd(True, k)
        assert (bd.stance, bd.stance_change) == (bs.stance, bs.stance_change), k


def test_the_attacker_keeps_its_sword_against_a_downed_defender():
    for k in range(1, 4):
        a, _ = _cd(True, k)
        assert a.sword == "drawn"


# --- hidden information -----------------------------------------------------------------
def _seat_view(ep, seat):
    return json.dumps([ep.observe(seat), list(ep.legal_actions(seat))], sort_keys=True, default=str)


def test_no_roll_outcome_is_visible_before_the_knockdown_frame():
    win = next(s for s in range(60) if _disarmed_after("sweep", s))
    loss = next(s for s in range(60) if not _disarmed_after("sweep", s))
    e1, e2 = duel(seed=win), duel(seed=loss)
    for seat in ("A", "B"):
        assert _seat_view(e1, seat) == _seat_view(e2, seat)
    e1.step("A", "SWEEP")
    e2.step("A", "SWEEP")
    for _ in range(V.SWEEP_FRAMES + 2):
        e1.tick()
        e2.tick()
        if rival(e1, "B").knocked_down or rival(e2, "B").knocked_down:
            break                                # the event frame itself: the outcome may show now
        for seat in ("A", "B"):
            assert _seat_view(e1, seat) == _seat_view(e2, seat)


def test_downed_guard_observation_keeps_its_shape_and_leaks_no_rng_words():
    ep, g = guard_duel()
    assert set(ep.observe("A")) == set(duel().observe("A"))
    flat = json.dumps(ep.observe("A"), default=str).lower()
    for word in ("rng", "seed", "randrange"):
        assert word not in flat


# --- spk2 (provisional: decision #275 revises the bot after 3c6ebcd) --------------------
def test_spk2_overrides_only_the_protected_body_rule():
    from agents import protected_aware as P
    from agents import spike_aware as S
    from agents.weapon_baseline import WeaponBaseline
    assert {n for n in vars(P.ProtectedAwareWeaponBaseline) if not n.startswith("__")} == {"_favours", "choose"}
    assert {n for n in vars(P.ProtectedAwareWeaponExecutor) if not n.startswith("__")} == {"_attack"}
    assert issubclass(P.ProtectedAwareWeaponExecutor, S.SpikeAwareWeaponExecutor)
    assert issubclass(P.ProtectedAwareWeaponBaseline, WeaponBaseline)


def test_spk2_equals_spk1_decisions_while_no_figure_is_protected():
    from agents import modes
    from pop.seats import WaitController
    from pop.versus import VersusEpisode
    from pop.versus_runner import VersusLimits, VersusRunner

    def inputs(name, a, b):
        def factory():
            return VersusEpisode(arena.situation("A"), {"A": a, "B": b}, 0, guard_posts={})
        r = VersusRunner(factory, {"A": modes.make_controller(name), "B": WaitController()},
                         limits=VersusLimits(max_frames=24), threaded=False).run(0)
        return [(x["frame"], x["input"]) for x in r["traces"]["A"] if "input" in x]
    for a, b in [((6, 2, 3, +1), (6, 2, 6, -1)), ((6, 2, 2, +1), (6, 2, 7, -1))]:
        assert inputs("baseline-weapon-spk1", a, b) == inputs("baseline-weapon-spk2", a, b)


def test_registration_leaves_the_other_bots_resolving_as_before():
    from agents import modes
    from evaluation import controllers as C
    for n in ("baseline-weapon-spk1", "baseline-4-spk1", "baseline-disguise-spk1",
              "baseline-weapon", "baseline-disguise"):
        assert C.make_scripted(n).name == n
        assert modes.make_controller(n).name == n
    assert C.describe(C.make_scripted("baseline-weapon-spk1"))["version"] == "spk1"
    assert C.describe(C.make_scripted("baseline-weapon-spk2"))["bot_module"] == "agents.protected_aware"
