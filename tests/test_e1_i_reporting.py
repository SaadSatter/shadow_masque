"""E1-I: D1, D2, D7 reporting helpers (evaluation/e1_reporting.py), on synthetic rows only."""

from __future__ import annotations

import math

import pytest

from evaluation import e1_reporting as E


def row(start, seat, result, opp="baseline-4", h=None, reason=None, stochastic=False):
    r = {"start": start, "seat": seat, "opponent": opp, "result": result,
         "state_hash": h if h is not None else f"{start}{seat}{opp}{result}"}
    if reason is not None or result == "draw":
        r["reason"] = reason or "time_up"
    if stochastic:
        r["stochastic"] = True
    return r


# ---- D1: what counts -----------------------------------------------------------------------------
def test_duplicate_deterministic_executions_count_once():
    rows = [row("s1", "A", "win", h="x"), row("s1", "A", "win", h="x"), row("s1", "A", "win", h="x")]
    k = E.execution_kinds(rows)
    assert k == {"independent_starts": 1, "conditions": 1, "stochastic_replicates": 0,
                 "duplicate_deterministic_executions": 2, "rows": 3, "nondeterministic_conditions": []}
    assert len(E.condition_table(rows)) == 1


def test_conditions_are_start_seat_opponent():
    rows = [row("s1", "A", "win"), row("s1", "B", "loss"), row("s1", "A", "win", opp="baseline-weapon"),
            row("s2", "A", "draw")]
    k = E.execution_kinds(rows)
    assert k["independent_starts"] == 2 and k["conditions"] == 4


def test_stochastic_rows_are_replicates_not_duplicates():
    rows = [row("s1", "A", "win", h="a", stochastic=True), row("s1", "A", "loss", h="b", stochastic=True),
            row("s1", "A", "win", h="a", stochastic=True)]
    k = E.execution_kinds(rows)
    assert k["stochastic_replicates"] == 2 and k["duplicate_deterministic_executions"] == 0
    cond = E.condition_table(rows)[0]
    assert cond["n_rows"] == 3 and cond["wins"] == 2 and cond["losses"] == 1
    assert cond["win_fraction"] == pytest.approx(2 / 3)


def test_a_deterministic_condition_with_two_hashes_is_flagged_not_averaged():
    rows = [row("s1", "A", "win", h="a"), row("s1", "A", "loss", h="b")]
    assert E.execution_kinds(rows)["nondeterministic_conditions"] == [("s1", "A", "baseline-4")]


def test_repeated_rows_without_a_state_hash_are_refused():
    rows = [{"start": "s", "seat": "A", "opponent": "o", "result": "win"}] * 2
    with pytest.raises(ValueError, match="state_hash"):
        E.execution_kinds(rows)


def test_bad_result_is_refused():
    with pytest.raises(ValueError):
        E.condition_table([row("s", "A", "tie")])


# ---- D2: start table, exact interval, sign test --------------------------------------------------
def games(spec):
    """spec: start -> (result seat A, result seat B)"""
    return [row(s, seat, res) for s, pair in spec.items() for seat, res in zip("AB", pair)]


def test_start_table_classifies_net_positive_neutral_negative():
    rows = games({"s1": ("win", "win"), "s2": ("win", "loss"), "s3": ("draw", "loss"), "s4": ("draw", "draw")})
    t = {r["start"]: r for r in E.start_table(rows)}
    assert t["s1"]["class"] == "net positive" and t["s1"]["results"] == ["win", "win"]
    assert t["s2"]["class"] == "neutral" and t["s3"]["class"] == "net negative"
    assert t["s4"]["class"] == "neutral" and t["s4"]["score"] == 1.0


def test_start_table_with_an_aborted_game_is_marked():
    t = E.start_table(games({"s1": ("win", "aborted")}))
    assert t[0]["class"] == "aborted"


def test_clopper_pearson_matches_known_values():
    lo, hi = E.clopper_pearson(4, 8)
    assert (lo, hi) == (pytest.approx(0.1570, abs=1e-3), pytest.approx(0.8430, abs=1e-3))
    assert E.clopper_pearson(0, 8)[0] == 0.0 and E.clopper_pearson(0, 8)[1] == pytest.approx(0.3694, abs=1e-3)
    assert E.clopper_pearson(8, 8) == (pytest.approx(0.6306, abs=1e-3), 1.0)
    assert E.clopper_pearson(0, 0) == (0.0, 1.0)
    with pytest.raises(ValueError):
        E.clopper_pearson(9, 8)


@pytest.mark.parametrize("pos,neg,p", [(8, 0, 1 / 256), (7, 1, 9 / 256), (6, 2, 37 / 256), (5, 3, 93 / 256)])
def test_sign_test_matches_the_proposal_values(pos, neg, p):
    r = E.sign_test(pos, neg)
    assert r["p_one_sided"] == pytest.approx(p) and r["label"] == "exploratory" and r["n"] == 8


def test_sign_test_is_not_run_below_five_non_neutral_starts():
    r = E.sign_test(3, 1)
    assert r["p_one_sided"] is None and "fewer than 5" in r["note"]


def test_cluster_wilson_is_labelled_approximate():
    r = E.cluster_wilson([1.0, 0.5, 0.5, 0.0, 1.0, 0.5, 0.5, 0.5])
    assert r["label"] == ("approximate sensitivity summary, not a formally valid cluster-adjusted "
                          "binomial interval")
    assert r["n_starts"] == 8 and r["score_share"] == pytest.approx(4.5 / 8)
    assert 0 < r["interval"][0] < r["score_share"] < r["interval"][1] < 1
    # the proposal's table: score 8 of 16 gives 0.22 to 0.78 at n = 8 starts
    half = E.cluster_wilson([0.5] * 8)["interval"]
    assert half == (pytest.approx(0.22, abs=0.01), pytest.approx(0.78, abs=0.01))


def test_start_level_summary_fixes_n_and_withholds_intervals_below_eight_starts():
    rows = games({f"s{i}": ("win", "draw") for i in range(8)})
    s = E.start_level_summary(rows)
    assert s["n_starts"] == 8 and s["net_positive"] == 8 and s["not_net_negative"] == 8
    assert s["exact_not_net_negative"][1] == 1.0 and s["sign_test"]["p_one_sided"] == pytest.approx(1 / 256)
    few = E.start_level_summary(games({"s1": ("win", "win"), "s2": ("loss", "loss")}))
    assert few["exact_not_net_negative"] is None and few["cluster_wilson"] is None
    assert few["table"]


# ---- D7: stalemate counting ----------------------------------------------------------------------
def test_stalemate_table_separates_time_up_other_draws_and_aborts():
    rows = [row("s1", "A", "win"), row("s2", "A", "loss"), row("s3", "A", "draw", reason="time_up"),
            row("s4", "A", "draw", reason="time_up"), row("s5", "A", "draw", reason="both_ko"),
            row("s6", "A", "aborted")]
    t = E.stalemate_table(rows)
    assert (t["wins"], t["losses"], t["draw_time_up"], t["draw_other"], t["aborted"]) == (1, 1, 2, 1, 1)
    assert t["conditions"] == 6 and t["time_up_share"] == pytest.approx(2 / 6)
    assert t["decisive_only"] == {"wins": 1, "losses": 1, "n": 2,
                                  "label": "description only; draws excluded; sealed scoring D=0.5 unchanged"}


def test_aborts_are_never_merged_into_draws():
    t = E.stalemate_table([row("s", "A", "aborted")])
    assert t["draw_time_up"] == 0 and t["draw_other"] == 0 and t["aborted"] == 1


def test_a_draw_without_a_reason_counts_as_other_not_time_up():
    r = {"start": "s", "seat": "A", "opponent": "o", "result": "draw", "state_hash": "h"}
    assert E.stalemate_table([r])["draw_other"] == 1


def test_stalemate_table_counts_conditions_not_duplicate_executions():
    rows = [row("s", "A", "draw", h="x")] * 4
    assert E.stalemate_table(rows)["conditions"] == 1


# ---- the H7 supplement ---------------------------------------------------------------------------
def test_h7_supplement_reports_the_reference_stalemates_from_its_own_rows():
    pol = [{"start": f"h7-{k}", "subject_seat": s, "result": "draw", "reason": "draw:time_up"}
           for k in range(1, 9) for s in "AB"]
    ref = [{**g, "result": "win" if g["start"] == "h7-1" else "draw"} for g in pol]
    sup = E.h7_supplement(pol, ref)
    assert sup["stalemate"]["draw_time_up"] == 16 and sup["reference_stalemate"]["draw_time_up"] == 14
    assert E.h7_supplement(pol)["reference_stalemate"] is None


def test_h7_supplement_from_decision_rows():
    pol = [{"start": f"h7-{k}", "subject_seat": s, "result": r}
           for k in range(1, 9) for s, r in (("A", "win"), ("B", "draw"))]
    sup = E.h7_supplement(pol)
    assert sup["decider"] == "sealed Wilson interval on score/16 (unchanged)"
    assert sup["start_level"]["net_positive"] == 8
    assert sup["reference_label"] == "symmetry reference"
    assert sup["stalemate"]["draw_other"] == 8      # the sealed rows carry no reason: never guessed
    assert "approximate sensitivity summary" in sup["cluster_wilson"]["label"]
    assert math.isclose(sup["cluster_wilson"]["score_share"], 0.75)
