"""M4-FA Gate 1 (QA): independent checks of the seeded sampler and `paired_table`.

Synthetic data only; no training, no checkpoint. Tests marked xfail(strict) are QA findings.
"""

from __future__ import annotations

import hashlib
import math
import random

import pytest

from agents.rl import sampling
from agents.rl.encoder import MACRO_SLOTS
from tools.rl import diagnostics as diag

N = len(MACRO_SLOTS)
WAIT = MACRO_SLOTS.index("WAIT")


def _my_key(seed: int, seat: str, idx: int) -> bytes:
    """Independent re-derivation of the documented encoding."""
    s = seat.encode()
    return (b"shadow-masque/sample/v1" + seed.to_bytes(8, "big") + len(s).to_bytes(1, "big") + s
            + idx.to_bytes(8, "big"))


@pytest.mark.parametrize("seed,seat,idx", [(1, "A", 23), (12, "A", 3), (0, "", 0), (2**64 - 1, "B", 2**64 - 1),
                                           (7, "seaté", 5)])
def test_derive_seed_matches_an_independent_derivation(seed, seat, idx):
    want = int.from_bytes(hashlib.sha256(_my_key(seed, seat, idx)).digest()[:8], "big")
    assert sampling.derive_seed(seed, seat, idx) == want


def test_t6_pair_and_seat_boundary_cannot_collide():
    assert sampling.derive_seed(1, "A", 23) != sampling.derive_seed(12, "A", 3)
    assert sampling.encode_key(1, "A", 0) != sampling.encode_key(1, "A\x00\x00\x00\x00\x00\x00\x00", 0)


def test_draws_depend_only_on_the_triple_and_are_replayable_from_any_index():
    s = sampling.SeededSampler(1.0, "A")
    s.reset(9)
    logits = [0.1 * i for i in range(N)]
    mask = [True] * N
    full = [sampling.sample_index(logits, mask, 1.0, s.derive(i)) for i in range(60)]
    again = [sampling.sample_index(logits, mask, 1.0, s.derive(i)) for i in range(59, -1, -1)][::-1]
    assert full == again


def test_masked_slots_are_never_drawn_over_many_seeds():
    logits = [5.0] * N
    mask = [i % 3 == 0 for i in range(N)]
    for seed in range(300):
        assert mask[sampling.sample_index(logits, mask, 1.0, seed)]


def test_sampling_leaves_the_global_random_stream_alone():
    random.seed(123)
    want = random.random()
    random.seed(123)
    sampling.sample_index([0.0] * N, [True] * N, 1.0, 5)
    assert random.random() == want


def test_failed_decisions_are_labelled_and_counted_per_seat():
    s = sampling.SeededSampler(1.0, "A")
    s.reset(1)

    class Boom:
        def logits(self, x):
            raise RuntimeError("x")

    for _ in range(3):
        assert s.act_safe(Boom(), [0.0], [True] * N) == WAIT
    assert s.stats()["fallbacks"] == 3
    assert all(e["source"] == "fallback" and e["macro"] == "WAIT" and e["seat"] == "A"
               for e in s.fallback_events)


def test_reset_clears_counters_and_restores_the_stream():
    s = sampling.SeededSampler(1.0, "A")
    s.reset(4)
    first = [s.derive(i) for i in range(5)]
    s.note_fallback("x")
    s.reset(4)
    assert s.stats()["fallbacks"] == 0 and s.fallback_events == [] and s.decisions == 0
    assert [s.derive(i) for i in range(5)] == first


def test_a_raising_clock_does_not_stop_the_seat_under_act_safe():
    def clock():
        raise RuntimeError("clock")

    class Net:
        def logits(self, x):
            return [0.0] * N

    s = sampling.SeededSampler(1.0, "A", clock=clock)
    s.reset(0)
    assert s.act_safe(Net(), [0.0], [True] * N) == WAIT and s.fallbacks == 1


@pytest.mark.parametrize("bad", [0, -1, math.nan, math.inf, True, "1", None])
def test_bad_temperatures_are_refused(bad):
    with pytest.raises(ValueError):
        sampling.SeededSampler(bad, "A")


@pytest.mark.parametrize("bad_logits", [[math.nan] + [0.0] * (N - 1), [math.inf] + [0.0] * (N - 1)])
def test_non_finite_logits_are_a_labelled_fallback_not_a_silent_pick(bad_logits):
    """A NaN/inf logit makes the probabilities NaN; the draw must not silently return a slot."""
    class Net:
        def logits(self, x):
            return bad_logits

    s = sampling.SeededSampler(1.0, "A")
    s.reset(0)
    s.act_safe(Net(), [0.0], [True] * N)
    assert s.fallbacks == 1


@pytest.mark.parametrize("t", [1e-300, 1e-12])
def test_tiny_temperature_does_not_overflow_into_a_nan_pick(t):
    logits = [float(i) for i in range(N)]
    p = sampling.masked_probs(logits, [True] * N, t)
    assert all(math.isfinite(v) for v in p) and abs(sum(p) - 1.0) < 1e-9


def _r(o, g, res, end):
    return {"opponent": o, "group": g, "result": res, "end": end, "steps": 4, "frames": 24,
            "seen_rival": False}


def test_paired_table_hand_counted_no_pooling_and_empty_inputs():
    g = [_r("x", "gg", "win", "win"), _r("x", "gg", "draw", "time_up"), _r("y", "gg", "loss", "loss")]
    s = [_r("x", "gg", "draw", "aborted"), _r("z", "ll", "win", "win")]
    t = diag.paired_table(g, s)
    assert sorted(t["matched"]) == ["x|gg"]
    m = t["matched"]["x|gg"]
    assert (m["greedy"]["n"], m["greedy"]["wins"], m["greedy"]["stalemates"]) == (2, 1, 1)
    assert (m["sampled"]["n"], m["sampled"]["aborts"], m["sampled"]["stalemates"]) == (1, 1, 0)
    assert t["greedy_only"] == ["y|gg"] and t["sampled_only"] == ["z|ll"]
    assert set(t) == {"matched", "greedy_only", "sampled_only", "note"}
    e = diag.paired_table([], [])
    assert e["matched"] == {} and e["greedy_only"] == [] and e["sampled_only"] == []
    only = diag.paired_table(g, [])
    assert only["matched"] == {} and only["greedy_only"] == ["x|gg", "y|gg"]


def test_c1_recheck_non_finite_edges():
    """M4-FA-c1 re-check: -inf-only support raises, -inf mixed with finite is a zero weight,
    -inf together with NaN raises, masked-out NaN/inf is ignored."""
    from agents.rl.sampling import masked_probs, sample_index

    ninf = -math.inf
    with pytest.raises(ValueError):
        masked_probs([ninf, ninf, 0.0], [True, True, False], 1.0)
    with pytest.raises(ValueError):
        masked_probs([ninf, math.nan, 0.0], [True, True, False], 1.0)
    p = masked_probs([ninf, 1.0, 2.0], [True, True, True], 1.0)
    assert p[0] == 0.0 and abs(sum(p) - 1.0) < 1e-12
    p = masked_probs([math.nan, math.inf, 0.0], [False, False, True], 1.0)
    assert p == [0.0, 0.0, 1.0]
    assert sample_index([math.nan, 0.0, 0.0], [False, True, False], 1.0, 7) == 1
