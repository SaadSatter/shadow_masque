"""M2 QA (independent). Runs the *old* code itself (tools/rl/train.py at 4dc8609, via `git show`),
not a copy: whole `train()` loops with a fake rollout, no learning (`ppo.update` is a deterministic
stub, `_run`/`_batch` are fakes). Compares tasks, logs, config and CLI against the new code."""
from __future__ import annotations

import copy
import json
import subprocess
import sys
import types
from dataclasses import asdict

import numpy as np
import pytest

from tools.rl import ppo, train as new

BASE = "4dc8609"
SUMMARY_KEYS = sorted(["commit", "seed", "updates", "episodes", "steps", "stopped", "policy_errors",
                       "weights_sha256", "checkpoint_chosen_by_score", "weights_file", "weights_failed",
                       "final_check_vs_baseline_tuning_pure_python"])      # wall_seconds popped in _run_loop


@pytest.fixture(scope="module")
def old():
    try:
        src = subprocess.run(["git", "show", f"{BASE}:tools/rl/train.py"], capture_output=True, text=True,
                             check=True).stdout
    except subprocess.CalledProcessError:
        pytest.skip(f"{BASE} not available in this clone")
    mod = types.ModuleType("tools.rl._old_train_4dc8609")
    mod.__package__ = "tools.rl"
    sys.modules[mod.__name__] = mod
    exec(compile(src, f"{BASE}:tools/rl/train.py", "exec"), mod.__dict__)
    return mod


def _run_loop(mod, tmp, monkeypatch, **over):
    """Run mod.train() with fakes; return (recorded tasks, log rows, summary, config.json)."""
    tmp.mkdir(parents=True, exist_ok=True)
    tasks = []

    def fake_run(task):
        tasks.append(copy.deepcopy({k: v for k, v in task.items() if k not in ("params", "reward")}))
        return {"actions": [0], "rewards": [0.0], "terminal": 0, "opponent": task["opponent"]["kind"],
                "fallbacks": 0, "policy_errors": 0}

    def fake_update(params, batch, lr, clip, epochs, mb, vf, ent, seed):
        params["actor"][0][1][:] += 1.0 + (seed % 7)          # every snapshot gets distinct weights
        return {}

    monkeypatch.setattr(mod, "_run", fake_run)
    monkeypatch.setattr(mod, "_batch", lambda eps, g, l: {"stub": 1})
    monkeypatch.setattr(ppo, "update", fake_update)
    cfg = dict(seed=3, total_seconds=1e9, episodes_per_iter=16, workers=1, max_iters=210, max_frames=10,
               out_dir=tmp, hidden=(4,), eval_episodes=0, final_eval_seeds=0, diagnostics=False)
    cfg.update(over)
    summary = mod.train(mod.TrainConfig(**cfg))
    rows = [json.loads(l) for l in (tmp / "log.jsonl").read_text().splitlines()]
    for r in rows:
        r.pop("elapsed_s", None)
    summary.pop("wall_seconds", None)
    return tasks, rows, summary, json.loads((tmp / "config.json").read_text())


@pytest.mark.parametrize("over", [
    dict(seed=0), dict(seed=3), dict(seed=11),
    dict(seed=5, snapshot_every=1, snapshot_pool=3, snapshot_prob=0.3),     # growth + eviction, other prob
    dict(seed=2, snapshot_prob=0.0), dict(seed=2, snapshot_prob=1.0),
])
def test_old_and_new_train_loops_plan_identically_over_210_updates(old, tmp_path, monkeypatch, over):
    to, ro, so, co = _run_loop(old, tmp_path / "o", monkeypatch, **over)
    tn, rn, sn, cn = _run_loop(new, tmp_path / "n", monkeypatch, **over)
    assert len(to) == len(tn) == 210 * 16
    assert tn == to                      # opponent (incl. snapshot weights), starts, seed, seat, rng_seed, first
    kinds = [t["opponent"]["kind"] for t in to]
    assert "baseline" in kinds and ("snapshot" in kinds or over.get("snapshot_prob") == 0.0)
    assert kinds[:16] == ["baseline"] * 16                                   # pool-empty start
    assert rn == ro                                                          # logged mix, counts, everything
    assert sn == so and sorted(sn) == SUMMARY_KEYS
    assert set(cn) - set(co) == {"opponent_mix"} and not set(co) - set(cn)
    # M3-F (#202): the two broad-eval defaults changed on purpose (0/2 -> 25/1); nothing else may differ.
    assert {k: v for k, v in cn.items() if k not in ("opponent_mix", "out_dir", "broad_eval_every", "broad_eval_seeds")} == \
           {k: v for k, v in co.items() if k not in ("out_dir", "broad_eval_every", "broad_eval_seeds")}


def test_pool_empty_start_and_growth_are_exercised(tmp_path, monkeypatch):
    t, rows, *_ = _run_loop(new, tmp_path / "n", monkeypatch, max_iters=12)
    # snapshot_every=5: pool empty for updates 1..5 (80 episodes), first snapshot appended after update 5
    assert all(x["opponent"]["kind"] == "baseline" for x in t[:80])
    assert any(x["opponent"]["kind"] == "snapshot" for x in t[80:])
    assert [r["opponent_mix"]["snapshot"] for r in rows[:5]] == [0] * 5


# ---- (2) non-default mixes: second stream only -----------------------------------------------
class _Spy:
    def __init__(self, g):
        self.g, self.calls = g, 0

    def random(self, *a, **k):
        self.calls += 1
        return self.g.random(*a, **k)

    def integers(self, *a, **k):
        self.calls += 1
        return self.g.integers(*a, **k)


def _pool(n):
    return [{"sizes": [1], "layers": [], "tag": i} for i in range(n)]


def test_mix_draws_only_from_rng2_and_primary_state_is_untouched():
    cfg = new.TrainConfig(opponent_mix=(("baseline", 1.0), ("snapshot", 3.0)), seed=4)
    rng, rng2 = np.random.default_rng(4), np.random.default_rng(99)
    before, before2 = rng.bit_generator.state, rng2.bit_generator.state
    spy, spy2 = _Spy(rng), _Spy(rng2)
    plans, mix = new.plan_opponents(cfg, _pool(4), spy, 0, spy2)
    assert spy.calls == 0 and rng.bit_generator.state == before
    assert spy2.calls > 0 and rng2.bit_generator.state != before2
    assert mix["baseline"] + mix["snapshot"] == cfg.episodes_per_iter and mix["snapshot"] > 0
    dflt, _ = new.plan_opponents(new.TrainConfig(seed=4), [], np.random.default_rng(4), 0)
    keys = ("starts", "seed", "learner_seat", "rng_seed", "learner_first")
    for a, b in zip(plans, dflt):
        assert {k: a[k] for k in keys} == {k: b[k] for k in keys}


def test_mix_requires_rng2_and_empty_pool_yields_baseline_only():
    cfg = new.TrainConfig(opponent_mix=(("snapshot", 1.0),))
    with pytest.raises(ValueError):
        new.plan_opponents(cfg, _pool(2), np.random.default_rng(0), 0)
    _, mix = new.plan_opponents(cfg, [], np.random.default_rng(0), 0, np.random.default_rng(1))
    assert mix == {"baseline": cfg.episodes_per_iter, "snapshot": 0}


@pytest.mark.parametrize("kind", ["baseline-disguise", "baseline-weapon", "", "Baseline", "rl"])
def test_unwired_kinds_raise_in_every_entry_point(kind, tmp_path):
    cfg = new.TrainConfig(opponent_mix=((kind, 1.0),), out_dir=tmp_path, max_iters=0)
    with pytest.raises(ValueError, match="not wired"):
        new.validate_sampling(cfg)
    with pytest.raises(ValueError):
        new.train(cfg)
    with pytest.raises(ValueError):
        new.plan_opponents(cfg, _pool(1), np.random.default_rng(0), 0, np.random.default_rng(1))
    cli = new.config_from_args(new.build_parser().parse_args(["--opponent-mix", f"{kind}=1"]))
    cli.out_dir, cli.max_iters = tmp_path, 0
    with pytest.raises(ValueError):                  # parsing accepts any name; train() rejects it
        new.train(cli)


def test_default_cfg_never_creates_rng2(monkeypatch, tmp_path):
    made = []
    real = np.random.default_rng
    monkeypatch.setattr(new.np.random, "default_rng", lambda *a, **k: (made.append(a), real(*a, **k))[1])
    new.train(new.TrainConfig(out_dir=tmp_path, max_iters=0, final_eval_seeds=0, workers=1, hidden=(4,)))
    assert len(made) == 2 and all(a[0] == 0 for a in made)       # init_params + primary rng, both seed 0


# ---- (3) CLI ---------------------------------------------------------------------------------
ARGSETS = [[], ["--seed", "7"], ["--seconds", "12.5", "--workers", "1"], ["--out", "x/y", "--no-shaping"],
           ["--no-diagnostics", "--broad-eval-every", "3", "--broad-eval-seeds", "1"],
           ["--seed", "2", "--seconds", "9", "--workers", "4", "--out", "z", "--no-shaping",
            "--no-diagnostics", "--broad-eval-every", "1", "--broad-eval-seeds", "5"]]


@pytest.mark.parametrize("argv", ARGSETS)
def test_cli_old_main_and_new_parser_build_equal_configs(old, monkeypatch, argv):
    got = {}
    monkeypatch.setattr(old, "train", lambda cfg: (got.setdefault("cfg", cfg), {"updates": 0, "stopped": "x",
                        "policy_errors": 0, "weights_sha256": None, "episodes": 0, "steps": 0})[1])
    monkeypatch.setattr(sys, "argv", ["train"] + argv)
    try:
        old.main()
    except SystemExit:
        pass
    new_cfg = new.config_from_args(new.build_parser().parse_args(argv))
    want = {**asdict(got["cfg"]), "opponent_mix": ()}
    for flag, key, new_default in (("--broad-eval-every", "broad_eval_every", 25),
                                   ("--broad-eval-seeds", "broad_eval_seeds", 1)):
        if flag not in argv:                 # M3-F (#202): the defaults changed on purpose (0/2 -> 25/1)
            want[key] = new_default
    assert asdict(new_cfg) == want


def test_no_flag_is_exactly_train_config():
    assert new.config_from_args(new.build_parser().parse_args([])) == new.TrainConfig()


def test_parser_option_set_is_old_plus_four():
    old_flags = {"--out", "--seed", "--seconds", "--workers", "--no-shaping", "--no-diagnostics",
                 "--broad-eval-every", "--broad-eval-seeds"}
    flags = {o for a in new.build_parser()._actions for o in a.option_strings if o.startswith("--")} - {"--help"}
    assert flags == old_flags | {"--snapshot-prob", "--snapshot-pool", "--snapshot-every", "--opponent-mix"}


@pytest.mark.parametrize("argv", [["--snapshot-prob", "-0.1"], ["--snapshot-prob", "1.01"],
                                  ["--snapshot-prob", "nan"], ["--snapshot-pool", "0"],
                                  ["--snapshot-every", "0"], ["--snapshot-every", "-3"],
                                  ["--opponent-mix", "baseline=-1"], ["--opponent-mix", "baseline=0,snapshot=0"],
                                  ["--opponent-mix", "baseline"], ["--opponent-mix", "baseline=x"]])
def test_bad_values_are_rejected(argv, tmp_path):
    with pytest.raises((ValueError, SystemExit)):
        cfg = new.config_from_args(new.build_parser().parse_args(argv))
        cfg.out_dir, cfg.max_iters = tmp_path, 0
        new.train(cfg)


def test_good_values_roundtrip():
    c = new.config_from_args(new.build_parser().parse_args(
        ["--snapshot-prob", "0.25", "--snapshot-pool", "3", "--snapshot-every", "2",
         "--opponent-mix", "baseline=0.6, snapshot=0.4"]))
    assert (c.snapshot_prob, c.snapshot_pool, c.snapshot_every) == (0.25, 3, 2)
    assert c.opponent_mix == (("baseline", 0.6), ("snapshot", 0.4))
    new.validate_sampling(c)
