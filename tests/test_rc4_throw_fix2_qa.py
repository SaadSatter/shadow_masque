"""QA re-check of the QA-THROW-FIX-1 repair: the lazy reset must not discard a live or reconnectable match."""
from tests.test_rc4_throw_fix_qa import decided_match, _run


def _double_drop():
    m, now = decided_match()
    toks = dict(m.tokens)
    m.connection_lost("A", now)
    m.connection_lost("B", now)
    _run(m, now)
    return m, now, toks


def test_reconnect_with_held_token_before_a_fresh_join_keeps_the_match():
    m, now, toks = _double_drop()
    r = m.join(toks["A"], now + 999)
    assert r["ok"] and r["seat"] == "A" and m.state == "ended"
    assert m.tokens == toks and m.connected["A"] and not m.connected["B"]


def test_fresh_join_while_one_seat_connected_is_full_and_does_not_reset():
    m, now = decided_match()
    toks = dict(m.tokens)
    m.connection_lost("A", now)
    _run(m, now)
    assert m.join(None, now + 999) == {"ok": False, "code": "full"}
    assert m.state == "ended" and m.tokens == toks


def test_fresh_join_with_both_connected_after_end_is_full():
    m, now = decided_match()
    _run(m, now)
    assert m.state == "ended"
    assert m.join(None, now + 1) == {"ok": False, "code": "full"}


def test_rematch_pending_with_one_seat_connected_survives_a_fresh_join():
    m, now = decided_match()
    _run(m, now)
    assert m.state == "ended"
    m.receive("A", '{"type":"rematch"}', now + 1)
    m.connection_lost("B", now + 2)
    assert "A" in m.rematch_pressed
    assert m.join(None, now + 3) == {"ok": False, "code": "full"}
    assert "A" in m.rematch_pressed and m.state == "ended"
