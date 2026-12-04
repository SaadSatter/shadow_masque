"""TR-XR c2 regression tests (F4 completeness, F3 recorded outcome). Synthetic, capped games."""

from __future__ import annotations

import pytest

from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
from evaluation import greedy_vs_sampled as gvs
from tools.rl import ppo

SIZES = (N_FEATURES, 64, 64, len(MACRO_SLOTS))
CAP = 60


@pytest.fixture(scope="module")
def weights(tmp_path_factory):
    path = tmp_path_factory.mktemp("c2w") / "w.json"
    return path, ppo.export_json(ppo.init_params(SIZES, seed=5), path)


@pytest.fixture(scope="module")
def one_cond_rows(weights, tmp_path_factory):
    """The full planned set for one tuning condition (the `small` fixture shrinks the table to it)."""
    p, sha = weights
    net, _ = gvs.load_checkpoint(p, sha)
    c = gvs.tuning_conditions()[:1]
    return gvs.run_games(gvs.plan_games(c), net, tmp_path_factory.mktemp("c2r") / "r.jsonl", sha=sha, max_frames=CAP)


@pytest.fixture
def small(monkeypatch):
    c = gvs.tuning_conditions()[:1]
    monkeypatch.setattr(gvs, "tuning_conditions", lambda: c)


def _ok(weights, rows):
    _, sha = weights
    gate = {"passed": True, "weights_sha256": sha}
    full = {"passed": True, "weights_sha256": sha,
            "verified_game_ids": sorted(r["game_id"] for r in gvs.replay_set(rows))}
    return gate, full


def test_complete_table_is_read(weights, one_cond_rows, small):
    gate, full = _ok(weights, one_cond_rows)
    rep = gvs.build_report(one_cond_rows, gate, full, require_full=True)
    assert rep["cells"]["S1"]["tuning"].get("readable") is not False
    assert "incomplete" not in rep["outcome_rows"]["S1"]["tuning"]["recorded_as"]
    assert gvs.completeness(one_cond_rows)["tuning"]["missing"] == []


@pytest.mark.parametrize("drop", ["late_sampled", "greedy_repeat", "last_row"])
def test_any_missing_row_makes_every_arm_unreadable(weights, one_cond_rows, small, drop):
    rows = list(one_cond_rows)
    if drop == "greedy_repeat":
        rows = [r for r in rows if r["kind"] != "repeat"]
    elif drop == "last_row":
        rows = rows[:-1]
    else:
        rows = [r for r in rows if not (r["arm"] == "S05" and r["seed"] >= 30008)]
    gate, full = _ok(weights, rows)
    rep = gvs.build_report(rows, gate, full, require_full=True)
    for arm in gvs.ARMS:
        assert rep["cells"][arm]["tuning"]["readable"] is False
        assert "Unreadable: incomplete" in rep["cells"][arm]["tuning"]["reason"]
    for arm in gvs.SAMPLED_ARMS:
        txt = rep["outcome_rows"][arm]["tuning"]["recorded_as"]
        assert txt.startswith("Unreadable: incomplete (") and " of " in txt
        assert rep["headline"][arm] == {}
    assert "incomplete (" in gvs.format_report(rep)


def test_verify_requires_complete_tables(weights, one_cond_rows, small):
    p, sha = weights
    part = [r for r in one_cond_rows if r["arm"] != "S05"]
    full = gvs.verify_replay_set(p, sha, part, CAP, fresh_process=False, require_complete=True)
    assert "rows_complete" in full["failed"] and not full["passed"]
    ok = gvs.verify_replay_set(p, sha, one_cond_rows, CAP, fresh_process=False, require_complete=True)
    assert ok["items"]["rows_complete"]["passed"] is True and "rows_complete" not in ok["failed"]


def test_verify_detects_edited_status_fallbacks_reason(weights, one_cond_rows):
    p, sha = weights
    for field, val in (("status", "edited"), ("fallbacks", {"A": 9, "B": 9}), ("reason", "won:A")):
        bad = [dict(r) for r in one_cond_rows]
        i = next(i for i, r in enumerate(bad) if r["arm"] == "G" and r["kind"] == "main")
        bad[i][field] = val
        full = gvs.verify_replay_set(p, sha, bad, CAP, fresh_process=False)
        assert "recorded_outcome" in full["failed"], field
        assert bad[i]["game_id"] in full["items"]["recorded_outcome"]["mismatches"]


def test_unedited_rows_pass_recorded_outcome(weights, one_cond_rows):
    p, sha = weights
    full = gvs.verify_replay_set(p, sha, one_cond_rows, CAP, fresh_process=False)
    assert full["items"]["recorded_outcome"]["passed"] is True
