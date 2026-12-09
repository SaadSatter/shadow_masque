from tests.test_rc4_throw_fix_qa import decided_match, _run


def test_both_dropped_in_epilogue_records_result_then_resets_lobby():
    got = []
    m, now = decided_match()
    m._on_finish = got.append
    m.connection_lost("A", now); m.connection_lost("B", now)
    _run(m, now)
    assert len(got) == 1                      # the engine result still stands and is recorded once
    assert m.state == "ended" and m.forfeit is None
    assert m.join(None, now + 999)["ok"]


def test_one_seat_staying_connected_does_not_reset():
    m, now = decided_match()
    m.connection_lost("A", now)
    _run(m, now)
    assert m.state == "ended"


def test_fresh_join_after_double_drop_gets_a_clean_waiting_lobby():
    m, now = decided_match()
    m.connection_lost("A", now); m.connection_lost("B", now)
    _run(m, now)
    r = m.join(None, now + 999)
    assert r["ok"] and r["seat"] == "A" and m.state == "waiting" and m.forfeit is None
    assert set(m.tokens) == {"A"}
