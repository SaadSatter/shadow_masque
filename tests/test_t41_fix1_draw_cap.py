"""T41-fix1 (decision #185): ACCEPT also requires at least 4 wins. Written before the change.

A draws-only result (0 W, 16 D, 0 L) used to be ACCEPT by arithmetic. It must not be. The rule
is checked in the module, in PROTOCOL.md 3.3 and in T28-retrain.md section 7. The parsed
H7_* constants block in PROTOCOL.md is deliberately unchanged (the T41 test pins it exactly),
so the minimum is written in prose and as a module constant tested here.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from evaluation import h7_decision as D
from tests.test_t41_h7_decision import _games, _wilson

ROOT = Path(__file__).resolve().parent.parent
PROTOCOL = (ROOT / "docs/final/evaluation/PROTOCOL.md").read_text()
RETRAIN = (ROOT / "docs/final/orchestration/proposals/T28-retrain.md").read_text()
SEC = PROTOCOL[PROTOCOL.index("### 3.3"):PROTOCOL.index("## 4. Freeze rule")]


def test_the_minimum_is_four_wins():
    assert D.ACCEPT_MIN_WINS == 4


def test_draws_only_is_not_accept():
    r = D.decide(_games(0, 16, 0), _games(8, 0, 8))
    assert r["outcome"] == "INCONCLUSIVE"
    assert r["accept_checks"]["min_wins_ok"] is False
    assert "min_wins_ok" in r["reasons"]


@pytest.mark.parametrize("w,expected", [(3, "INCONCLUSIVE"), (4, "ACCEPT")])
def test_the_boundary_is_four_wins_with_everything_else_passing(w, expected):
    # No losses, the rest draws: score and lower bound clear 0.25, W-L >= the reference's 0.
    assert _wilson(w + 0.5 * (16 - w), 16)[0] >= 0.25
    assert D.decide(_games(w, 16 - w, 0), _games(8, 0, 8))["outcome"] == expected


def test_a_policy_matching_a_drawish_reference_with_few_wins_is_not_accept():
    assert D.decide(_games(1, 14, 1), _games(0, 15, 1))["outcome"] == "INCONCLUSIVE"


def test_fail_still_beats_the_wins_check():
    assert D.decide(_games(2, 4, 10), _games(8, 0, 8))["outcome"] == "FAIL"
    assert D.decide(_games(16, 0, 0, errors=1), _games(8, 0, 8))["outcome"] == "FAIL"


def test_accept_still_needs_the_other_two_checks():
    assert D.decide(_games(8, 0, 8), _games(9, 0, 7))["outcome"] == "INCONCLUSIVE"
    assert D.decide(_games(7, 0, 9), _games(7, 0, 9))["outcome"] == "INCONCLUSIVE"


def test_protocol_and_retrain_state_the_cap():
    low = SEC.lower()
    assert "at least 4 wins" in low
    assert "0 w, 16 d, 0 l" in low
    r = RETRAIN[RETRAIN.index("3. **Held-out H7"):].lower()
    r = r[:r.index("screening limitation")]
    assert "at least 4 wins" in r
    assert "#185" in SEC and "#185" in RETRAIN


def test_the_old_draws_only_caveat_is_gone():
    assert "accepted by the arithmetic of this bar" not in SEC


def test_parsed_constants_block_is_unchanged():
    consts = dict(re.findall(r"^(H7_[A-Z_]+) = ([0-9.]+)$", SEC, re.M))
    assert set(consts) == {"H7_N_STARTS", "H7_N_GAMES", "H7_FAIL_UPPER_BELOW",
                           "H7_ACCEPT_LOWER_AT_LEAST", "H7_STRATUM_MIN_STARTS"}
