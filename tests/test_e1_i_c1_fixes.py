"""E1-I-c1 regression tests (F1, N1, N4). Synthetic data only: no H7 file or real ledger is touched."""

from __future__ import annotations

import json

import pytest

from evaluation import e1_reporting as E
from tests.test_t41_fix2_run_h7 import fake_runner, kwargs
from tools.eval import run_h7 as R


def row(start, seat, result, opponent="baseline-4", **extra):
    return {"start": start, "seat": seat, "opponent": opponent, "result": result,
            "state_hash": f"{start}{seat}{opponent}", **extra}


def eight(aborted=2, flagged=0):
    rows = []
    for i in range(8):
        s = f"s{i}"
        if i < aborted:
            rows += [row(s, "A", "aborted"), row(s, "B", "draw")]
        elif i < aborted + flagged:
            rows += [row(s, "A", "win"), {**row(s, "A", "loss"), "state_hash": "other"}, row(s, "B", "win")]
        else:
            rows += [row(s, "A", "loss"), row(s, "B", "loss")]
    return rows


# ---- F1 -----------------------------------------------------------------------------------------
def test_f1_aborted_starts_are_not_not_net_negative_and_stay_in_the_denominator():
    s = E.start_level_summary(eight(aborted=2))
    assert s["aborted"] == 2 and s["net_negative"] == 6 and s["not_net_negative"] == 0
    assert s["exact_not_net_negative"] == E.clopper_pearson(0, 8)


def test_f1_a_clean_summary_is_unchanged():
    rows = [row(f"s{i}", seat, "win") for i in range(8) for seat in "AB"]
    s = E.start_level_summary(rows)
    assert s["not_net_negative"] == 8 and s["aborted"] == 0 and s["flagged_nondeterministic"] == 0


# ---- N1 -----------------------------------------------------------------------------------------
def test_n1_a_flagged_deterministic_condition_is_not_averaged_in_the_start_summary():
    s = E.start_level_summary(eight(aborted=0, flagged=3))
    assert s["flagged_nondeterministic"] == 3
    assert s["net_positive"] == 0 and s["neutral"] == 0
    assert s["not_net_negative"] == 0          # unresolved starts are failures, not successes
    flagged_rows = [t for t in s["table"] if t["summary_class"] == "flagged"]
    assert flagged_rows[0]["flagged_conditions"] == [("s0", "A", "baseline-4")]


def test_n1_a_stochastic_condition_is_still_averaged_not_flagged():
    rows = [row("s", "A", "win", stochastic=True), {**row("s", "A", "loss", stochastic=True), "state_hash": "z"}]
    t = E.start_table(rows)[0]
    assert t["flagged_conditions"] == [] and t["summary_class"] == t["class"]


# ---- N4 -----------------------------------------------------------------------------------------
def test_n4_a_fresh_test_ledger_still_sees_the_real_ledgers_claim(tmp_path):
    first = kwargs(tmp_path, policy_key="a" * 64)
    R.run_h7(**first, trial_runner=fake_runner({}))
    other = kwargs(tmp_path, policy_key="b" * 64, out_dir=tmp_path / "r2")
    other["ledger_path"] = tmp_path / "other_ledger.jsonl"
    with pytest.raises(R.H7Error, match="second claim refused"):
        R.run_h7(**other, guard_ledger_path=first["ledger_path"], trial_runner=fake_runner({}))
    assert "second claim refused" in R.refusals_path(other["ledger_path"]).read_text()


def test_n4_the_claim_is_recorded_in_the_guard_ledger_too(tmp_path):
    kw = kwargs(tmp_path, policy_key="a" * 64)
    kw["ledger_path"] = tmp_path / "other_ledger.jsonl"
    guard = tmp_path / "guard.jsonl"
    R.run_h7(**kw, guard_ledger_path=guard, trial_runner=fake_runner({}))
    assert [json.loads(x)["status"] for x in guard.read_text().splitlines()] == ["claimed"]


def test_n4_the_frozen_check_runs_through_the_guard_path_when_the_ordinary_one_is_skipped(tmp_path):
    kw = kwargs(tmp_path, policy_key="a" * 64)
    with pytest.raises(R.H7Error, match="frozen commit"):
        R.run_h7(**kw, guard_frozen_path=tmp_path / "missing.frozen_commit", trial_runner=fake_runner({}))


def _capture(monkeypatch, tmp_path, extra):
    seen = {}

    def fake_run(**kw):
        seen.update(kw)
        raise R.H7Error("stop")
    w = tmp_path / "w.bin"
    w.write_bytes(b"w")
    key = tmp_path / "k"
    key.write_text("ab" * 32)
    monkeypatch.setattr(R, "load_policy", lambda weights, sha: None)
    monkeypatch.setattr(R, "run_h7", fake_run)
    from agents.rl.policy import file_sha256
    rc = R.main(["--weights", str(w), "--sha256", file_sha256(w), "--seed-key-file", str(key),
                 "--out", str(tmp_path / "o"), *extra])
    return rc, seen


def test_n4_main_keeps_real_ledger_and_frozen_guards_for_a_test_ledger_on_the_real_sealed_file(monkeypatch, tmp_path):
    rc, seen = _capture(monkeypatch, tmp_path, ["--test-paths", "--ledger", str(tmp_path / "fresh.jsonl")])
    assert seen["guard_ledger_path"] == R.DEFAULT_LEDGER and seen["guard_frozen_path"] == R.DEFAULT_FROZEN


def test_n4_main_adds_no_guard_for_a_synthetic_sealed_file(monkeypatch, tmp_path):
    rc, seen = _capture(monkeypatch, tmp_path, ["--test-paths", "--h7", str(tmp_path / "h.json"),
                                                 "--manifest", str(tmp_path / "m.json"),
                                                 "--ledger", str(tmp_path / "l.jsonl")])
    assert rc == 2 and seen and "guard_ledger_path" not in seen
