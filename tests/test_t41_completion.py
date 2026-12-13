"""T41 (decision #183): what counts as a finished training run.

Three different things, kept apart:
  * the wall-clock cap (5,100 s) is a ceiling, not a target;
  * minimum useful progress is a measurable floor fixed before the run;
  * successful completion = integrity checks pass AND the floor is met, whether the run stopped at
    the cap or ended normally before it.
The trainer's `summary.json` records which stop reason occurred. Written before the code.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

import pytest

from tools.rl import completion, train

ROOT = Path(__file__).resolve().parent.parent


def _row(i, wr=0.0, errors=0, **kw):
    r = {"update": i, "steps": 700 * i, "episodes": 16 * i, "mean_return": 0.1, "mean_terminal": 0.0,
         "train_win_rate_vs_baseline": wr, "policy_errors": errors, "elapsed_s": float(i)}
    r.update(kw)
    return r


def _log(n=120, start=0.1, end=0.4):
    return [_row(i + 1, start + (end - start) * i / max(1, n - 1)) for i in range(n)]


def _summary(**kw):
    s = {"commit": "abc", "seed": 0, "updates": 120, "episodes": 1920, "steps": 84000,
         "wall_seconds": 5101.0, "stopped": "time_cap", "policy_errors": 0,
         "weights_sha256": "f" * 64, "checkpoint_chosen_by_score": False,
         "weights_file": "weights.json", "weights_failed": False,
         "final_check_vs_baseline_tuning_pure_python": {"failed": False, "policy_errors": 0}}
    s.update(kw)
    return s


# ---- the constants are the ones written in the docs -------------------------------------------
def test_floor_constants_are_pinned_and_match_the_proposal_text():
    assert (completion.MIN_UPDATES, completion.MIN_STEPS, completion.SIGNAL_WINDOW) == (100, 50_000, 20)
    assert completion.WALL_CAP_SECONDS == 5100.0
    text = (ROOT / "docs/final/orchestration/proposals/T28-prep-final.md").read_text()
    block = re.search(r"```\s*\n(COMPLETION_[A-Z_]+ = .*?)```", text, re.S).group(1)
    got = dict(re.findall(r"^(COMPLETION_[A-Z_]+) = ([0-9_.]+)$", block, re.M))
    assert got == {"COMPLETION_WALL_CAP_SECONDS": "5100", "COMPLETION_MIN_UPDATES": "100",
                   "COMPLETION_MIN_STEPS": "50000", "COMPLETION_SIGNAL_WINDOW": "20"}


def test_defaults_are_decision_183s_configuration():
    cfg = train.TrainConfig()
    assert (cfg.seed, cfg.workers, cfg.total_seconds, cfg.snapshot_prob) == (0, 2, 5100.0, 0.5)
    text = (ROOT / "docs/final/orchestration/proposals/T28-prep-final.md").read_text()
    assert ("uv run --frozen --extra play --extra train python -m tools.rl.train "
            "--out tools/rl/logs/scroll-run-1 --seed 0 --seconds 5100 --workers 2") in text


# ---- the trainer records the stop reason ----------------------------------------------------------
def _tiny(tmp_path, **kw):
    cfg = train.TrainConfig(seed=0, workers=1, out_dir=tmp_path, hidden=(8, 8), eval_episodes=0,
                            final_eval_seeds=0, max_frames=60, **kw)
    return train.train(cfg)


def test_summary_records_a_cap_stop(tmp_path):
    s = _tiny(tmp_path, total_seconds=0.0)
    assert s["stopped"] == "time_cap"
    assert json.loads((tmp_path / "summary.json").read_text())["stopped"] == "time_cap"
    assert json.loads((tmp_path / "config.json").read_text())["total_seconds"] == 0.0
    a = completion.assess(s, [], json.loads((tmp_path / "config.json").read_text()))
    assert a["stop_reason"] == "time_cap" and a["cap_reached"] is True and a["wall_cap_seconds"] == 0.0


def test_summary_records_a_normal_end_before_the_cap(tmp_path):
    s = _tiny(tmp_path, total_seconds=600.0, max_iters=0)
    assert s["stopped"] == "max_iters" and s["wall_seconds"] < 600.0
    a = completion.assess(s, [], json.loads((tmp_path / "config.json").read_text()))
    assert a["stop_reason"] == "max_iters" and a["cap_reached"] is False and a["wall_cap_seconds"] == 600.0


def test_trainer_summary_keys_are_unchanged_by_t41():
    """The T17 QA test pins the key set; the stop reason is the existing `stopped` field."""
    import inspect
    src = inspect.getsource(train.train)
    assert "stop_reason" not in src and "cap_reached" not in src


# ---- the assessment ------------------------------------------------------------------------------
def test_cap_stop_with_the_floor_met_is_a_success():
    a = completion.assess(_summary(), _log())
    assert a["successful"] and a["floor_met"] and a["integrity_ok"] and a["cap_reached"]


def test_normal_end_before_the_cap_is_not_a_failure_if_the_floor_is_met():
    s = _summary(stopped="max_iters", wall_seconds=3000.0)
    a = completion.assess(s, _log())
    assert a["successful"] and not a["cap_reached"] and a["stop_reason"] == "max_iters"


def test_a_cap_stop_with_the_floor_missed_is_not_a_success():
    s = _summary(updates=99, steps=84000)
    a = completion.assess(s, _log(99))
    assert a["integrity_ok"] and not a["floor_met"] and not a["successful"]


@pytest.mark.parametrize("field,value", [("updates", 99), ("steps", 49_999)])
def test_each_floor_number_binds(field, value):
    s = _summary(**{field: value})
    assert not completion.assess(s, _log(120))["floor_met"]
    ok = _summary(**{field: {"updates": 100, "steps": 50_000}[field]})
    assert completion.assess(ok, _log(120))["floor_met"]


def test_no_learning_signal_misses_the_floor():
    flat = [_row(i + 1, 0.2) for i in range(120)]
    a = completion.assess(_summary(), flat)
    assert not a["learning_signal"] and not a["floor_met"] and not a["successful"]
    down = _log(120, 0.4, 0.1)
    assert not completion.assess(_summary(), down)["learning_signal"]


def test_signal_compares_the_last_window_with_the_first_and_ignores_missing_rates():
    rows = _log(120)
    for r in rows[:5]:
        r["train_win_rate_vs_baseline"] = None
    a = completion.assess(_summary(), rows)
    assert a["learning_signal"] and a["first_window_win_rate"] < a["last_window_win_rate"]


def test_a_policy_error_anywhere_fails_integrity_even_when_the_floor_is_met():
    rows = _log()
    rows[50]["policy_errors"] = 1
    a = completion.assess(_summary(), rows)
    assert a["floor_met"] and not a["integrity_ok"] and not a["successful"]
    assert not completion.assess(_summary(policy_errors=2), _log())["successful"]


@pytest.mark.parametrize("kw", [
    dict(stopped="policy_error"),
    dict(stopped="final_check_policy_error", weights_failed=True, weights_file="weights.failed.json"),
    dict(weights_sha256=None),
    dict(final_check_vs_baseline_tuning_pure_python={"failed": True, "policy_errors": 3}),
])
def test_stops_and_failed_checks_that_are_never_a_success(kw):
    a = completion.assess(_summary(**kw), _log())
    assert not a["integrity_ok"] and not a["successful"]


def test_a_non_finite_number_in_the_log_fails_integrity():
    rows = _log()
    rows[10]["mean_return"] = math.nan
    assert not completion.assess(_summary(), rows)["integrity_ok"]


def test_assess_is_read_only_and_cli_reads_a_run_folder(tmp_path, capsys):
    (tmp_path / "summary.json").write_text(json.dumps(_summary()))
    (tmp_path / "log.jsonl").write_text("\n".join(json.dumps(r) for r in _log()) + "\n")
    before = sorted(p.name for p in tmp_path.iterdir())
    assert completion.main([str(tmp_path)]) == 0
    assert sorted(p.name for p in tmp_path.iterdir()) == before
    assert json.loads(capsys.readouterr().out)["successful"] is True
    (tmp_path / "summary.json").write_text(json.dumps(_summary(updates=3)))
    assert completion.main([str(tmp_path)]) == 1
