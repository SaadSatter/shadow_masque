"""TR-XR Gate 1 QA tests (independent). Synthetic only; no full experiment, no H7."""

from __future__ import annotations

import json
from fractions import Fraction

import pytest

from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
from evaluation import greedy_vs_sampled as gvs
from tools.rl import ppo

SIZES = (N_FEATURES, 64, 64, len(MACRO_SLOTS))


@pytest.fixture(scope="module")
def weights(tmp_path_factory):
    path = tmp_path_factory.mktemp("qw") / "w.json"
    return path, ppo.export_json(ppo.init_params(SIZES, seed=5), path)


def test_plan_counts_and_repeat_seed():
    allc = gvs.all_conditions()
    assert len(allc) == 48
    assert len(gvs.plan_games(allc, repeats=False)) == 1584
    g = gvs.plan_games(allc)
    assert len(g) == 1584 + 48
    assert {x.seed for x in g if x.kind == "repeat"} == {30015}
    assert {x.arm for x in g if x.kind == "repeat"} == {"G"}
    assert all(x.seed == 30000 for x in g if x.arm == "G" and x.kind == "main")
    assert {x.seed for x in g if x.arm != "G"} == set(range(30000, 30016))


def test_tuning_precedes_validation_in_conditions():
    assert [c.table for c in gvs.all_conditions()] == ["tuning"] * 32 + ["validation"] * 16


def test_cli_refuses_each_other_opponent(weights, tmp_path):
    p, sha = weights
    for opp in ("baseline-disguise", "baseline-weapon", "model", "wait", "H7", "heldout"):
        rc = gvs.main(["gate", "--weights", str(p), "--sha256", sha, "--out", str(tmp_path), "--opponent", opp])
        assert rc == 2


def test_run_refuses_without_gate_and_without_sha(weights, tmp_path):
    p, sha = weights
    assert gvs.main(["run", "--weights", str(p), "--sha256", sha, "--out", str(tmp_path), "--table", "tuning"]) == 2
    with pytest.raises(SystemExit):
        gvs.main(["run", "--weights", str(p), "--out", str(tmp_path), "--table", "tuning"])
    assert gvs.main(["run", "--weights", str(p), "--sha256", "", "--out", str(tmp_path), "--table", "tuning"]) == 2


def test_run_refuses_gate_for_other_weights(weights, tmp_path):
    p, sha = weights
    (tmp_path / "gate.json").write_text(json.dumps({"passed": True, "weights_sha256": "0" * 64,
                                                     "per_arm_s": {"G": 0.001}}))
    assert gvs.main(["run", "--weights", str(p), "--sha256", sha, "--out", str(tmp_path), "--table", "tuning"]) == 2


def test_run_over_budget_needs_nonblank_approval(weights, tmp_path):
    p, sha = weights
    (tmp_path / "gate.json").write_text(json.dumps({"passed": True, "weights_sha256": sha,
                                                     "per_arm_s": {"G": 0.45}}))
    assert gvs.main(["run", "--weights", str(p), "--sha256", sha, "--out", str(tmp_path), "--table", "tuning"]) == 2
    assert gvs.main(["run", "--weights", str(p), "--sha256", sha, "--out", str(tmp_path), "--table", "tuning",
                     "--approval", "   "]) == 2


@pytest.mark.parametrize("bad", ["evaluation/heldout/x", "a/../evaluation/heldout/y", "H7.json", "x/ledger.jsonl",
                                 "evaluation/HELDOUT/w.json"])
def test_h7_paths_refused(bad):
    with pytest.raises(gvs.RefusedError):
        gvs.refuse_h7_path(bad)


def test_validation_refused_with_incomplete_tuning(tmp_path):
    (tmp_path / "rows-tuning.jsonl").write_text("{}\n" * 10)
    with pytest.raises(gvs.RefusedError):
        gvs.check_validation_allowed(tmp_path, "HEAD")
    with pytest.raises(gvs.RefusedError):
        gvs.check_validation_allowed(tmp_path, None)


def test_sampled_unreadable_without_gate_and_with_failed_gate():
    r = [{"table": "tuning", "start": "T0", "subject_seat": "A", "start_order": "first", "arm": "S1", "seed": 30000,
          "kind": "main", "opponent": "baseline-4", "result": "loss", "reason": "won:B", "state_hash": "x",
          "frames": 5, "fallbacks": {"A": 0, "B": 0}}]
    for gate in (None, {"passed": False, "failed": ["same_process"]}):
        rep = gvs.build_report(r, gate)
        assert rep["cells"]["S1"]["tuning"]["readable"] is False
        assert "Unreadable" in rep["outcome_rows"]["S1"]["tuning"]["recorded_as"]


@pytest.mark.parametrize("gd,sd,gl,sl,expect", [
    (0, Fraction(1, 2), 0, 0, "No stalemate"),
    (Fraction(1, 2), Fraction(1, 4), Fraction(1, 10), Fraction(1, 5), "Trade"),
    (Fraction(1, 2), Fraction(1, 4), Fraction(1, 5), Fraction(1, 5), "Fewer draws without more"),
    (Fraction(1, 2), Fraction(1, 4), Fraction(1, 5), Fraction(1, 10), "Fewer draws without more"),
    (Fraction(1, 2), Fraction(1, 2), 0, 1, "No reduction"),
    (Fraction(1, 2), Fraction(3, 4), 0, 0, "No reduction"),
])
def test_outcome_rows_section_8(gd, sd, gl, sl, expect):
    assert gvs.classify_cell(gd, sd, gl, sl).startswith(expect)


@pytest.mark.xfail(strict=True, reason="F1: result rows carry no weights SHA, so a resumed file can mix checkpoints")
def test_rows_record_checkpoint_identity(weights, tmp_path):
    p, sha = weights
    net, _ = gvs.load_checkpoint(p, sha)
    g = gvs.plan_games(gvs.tuning_conditions()[:1], repeats=False)[:1]
    rows = gvs.run_games(g, net, tmp_path / "rows.jsonl", sha=sha, max_frames=60)
    assert rows[0].get("weights_sha256") == sha
