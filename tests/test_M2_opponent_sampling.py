"""M2: configurable opponent sampling; the default must equal the sealed (pre-M2) behaviour.

No learning anywhere: `ppo.update` is replaced by a stub. Written before the code.
`_pre_m2_plan` is a verbatim copy of the inline planning loop of `train()` at 4dc8609."""
from __future__ import annotations

import json

import numpy as np
import pytest

from tools.rl import env, ppo, train

SUMMARY_KEYS = ["checkpoint_chosen_by_score", "commit", "episodes", "final_check_vs_baseline_tuning_pure_python",
                "policy_errors", "seed", "steps", "stopped", "updates", "wall_seconds", "weights_failed",
                "weights_file", "weights_sha256"]


def _pre_m2_plan(cfg, pool, rng, episodes):
    """The loop body of train() before M2, with params/reward/diagnostics left out (constants)."""
    out, mix = [], {"baseline": 0, "snapshot": 0}
    for k in range(cfg.episodes_per_iter):
        i = episodes + k
        starts, seat, first = train._combo(i)
        use_snap = bool(pool) and rng.random() < cfg.snapshot_prob
        opp = env.snapshot_opponent(pool[int(rng.integers(len(pool)))]) if use_snap \
            else env.baseline_opponent()
        mix[opp["kind"]] += 1
        out.append(dict(opponent=opp, starts=starts, seed=cfg.seed * 100003 + i, learner_seat=seat,
                        rng_seed=cfg.seed * 7919 + i, learner_first=first))
    return out, mix


def _fake(n):
    return {"sizes": [1], "layers": [], "tag": n}


def _drive(planner, cfg, updates, **kw):
    """Run `updates` planning rounds with a fake pool that grows like the trainer's."""
    rng = np.random.default_rng(cfg.seed)
    pool, episodes, log = [], 0, []
    for u in range(1, updates + 1):
        plans, mix = planner(cfg, pool, rng, episodes, **kw)
        log.append((plans, mix, rng.bit_generator.state))
        episodes += cfg.episodes_per_iter
        if u % cfg.snapshot_every == 0:
            pool.append(_fake(u))
            pool = pool[-cfg.snapshot_pool:]
    return log


@pytest.mark.parametrize("seed", [0, 3, 17])
def test_default_plan_equals_pre_m2_over_250_updates(seed):
    cfg = train.TrainConfig(seed=seed)
    old = _drive(_pre_m2_plan, cfg, 250)
    new = _drive(train.plan_opponents, cfg, 250)
    assert len(old) == len(new) == 250
    for (op, om, os_), (np_, nm, ns) in zip(old, new):
        assert op == np_
        assert om == nm
        assert os_ == ns                       # the primary RNG state is identical after every update
    assert any(m["snapshot"] for _, m, _ in new) and any(m["baseline"] for _, m, _ in new)


def test_default_plan_without_pool_draws_nothing():
    cfg = train.TrainConfig()
    rng = np.random.default_rng(0)
    before = rng.bit_generator.state
    plans, mix = train.plan_opponents(cfg, [], rng, 0)
    assert rng.bit_generator.state == before and mix == {"baseline": 16, "snapshot": 0}


def test_non_default_snapshot_prob_keeps_the_primary_call_order():
    cfg = train.TrainConfig(snapshot_prob=0.2, snapshot_pool=3, snapshot_every=2)
    assert _drive(_pre_m2_plan, cfg, 60) == _drive(train.plan_opponents, cfg, 60)


def test_opponent_mix_uses_a_second_stream_and_leaves_the_primary_untouched():
    cfg = train.TrainConfig(opponent_mix=(("baseline", 0.7), ("snapshot", 0.3)))
    rng, rng2 = np.random.default_rng(0), np.random.default_rng(99)
    pool = [_fake(1), _fake(2)]
    s1, s2 = rng.bit_generator.state, rng2.bit_generator.state
    plans, mix = train.plan_opponents(cfg, pool, rng, 0, rng2=rng2)
    assert rng.bit_generator.state == s1
    assert rng2.bit_generator.state != s2
    assert sum(mix.values()) == 16 and len(plans) == 16
    # starts, seats and seeds do not depend on the mix
    ref, _ = _pre_m2_plan(cfg, [], np.random.default_rng(0), 0)
    for a, b in zip(plans, ref):
        assert {k: v for k, v in a.items() if k != "opponent"} == {k: v for k, v in b.items() if k != "opponent"}


def test_opponent_mix_without_second_stream_is_an_error():
    cfg = train.TrainConfig(opponent_mix=(("baseline", 1.0),))
    with pytest.raises(ValueError):
        train.plan_opponents(cfg, [], np.random.default_rng(0), 0)


def test_unwired_kinds_are_rejected_by_name():
    for kind in ("baseline-disguises", "nonsense"):          # M5 wired the two specialists
        cfg = train.TrainConfig(opponent_mix=((kind, 1.0),))
        with pytest.raises(ValueError, match=kind):
            train.plan_opponents(cfg, [], np.random.default_rng(0), 0, rng2=np.random.default_rng(1))
    assert set(train.OPPONENT_KINDS) == {"baseline", "snapshot", "baseline-disguise", "baseline-weapon",
                                         "baseline-lurk"}   # M5; TR-2-I added baseline-lurk


def test_mix_with_empty_pool_falls_back_to_baseline():
    cfg = train.TrainConfig(opponent_mix=(("snapshot", 1.0),))
    _, mix = train.plan_opponents(cfg, [], np.random.default_rng(0), 0, rng2=np.random.default_rng(1))
    assert mix == {"baseline": 16, "snapshot": 0, "baseline-disguise": 0, "baseline-weapon": 0,
                   "baseline-lurk": 0}   # M5: 4 keys; TR-2-I: 5


def test_defaults_are_the_sealed_values():
    c = train.TrainConfig()
    assert (c.snapshot_prob, c.snapshot_pool, c.snapshot_every, c.opponent_mix) == (0.5, 6, 5, ())
    assert (c.episodes_per_iter, c.workers, c.total_seconds, c.seed) == (16, 2, 5100.0, 0)


@pytest.mark.parametrize("bad", [dict(snapshot_prob=-0.1), dict(snapshot_prob=1.5), dict(snapshot_pool=0),
                                 dict(snapshot_every=0), dict(opponent_mix=(("baseline", -1.0),)),
                                 dict(opponent_mix=(("baseline", 0.0),))])
def test_invalid_values_are_rejected(bad, tmp_path):
    with pytest.raises(ValueError):
        train.train(train.TrainConfig(out_dir=tmp_path, max_iters=0, final_eval_seeds=0, workers=1, **bad))


def test_cli_without_flags_builds_the_default_config():
    cfg = train.config_from_args(train.build_parser().parse_args([]))
    assert cfg == train.TrainConfig()


def test_cli_flags_set_the_new_fields():
    a = train.build_parser().parse_args(["--snapshot-prob", "0.25", "--snapshot-pool", "3",
                                         "--snapshot-every", "10",
                                         "--opponent-mix", "baseline=0.6,snapshot=0.4"])
    c = train.config_from_args(a)
    assert (c.snapshot_prob, c.snapshot_pool, c.snapshot_every) == (0.25, 3, 10)
    assert c.opponent_mix == (("baseline", 0.6), ("snapshot", 0.4))


def test_zero_update_train_pins_summary_keys_and_records_config(tmp_path, monkeypatch):
    monkeypatch.setattr(ppo, "update", lambda *a, **k: pytest.fail("optimiser called"))
    s = train.train(train.TrainConfig(out_dir=tmp_path, max_iters=0, final_eval_seeds=0, workers=1,
                                      hidden=(8, 8)))
    assert sorted(s) == SUMMARY_KEYS and s["updates"] == 0
    cfg = json.loads((tmp_path / "config.json").read_text())
    assert cfg["snapshot_prob"] == 0.5 and cfg["snapshot_pool"] == 6 and cfg["snapshot_every"] == 5
    assert cfg["opponent_mix"] == []
