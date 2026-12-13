"""EVAL-M4FA-1: tiny temperature must give a labelled WAIT fallback, never a silent pick."""
import pytest

from agents.rl.sampling import WAIT, SeededSampler, masked_probs, sample_index

LOGITS = [1.0, 2.0, 3.0, 0.5, 0.0]
MASK = [True] * 5


class _Net:
    def logits(self, x):
        return LOGITS


@pytest.mark.parametrize("t", [1e-320, 5e-324])
def test_tiny_temperature_refuses(t):
    with pytest.raises(ValueError):
        masked_probs(LOGITS, MASK, t)
    with pytest.raises(ValueError):
        sample_index(LOGITS, MASK, t, 1)


@pytest.mark.parametrize("t", [1e-320, 5e-324])
def test_tiny_temperature_is_labelled_fallback(t):
    s = SeededSampler(t, "A")
    s.reset(1)
    assert s.act_safe(_Net(), None, MASK) == WAIT
    st = s.stats()
    assert st["fallbacks"] == 1
    assert s.fallback_events[0]["source"] == "fallback"


@pytest.mark.parametrize("t", [1e-3, 1e-300, 0.1, 1.0])
def test_sane_temperatures_unchanged(t):
    p = masked_probs(LOGITS, MASK, t)
    assert abs(sum(p) - 1.0) < 1e-12
    assert p.index(max(p)) == 2
