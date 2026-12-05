"""M5: the T43 and T44 specialists as training opponents; the explicit no-snapshot rule.

No learning anywhere: `ppo.update` is replaced by a stub wherever a rollout runs (a fixed-policy
rollout, no optimiser step). Written before the code (decision #202 item 6, #203)."""
from __future__ import annotations

import json
from collections import Counter

import numpy as np
import pytest

from agents.macros import MacroController
from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
from tools.rl import env, ppo, train

KINDS = ("baseline", "snapshot", "baseline-disguise", "baseline-weapon", "baseline-lurk")   # TR-2-I: +lurk
PROPOSED = (("baseline", 25.0), ("baseline-disguise", 15.0), ("baseline-weapon", 10.0), ("snapshot", 50.0))


def _fake(n):
    return {"sizes": [1], "layers": [], "tag": n}


def _cfg(**kw):
    return train.TrainConfig(opponent_mix=PROPOSED, **kw)


def _plan(cfg, pool, seed=99, episodes=0):
    return train._plan(cfg, pool, np.random.default_rng(cfg.seed), episodes, np.random.default_rng(seed))


# ------------------------------------------------------------ registration
def test_kinds_are_registered_in_order():
    assert train.OPPONENT_KINDS == KINDS


@pytest.mark.parametrize("kind,name", [("baseline-disguise", "baseline-disguise"),
                                       ("baseline-weapon", "baseline-weapon")])
def test_specialists_build_fresh_controllers(kind, name):
    a, b = env.make_opponent(env.specialist_opponent(kind)), env.make_opponent(env.specialist_opponent(kind))
    assert isinstance(a, MacroController) and a.name == name and a is not b
    assert env.specialist_opponent(kind) == {"kind": kind}


def test_specialist_opponent_rejects_other_kinds():
    for k in ("baseline", "snapshot", "nonsense"):
        with pytest.raises(ValueError):
            env.specialist_opponent(k)


def test_cli_accepts_the_proposed_mix():
    a = train.build_parser().parse_args(
        ["--opponent-mix", "baseline=25,baseline-disguise=15,baseline-weapon=10,snapshot=50"])
    assert train.config_from_args(a).opponent_mix == PROPOSED


def test_unknown_kinds_still_rejected_by_name():
    for kind in ("nonsense", "Baseline-Weapon", ""):
        with pytest.raises(ValueError, match="not wired"):
            train.validate_sampling(train.TrainConfig(opponent_mix=((kind, 1.0),)))


# ------------------------------------------------------------ default untouched
def test_default_mix_counter_and_rule_are_the_sealed_ones():
    cfg = train.TrainConfig()
    plans, mix = train.plan_opponents(cfg, [], np.random.default_rng(0), 0)
    assert mix == {"baseline": 16, "snapshot": 0} and list(mix) == ["baseline", "snapshot"]
    assert len(plans) == 16


def test_default_log_row_and_config_have_no_m5_keys(tmp_path, monkeypatch):
    monkeypatch.setattr(ppo, "update", lambda *a, **k: {})
    train.train(train.TrainConfig(out_dir=tmp_path, max_iters=1, max_frames=30, final_eval_seeds=0,
                                  eval_episodes=0, workers=1, hidden=(8, 8)))
    row = json.loads((tmp_path / "log.jsonl").read_text().splitlines()[0])
    assert row["opponent_mix"] == {"baseline": 16, "snapshot": 0}
    assert not [k for k in row if k.startswith("opponent_") and k != "opponent_mix"]
    assert "opponent_rule" not in json.loads((tmp_path / "config.json").read_text())


# ------------------------------------------------------------ sampling
def test_non_default_counter_is_built_from_opponent_kinds():
    _, mix, _ = _plan(_cfg(), [_fake(1)])
    assert tuple(mix) == KINDS and sum(mix.values()) == 16


def test_effective_frequencies_with_a_pool_match_the_weights():
    cfg = _cfg()
    tot, n = Counter(), 0
    for u in range(600):                                   # 9,600 episodes
        _, mix, un = _plan(cfg, [_fake(1)], seed=u)
        tot.update(mix); n += 16
        assert un == {}
    for k, w in (("baseline", .25), ("baseline-disguise", .15), ("baseline-weapon", .10), ("snapshot", .50)):
        assert abs(tot[k] / n - w) < 0.02, (k, tot[k] / n)


def test_sampling_is_deterministic_under_a_fixed_seed_and_leaves_the_primary_stream_alone():
    cfg = _cfg()
    pool = [_fake(1), _fake(2)]
    rng = np.random.default_rng(0)
    s = rng.bit_generator.state
    a = train._plan(cfg, pool, rng, 0, np.random.default_rng(5))
    assert rng.bit_generator.state == s
    b = train._plan(cfg, pool, np.random.default_rng(0), 0, np.random.default_rng(5))
    c = train._plan(cfg, pool, np.random.default_rng(0), 0, np.random.default_rng(6))
    assert a == b and a != c
    # starts, seats and seeds do not depend on the mix
    ref, _ = train.plan_opponents(train.TrainConfig(), [], np.random.default_rng(0), 0)
    for p, q in zip(a[0], ref):
        assert {k: v for k, v in p.items() if k != "opponent"} == {k: v for k, v in q.items() if k != "opponent"}


def test_plan_opponents_keeps_its_two_value_return():
    out = train.plan_opponents(_cfg(), [_fake(1)], np.random.default_rng(0), 0, np.random.default_rng(1))
    assert len(out) == 2


# ------------------------------------------------------------ the no-snapshot rule
def test_no_snapshot_means_baseline_4_takes_the_slot_and_nothing_is_renormalised():
    cfg = _cfg()
    tot, un, n = Counter(), Counter(), 0
    for u in range(600):
        plans, mix, unavailable = _plan(cfg, [], seed=u)
        tot.update(mix); un.update(unavailable); n += 16
        assert mix["snapshot"] == 0
        assert all(p["opponent"]["kind"] != "snapshot" for p in plans)
    # the specialists keep their approved shares (15 % and 10 %); baseline-4 holds 25 % + 50 %
    assert abs(tot["baseline-disguise"] / n - .15) < .02 and abs(tot["baseline-weapon"] / n - .10) < .02
    assert abs(tot["baseline"] / n - .75) < .02
    assert abs(un["snapshot"] / n - .50) < .02


def test_no_snapshot_draws_are_the_same_as_with_a_pool_for_the_non_snapshot_slots():
    cfg = _cfg()
    with_pool = _plan(cfg, [_fake(1)])[0]
    without = _plan(cfg, [])[0]
    for p, q in zip(with_pool, without):
        if p["opponent"]["kind"] != "snapshot":
            assert p["opponent"] == q["opponent"]
        else:
            assert q["opponent"] == {"kind": "baseline"}


def test_rule_is_stated_in_one_place():
    assert "baseline" in train.NO_SNAPSHOT_RULE and "not redistributed" in train.NO_SNAPSHOT_RULE


def _stub_run(tmp_path, monkeypatch, iters, **kw):
    monkeypatch.setattr(ppo, "update", lambda *a, **k: {})            # no optimiser step
    cfg = _cfg(out_dir=tmp_path, max_iters=iters, max_frames=30, final_eval_seeds=0, eval_episodes=0,
               workers=1, hidden=(8, 8), snapshot_every=2, **kw)
    train.train(cfg)
    return [json.loads(l) for l in (tmp_path / "log.jsonl").read_text().splitlines()]


def test_the_rule_and_the_substitution_are_logged(tmp_path, monkeypatch, capsys):
    rows = _stub_run(tmp_path, monkeypatch, 3)
    cfgj = json.loads((tmp_path / "config.json").read_text())
    assert cfgj["opponent_rule"] == train.NO_SNAPSHOT_RULE
    r1, r2, r3 = rows
    # updates 1 and 2: no snapshot yet (the first is added after update 2), so every snapshot draw is substituted
    for r in (r1, r2):
        assert r["snapshot_pool_size"] == 0
        assert r["opponent_substituted"] == {"snapshot": r["opponent_sampled"]["snapshot"]}
        assert r["opponent_mix"]["snapshot"] == 0
        assert r["opponent_mix"]["baseline"] >= r["opponent_sampled"]["baseline"]
    assert r3["snapshot_pool_size"] == 1 and r3["opponent_substituted"] == {}
    assert r3["opponent_mix"] == r3["opponent_sampled"]
    assert sum(r1["opponent_mix"].values()) == 16
    assert "no snapshot" in capsys.readouterr().err                   # visible once on the console


def test_diagnostic_attribution_is_per_opponent_kind(tmp_path, monkeypatch):
    rows = _stub_run(tmp_path, monkeypatch, 4)
    seen = set()
    for r in rows:
        by = r["diag"]["stochastic_train"]["by_opponent"]
        assert {k: v["n"] for k, v in by.items()} == {k: v for k, v in r["opponent_mix"].items() if v}
        seen |= set(by)
    assert {"baseline-disguise", "baseline-weapon"} <= seen


# ------------------------------------------------------------ boundaries
def test_observation_and_action_boundaries_are_unchanged():
    assert N_FEATURES == 251
    assert "RIG_TRAP" in MACRO_SLOTS and len(MACRO_SLOTS) == 9
    from agents.rl.encoder import macro_mask
    import inspect
    assert "RIG_TRAP stays False" in inspect.getsource(macro_mask)


def test_a_specialist_episode_runs_end_to_end_without_policy_errors():
    params = ppo.init_params((N_FEATURES, 8, 8, len(MACRO_SLOTS)), 0)
    for kind in ("baseline-disguise", "baseline-weapon"):
        ep = env.play_episode(params, env.specialist_opponent(kind), env.TRAIN_STARTS[0], seed=1,
                              learner_seat="A", rng_seed=1, max_frames=120)
        assert ep["opponent"] == kind and ep["policy_errors"] == 0
