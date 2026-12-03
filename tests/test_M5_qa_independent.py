"""M5 Gate 1 (QA): independent checks. No training; ppo.update is stubbed wherever a rollout runs."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from collections import Counter

import numpy as np
import pytest

from tools.rl import env, ppo, train

BASE = "0fef4a5"
PROPOSED = (("baseline", 25.0), ("baseline-disguise", 15.0), ("baseline-weapon", 10.0), ("snapshot", 50.0))


def _old_train(tmp_path):
    try:
        src = subprocess.run(["git", "show", f"{BASE}:tools/rl/train.py"], capture_output=True, text=True,
                             check=True).stdout
    except Exception as e:                                       # pragma: no cover
        pytest.fail(f"cannot read the sealed train.py at {BASE}: {e}")
    p = tmp_path / "old_train_m5qa.py"
    p.write_text(src)
    spec = importlib.util.spec_from_file_location("old_train_m5qa", p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["old_train_m5qa"] = mod
    spec.loader.exec_module(mod)
    return mod


def _pool(n):
    return [{"sizes": [1], "layers": [], "tag": i} for i in range(n)]


def _sig(plans):
    return [(p["opponent"], p["starts"], p["seed"], p["learner_seat"], p["rng_seed"], p["learner_first"])
            for p in plans]


def test_default_plans_match_the_sealed_code_draw_for_draw(tmp_path):
    old = _old_train(tmp_path)
    for seed in (0, 1, 7):
        cfg_n, cfg_o = train.TrainConfig(seed=seed), old.TrainConfig(seed=seed)
        rn, ro = np.random.default_rng(seed), np.random.default_rng(seed)
        ep = 0
        for u in range(1, 61):
            pool = _pool(min(6, u // 5))
            pn, mn = train.plan_opponents(cfg_n, pool, rn, ep)
            po, mo = old.plan_opponents(cfg_o, pool, ro, ep)
            assert _sig(pn) == _sig(po) and mn == mo and set(mn) == {"baseline", "snapshot"}
            ep += cfg_n.episodes_per_iter
        assert rn.bit_generator.state == ro.bit_generator.state


def test_two_kind_mix_with_pool_matches_the_sealed_code(tmp_path):
    old = _old_train(tmp_path)
    mix = (("baseline", 50.0), ("snapshot", 50.0))
    cn, co = train.TrainConfig(opponent_mix=mix), old.TrainConfig(opponent_mix=mix)
    pool = _pool(3)
    pn, mn = train.plan_opponents(cn, pool, np.random.default_rng(0), 0, np.random.default_rng(5))
    po, mo = old.plan_opponents(co, pool, np.random.default_rng(0), 0, np.random.default_rng(5))
    assert _sig(pn) == _sig(po) and mn["snapshot"] == mo["snapshot"] and mn["baseline"] == mo["baseline"]


def test_kind_draw_stream_is_independent_of_pool_state_and_never_renormalised():
    cfg = train.TrainConfig(opponent_mix=PROPOSED)
    empty, _, unav = train._plan(cfg, [], np.random.default_rng(0), 0, np.random.default_rng(3))
    full, _, _ = train._plan(cfg, _pool(2), np.random.default_rng(0), 0, np.random.default_rng(3))
    kind_e = [p["opponent"]["kind"] for p in empty]
    kind_f = [p["opponent"]["kind"] for p in full]
    # the pool-index draw of a real snapshot game consumes one extra rng2 value (documented by the
    # ml-agent), so streams agree exactly up to the first real snapshot game, and the substitution
    # itself consumes nothing: every empty-pool draw of "snapshot" is a baseline at the same position.
    first = kind_f.index("snapshot")
    assert kind_f[:first] == kind_e[:first] and kind_e[first] == "baseline"
    assert "snapshot" not in kind_e and unav["snapshot"] >= 1
    # never renormalised: 4000 empty-pool episodes keep the specialists at about 15 % and 10 %
    cfg2 = train.TrainConfig(opponent_mix=PROPOSED, episodes_per_iter=4000)
    big, _, u2 = train._plan(cfg2, [], np.random.default_rng(0), 0, np.random.default_rng(3))
    c = Counter(p["opponent"]["kind"] for p in big)
    assert abs(c["baseline-disguise"] / 4000 - .15) < .02 and abs(c["baseline-weapon"] / 4000 - .10) < .02
    assert abs(c["baseline"] / 4000 - .75) < .02 and u2["snapshot"] == 4000 - sum(c.values()) + u2["snapshot"]


def test_independent_sampling_frequencies_seed0_100_updates():
    cfg = train.TrainConfig(opponent_mix=PROPOSED, seed=0)
    rng, rng2 = np.random.default_rng(0), np.random.default_rng(0 ^ train.MIX_STREAM_XOR)
    played, drawn, subs, ep = Counter(), Counter(), 0, 0
    for u in range(1, 101):
        pool = _pool(min(6, (u - 1) // 5))                 # first snapshot after update 5
        plans, mix, unav = train._plan(cfg, pool, rng, ep, rng2)
        ep += 16
        played.update(mix)
        drawn.update(mix)
        for k, n in unav.items():
            drawn[k] += n
            drawn["baseline"] -= n
            subs += n
    n = 1600
    print("QA played %:", {k: round(100 * v / n, 1) for k, v in played.items()})
    print("QA drawn %:", {k: round(100 * v / n, 1) for k, v in drawn.items()}, "substituted", subs)
    assert sum(played.values()) == n and subs > 0
    assert set(played) == set(train.OPPONENT_KINDS)
    for k, w in (("baseline", .25), ("baseline-disguise", .15), ("baseline-weapon", .10), ("snapshot", .5)):
        assert abs(drawn[k] / n - w) < 0.04


def test_plan_determinism_and_primary_rng_untouched():
    cfg = train.TrainConfig(opponent_mix=PROPOSED)
    r = np.random.default_rng(0)
    st = r.bit_generator.state
    a, _, _ = train._plan(cfg, _pool(2), r, 0, np.random.default_rng(9))
    b, _, _ = train._plan(cfg, _pool(2), np.random.default_rng(0), 0, np.random.default_rng(9))
    assert _sig(a) == _sig(b) and r.bit_generator.state == st


def test_all_snapshot_mix_empty_pool_is_all_baseline_and_counted():
    cfg = train.TrainConfig(opponent_mix=(("snapshot", 1.0),))
    plans, mix, unav = train._plan(cfg, [], np.random.default_rng(0), 0, np.random.default_rng(1))
    assert mix["baseline"] == 16 and unav == {"snapshot": 16}


def test_end_to_end_stub_run_logs_and_stderr(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(ppo, "update", lambda *a, **k: {})
    cfg = train.TrainConfig(opponent_mix=PROPOSED, out_dir=tmp_path, max_iters=3, max_frames=30,
                            final_eval_seeds=0, eval_episodes=0, workers=1, hidden=(8, 8), snapshot_every=2)
    train.train(cfg)
    err = capsys.readouterr().err
    assert err.count("no snapshot in the pool") == 1            # once only
    rows = [json.loads(l) for l in (tmp_path / "log.jsonl").read_text().splitlines()]
    for r in rows:
        assert sum(r["opponent_mix"].values()) == 16 and sum(r["opponent_sampled"].values()) == 16
        assert set(r["opponent_mix"]) == set(train.OPPONENT_KINDS)
        sub = r["opponent_substituted"].get("snapshot", 0)
        assert r["opponent_mix"]["snapshot"] == r["opponent_sampled"]["snapshot"] - sub
        assert r["opponent_mix"]["baseline"] == r["opponent_sampled"]["baseline"] + sub
        for k in ("baseline-disguise", "baseline-weapon"):    # specialists never altered by substitution
            assert r["opponent_mix"][k] == r["opponent_sampled"][k]
    assert rows[0]["snapshot_pool_size"] == 0 and rows[-1]["snapshot_pool_size"] >= 1
    assert json.loads((tmp_path / "config.json").read_text())["opponent_rule"] == train.NO_SNAPSHOT_RULE


def test_default_run_has_two_key_counter_and_no_m5_keys(tmp_path, monkeypatch):
    monkeypatch.setattr(ppo, "update", lambda *a, **k: {})
    train.train(train.TrainConfig(out_dir=tmp_path, max_iters=1, max_frames=30, final_eval_seeds=0,
                                  eval_episodes=0, workers=1, hidden=(8, 8)))
    row = json.loads((tmp_path / "log.jsonl").read_text().splitlines()[0])
    assert set(row["opponent_mix"]) == {"baseline", "snapshot"}
    assert not {"opponent_sampled", "opponent_substituted", "snapshot_pool_size"} & set(row)


def test_observation_width_and_specialist_spec_carry_no_state():
    from agents.rl.encoder import N_FEATURES
    assert N_FEATURES == 251
    assert env.specialist_opponent("baseline-weapon") == {"kind": "baseline-weapon"}
