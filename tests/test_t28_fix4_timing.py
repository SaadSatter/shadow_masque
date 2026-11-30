"""T28-fix4 item 3: the live AI seat's 0.04 s budget (#45), tested without a wall-clock bound.

`test_qa_T22_probes.py::test_server_ai_seat_gets_only_seat_b_and_a_slow_policy_is_a_logged_
fallback_never_sent` times `advance()` and asserts it stays under 0.15 s. What that really
checks is "a tick does not wait for the policy". `TimeLimitedRival.__call__` waits at most
`budget_s` (0.04 s) on an Event, so a thread-scheduling stall of ~0.1 s on a loaded machine
(seen at 0.160 s) fails the bound without any change to the product. This version blocks the
policy on an Event instead of sleeping: the property is that `advance()` returns while the
policy is provably still blocked, which holds however slowly the scheduler runs.
"""

from __future__ import annotations

import json
import threading
import time

import pytest

from server import modes as smodes
from server.match import TICK_S

SAFETY_S = 10.0          # only ends a hung test; never part of an assertion about speed


@pytest.mark.parametrize("mode", ["ai", "baseline"])
def test_a_blocked_policy_never_holds_a_tick_and_its_late_answer_is_dropped(mode):
    m = smodes.make_match(mode, seed=7)
    m.join(None, 0.0)
    rival = m.game.rival
    ctrl = rival.inner.controller
    real = ctrl.decide
    started, release, finished = threading.Event(), threading.Event(), threading.Event()
    gate = {"on": False}

    def decide(obs, legal):
        if not gate["on"]:
            return real(obs, legal)
        started.set()
        assert release.wait(SAFETY_S)              # blocked until the test lets it go
        try:
            return real(obs, legal)
        finally:
            finished.set()
    ctrl.decide = decide

    now = 0.0
    for _ in range(30):
        now += TICK_S
        m.advance(now)
    assert m.trace()["fallbacks"] == []

    gate["on"] = True
    slow_before = rival.slow
    for _ in range(40):
        now += TICK_S
        m.advance(now)
        if started.is_set():
            break
    assert started.is_set(), "the rival was never asked"
    # The policy is blocked right now, and advance() has already returned: the tick did not
    # wait for it. This is the whole property, and no clock is involved.
    assert not release.is_set() and not finished.is_set()
    assert rival.slow > slow_before
    for _ in range(5):                              # still blocked: more ticks, still not held
        now += TICK_S
        m.advance(now)
        assert not finished.is_set()

    release.set()
    assert finished.wait(SAFETY_S)
    deadline = time.monotonic() + SAFETY_S          # let the worker clear before the next tick
    while rival._busy.is_set() and time.monotonic() < deadline:
        time.sleep(0.001)
    assert not rival._busy.is_set()
    gate["on"] = False
    for _ in range(3):
        now += TICK_S
        m.advance(now)

    fb = m.trace()["fallbacks"]
    assert fb and all(f["source"] == "fallback" and f["seat"] == "B" for f in fb)
    assert any(f["reason"] == "slow_answer_replaced_by_wait" for f in fb)
    wire = json.dumps(m.drain("A"))
    for word in ("fallback", "source", "slow_answer", "policy_error"):
        assert word not in wire
    m.close()
