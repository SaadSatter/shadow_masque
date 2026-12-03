"""Regression for QA-M4FA-1: non-finite logits must raise (-> labelled fallback), never pick silently."""
import math

import pytest

from agents.rl import sampling

N = len(sampling.MACRO_SLOTS)


def test_nonfinite_among_allowed_raises_and_counts_per_seat():
    for bad in (math.nan, math.inf, -math.inf):
        class Net:
            def logits(self, x):
                return [bad] * N
        s = sampling.SeededSampler(1.0, "B")
        s.reset(3)
        assert s.act_safe(Net(), [0.0], [True] * N) == sampling.WAIT
        assert s.fallbacks == 1
        ev = s.fallback_events[0]
        assert ev["source"] == "fallback" and ev["seat"] == "B" and ev["macro"] == "WAIT"
        assert s.decisions == 0


def test_nonfinite_in_masked_out_slot_is_ignored_and_lone_neg_inf_is_zero_weight():
    logits = [math.nan] + [-math.inf] + [0.0] * (N - 2)
    mask = [False] + [True] * (N - 1)
    p = sampling.masked_probs(logits, mask, 1.0)
    assert p[0] == 0.0 and p[1] == 0.0 and abs(sum(p) - 1.0) < 1e-9


def test_sample_index_raises_directly():
    with pytest.raises(ValueError):
        sampling.sample_index([math.nan] * N, [True] * N, 1.0, 1)
