"""E1-I Gate 2 (evaluation specialist). Synthetic data only: no H7 file, ledger or real run is touched.

Characterisation tests record what the code does today, so the report's findings are reproducible.
F1 (aborted start) is fixed in E1-I-c1; its xfail marker was removed by QA.
"""

from __future__ import annotations

import json

import pytest

from evaluation import e1_reporting as E
from tests.test_t41_fix2_run_h7 import fake_runner, kwargs
from tools.eval import run_h7 as R

TOKEN = {"authorised_by": "synthetic", "date": "2026-12-04", "disclosure": "synthetic disclosure"}


def row(start, seat, result, opponent="baseline-4", **extra):
    return {"start": start, "seat": seat, "opponent": opponent, "result": result,
            "state_hash": f"{start}{seat}{opponent}", **extra}


# ---- M1 (superseded by decision #203, E1-I-T2): the token is bound, single use, consumed ----------
def _decisions(tmp_path):
    f = tmp_path / "DECISIONS-test.md"
    f.write_text("| # | what |\n|---|---|\n| 203 | x |\n")
    return [f]


def _strict_token(tmp_path, name, weights):
    sealed = json.loads((tmp_path / "H7.manifest.json").read_text())["sha256"]
    p = tmp_path / name
    p.write_text(json.dumps({**TOKEN, "weights_sha256": weights, "sealed_sha256": sealed, "decision_id": 203}))
    return p


def test_one_token_authorises_exactly_one_later_claim_for_exactly_its_weights(tmp_path):
    R.run_h7(**kwargs(tmp_path, policy_key="a" * 64), trial_runner=fake_runner({}))
    tok = _strict_token(tmp_path, "token.json", "b" * 64)
    with pytest.raises(R.H7Error, match="second claim"):                       # other weights: refused, unconsumed
        R.run_h7(**kwargs(tmp_path, policy_key="c" * 64, out_dir=tmp_path / "c"),
                 second_claim_token_path=tok, decision_files=_decisions(tmp_path), trial_runner=fake_runner({}))
    assert tok.exists()
    R.run_h7(**kwargs(tmp_path, policy_key="b" * 64, out_dir=tmp_path / "b"),
             second_claim_token_path=tok, decision_files=_decisions(tmp_path), trial_runner=fake_runner({}))
    assert not tok.exists()                                                      # consumed with the claim line
    with pytest.raises(R.H7Error, match="second claim"):                       # the same token cannot be reused
        R.run_h7(**kwargs(tmp_path, policy_key="d" * 64, out_dir=tmp_path / "d"),
                 second_claim_token_path=tok, decision_files=_decisions(tmp_path), trial_runner=fake_runner({}))
    lines = [json.loads(x) for x in (tmp_path / "ledger.jsonl").read_text().splitlines()]
    claims = [x for x in lines if x.get("status") == "claimed"]
    assert len(claims) == 2 and claims[1]["second_claim"] is True
    assert claims[1]["owner_token"]["weights_sha256"] == "b" * 64


def test_the_token_must_name_a_weights_hash_a_sealed_hash_and_a_decision():
    assert {"authorised_by", "date", "disclosure"} <= set(R.TOKEN_FIELDS)
    src = open(R.__file__).read()
    for name in ("weights_sha256", "sealed_sha256", "decision_id"):
        assert name in src
    assert not hasattr(R, "read_owner_token")                                    # the legacy weak path is gone


# ---- D6 is keyed on the ledger path: a fresh ledger is a fresh claim ----------------------------
def test_a_fresh_ledger_path_does_not_see_the_earlier_claim(tmp_path):
    first = kwargs(tmp_path, policy_key="a" * 64)
    R.run_h7(**first, trial_runner=fake_runner({}))
    other = kwargs(tmp_path, policy_key="b" * 64, out_dir=tmp_path / "r2")
    other["ledger_path"] = tmp_path / "other_ledger.jsonl"
    R.run_h7(**other, trial_runner=fake_runner({}))          # no refusal: the guard reads only this ledger


# ---- D2 / D7: aborted starts and the exact interval ---------------------------------------------
def _eight_starts_two_aborted():
    rows = []
    for i in range(8):
        s = f"s{i}"
        rows += ([row(s, "A", "aborted"), row(s, "B", "draw")] if i < 2
                 else [row(s, "A", "loss"), row(s, "B", "loss")])
    return rows


def test_aborted_starts_are_a_separate_class():
    s = E.start_level_summary(_eight_starts_two_aborted())
    assert s["aborted"] == 2 and s["net_negative"] == 6


def test_an_aborted_start_is_not_counted_as_not_net_negative():
    s = E.start_level_summary(_eight_starts_two_aborted())
    assert s["not_net_negative"] == 0


# ---- D1: start class merges opponents; a nondeterministic condition is averaged -----------------
def test_start_class_merges_opponents_so_callers_must_filter_by_opponent():
    rows = [row("s", "A", "win"), row("s", "B", "win"),
            row("s", "A", "loss", "baseline-weapon"), row("s", "B", "loss", "baseline-weapon")]
    assert E.start_table(rows)[0]["class"] == "neutral"
    assert len(E.start_table([r for r in rows if r["opponent"] == "baseline-4"])) == 1


def test_a_deterministic_condition_with_two_outcomes_is_flagged_in_the_summary_not_averaged():
    """E1-I-c1 (N1): the table row keeps the plain mean in `class`; the summary uses `summary_class`."""
    rows = [row("s", "A", "win"), {**row("s", "A", "loss"), "state_hash": "other"}]
    assert E.execution_kinds(rows)["nondeterministic_conditions"] == [("s", "A", "baseline-4")]
    t = E.start_table(rows)[0]
    assert t["class"] == "neutral" and t["summary_class"] == "flagged"
