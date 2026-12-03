"""M3 Gate 2 (Evaluation Specialist), what QA did not run: the workers>1 pool path for the `diag`
key, the zero-update guarantee across worker counts, and the `final_check` path.

No learning (`ppo.update` is replaced, so weights stay at their seeded initial values), no H7, nothing
under evaluation/heldout, dev tuning scenarios only, tiny `max_frames` except the one final_check test."""
from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

from tools.rl import ppo, train

ROOT = Path(__file__).resolve().parent.parent


def _run(tmp, monkeypatch, workers, **over):
    calls = []

    def fake_update(params, batch, lr, clip, epochs, mb, vf, ent, seed):
        calls.append(seed)
        return {}

    monkeypatch.setattr(ppo, "update", fake_update)
    cfg = dict(seed=5, total_seconds=600, episodes_per_iter=4, workers=workers, max_iters=2,
               max_frames=120, out_dir=tmp, hidden=(8, 8), eval_episodes=3, snapshot_every=1,
               final_eval_seeds=0, broad_eval_every=2, broad_eval_seeds=1)
    cfg.update(over)
    summary = train.train(train.TrainConfig(**cfg))
    rows = [json.loads(l) for l in (Path(tmp) / "log.jsonl").read_text().splitlines()]
    for r in rows:
        r.pop("elapsed_s", None)
    return summary, rows, calls


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    mp_ = pytest.MonkeyPatch()
    try:
        out = {}
        for w in (1, 2, 3):
            out[w] = _run(tmp_path_factory.mktemp(f"w{w}"), mp_, w)
        return out
    finally:
        mp_.undo()


def test_diag_identical_for_one_two_and_three_workers(runs):
    """Same rows (every key, `diag` included) whatever the pool size: aggregation is in the main
    process from ordered `pool.map` results."""
    base = runs[1][1]
    assert len(base) == 2 and all("diag" in r for r in base)
    for w in (2, 3):
        assert runs[w][1] == base, f"log rows differ with workers={w}"


def test_zero_update_weights_and_summary_equal_across_worker_counts(runs):
    s1 = runs[1][0]
    for w in (2, 3):
        sw = runs[w][0]
        assert sw["weights_sha256"] == s1["weights_sha256"]       # no learning: init weights, same seed
        assert sorted(sw) == sorted(s1)
        assert {k: sw[k] for k in ("episodes", "steps", "updates", "policy_errors")} == \
               {k: s1[k] for k in ("episodes", "steps", "updates", "policy_errors")}
    assert runs[1][2] == runs[2][2] == runs[3][2]                  # same per-update optimiser seeds


def test_pool_diag_has_the_documented_blocks(runs):
    for w, (_, rows, _) in runs.items():
        d = rows[0]["diag"]
        assert set(d) == {"stochastic_train", "greedy_eval"}       # broad eval is off at update 1
        d2 = rows[1]["diag"]
        assert set(d2) == {"stochastic_train", "greedy_eval", "broad_greedy_eval"}
        assert d2["broad_greedy_eval"]["all"]["n"] == 64           # one seed x 64 distinct combos
        assert sorted(d2["broad_greedy_eval"]["by_pair"], key=int) == [str(i) for i in range(16)]
        assert d2["greedy_eval"]["all"]["n"] == 3
        assert d2["stochastic_train"]["all"]["n"] == 4


def test_diag_off_removes_only_the_diag_key_with_workers(tmp_path, monkeypatch, runs):
    _, rows, _ = _run(tmp_path, monkeypatch, 2, diagnostics=False, broad_eval_every=0)
    old = [{k: v for k, v in r.items() if k != "diag"} for r in runs[2][1]]
    assert all("diag" not in r for r in rows)
    # eval_policy_errors / policy_errors are equal because no broad errors occur here
    assert [{k: v for k, v in r.items()} for r in rows] == old


def test_final_check_path_unchanged_and_independent_of_diagnostics(tmp_path, monkeypatch):
    """final_check is pure Python over the exported weights; it must not import or read the new
    diagnostics, and its result must not depend on the diagnostics switch or worker count."""
    tree = ast.parse((ROOT / "tools/rl/train.py").read_text())
    fc = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "final_check")
    names = {n.attr for n in ast.walk(fc) if isinstance(n, ast.Attribute)} | \
            {n.id for n in ast.walk(fc) if isinstance(n, ast.Name)}
    assert "diag" not in names and "diagnostics" not in names and "play_episode" not in names
    res = {}
    for label, kw in (("on_w2", dict(workers=2)), ("off_w1", dict(workers=1, diagnostics=False))):
        s, rows, _ = _run(tmp_path / label, monkeypatch, kw.pop("workers"), max_iters=1, eval_episodes=0,
                          broad_eval_every=0, final_eval_seeds=1, **kw)
        res[label] = s
    a, b = res["on_w2"]["final_check_vs_baseline_tuning_pure_python"], res["off_w1"]["final_check_vs_baseline_tuning_pure_python"]
    assert a == b and a["episodes"] >= 32
    assert res["on_w2"]["weights_sha256"] == res["off_w1"]["weights_sha256"]
    assert res["on_w2"]["stopped"] == "max_iters" == res["off_w1"]["stopped"]
