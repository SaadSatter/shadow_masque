"""T41 (decision #182): the frozen H7 decision rule, and a check that the evaluator implements it
exactly. Written before `evaluation/h7_decision.py` and before PROTOCOL.md 3.3.

The rule is checked three ways: the numbers in PROTOCOL.md equal the module's constants; an
independent re-implementation written here from the prose agrees with the module on every
(W, D, L) the 16 games can produce and on a grid of reference results; and the structural
requirements (16 games = 8 starts x 2 seat orders, the same games for the reference, strata
minimum) are enforced.
"""

from __future__ import annotations

import itertools
import math
import re
from pathlib import Path

import pytest

from evaluation import h7_decision as D
from evaluation.stats import wilson

ROOT = Path(__file__).resolve().parent.parent
PROTOCOL = (ROOT / "docs/final/evaluation/PROTOCOL.md").read_text()


# ---- the written rule -----------------------------------------------------------------------------
def test_protocol_has_the_frozen_section_and_its_constants_equal_the_modules():
    assert "### 3.3" in PROTOCOL
    sec = PROTOCOL[PROTOCOL.index("### 3.3"):PROTOCOL.index("## 4. Freeze rule")]
    consts = dict(re.findall(r"^(H7_[A-Z_]+) = ([0-9.]+)$", sec, re.M))
    assert consts == {"H7_N_STARTS": "8", "H7_N_GAMES": "16", "H7_FAIL_UPPER_BELOW": "0.5",
                      "H7_ACCEPT_LOWER_AT_LEAST": "0.25", "H7_STRATUM_MIN_STARTS": "4"}
    assert (D.N_STARTS, D.N_GAMES, D.FAIL_UPPER_BELOW, D.ACCEPT_LOWER_AT_LEAST,
            D.STRATUM_MIN_STARTS) == (8, 16, 0.5, 0.25, 4)


def test_protocol_states_the_required_wording_and_definitions():
    sec = PROTOCOL[PROTOCOL.index("### 3.3"):PROTOCOL.index("## 4. Freeze rule")]
    low = sec.lower()
    for needle in ("independent start configurations", "total games", "effective n",
                   "baseline-4 (path margin 1)", "w = 1, d = 0.5, l = 0", "wilson",
                   "fail", "accept", "inconclusive", "same cli call",
                   "does not establish statistical superiority", "insufficient sample, no claim",
                   "no seat-b ledge mirrors", "frozen at the seal"):
        assert needle in low, needle


# ---- an independent re-implementation, from the prose ----------------------------------------------
def _wilson(s, n, z=1.959963984540054):
    p = s / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def _expected(w, d, l, ref_wl, errors=0, aborted=0):
    if errors or aborted:
        return "FAIL"
    lo, hi = _wilson(w + 0.5 * d, 16)
    if hi < 0.5:
        return "FAIL"
    if (w - l) >= ref_wl and lo >= 0.25 and w >= 4:
        return "ACCEPT"
    return "INCONCLUSIVE"


def _games(w, d, l, seats=None, errors=0):
    out, i = [], 0
    for res, k in (("win", w), ("draw", d), ("loss", l)):
        for _ in range(k):
            out.append({"start": f"h7{i // 2 + 1}", "subject_seat": "AB"[i % 2], "result": res,
                        "policy_errors": 0})
            i += 1
    if errors:
        out[0]["policy_errors"] = errors
    return out


def _all_wdl():
    return [(w, d, 16 - w - d) for w in range(17) for d in range(17 - w)]


def test_module_equals_the_independent_reimplementation_on_every_wdl_and_reference():
    for (w, d, l), ref in itertools.product(_all_wdl(), range(-16, 17, 2)):
        rw = max(0, ref)
        rl = max(0, -ref)
        reference = _games(rw, 16 - rw - rl, rl)
        got = D.decide(_games(w, d, l), reference)["outcome"]
        assert got == _expected(w, d, l, ref), (w, d, l, ref)


def test_the_boundaries_in_wins_and_draws():
    # Wilson upper < 0.5 only at 4.0 win-equivalents or fewer (PROTOCOL 3.3, Gate 2 F8); lower >= 0.25 from 7.5.
    assert _wilson(4.0, 16)[1] < 0.5 <= _wilson(4.5, 16)[1]
    assert _wilson(7.0, 16)[0] < 0.25 <= _wilson(7.5, 16)[0]
    ref = _games(8, 0, 8)        # reference W-L = 0
    assert D.decide(_games(4, 0, 12), ref)["outcome"] == "FAIL"
    assert D.decide(_games(2, 4, 10), ref)["outcome"] == "FAIL"          # 4.0 win-equivalents
    assert D.decide(_games(5, 0, 11), ref)["outcome"] == "INCONCLUSIVE"  # 5.0, below the reference
    assert D.decide(_games(8, 0, 8), ref)["outcome"] == "ACCEPT"
    assert D.decide(_games(0, 16, 0), ref)["outcome"] == "INCONCLUSIVE"  # draws only: #185 needs >= 4 wins
    assert D.decide(_games(1, 14, 1), _games(0, 15, 1))["outcome"] == "INCONCLUSIVE"


def test_below_the_reference_is_never_accept_and_a_low_lower_bound_is_never_accept():
    ref = _games(6, 4, 6)
    assert D.decide(_games(5, 6, 5), _games(7, 0, 9))["outcome"] == "ACCEPT"   # 0 >= -2, share 0.5
    assert D.decide(_games(7, 0, 9), _games(8, 0, 8))["outcome"] == "INCONCLUSIVE"
    assert D.decide(_games(7, 0, 9), _games(8, 0, 8))["accept_checks"]["wins_minus_losses_ok"] is False
    # W - L at the reference but a share of 7 of 16: lower bound 0.231 < 0.25
    r = D.decide(_games(7, 0, 9), _games(7, 0, 9))
    assert r["outcome"] == "INCONCLUSIVE" and r["accept_checks"]["lower_bound_ok"] is False
    assert ref


def test_any_policy_error_fails_even_a_perfect_score():
    r = D.decide(_games(16, 0, 0, errors=1), _games(8, 0, 8))
    assert r["outcome"] == "FAIL" and r["reasons"] == ["policy_error"]


def test_an_aborted_game_fails():
    games = _games(15, 0, 0) + [{"start": "h78", "subject_seat": "B", "result": "aborted",
                                 "policy_errors": 0}]
    assert D.decide(games, _games(8, 0, 8))["outcome"] == "FAIL"


def test_reported_numbers_use_w1_d_half_l0_over_sixteen_games():
    r = D.decide(_games(6, 4, 6), _games(8, 0, 8))
    assert (r["wins"], r["draws"], r["losses"], r["n_games"], r["n_starts"]) == (6, 4, 6, 16, 8)
    assert r["score"] == 8.0 and r["score_share"] == 0.5
    assert r["wilson"] == pytest.approx(wilson(8.0, 16)) and r["wilson_n"] == 16
    assert r["reference"]["wins_minus_losses"] == 0
    assert "does not establish statistical superiority" in r["wording"]
    assert "effective n" in r["effective_n_note"].lower()


def test_reference_must_be_the_same_games():
    pol = _games(8, 0, 8)
    ref = _games(8, 0, 8)
    ref[0] = dict(ref[0], start="h7-other")
    with pytest.raises(D.ProtocolError):
        D.decide(pol, ref)
    with pytest.raises(D.ProtocolError):
        D.decide(pol[:15], pol[:15])                       # 15 games
    dup = [dict(g) for g in pol]
    dup[1] = dict(dup[0])
    with pytest.raises(D.ProtocolError):
        D.decide(dup, pol)                                  # a repeated game, a missing one


def test_games_must_be_eight_starts_in_both_seat_orders():
    bad = [dict(g, subject_seat="A") for g in _games(8, 0, 8)]    # one seat order only
    with pytest.raises(D.ProtocolError):
        D.decide(bad, bad)


# ---- strata -------------------------------------------------------------------------------------------
def _stratified(spec):
    """spec: {stratum: n_starts}; every start in both orders, all wins for the policy."""
    games, strata, k = [], {}, 0
    for name, n in spec.items():
        for _ in range(n):
            k += 1
            strata[f"h7{k}"] = name
            games += [{"start": f"h7{k}", "subject_seat": s, "result": "win", "policy_errors": 0}
                      for s in "AB"]
    return games, strata


def test_a_stratum_below_the_minimum_gets_no_claim():
    games, strata = _stratified({"ledge": 7, "ground": 1})
    rep = D.stratum_report(games, strata)
    assert rep["ground"]["starts"] == 1 and rep["ground"]["claim"] == "insufficient sample, no claim"
    assert "wilson" not in rep["ground"]
    assert rep["ledge"]["starts"] == 7 and rep["ledge"]["claim"] == "reported"
    assert rep["ledge"]["wilson"] == pytest.approx(wilson(14, 14))


def test_a_stratum_at_the_minimum_is_reported_and_below_it_is_not():
    for n, claim in ((4, "reported"), (3, "insufficient sample, no claim")):
        games, strata = _stratified({"ledge": 8 - n, "ground": n})
        assert D.stratum_report(games, strata)["ground"]["claim"] == claim


def test_strata_never_change_the_outcome():
    games, strata = _stratified({"ledge": 4, "ground": 4})
    base = D.decide(games, _games(8, 0, 8))
    assert D.decide(games, _games(8, 0, 8), strata=strata)["outcome"] == base["outcome"]
    assert "strata" in D.decide(games, _games(8, 0, 8), strata=strata)


def test_start_stratum_is_ground_only_when_both_rivals_start_on_the_ground_floor():
    assert D.start_stratum(("ground", "ground")) == "ground"
    assert D.start_stratum(("ground", "upper")) == "ledge"
    assert D.start_stratum(("mid", "upper")) == "ledge"
