"""Gate 1 QA probes for TR3-DEFAULT (independent of the Tech Lead's tests). No network."""
from __future__ import annotations

import hashlib
import importlib.util
from pathlib import Path

import pytest

from agents import modes
from agents.rl import policy

import sm_playtest

ROOT = Path(__file__).resolve().parent.parent
TR3_SHA = "7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab"
TR2_SHA = "254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab"


@pytest.fixture
def clean(monkeypatch):
    for obj, name in ((policy, "RIVAL_WEIGHTS"), (policy, "RIVAL_SHA256"), (modes, "_rl_rival")):
        monkeypatch.setattr(obj, name, getattr(obj, name))
    monkeypatch.delenv("SM_RIVAL", raising=False)
    sm_playtest.install()


def _one_error(monkeypatch, at=3):
    from agents.rl import tr3
    real, n = tr3.EncoderTR3.features, [0]

    def f(self, *a, **k):
        n[0] += 1
        if n[0] == at:
            raise RuntimeError("one injected inference error")
        return real(self, *a, **k)
    monkeypatch.setattr(tr3.EncoderTR3, "features", f)


def test_pinned_hashes_match_files():
    assert sm_playtest.TR3_SHA256 == TR3_SHA == hashlib.sha256(Path(sm_playtest.TR3_WEIGHTS).read_bytes()).hexdigest()
    assert sm_playtest.TR2_SHA256 == TR2_SHA == hashlib.sha256(Path(sm_playtest.TR2_WEIGHTS).read_bytes()).hexdigest()


def test_tr3_hash_mismatch_raises_weights_error_in_build_and_load(clean, monkeypatch, tmp_path):
    monkeypatch.setattr(sm_playtest, "TR3_SHA256", "0" * 64)
    spec = importlib.util.spec_from_file_location("qa_build", ROOT / "tools/web/build.py")
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    with pytest.raises(policy.WeightsError):
        b.build(tmp_path / "d")
    policy.RIVAL_SHA256 = "0" * 64
    with pytest.raises(policy.WeightsError):
        modes.verify_shipped()


def test_one_inference_error_is_exactly_one_labelled_fallback_in_the_runner(clean, monkeypatch):
    from pop.versus import arena_episode
    from pop.versus_runner import VersusLimits, VersusRunner

    class Idle:
        name, kind = "idle", "baseline"

        def decide(self, o, l):
            return "WAIT"
    _one_error(monkeypatch)
    res = VersusRunner(lambda: arena_episode(0), {"A": Idle(), "B": modes.make_controller("ai")},
                       limits=VersusLimits(max_frames=300)).run(0)
    fb = [r for r in res["traces"]["B"] if r["source"] == "fallback"]
    assert len(fb) == 1 and fb[0]["fallback_reason"] == "error"
    assert res["seats"]["B"]["fallbacks"] == 1
    assert any(r["source"] == "controller" for r in res["traces"]["B"][res["traces"]["B"].index(fb[0]) + 1:])


def test_one_inference_error_executes_one_fallback_in_the_seat_rival(clean, monkeypatch):
    from pop.versus import arena_episode
    _one_error(monkeypatch)
    ep = arena_episode(0)
    ep.reset(0)
    r = modes.make_seat_rival("ai")
    r.reset(0)
    for _ in range(120):
        modes.step_ai_seat(ep, r, "B")
        ep.tick()
    assert r.policy_errors == 1 and r.fallbacks == 1          # one failure, one fallback execution
    assert {e["reason"] for e in r.fallback_log} == {"policy_error", "controller_failed_no_input"}
    assert {e["call"] for e in r.fallback_log} and len({e["call"] for e in r.fallback_log}) == 1
    assert all(e["source"] == "fallback" for e in r.fallback_log)


def test_guard_changes_nothing_without_errors(clean):
    """Same seed twice, wrapped TR-3 controller: identical traces (determinism, wrapper is inert on success)."""
    from pop.versus import arena_episode
    from pop.versus_runner import VersusLimits, VersusRunner

    class Idle:
        name, kind = "idle", "baseline"

        def decide(self, o, l):
            return "WAIT"

    def run():
        res = VersusRunner(lambda: arena_episode(0), {"A": Idle(), "B": modes.make_controller("ai")},
                           limits=VersusLimits(max_frames=400)).run(0)
        return [(r["input"], r["source"]) for r in res["traces"]["B"]], res["seats"]["B"]["fallbacks"]
    a, b = run(), run()
    assert a == b and a[1] == 0


# --- FINDING F1 (decision #316 condition): one failure is counted twice by log-entry counters -----------
@pytest.mark.xfail(strict=True, reason="F1: len(fallback_log) counts one TR-3 failure twice (play.py:413, server/match.py:442)")
def test_f1_log_entry_count_equals_failure_count_in_the_seat_rival(clean, monkeypatch):
    from pop.versus import arena_episode
    _one_error(monkeypatch)
    ep = arena_episode(0)
    ep.reset(0)
    r = modes.make_seat_rival("ai")
    r.reset(0)
    for _ in range(120):
        modes.step_ai_seat(ep, r, "B")
        ep.tick()
    assert len(r.fallback_log) == r.policy_errors == 1


@pytest.mark.xfail(strict=True, reason="F1: server trace()['fallbacks'] holds 2 entries per failure (server/match.py:442)")
def test_f1_server_trace_fallbacks_one_per_failure(clean, monkeypatch):
    from server import modes as sm
    from server.match import TICK_S
    _one_error(monkeypatch)
    m = sm.make_match("ai", seed=4)
    m.join(None, 0.0)
    t = 0.0
    for _ in range(60):
        t += TICK_S
        m.advance(t)
    assert len(m.trace()["fallbacks"]) == 1


def test_f1_bridge_label_counts_once(clean, monkeypatch):
    """web/bridge.py label uses `fallbacks` (1), so the browser is not affected."""
    from pop.versus import arena_episode
    _one_error(monkeypatch)
    ep = arena_episode(0)
    ep.reset(0)
    r = modes.make_seat_rival("ai")
    r.reset(0)
    for _ in range(120):
        modes.step_ai_seat(ep, r, "B")
        ep.tick()
    assert r.fallbacks == 1
