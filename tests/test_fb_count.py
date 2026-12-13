"""FB-COUNT-c1 (#317): one failed decision is one fallback, however many diagnostic reasons it carries."""
from web.fallback_count import count_failed_decisions


def e(call, reason, seat="B", **kw):
    return {"call": call, "seat": seat, "source": "fallback", "reason": reason, **kw}


def test_zero_failures():
    assert count_failed_decisions([]) == 0


def test_one_failure_with_two_reasons_is_one():
    log = [e(49, "controller_failed_no_input"), e(49, "policy_error")]
    assert count_failed_decisions(log) == 1
    assert len(log) == 2                     # both diagnostic reasons stay in the log


def test_distinct_failures_are_counted_separately():
    log = [e(3, "controller_failed_no_input"), e(3, "policy_error"), e(9, "policy_error")]
    assert count_failed_decisions(log) == 2


def test_same_call_on_different_seats_is_two():
    assert count_failed_decisions([e(5, "policy_error", seat="A"), e(5, "policy_error", seat="B")]) == 2


def test_same_call_in_different_matches_is_two():
    log = [e(5, "policy_error", match="r1"), e(5, "controller_failed_no_input", match="r1"),
           e(5, "policy_error", match="r2")]
    assert count_failed_decisions(log) == 2
    assert count_failed_decisions([e(5, "policy_error")], match="r1") == 1


def test_server_entries_use_the_frame():
    a = {"frame": 10, "seat": "B", "source": "fallback", "reason": "controller_failed_no_input"}
    b = dict(a, reason="policy_error")
    assert count_failed_decisions([a, b, dict(a, frame=20)]) == 2


def test_modes_rival_one_injected_error_is_one_decision():
    from agents import modes

    class Boom:
        policy_errors_n = 0
        def policy_errors(self):
            return self.policy_errors_n
        def reset(self, seed): pass
        def decide(self, obs, legal):
            self.policy_errors_n += 1
            raise RuntimeError("x")

    rival = modes._rival_class()(Boom(), "ai")
    rival(None, ("WAIT",))
    assert len(rival.fallback_log) == 2
    assert count_failed_decisions(rival.fallback_log) == 1
    assert rival.fallbacks == 1
