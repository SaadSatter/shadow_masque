"""TR-XR c1 QA probes (independent). Synthetic only; capped games; no full experiment, no H7."""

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
    path = tmp_path_factory.mktemp("c1qw") / "w.json"
    return path, ppo.export_json(ppo.init_params(SIZES, seed=5), path)


@pytest.fixture(scope="module")
def rows(weights, tmp_path_factory):
    p, sha = weights
    net, _ = gvs.load_checkpoint(p, sha)
    c = gvs.tuning_conditions()[:1]
    games = [gvs.Game(c[0], a, s) for a in gvs.ARMS for s in ((30000,) if a == "G" else (30000, 30001, 30002))]
    return gvs.run_games(games, net, tmp_path_factory.mktemp("c1qr") / "rows.jsonl", sha=sha, max_frames=CAP)


def test_report_unreadable_without_replay_full(weights, rows):
    _, sha = weights
    gate = {"passed": True, "weights_sha256": sha}
    rep = gvs.build_report(rows, gate, None, require_full=True)
    for arm in gvs.SAMPLED_ARMS:
        assert rep["cells"][arm]["tuning"]["readable"] is False
        assert "not read" in rep["outcome_rows"][arm]["tuning"]["recorded_as"]
        assert rep["headline"][arm] == {}


def test_failed_or_skipped_full_replay_unreadable(weights, rows):
    _, sha = weights
    gate = {"passed": True, "weights_sha256": sha}
    ids = sorted(r["game_id"] for r in gvs.replay_set(rows))
    for passed in (False, None):
        full = {"passed": passed, "weights_sha256": sha, "verified_game_ids": ids}
        assert gvs.build_report(rows, gate, full, require_full=True)["cells"]["S1"]["tuning"]["readable"] is False


def test_rows_without_sha_unreadable_under_full(weights, rows):
    _, sha = weights
    gate = {"passed": True, "weights_sha256": sha}
    bare = [{k: v for k, v in r.items() if k != "weights_sha256"} for r in rows]
    ids = sorted(r["game_id"] for r in gvs.replay_set(bare))
    full = {"passed": True, "weights_sha256": sha, "verified_game_ids": ids}
    assert gvs.build_report(bare, gate, full, require_full=True)["cells"]["S1"]["tuning"]["readable"] is False


def test_appended_row_after_verify_is_unreadable(weights, rows):
    p, sha = weights
    gate = {"passed": True, "weights_sha256": sha}
    ids = sorted(r["game_id"] for r in gvs.replay_set(rows))
    full = {"passed": True, "weights_sha256": sha, "verified_game_ids": ids}
    extra = dict(rows[0], game_id=rows[0]["game_id"] + "-x", arm="S1", seed=30000)
    assert gvs.build_report(rows + [extra], gate, full, require_full=True)["cells"]["S1"]["tuning"]["readable"] is False


@pytest.mark.xfail(strict=True, reason="F3: verify compares state_hash/trace_sha only, not the row result")
def test_verify_detects_edited_result_field(weights, rows):
    """F3: a row whose recorded result was edited (state_hash/trace_sha untouched) must fail verification."""
    p, sha = weights
    i = next(i for i, r in enumerate(rows) if r["arm"] == "G")
    bad = [dict(x) for x in rows]
    bad[i]["result"] = "win" if rows[i]["result"] != "win" else "loss"
    full = gvs.verify_replay_set(p, sha, bad, CAP, fresh_process=False)
    assert full["failed"], "edited result field not detected by verify (replay compares hashes only)"


@pytest.mark.xfail(strict=True, reason="F3: verify compares state_hash/trace_sha only, not the row result")
def test_edited_outcome_of_non_member_sampled_row_is_not_read(weights, rows):
    """F3: an edited sampled outcome (here an aborted replay-set row turned into a win) is read after verify passes."""
    p, sha = weights
    s = next(r for r in rows if r["arm"] == "S1" and r["seed"] == 30002)
    bad = [dict(x) for x in rows]
    for x in bad:
        if x["game_id"] == s["game_id"]:
            x["result"] = "win"
    full = gvs.verify_replay_set(p, sha, bad, CAP, fresh_process=False)
    full["passed"] = not full["failed"]
    gate = {"passed": True, "weights_sha256": sha}
    cell = gvs.build_report(bad, gate, full, require_full=True)["cells"]["S1"]["tuning"]
    assert cell.get("readable") is False, "a sampled row with an edited outcome was read after verification"


def test_run_cli_refuses_capped_gate(weights, tmp_path):
    p, sha = weights
    (tmp_path / "gate.json").write_text(json.dumps(
        {"passed": True, "weights_sha256": sha, "per_arm_s": {"G": 0.3}, "slice": {"max_frames": 100}}))
    assert gvs.main(["run", "--weights", str(p), "--sha256", sha, "--out", str(tmp_path), "--table", "tuning",
                     "--approval", "x"]) == 2


def test_resume_refuses_mixed_sha_row_in_middle(weights, tmp_path):
    p, sha = weights
    net, _ = gvs.load_checkpoint(p, sha)
    g = gvs.plan_games(gvs.tuning_conditions()[:1], repeats=False)[:2]
    f = tmp_path / "r.jsonl"
    gvs.run_games(g[:1], net, f, sha=sha, max_frames=CAP)
    with f.open("a") as fh:
        fh.write(json.dumps({"game_id": "zzz", "weights_sha256": "3" * 64}) + "\n")
    with pytest.raises(gvs.RefusedError):
        gvs.run_games(g, net, f, sha=sha, max_frames=CAP)
