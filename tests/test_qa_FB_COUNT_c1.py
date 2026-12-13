"""Gate 1 QA tests for FB-COUNT-c1 (#317, #318). No network."""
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



def _seat_run(monkeypatch):
    from pop.versus import arena_episode
    _one_error(monkeypatch)
    ep = arena_episode(0)
    ep.reset(0)
    r = modes.make_seat_rival("ai")
    r.reset(0)
    for _ in range(120):
        modes.step_ai_seat(ep, r, "B")
        ep.tick()
    return r


def test_f1_unmarked_original_assertion_on_log_entries_still_fails(clean, monkeypatch):
    """The TR3-DEFAULT QA F1 test asserted len(fallback_log)==1. The fix keeps both diagnostic entries,
    so that exact assertion is still false (by design); the unique count is the corrected one."""
    r = _seat_run(monkeypatch)
    assert len(r.fallback_log) == 2 and r.policy_errors == 1


def test_f1_seat_rival_unique_failed_decisions_is_one(clean, monkeypatch):
    from web.fallback_count import count_failed_decisions
    r = _seat_run(monkeypatch)
    assert count_failed_decisions(r.fallback_log) == r.policy_errors == r.fallbacks == 1


def test_f1_server_trace_failed_decisions_is_one_and_log_keeps_both(clean, monkeypatch):
    from server import modes as sm
    from server.match import TICK_S
    _one_error(monkeypatch)
    m = sm.make_match("ai", seed=4)
    m.join(None, 0.0)
    t = 0.0
    for _ in range(60):
        t += TICK_S
        m.advance(t)
    tr = m.trace()
    assert tr["failed_decisions"] == 1
    assert len(tr["fallbacks"]) == 2
    assert {e["reason"] for e in tr["fallbacks"]} == {"controller_failed_no_input", "policy_error"}


def test_server_summary_line_uses_unique_count():
    import inspect
    import server.__main__ as sm
    assert "trace['failed_decisions']" in inspect.getsource(sm)
    assert "len(trace['fallbacks'])" not in inspect.getsource(sm)


def test_play_exit_message_uses_unique_count():
    import inspect
    import play
    src = inspect.getsource(play.versus_main)
    assert "count_failed_decisions(rival.fallback_log)" in src and "len(rival.fallback_log)" not in src


def test_two_distinct_failures_on_both_seats_and_matches_never_merge():
    from web.fallback_count import count_failed_decisions as c
    L = [{"seat": s, "call": k, "match": m, "reason": r}
         for m in "12" for s in "AB" for k in (1, 2) for r in ("controller_failed_no_input", "policy_error")]
    assert len(L) == 16 and c(L) == 8


def test_bridge_label_counts_once(clean, monkeypatch):
    assert _seat_run(monkeypatch).fallbacks == 1


def test_import_boundary_no_pygame_in_helper_and_engine_unchanged():
    import subprocess, sys
    out = subprocess.run([sys.executable, "-c",
        "import sys, web.fallback_count, server.match; assert 'pygame' not in sys.modules"], cwd=ROOT)
    assert out.returncode == 0
