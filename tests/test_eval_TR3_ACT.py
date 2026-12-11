"""Gate 2 (Evaluation Specialist) probes for TR3-ACT @ 371df95: flip-cancellation phases, the kick bot's press rule
when asked mid-flip, the cause of the missing middle presses in duels, legality and the KickMeter. Offline, no
training, no network, no held-out file."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from evaluation import tr3_act_phases as ph
from evaluation.tr3_act_eval import combos, make, play

STANDING_LEGAL = range(7, 13)           # R-V10 / engine: KICK listed from move frame 7 of the 12-frame flip
RUNNING_LEGAL = range(1, 9)


@pytest.fixture(scope="module")
def grid():
    return ph.grid()


def test_engine_lists_kick_exactly_in_the_documented_windows(grid):
    assert [r["press_frame"] for r in grid["JUMP_RIGHT"] if r["kick_legal"]] == list(STANDING_LEGAL)
    assert [r["press_frame"] for r in grid["RUN_JUMP_RIGHT"] if r["kick_legal"]] == list(RUNNING_LEGAL)


@pytest.mark.parametrize("flip,phase", [("RUN_JUMP_RIGHT", "early"), ("RUN_JUMP_RIGHT", "mid"),
                                        ("RUN_JUMP_RIGHT", "late"), ("JUMP_RIGHT", "mid"), ("JUMP_RIGHT", "late")])
def test_a_kick_pressed_at_each_phase_of_each_flip_knocks_a_rival_down(grid, flip, phase):
    rows = [r for r in grid[flip] if r["phase"] == phase and r["kick_legal"]]
    assert rows and all(r["bodies_hit"] for r in rows), rows


def test_a_standing_flip_has_no_legal_early_press(grid):
    assert not [r for r in grid["JUMP_RIGHT"] if r["phase"] == "early" and r["kick_legal"]]


@pytest.mark.parametrize("flip", ["JUMP_RIGHT", "RUN_JUMP_RIGHT"])
def test_the_bot_presses_only_legally_and_every_press_lands_when_asked_at_any_frame(flip):
    rows = ph.bot_asked_at(flip, 12 if flip == "JUMP_RIGHT" else 8)
    assert rows and all(r["legal"] for r in rows)
    kicks = [r for r in rows if r["action"] == "KICK"]
    assert kicks and all(r["knocked_down"] for r in kicks)
    assert {"mid"} <= {r["phase"] for r in kicks}            # asked mid-flip, the bot does press and it lands


def test_the_cadence_never_asks_the_bot_mid_flip():
    """Cause of the missing middle presses: at the planner call, frames left in the current move are almost
    always 0 (idle), so the 6-frame cadence lands on frame 2 and 8 of a running flip and 12 of a standing one."""
    out = ph.left_histogram(seeds=1)
    assert out["phases_offered_by_planner_in_duels"].get("mid", 0) == 0
    assert set(out["presses_taken"]) <= {"early|frames=8", "late|frames=12"}


def test_a_kickmeter_disarm_count_matches_the_engine_roll():
    from agents.rl.tr3 import KickMeter, metered_episode_factory
    from pop import arena
    from pop.versus import VersusEpisode
    dropped = counted = 0
    for seed in range(40):
        meter = KickMeter()
        starts = {"A": (2, 0, 1, +1), "B": (2, 0, 4, -1)}
        ep = metered_episode_factory(lambda: VersusEpisode(arena.situation("A"), starts, seed, guard_posts={}), meter)()
        ep.step("B", "DRAW")
        for _ in range(30):
            ep.tick()
        ep.step("A", "JUMP_RIGHT")
        for _ in range(80):
            m = ep._duel.motion("A")
            if m and m["effect"] == "flipped" and m["frame"] == 8:
                break
            ep.tick()
        ep.step("A", "KICK")
        for _ in range(20):
            ep.tick()
        dropped += ep._duel.rivals["B"].sword != "drawn"
        counted += meter.counts["A"]["disarms_by_kick"]
    assert dropped == counted and 0 < counted < 40


def test_the_kick_bot_is_legal_and_kicks_in_real_duels():
    sent = bad = 0
    for o in ("ai", "baseline-weapon-spk4"):
        for (p, seat, first) in combos()[:8]:
            kb = make("baseline-kick-v1")
            orig = kb.decide

            def spy(obs, legal, orig=orig):
                nonlocal sent, bad
                a = orig(obs, legal)
                bad += a != "WAIT" and a not in legal
                if a == "KICK":
                    sent += 1
                    bad += "KICK" not in legal or (obs["me"].get("motion") or {}).get("effect") not in ("flipped", "jumped")
                return a
            kb.decide = spy
            play(kb, make(o), p, seat, first, 10_000)
    assert sent > 0 and bad == 0


def test_the_recorded_legacy_parity_is_identical_to_the_base():
    """The two files are the outputs of `python -m evaluation.tr3_act_eval parity` run on d312a56 and on 371df95."""
    d = Path(__file__).resolve().parent.parent / "evaluation" / "results" / "tr3_act_eval"
    a, b = json.loads((d / "parity_base.json").read_text()), json.loads((d / "parity_head.json").read_text())
    assert len(a) == 1152 and a == b


def _staged_kick_on_armed_rival(seed, reset_like_the_runner):
    from agents.rl.tr3 import KickMeter, metered_episode_factory
    from pop import arena
    from pop.versus import VersusEpisode
    meter = KickMeter()
    starts = {"A": (2, 0, 1, +1), "B": (2, 0, 4, -1)}
    ep = metered_episode_factory(lambda: VersusEpisode(arena.situation("A"), starts, seed, guard_posts={}), meter)()
    if reset_like_the_runner:
        ep.reset(seed)                  # pop/versus_runner.py:314 calls ep.reset(seed), which builds a new Duel
    ep.step("B", "DRAW")
    for _ in range(30):
        ep.tick()
    ep.step("A", "JUMP_RIGHT")
    for _ in range(80):
        m = ep._duel.motion("A")
        if m and m["effect"] == "flipped" and m["frame"] == 8:
            break
        ep.tick()
    ep.step("A", "KICK")
    for _ in range(20):
        ep.tick()
    return ep._duel.rivals["B"].sword != "drawn", meter.counts["A"]["disarms_by_kick"], meter.counts["A"]["kick_knockdowns"]


def test_kickmeter_counts_disarms_after_the_runners_reset():
    rows = [_staged_kick_on_armed_rival(s, True) for s in range(60)]
    assert sum(r[0] for r in rows) > 0                                  # the engine did drop swords
    assert sum(r[0] for r in rows) == sum(r[1] for r in rows)           # and the meter must have counted each


def test_kickmeter_knockdowns_survive_the_reset_so_only_disarms_are_affected():
    rows = [_staged_kick_on_armed_rival(s, True) for s in range(20)]
    assert all(r[2] == 1 for r in rows)


def test_kickmeter_disarms_match_the_engine_in_runner_driven_games_and_the_meter_changes_nothing():
    """D1 regression: through VersusRunner (which resets the episode), the meter counts every Duel.drop_sword call
    the engine makes, and the game is byte-identical with and without the meter."""
    from agents.rl.tr3 import KickMeter
    from pop.versus import Duel
    calls = []
    real = Duel.drop_sword

    def counting(self, r, behind):
        calls.append(r.seat)
        return real(self, r, behind)
    Duel.drop_sword = counting
    try:
        engine = metered = 0
        for opp in ("ai", "baseline-4-spk1"):
            for p in range(4):
                for seed in (10000, 10001):
                    del calls[:]
                    bare = play(make("baseline-kick-v1"), make(opp), p, "A", True, seed)
                    n_bare = len(calls)
                    del calls[:]
                    meter = KickMeter()
                    with_meter = play(make("baseline-kick-v1"), make(opp), p, "A", True, seed, meter=meter)
                    assert with_meter == bare and len(calls) == n_bare
                    t = meter.totals()
                    assert t["disarms_by_kick"] + t["disarms_other"] == len(calls)
                    engine += len(calls)
                    metered += t["disarms_by_kick"] + t["disarms_other"]
        assert engine > 0 and engine == metered
    finally:
        Duel.drop_sword = real
