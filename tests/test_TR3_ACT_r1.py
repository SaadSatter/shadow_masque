"""TR3-ACT-r1 (decision #292): the kicker is wired into the TR-3 opponent kinds and mix, the reward stays
untouched, kick metrics are separate from the reward, and the two #292.1 test narrowings are exact."""

from __future__ import annotations

from pathlib import Path

import pytest

from agents.modes import make_controller
from agents.rl import tr3
from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner

ROOT = Path(__file__).resolve().parent.parent


def test_resolve_kick_opponent_is_the_real_factory():
    from agents import kick_bot
    assert tr3.resolve_kick_opponent() is kick_bot.make_kick_bot
    assert tr3.KICK_OPPONENT_KIND == kick_bot.NAME == "baseline-kick-v1"
    ctrl = tr3.resolve_kick_opponent()()
    assert ctrl.name == "baseline-kick-v1" and ctrl.kind == "scripted"


def test_mix_numbers_are_292_2():
    m = tr3.TR3_MIX
    assert m["baseline-kick-v1"] == 20 and m["snapshot"] == 25
    scripted = [m[k] for k in tr3.D6_SCRIPTED_MIX]
    assert sum(scripted) == 55 and sum(m.values()) == 100
    for k, old in tr3.D6_SCRIPTED_MIX.items():
        assert m[k] == int(m[k]) and abs(m[k] - old * 55 / 75) < 1.0
    assert scripted == [15, 11, 15, 14]


def test_pre_snapshot_redistribution_is_proportional_over_the_other_kinds():
    r = tr3.mix_before_first_snapshot()
    assert "snapshot" not in r and sum(r.values()) == pytest.approx(100.0)
    assert r["baseline-kick-v1"] == pytest.approx(100 * 20 / 75)
    assert r["baseline-4-spk1"] == pytest.approx(100 * 15 / 75)
    old = {**tr3.D6_SCRIPTED_MIX, "snapshot": 25}
    assert tr3.mix_before_first_snapshot(old)["baseline-weapon-spk4"] == pytest.approx(100 * 20 / 75)


def test_no_reward_or_trainer_file_reads_the_kick_metrics():
    for rel in ("tools/rl/env.py", "tools/rl/train.py", "tools/rl/ppo.py"):
        t = (ROOT / rel).read_text()
        # TR3-WIRE: the trainer now imports the TR-3 vocabulary (`agents.rl.tr3`) by design (#291, #292), so the word
        # "tr3" is no longer forbidden; what stays forbidden is any read of the kick metrics (#292.3: reward unchanged).
        assert "KickMeter" not in t and "kick_knockdowns" not in t and "metered_episode_factory" not in t


PAIRS = [(arena.STARTS["A"], arena.STARTS["B"]), ((1, 2, 3, +1), (3, 2, 6, -1)),
         ((1, 2, 8, -1), (4, 2, 4, +1)), ((2, 2, 6, -1), (5, 2, 4, +1))]


def _run(kicker_first, seed, meter=None, frames=900, pair=0):
    a, b = PAIRS[pair]
    place = {"A": a, "B": b}
    base = lambda: VersusEpisode(arena.situation("A"), place, 0, 3600, arena.GUARD_POSTS)
    factory = tr3.metered_episode_factory(base, meter) if meter is not None else base
    ctrls = {"A": make_controller("baseline-kick-v1"), "B": make_controller("baseline-weapon-spk4")}
    if not kicker_first:
        ctrls = {"A": ctrls["B"], "B": ctrls["A"]}
    return VersusRunner(factory, ctrls, limits=VersusLimits(max_frames=frames), copy_mode="json",
                        threaded=False, clock=lambda: 0.0).run(seed)


def test_kick_meter_counts_kicks_for_the_kicker_only_and_is_deterministic():
    m1, m2 = tr3.KickMeter(), tr3.KickMeter()
    for meter in (m1, m2):
        for pair in range(len(PAIRS)):
            _run(True, 10_000, meter, frames=1800, pair=pair)
    assert m1.counts == m2.counts
    k = m1.counts["A"]
    assert k["kick_attempts"] >= 1, m1.counts
    assert m1.counts["B"]["kick_attempts"] == 0
    assert k["kick_knockdowns"] <= k["kick_attempts"]
    assert set(m1.totals()) == set(tr3.KickMeter.FIELDS)


def test_kick_meter_does_not_change_the_game():
    plain = _run(True, 10_000, frames=1800, pair=1)
    metered = _run(True, 10_000, tr3.KickMeter(), frames=1800, pair=1)
    assert plain["final_snapshot_sha256"] == metered["final_snapshot_sha256"]
    assert plain["traces"] == metered["traces"]


def test_kick_is_named_only_in_the_two_exact_files():
    names = {p.relative_to(ROOT).as_posix() for p in (ROOT / "agents").rglob("*.py")
             if "KICK" in p.read_text()}
    assert names <= {"agents/kick_bot.py", "agents/rl/tr3.py"}
