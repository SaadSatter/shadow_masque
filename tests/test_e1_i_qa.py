"""E1-I Gate 1 (QA) tests: independent re-derivation of the reporting numbers and extra D6 / D3 / R3
probes. Synthetic data only; no H7 file or ledger is opened."""

from __future__ import annotations

import json
import random
from fractions import Fraction
from math import comb

import pytest

from evaluation import controllers, e1_reporting as rep, e1_variants, suite
from tests.test_t41_fix2_run_h7 import fake_runner, kwargs
from tools.eval import run_h7 as R


def _cdf(k, n, p):
    return sum(comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k + 1))


def _bisect(f, target, decreasing):
    lo, hi = Fraction(0), Fraction(1)
    for _ in range(60):
        mid = (lo + hi) / 2
        if (f(mid) > target) == decreasing:
            lo = mid
        else:
            hi = mid
    return float((lo + hi) / 2)


@pytest.mark.parametrize("k,n", [(0, 8), (8, 8), (4, 8), (7, 8), (3, 10), (1, 5), (12, 20)])
def test_clopper_pearson_matches_an_exact_fraction_bisection(k, n):
    lo = 0.0 if k == 0 else _bisect(lambda p: 1 - _cdf(k - 1, n, p), Fraction(1, 40), False)
    hi = 1.0 if k == n else _bisect(lambda p: _cdf(k, n, p), Fraction(1, 40), True)
    got = rep.clopper_pearson(k, n)
    assert got[0] == pytest.approx(lo, abs=1e-6) and got[1] == pytest.approx(hi, abs=1e-6)


@pytest.mark.parametrize("pos,neg", [(8, 0), (7, 1), (6, 2), (5, 3), (5, 0), (3, 3), (0, 6)])
def test_sign_test_matches_exact_tail(pos, neg):
    n = pos + neg
    assert rep.sign_test(pos, neg)["p_one_sided"] == pytest.approx(
        float(Fraction(sum(comb(n, i) for i in range(pos, n + 1)), 2**n)))


def test_sign_test_is_not_run_below_five_non_neutral_starts():
    assert rep.sign_test(4, 0)["p_one_sided"] is None


def test_a_crashed_claim_still_consumes_the_sealed_file(tmp_path):
    kw = kwargs(tmp_path, policy_key="k" * 64)

    def boom(*a, **k):
        raise RuntimeError("crash")
    try:
        R.run_h7(**kw, trial_runner=boom)
    except Exception:
        pass
    with pytest.raises(R.H7Error, match="second claim"):
        R.run_h7(**kwargs(tmp_path, policy_key="z" * 64, out_dir=tmp_path / "r2"),
                 trial_runner=fake_runner({}))


def test_the_default_token_path_is_outside_the_evaluator_dirs_and_is_not_dirt():
    rel = R.DEFAULT_OWNER_TOKEN.relative_to(R.ROOT).as_posix()
    assert not rel.startswith(suite.EVALUATOR_DIRS)
    assert suite._dirty(f"?? {rel}\0") is False


@pytest.mark.parametrize("name", ["baseline-disguise", "baseline-weapon", "versus-baseline+noise0.05",
                                  "", "Versus-Baseline"])
def test_run_h7_refuses_every_opponent_but_baseline_4_before_claiming(tmp_path, name):
    kw = kwargs(tmp_path)
    with pytest.raises(R.H7Error, match="baseline-4 only"):
        R.run_h7(**kw, opponent=name, trial_runner=fake_runner({}))
    assert not (tmp_path / "ledger.jsonl").exists() or (tmp_path / "ledger.jsonl").read_text() == ""


def test_noise_rate_is_near_five_percent_and_reproducible():
    class Inner:
        name, kind = "x", "scripted"

        def reset(self, seed):
            pass

        def decide(self, obs, legal):
            return "WAIT"
    legal = ("WAIT", "A", "B", "C")

    def run():
        c = e1_variants.NoisyController(Inner(), seed=7)
        return [c.decide({}, legal) for _ in range(20000)]
    a = run()
    assert a == run()
    changed = sum(x != "WAIT" for x in a) / len(a)
    # a random legal pick may equal WAIT (1 in 4), so the visible rate is 0.05 * 3/4
    assert changed == pytest.approx(0.05 * 0.75, abs=0.006)
    with pytest.raises(ValueError):
        e1_variants.NoisyController(Inner(), seed=1, e=0.1)
