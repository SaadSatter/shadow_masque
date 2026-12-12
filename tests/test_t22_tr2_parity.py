"""T22-TR2: the TR-2 rival behaves in the game as in evaluation (game == VersusRunner).

Replaces, for TR-2 (`policy.RIVAL_WEIGHTS` / `RIVAL_SHA256`), the five T22 parity tests that stay
skipped on the legacy `SHIPPED_*` fixture (tests/conftest.py). Checks: same inputs (WAIT filtered),
same whole final snapshot, WAIT anti-vacuity, no fallbacks, no policy errors, and the WAIT root
cause (forwarding WAIT on the game cadence equals the runner). Seat B is the rival, seat A the
scripted baseline, 720 frames, `arena_episode`. No training, no network.
"""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.usefixtures("tr2_rival")      # TR3-DEFAULT (#306): these pin TR-2

from agents import modes
from agents.rl import policy
from agents.versus_baseline import make_baseline
from pop.versus import arena_episode
from pop.versus_runner import VersusLimits, VersusRunner, snapshot

SEEDS = (0, 3, 1, 2, 5, 7, 11, 4, 6, 8, 9, 10)   # the original T22 seeds plus six more
FRAMES = 720


def _rival():
    return policy.make_rl_rival(policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256)


def _runner(seed):
    return VersusRunner(
        lambda: arena_episode(seed), {"A": make_baseline(), "B": _rival()},
        limits=VersusLimits(max_frames=FRAMES), threaded=False).run(seed)


def _game(seed):
    ep = arena_episode(seed)
    ep.reset(seed)
    a = modes._rival_class()(make_baseline(), "baseline")
    b = modes.make_seat_rival("ai")
    a.reset(seed)
    b.reset(seed)
    inputs = []
    while ep.outcome()["status"] == "ongoing" and ep.outcome()["frames"] < FRAMES:
        frame = ep.outcome()["frames"]
        modes.step_ai_seat(ep, a, "A")
        act = modes.step_ai_seat(ep, b, "B")
        if act is not None:
            inputs.append((frame, act))
        ep.tick()
    return ep, inputs, b


def _game_forwarding_wait(seed):
    """Game cadence (ticks 0, 6, 12 ...), WAIT submitted as the input it is, and, like
    VersusRunner (pop/versus_runner.py:340), only seats with a legal input are asked."""
    ep = arena_episode(seed)
    ep.reset(seed)
    ctrls = {"A": make_baseline(), "B": _rival()}
    for c in ctrls.values():
        c.reset(seed)
    while ep.outcome()["status"] == "ongoing" and ep.outcome()["frames"] < FRAMES:
        if ep.outcome()["frames"] % 6 == 0:
            views = {s: (ep.observe(s), tuple(ep.legal_actions(s))) for s in ctrls}
            for seat, c in ctrls.items():
                obs, legal = views[seat]
                if legal:
                    ep.step(seat, c.decide(obs, legal))
        ep.tick()
    return ep


@pytest.mark.parametrize("seed", SEEDS)
def test_tr2_cause_is_wait_mapped_to_no_input(seed):
    assert _runner(seed)["final_snapshot"] == snapshot(_game_forwarding_wait(seed))


@pytest.mark.parametrize("seed", SEEDS)
def test_tr2_game_path_matches_runner_path(seed):
    res = _runner(seed)
    ep, game_b, b = _game(seed)
    runner_b = [(r["frame"], r["input"]) for r in res["traces"]["B"]
                if r["input"] not in (None, "WAIT")]
    game_acts = [(f, a) for f, a in game_b if a != "WAIT"]
    assert runner_b, "the rival never acted: the comparison would be vacuous"
    assert any(a == "WAIT" for _, a in game_b), "the game must submit WAIT (EVAL-T22-1)"
    assert runner_b == game_acts
    assert res["final_snapshot"] == snapshot(ep)
    assert b.policy_errors == 0 and b.fallback_log == []
    assert res["seats"]["B"]["fallbacks"] == 0
