"""INTEG-check (QA): opponent sampling on the integrated line 852d1d7. No training, no updates.

`_sealed_plan` transcribes the planning loop of train() at the sealed commit aa2c0dd
(tools/rl/train.py lines 169-181 there); it is written independently of tests/test_M2_*.py."""
from __future__ import annotations

import numpy as np

from tools.rl import env, train


def _sealed_plan(cfg, pool, rng, episodes):
    tasks, mix = [], {"baseline": 0, "snapshot": 0}
    for k in range(cfg.episodes_per_iter):
        i = episodes + k
        starts, seat, first = train._combo(i)
        use_snap = bool(pool) and rng.random() < cfg.snapshot_prob
        opp = env.snapshot_opponent(pool[int(rng.integers(len(pool)))]) if use_snap \
            else env.baseline_opponent()
        mix[opp["kind"]] += 1
        tasks.append(dict(opponent=opp, starts=starts, seed=cfg.seed * 100003 + i, learner_seat=seat,
                          rng_seed=cfg.seed * 7919 + i, learner_first=first))
    return tasks, mix


def _pool(n):
    return [{"sizes": [1], "layers": [], "tag": j} for j in range(n)]


def test_sealed_defaults_unchanged():
    d = train.TrainConfig()
    assert (d.episodes_per_iter, d.snapshot_every, d.snapshot_pool, d.snapshot_prob, d.opponent_mix) \
        == (16, 5, 6, 0.5, ())
    a = train.config_from_args(train.build_parser().parse_args([]))
    assert (a.snapshot_every, a.snapshot_pool, a.snapshot_prob, a.opponent_mix) == (5, 6, 0.5, ())


def test_default_plan_equals_sealed_plan():
    for seed in (0, 1, 42):
        cfg = train.TrainConfig(seed=seed)
        r1, r2 = np.random.default_rng(seed), np.random.default_rng(seed)
        eps, saw_snap = 0, False
        for u in range(1, 61):
            pool = _pool(min(6, u // 5))
            a, ma = _sealed_plan(cfg, pool, r1, eps)
            b, mb = train.plan_opponents(cfg, pool, r2, eps)
            assert a == b and ma == mb
            assert r1.bit_generator.state == r2.bit_generator.state
            saw_snap |= mb["snapshot"] > 0
            eps += cfg.episodes_per_iter
        assert saw_snap


def test_cli_flags_reach_the_config():
    a = train.config_from_args(train.build_parser().parse_args(
        ["--snapshot-prob", "0.25", "--snapshot-pool", "3", "--snapshot-every", "2",
         "--opponent-mix", "baseline=0.6,snapshot=0.4"]))
    assert (a.snapshot_prob, a.snapshot_pool, a.snapshot_every) == (0.25, 3, 2)
    assert dict(a.opponent_mix) == {"baseline": 0.6, "snapshot": 0.4}


def _share(cfg, updates, seed):
    rng, rng2 = np.random.default_rng(seed), np.random.default_rng(seed ^ train.MIX_STREAM_XOR)
    tot = {"baseline": 0, "snapshot": 0}
    for u in range(updates):
        _, m = train.plan_opponents(cfg, _pool(3), rng, u * 16, rng2)
        for k in tot:
            tot[k] += m[k]
    return tot


def test_opponent_mix_proportions_fixed_seed():
    cfg = train.config_from_args(train.build_parser().parse_args(
        ["--opponent-mix", "baseline=0.6,snapshot=0.4", "--seed", "7"]))
    tot = _share(cfg, 200, 7)
    n = sum(tot.values())
    assert n == 3200
    assert abs(tot["snapshot"] / n - 0.4) < 0.03, tot
    assert _share(cfg, 200, 7) == tot        # same seed, same counts


def test_snapshot_prob_proportion_default_rule():
    cfg = train.config_from_args(train.build_parser().parse_args(["--snapshot-prob", "0.25"]))
    rng, tot = np.random.default_rng(3), 0
    for u in range(200):
        _, m = train.plan_opponents(cfg, _pool(3), rng, u * 16)
        tot += m["snapshot"]
    assert abs(tot / 3200 - 0.25) < 0.03, tot
