"""QA (TR3-ACT-fix-qa) independent probe of the D1 repair at 44fda47. Offline, no training."""
from __future__ import annotations

import pytest

from evaluation.tr3_act_eval import EVERY, combos, make, play, tuning_starts
from pop import arena
from pop.versus import Duel, VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner

OPPS = ["ai", "baseline-weapon-spk4", "baseline-4-spk1", "baseline-disguise-spk1", "lurk"]


@pytest.fixture
def engine_calls():
    calls, real = [], Duel.drop_sword

    def counting(self, r, behind):
        calls.append(r.seat)
        return real(self, r, behind)
    Duel.drop_sword = counting
    try:
        yield calls
    finally:
        Duel.drop_sword = real


def test_one_shared_meter_equals_engine_per_victim_seat_over_all_seats_and_starts(engine_calls):
    """All 32 combos (both seats, both start orders) x 5 opponents, ONE meter across every game (no double
    counting across resets or new episodes). A victim in seat X is credited to the other seat as attacker."""
    from agents.rl.tr3 import KickMeter
    meter = KickMeter()
    by_victim = {"A": 0, "B": 0}
    for opp in OPPS:
        for (p, seat, first) in combos():
            del engine_calls[:]
            play(make("baseline-kick-v1"), make(opp), p, seat, first, 10000, meter=meter)
            for v in engine_calls:
                by_victim[v] += 1
    c = meter.counts
    got_victim_a = c["B"]["disarms_by_kick"] + c["B"]["disarms_other"]
    got_victim_b = c["A"]["disarms_by_kick"] + c["A"]["disarms_other"]
    assert sum(by_victim.values()) > 0
    assert (got_victim_a, got_victim_b) == (by_victim["A"], by_victim["B"])


def test_rematch_on_the_same_runner_does_not_double_count(engine_calls):
    from agents.rl.tr3 import KickMeter, metered_episode_factory
    for p in range(4):
        a, b = tuning_starts()[p]
        meter = KickMeter()
        fac = metered_episode_factory(lambda: VersusEpisode(arena.situation("A"), {"A": a, "B": b}, 0, 3600,
                                                            arena.GUARD_POSTS), meter)
        runner = VersusRunner(fac, {"A": make("baseline-kick-v1"), "B": make("ai")}, decision_every=EVERY,
                              limits=VersusLimits(max_frames=3600), copy_mode="json", threaded=False,
                              clock=lambda: 0.0)
        for seed in (10000, 10001, 10000):
            del engine_calls[:]
            before = meter.totals()
            runner.run(seed)
            after = meter.totals()
            d = sum(after[f] - before[f] for f in ("disarms_by_kick", "disarms_other"))
            assert d == len(engine_calls)
