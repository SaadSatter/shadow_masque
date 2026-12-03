"""E1-I Gate 2 (evaluation specialist). Synthetic data only: no H7 file, ledger or real run is touched.

Characterisation tests record what the code does today, so the report's findings are reproducible.
The one xfail states the behaviour the protocol document promises and the code does not give.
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


# ---- M1: the owner token is neither single-use nor bound to a weights hash ---------------------
def test_one_token_authorises_every_later_claim_whatever_the_weights(tmp_path):
    kw = kwargs(tmp_path, policy_key="a" * 64)
    R.run_h7(**kw, trial_runner=fake_runner({}))
    tok = tmp_path / "token.json"
    tok.write_text(json.dumps(TOKEN))
    for key in ("b" * 64, "c" * 64, "d" * 64):
        R.run_h7(**kwargs(tmp_path, policy_key=key, out_dir=tmp_path / key[:1]),
                 owner_token_path=tok, trial_runner=fake_runner({}))
    lines = [json.loads(x) for x in (tmp_path / "ledger.jsonl").read_text().splitlines()]
    claims = [x for x in lines if x.get("status") == "claimed"]
    assert len(claims) == 4
    assert len({x["owner_token"]["sha256"] for x in claims[1:]}) == 1       # same token, three claims


def test_the_token_has_no_field_that_names_a_weights_hash():
    assert "weights_sha256" not in R.TOKEN_FIELDS and "policy_key" not in R.TOKEN_FIELDS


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


@pytest.mark.xfail(strict=True, reason="E1-I-eval F1: an aborted start is counted as 'not net negative', "
                                       "which flatters the exact interval; D7 keeps aborts separate")
def test_an_aborted_start_is_not_counted_as_not_net_negative():
    s = E.start_level_summary(_eight_starts_two_aborted())
    assert s["not_net_negative"] == 0


# ---- D1: start class merges opponents; a nondeterministic condition is averaged -----------------
def test_start_class_merges_opponents_so_callers_must_filter_by_opponent():
    rows = [row("s", "A", "win"), row("s", "B", "win"),
            row("s", "A", "loss", "baseline-weapon"), row("s", "B", "loss", "baseline-weapon")]
    assert E.start_table(rows)[0]["class"] == "neutral"
    assert len(E.start_table([r for r in rows if r["opponent"] == "baseline-4"])) == 1


def test_a_deterministic_condition_with_two_outcomes_is_flagged_but_still_averaged():
    rows = [row("s", "A", "win"), {**row("s", "A", "loss"), "state_hash": "other"}]
    assert E.execution_kinds(rows)["nondeterministic_conditions"] == [("s", "A", "baseline-4")]
    assert E.start_table(rows)[0]["class"] == "neutral"       # the doc says "never averaged"
