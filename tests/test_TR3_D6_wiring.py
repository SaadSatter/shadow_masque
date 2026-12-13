"""TR3-D6: the spk training opponents and the redistribute-before-first-snapshot rule (#284).

Written before the code. No optimiser step anywhere: `ppo.update` is stubbed wherever `train.train`
runs and no test calls a learning loop. Golden plan signatures were computed at base e367e7f (before
any trainer change) with the TR-2 mix, a 3-entry pool and `default_rng(99)` for the mix stream.
"""
from __future__ import annotations

import ast
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

from agents.lurk_baseline import make_wait_only
from agents.macros import MacroController
from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusRunner
from tools.rl import env, ppo, provenance, train, train_tr3

ROOT = Path(__file__).resolve().parent.parent

TR2_MIX = (("baseline", 25.0), ("baseline-disguise", 15.0), ("baseline-weapon", 10.0),
           ("baseline-lurk", 20.0), ("snapshot", 30.0))
TR2_PLAN_POOL = "c630ed347f9b7ded"       # TR-2 mix, pool of 3
TR2_PLAN_EMPTY = "107d5145c5b7eb72"      # TR-2 mix, empty pool (2 snapshot draws substituted)
TR3_MIX = (("baseline-4-spk1", 20.0), ("baseline-disguise-spk1", 15.0), ("baseline-weapon-spk4", 20.0),
           ("baseline-lurk-spk1", 20.0), ("snapshot", 25.0))
SPK = ("baseline-4-spk1", "baseline-disguise-spk1", "baseline-weapon-spk3", "baseline-weapon-spk4",
       "baseline-lurk-spk1")
POOL = [{"sizes": [1], "layers": [], "tag": i} for i in range(3)]


def _sig(plans):
    rows = [[p["opponent"]["kind"], p["starts"], p["seed"], p["learner_seat"], p["rng_seed"],
             p["learner_first"]] for p in plans]
    return hashlib.sha256(json.dumps(rows, default=str).encode()).hexdigest()[:16]


def _plan(cfg, pool, n=16, seed=99):
    cfg = type(cfg)(**{**cfg.__dict__, "episodes_per_iter": n})
    return train._plan(cfg, pool, np.random.default_rng(cfg.seed), 0, np.random.default_rng(seed))


# --------------------------------------------------------------- registration
@pytest.mark.parametrize("kind", SPK)
def test_spk_kinds_resolve_to_fresh_six_frame_controllers(kind):
    assert kind in env.SPK_KINDS
    assert env.specialist_opponent(kind) == {"kind": kind}
    a, b = env.make_opponent({"kind": kind}), env.make_opponent({"kind": kind})
    assert isinstance(a, MacroController) and a is not b and a.name == kind
    assert a.executor.every == env.EVERY == 6 and a.kind == "scripted"


def test_spk_kinds_are_exactly_these_five_and_the_old_tuples_are_unchanged():
    assert env.SPK_KINDS == SPK
    assert env.SPECIALIST_KINDS == ("baseline-disguise", "baseline-weapon", "baseline-lurk")
    assert train.OPPONENT_KINDS == ("baseline", "snapshot", "baseline-disguise", "baseline-weapon",
                                    "baseline-lurk")
    assert train.SEALED_KINDS == ("baseline", "snapshot")


def test_unknown_names_are_still_rejected():
    with pytest.raises(ValueError):
        env.specialist_opponent("baseline-weapon-spk2")          # held out of training (#281)
    with pytest.raises(ValueError, match="not wired"):
        train.validate_sampling(train.TrainConfig(opponent_mix=(("baseline-weapon-spk2", 1.0),)))


def test_tr3_mix_validates_and_parses_from_the_cli():
    train.validate_sampling(train.TrainConfig(opponent_mix=TR3_MIX))
    text = ",".join(f"{k}={int(w)}" for k, w in TR3_MIX)
    assert train.parse_mix(text) == TR3_MIX


@pytest.mark.parametrize("kind", SPK)
def test_each_spk_opponent_plays_a_short_fixed_policy_rollout(kind):
    a, b = env.TUNING_STARTS[1]
    factory = lambda: VersusEpisode(arena.situation("A"), {"A": a, "B": b}, 0, 240, arena.GUARD_POSTS)
    res = VersusRunner(factory, {"A": make_wait_only(), "B": env.make_opponent({"kind": kind})},
                       decision_every=6, copy_mode="json", threaded=False, clock=lambda: 0.0).run(10_000)
    assert res["outcome"]["reason"] is not None or res["traces"]["B"]


def test_scripted_kinds_have_no_snapshot_sha():
    for kind in SPK:
        assert provenance.opponent_sha({"kind": kind}) is None


def test_hidden_information_source_scan():
    banned_roots = {"pygame", "evaluation", "tools"}
    banned_mods = {"pop.versus", "pop.engine", "pop.versus_runner"}
    for f in ("spike_aware", "hold_aware", "lunge_aware", "lurk_spike_aware", "lurk_baseline"):
        tree = ast.parse((ROOT / "agents" / f"{f}.py").read_text())
        mods = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom) and n.module:
                mods.add(n.module)
            elif isinstance(n, ast.Import):
                mods.update(a.name for a in n.names)
        assert not {m for m in mods if m.split(".")[0] in banned_roots or m in banned_mods}, f


# --------------------------------------------------- TR-2 behaviour is byte-identical
def test_tr2_mix_draws_are_unchanged_with_a_pool_and_with_none():
    plans, mix, un = _plan(train.TrainConfig(opponent_mix=TR2_MIX), POOL)
    assert _sig(plans) == TR2_PLAN_POOL and un == {}
    assert list(mix) == list(train.OPPONENT_KINDS)               # same five keys, same order
    plans, mix, un = _plan(train.TrainConfig(opponent_mix=TR2_MIX), [])
    assert _sig(plans) == TR2_PLAN_EMPTY and un == {"snapshot": 2}


def test_new_flag_defaults_off_and_default_config_gains_no_log_keys(tmp_path, monkeypatch):
    assert not hasattr(train.TrainConfig(), "redistribute_no_snapshot")      # TR-2 config shape untouched
    assert train_tr3.TR3Config().redistribute_no_snapshot is False
    assert "--redistribute-no-snapshot" not in train.build_parser().format_help()
    assert train.config_from_args(train.build_parser().parse_args([])) == train.TrainConfig()
    assert train_tr3.config_from_args(train_tr3.build_parser().parse_args([])).redistribute_no_snapshot is False
    monkeypatch.setattr(ppo, "update", lambda *a, **k: {})
    train.train(train.TrainConfig(out_dir=tmp_path, max_iters=1, max_frames=30, final_eval_seeds=0,
                                  eval_episodes=0, workers=1, hidden=(8, 8), opponent_mix=TR2_MIX))
    row = json.loads((tmp_path / "log.jsonl").read_text().splitlines()[0])
    assert "opponent_redistributed" not in row
    assert json.loads((tmp_path / "config.json").read_text())["opponent_rule"] == train.NO_SNAPSHOT_RULE


# ------------------------------------------------------------- the TR-3 mix, counted
def test_tr3_mix_counter_has_the_five_old_keys_plus_the_named_spk_kinds():
    _, mix, _ = _plan(train.TrainConfig(opponent_mix=TR3_MIX), POOL)
    assert list(mix)[:5] == list(train.OPPONENT_KINDS)
    assert set(mix) == set(train.OPPONENT_KINDS) | {k for k, _ in TR3_MIX if k in SPK}
    assert sum(mix.values()) == 16
    assert mix["baseline"] == 0 and mix["baseline-lurk"] == 0           # the historical bots are never drawn


def test_tr3_shares_with_a_pool_are_the_stated_weights():
    plans, mix, un = _plan(train.TrainConfig(opponent_mix=TR3_MIX), POOL, n=20000)
    got = {k: v / 20000 for k, v in mix.items() if v}
    for k, w in TR3_MIX:
        assert abs(got[k] - w / 100) < 0.015, (k, got[k])
    assert un == {}


# -------------------------------------------- redistribute before the first valid snapshot
def _cfg3(**kw):
    return train_tr3.TR3Config(opponent_mix=TR3_MIX, redistribute_no_snapshot=True, **kw)


def test_without_the_flag_an_empty_pool_substitutes_as_before():
    plans, mix, un = _plan(train.TrainConfig(opponent_mix=TR3_MIX), [], n=2000)
    assert un["snapshot"] > 400 and mix["baseline"] == un["snapshot"]


def test_redistribute_empty_pool_shares_are_the_scripted_weights_over_75():
    plans, mix, un = _plan(_cfg3(), [], n=30000)
    assert un == {} and mix["baseline"] == 0 and mix.get("snapshot", 0) == 0
    exp = {"baseline-4-spk1": 20 / 75, "baseline-disguise-spk1": 15 / 75, "baseline-weapon-spk4": 20 / 75,
           "baseline-lurk-spk1": 20 / 75}
    for k, p in exp.items():
        assert abs(mix[k] / 30000 - p) < 0.012, (k, mix[k] / 30000, p)


def test_redistribute_with_a_pool_is_identical_to_the_flag_off_plan():
    on, mon, _ = _plan(_cfg3(), POOL, n=64)
    off, moff, _ = _plan(train.TrainConfig(opponent_mix=TR3_MIX), POOL, n=64)
    assert _sig(on) == _sig(off) and mon == moff


def test_redistribute_uses_one_mix_draw_per_episode_so_the_stream_is_not_shifted():
    """Same rng2 stream position after an empty-pool update whether or not the flag is on."""
    assert _after(False) == _after(True)


def _after(flag):
    cfg = train_tr3.TR3Config(opponent_mix=TR3_MIX, redistribute_no_snapshot=flag, episodes_per_iter=16)
    r2 = np.random.default_rng(5)
    train._plan(cfg, [], np.random.default_rng(0), 0, r2)
    return r2.random()


def test_redistribute_needs_a_scripted_weight():
    with pytest.raises(ValueError, match="redistribute"):
        train.validate_sampling(train_tr3.TR3Config(opponent_mix=(("snapshot", 1.0),),
                                                    redistribute_no_snapshot=True))


def test_cli_flag_and_rule_text_and_log_key(tmp_path, monkeypatch):
    a = train_tr3.build_parser().parse_args(["--opponent-mix", "baseline-4-spk1=1,snapshot=1",
                                             "--redistribute-no-snapshot"])
    assert train_tr3.config_from_args(a).redistribute_no_snapshot is True
    monkeypatch.setattr(ppo, "update", lambda *x, **k: {})
    train.train(train_tr3.TR3Config(out_dir=tmp_path, max_iters=1, max_frames=30, final_eval_seeds=0,
                                    eval_episodes=0, workers=1, hidden=(8, 8),
                                    opponent_mix=(("baseline-4-spk1", 1.0), ("snapshot", 1.0)),
                                    redistribute_no_snapshot=True))
    conf = json.loads((tmp_path / "config.json").read_text())
    assert conf["opponent_rule"] == train.REDISTRIBUTE_RULE != train.NO_SNAPSHOT_RULE
    row = json.loads((tmp_path / "log.jsonl").read_text().splitlines()[0])
    assert row["snapshot_pool_size"] == 0 and row["opponent_redistributed"] == 16
    assert row["opponent_substituted"] == {}
    assert row["opponent_mix"]["baseline-4-spk1"] == 16
