"""QA probes for INT-I (Gate 1). Independent of tests/test_int_i_pin.py: other seeds, both
seats driven by TR-2, determinism, and a check that the empty-legal hunk is actually exercised."""
import json

import pytest

from agents import modes
from agents.rl import policy

pytestmark = [pytest.mark.skipif(not policy.RIVAL_WEIGHTS.is_file(), reason="TR-2 file absent"),
              pytest.mark.usefixtures("tr2_rival")]      # TR3-DEFAULT (#306)


def _runner(seed, frames, both):
    from agents.versus_baseline import make_baseline
    from pop.versus import arena_episode
    from pop.versus_runner import VersusLimits, VersusRunner

    def mk():
        return policy.make_rl_rival(policy.RIVAL_WEIGHTS, policy.RIVAL_SHA256)
    seats = {"A": mk() if both else make_baseline(), "B": mk()}
    return VersusRunner(lambda: arena_episode(seed), seats,
                        limits=VersusLimits(max_frames=frames), threaded=False).run(seed)


def _game(seed, frames, both, empty_seen=None):
    from agents.versus_baseline import make_baseline
    from pop.versus import arena_episode
    ep = arena_episode(seed)
    ep.reset(seed)
    a = modes.make_seat_rival("ai") if both else modes._rival_class()(make_baseline(), "baseline")
    b = modes.make_seat_rival("ai")
    a.reset(seed)
    b.reset(seed)
    log = {"A": [], "B": []}
    while ep.outcome()["status"] == "ongoing" and ep.outcome()["frames"] < frames:
        f = ep.outcome()["frames"]
        for seat, r in (("A", a), ("B", b)):
            if empty_seen is not None and not ep.legal_actions(seat):
                empty_seen.append((f, seat))
            act = modes.step_ai_seat(ep, r, seat)
            if act not in (None, "WAIT"):
                log[seat].append((f, act))
        ep.tick()
    return ep, log


@pytest.mark.parametrize("seed,both", [(1, False), (7, False), (3, True)])
def test_game_path_equals_runner_path_other_seeds_and_both_seats(seed, both):
    from pop.versus_runner import snapshot
    res = _runner(seed, 900, both)
    ep, log = _game(seed, 900, both)
    for seat in (("A", "B") if both else ("B",)):
        want = [(r["frame"], r["input"]) for r in res["traces"][seat]
                if r["input"] not in (None, "WAIT")]
        assert want, f"vacuous: seat {seat} never acted"
        assert want == log[seat], seat
    assert res["final_snapshot"] == snapshot(ep)


def test_the_empty_legal_case_really_occurs_in_a_duel():
    """If it never occurred, the hunk and its parity test would pass with the hunk removed."""
    seen = []
    _game(0, 720, False, seen)
    assert any(s == "B" for _, s in seen)


def test_same_seed_twice_gives_identical_game_inputs():
    _, l1 = _game(5, 600, False)
    _, l2 = _game(5, 600, False)
    assert l1 == l2 and l1["B"]


def test_the_rival_rejects_a_non_legal_answer_and_logs_a_fallback():
    class Bad:
        def decide(self, obs, legal):
            return "NOT_AN_ACTION"

        def reset(self, seed):
            pass
    r = modes._rival_class()(Bad(), "ai", every=1)
    assert r({}, ["RIGHT"]) is None
    assert r.fallbacks == 1 and r.fallback_log[0]["source"] == "fallback"


def test_empty_legal_is_not_counted_as_a_fallback():
    class Boom:
        def decide(self, obs, legal):
            raise AssertionError

        def reset(self, seed):
            pass
    r = modes._rival_class()(Boom(), "ai", every=1)
    assert r({}, ()) is None and r({}, []) is None
    assert r.fallbacks == 0 and r.fallback_log == []


def test_server_messages_in_blind_mode_never_name_the_rival_or_hidden_facts():
    from server import modes as smodes
    from server.match import TICK_S
    m = smodes.make_match("ai", seed=11, neutral=True)
    m.join(None, 0.0)
    now = 0.0
    for _ in range(200):
        now += TICK_S
        m.advance(now)
    blob = json.dumps(m.drain("A"))
    for w in ("254690a8", "scroll-run", "ppo-", "RIG_TRAP", "rig_trap", '"seed"'):
        assert w not in blob, w
    m.close()
