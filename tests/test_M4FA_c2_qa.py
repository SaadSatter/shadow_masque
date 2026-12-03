"""QA re-check of EVAL-M4FA-1: tiny temperatures never yield a silent pick."""
import math
import pytest
from agents.rl.sampling import masked_probs

L = [1.0, 2.0, 3.0, 0.5, 0.0]
ALL = [True] * 5


@pytest.mark.parametrize("t", [1e-320, 5e-324])
@pytest.mark.parametrize("logits", [L, [-1.0, -2.0, -3.0, -0.5, -4.0], [0.0] * 5])
def test_tiny_temperature_never_returns_nan(logits, t):
    try:
        p = masked_probs(logits, ALL, t)
    except ValueError:
        return
    assert all(math.isfinite(x) for x in p) and abs(sum(p) - 1) < 1e-9


@pytest.mark.parametrize("t", [1e-3, 1e-300, 0.1, 1.0, 2.0])
def test_normal_temperature_valid(t):
    p = masked_probs(L, ALL, t)
    assert abs(sum(p) - 1) < 1e-9 and p.index(max(p)) == 2
