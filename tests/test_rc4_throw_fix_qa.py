"""QA of RC4-THROW-fix c1: paths around the epilogue disconnect repair."""
from __future__ import annotations

import pytest

from server.match import FORFEIT_GRACE_S, TICK_S, Match
from tests.test_rc4_throw_fix_c1 import decided_match


def _run(m, now, n=400):
    for i in range(1, n):
        m.advance(now + i * TICK_S)
    return now + n * TICK_S


def test_reconnect_during_epilogue_keeps_result_and_connects():
    m, now = decided_match()
    tok = m.tokens["A"]
    m.connection_lost("A", now)
    assert m.join(tok, now + TICK_S)["ok"] and m.connected["A"]
    _run(m, now + TICK_S)
    assert m.state == "ended" and m.forfeit is None and m.episode.outcome()["reason"] == "won:A"


def test_rematch_after_epilogue_drop_of_one_seat_waits_for_reconnect():
    m, now = decided_match()
    tok = m.tokens["B"]
    m.connection_lost("B", now)
    end = _run(m, now)
    assert m.state == "ended"
    m.receive("A", '{"type":"rematch"}', end)
    assert m.state == "ended"                       # B is gone: no restart yet
    m.join(tok, end + 1)
    m.receive("B", '{"type":"rematch"}', end + 1)
    assert m.state == "playing" and m.forfeit is None
    assert m.episode.outcome()["status"] != "terminal"


@pytest.mark.xfail(strict=True, reason="QA-THROW-FIX-1: both seats dropped in the epilogue leave an ended match that never resets to the lobby")
def test_both_dropped_in_epilogue_does_not_strand_the_room():
    m, now = decided_match()
    m.connection_lost("A", now); m.connection_lost("B", now)
    _run(m, now)
    # nobody is connected after the end: the room should be reusable (lobby) like the ordinary ended+left path
    assert m.state in ("waiting", "ended")
    r = m.join(None, now + 999)
    print("state", m.state, "join", r)
    assert r["ok"]


def test_mid_play_disconnect_still_pauses_and_forfeits():
    m = Match(); m.join(None, 0.0); m.join(None, 0.0)
    m.advance(TICK_S * 3)
    m.connection_lost("A", TICK_S * 3)
    assert m.state == "paused" and "A" in m.deadline
    m.advance(TICK_S * 3 + FORFEIT_GRACE_S + 1)
    assert m.state == "ended" and m.forfeit == "A"


def test_mid_play_reconnect_resumes():
    m = Match(); m.join(None, 0.0); tok = m.join(None, 0.0)["token"]
    m.advance(TICK_S * 3)
    m.connection_lost("B", TICK_S * 3)
    assert m.state == "paused"
    m.join(tok, TICK_S * 4)
    assert m.state == "playing" and not m.deadline
