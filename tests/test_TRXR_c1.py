"""TR-XR c1 regression tests (F1, F2, N2). Synthetic fixtures only; no full experiment, no H7."""

from __future__ import annotations

import json

import pytest

from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
from evaluation import greedy_vs_sampled as gvs
from tools.rl import ppo

SIZES = (N_FEATURES, 64, 64, len(MACRO_SLOTS))
CAP = 60


@pytest.fixture(scope="module")
def weights(tmp_path_factory):
    path = tmp_path_factory.mktemp("c1w") / "w.json"
    return path, ppo.export_json(ppo.init_params(SIZES, seed=5), path)


@pytest.fixture(scope="module")
def rows(weights, tmp_path_factory):
    p, sha = weights
    net, _ = gvs.load_checkpoint(p, sha)
    games = [gvs.Game(c, a, s) for c in gvs.tuning_conditions()[:1] for a in gvs.ARMS for s in ((30000,) if a == "G" else (30000, 30001))]
    return gvs.run_games(games, net, tmp_path_factory.mktemp("c1r") / "rows.jsonl", sha=sha, max_frames=CAP)


def test_rows_carry_sha_and_resume_refuses_other_checkpoint(weights, tmp_path):
    p, sha = weights
    net, _ = gvs.load_checkpoint(p, sha)
    g = gvs.plan_games(gvs.tuning_conditions()[:1], repeats=False)[:1]
    f = tmp_path / "rows.jsonl"
    assert gvs.run_games(g, net, f, sha=sha, max_frames=CAP)[0]["weights_sha256"] == sha
    with pytest.raises(gvs.RefusedError):
        gvs.run_games(g, net, f, sha="1" * 64, max_frames=CAP)


def test_resume_refuses_rows_without_sha(weights, tmp_path):
    p, sha = weights
    net, _ = gvs.load_checkpoint(p, sha)
    g = gvs.plan_games(gvs.tuning_conditions()[:1], repeats=False)[:1]
    f = tmp_path / "rows.jsonl"
    f.write_text(json.dumps({"game_id": g[0].gid}) + "\n")
    with pytest.raises(gvs.RefusedError):
        gvs.run_games(g, net, f, sha=sha, max_frames=CAP)


def test_verify_passes_and_report_requires_it(weights, rows):
    p, sha = weights
    gate = {"passed": True, "weights_sha256": sha}
    full = gvs.verify_replay_set(p, sha, rows, CAP, fresh_process=False)
    assert full["items"]["same_process"]["passed"] and full["items"]["replay_without_policy"]["passed"]
    assert full["passed"] is False and full["skipped"] == ["fresh_processes"]     # skipped is not a pass
    unread = gvs.build_report(rows, gate, None, require_full=True)
    assert unread["cells"]["S1"]["tuning"]["readable"] is False
    assert "replay not verified" in unread["cells"]["S1"]["tuning"]["reason"]
    # c2 (orchestrator ruling): a partial table is never readable (F4); the readable case needs a complete planned table.
    partial = gvs.build_report(rows, gate, dict(full, passed=True), require_full=True)
    assert partial["cells"]["S1"]["tuning"]["readable"] is False
    assert "incomplete" in partial["cells"]["S1"]["tuning"]["reason"]


def test_complete_table_with_passing_verify_is_read(weights, tmp_path, monkeypatch):
    p, sha = weights
    c = gvs.tuning_conditions()[:1]
    monkeypatch.setattr(gvs, "tuning_conditions", lambda: c)
    net, _ = gvs.load_checkpoint(p, sha)
    full_rows = gvs.run_games(gvs.plan_games(c), net, tmp_path / "r.jsonl", sha=sha, max_frames=CAP)
    gate = {"passed": True, "weights_sha256": sha}
    ids = sorted(r["game_id"] for r in gvs.replay_set(full_rows))
    ok = {"passed": True, "weights_sha256": sha, "verified_game_ids": ids}
    good = gvs.build_report(full_rows, gate, ok, require_full=True)
    assert good["cells"]["S1"]["tuning"].get("readable") is not False


def test_report_refuses_full_replay_for_other_weights_or_partial_coverage(weights, rows):
    _, sha = weights
    gate = {"passed": True, "weights_sha256": sha}
    ids = sorted(r["game_id"] for r in gvs.replay_set(rows))
    other = {"passed": True, "weights_sha256": "2" * 64, "verified_game_ids": ids}
    assert gvs.build_report(rows, gate, other, require_full=True)["cells"]["S1"]["tuning"]["readable"] is False
    partial = {"passed": True, "weights_sha256": sha, "verified_game_ids": ids[:-1]}
    assert gvs.build_report(rows, gate, partial, require_full=True)["cells"]["S1"]["tuning"]["readable"] is False


def test_verify_detects_tampered_row(weights, rows):
    p, sha = weights
    bad = [dict(r) for r in rows]
    bad[0]["trace_sha"] = "0" * 64
    full = gvs.verify_replay_set(p, sha, bad, CAP, fresh_process=False)
    assert full["passed"] is False and "same_process" in full["failed"]


def test_verify_fresh_processes_bounded(weights, rows):
    p, sha = weights
    full = gvs.verify_replay_set(p, sha, rows[:2], CAP, fresh_process=True)
    assert full["passed"] is True and full["items"]["fresh_processes"]["pythonhashseeds"] == [1, 2]


def test_run_refuses_capped_gate(weights, tmp_path):
    p, sha = weights
    gate = {"passed": True, "weights_sha256": sha, "per_arm_s": {"G": 0.01}, "slice": {"max_frames": 100}}
    (tmp_path / "gate.json").write_text(json.dumps(gate))
    rc = gvs.main(["run", "--weights", str(p), "--sha256", sha, "--out", str(tmp_path), "--table", "tuning"])
    assert rc == 2


def test_report_cli_needs_replay_full(weights, rows, tmp_path):
    _, sha = weights
    (tmp_path / "gate.json").write_text(json.dumps({"passed": True, "weights_sha256": sha}))
    (tmp_path / "rows-tuning.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert gvs.main(["report", "--out", str(tmp_path)]) == 0
    assert "replay not verified" in (tmp_path / "report.txt").read_text()


def test_verify_fails_on_row_outside_the_plan(weights, rows):
    p, sha = weights
    stray = dict(rows[0], game_id="tuning/T0/A/first/G/30001/main", seed=30001)
    full = gvs.verify_replay_set(p, sha, [*rows, stray], CAP, fresh_process=False)
    assert full["passed"] is False and "rows_checkpoint" in full["failed"]
