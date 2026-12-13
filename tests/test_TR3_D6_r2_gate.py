"""TR3-D6-r2 (#286): snapshot integrity gate before self-play admission. Written before the code.
No optimiser step: `ppo.update` is stubbed wherever `train.train` runs. No competence test anywhere."""
from __future__ import annotations

import copy
import dataclasses
import json

import numpy as np
import pytest

from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
from tools.rl import ppo, snapshot_gate, train, train_tr3

SIZES = (N_FEATURES, 8, 8, len(MACRO_SLOTS))


def _good():
    return ppo.actor_dict(ppo.init_params(SIZES, 3))


def test_a_fresh_actor_passes():
    ok, reason = snapshot_gate.check_snapshot(_good(), SIZES)
    assert ok and reason == "ok"


def test_probe_set_is_fixed_and_masks_never_allow_rig_trap():
    a, b = snapshot_gate.probe_set(), snapshot_gate.probe_set()
    assert all(np.array_equal(x, y) for x, y in zip(a[0], b[0])) and a[1] == b[1]
    rig = MACRO_SLOTS.index("RIG_TRAP")
    assert all(not m[rig] for m in a[1]) and all(any(m) for m in a[1])


def _mut(f):
    d = copy.deepcopy(_good())
    f(d)
    return d


@pytest.mark.parametrize("name,mutate,needle", [
    ("nan weight", lambda d: d["layers"][0]["w"][0].__setitem__(0, float("nan")), "finite"),
    ("inf bias", lambda d: d["layers"][1]["b"].__setitem__(2, float("inf")), "finite"),
    ("wrong format", lambda d: d.__setitem__("format", "other"), "format"),
    ("wrong sizes", lambda d: d.__setitem__("sizes", [N_FEATURES, 4, 9]), "sizes"),
    ("missing layers", lambda d: d.__setitem__("layers", d["layers"][:-1]), "layer"),
    ("ragged weight row", lambda d: d["layers"][0]["w"].pop(), "shape"),
    ("short bias", lambda d: d["layers"][2]["b"].pop(), "shape"),
    ("not a dict", None, "load"),
    ("string weight", lambda d: d["layers"][0]["w"][0].__setitem__(0, "x"), "load"),
])
def test_invalid_snapshots_are_rejected_with_a_reason(name, mutate, needle):
    d = "garbage" if mutate is None else _mut(mutate)
    ok, reason = snapshot_gate.check_snapshot(d, SIZES)
    assert not ok and needle in reason, (name, reason)


def test_finite_weights_that_overflow_the_logits_are_reported_as_a_policy_failure():
    def f(d):
        d["layers"][0]["w"] = [[1e308] * len(r) for r in d["layers"][0]["w"]]
        d["layers"][1]["w"] = [[1e308] * len(r) for r in d["layers"][1]["w"]]
        d["layers"][2]["w"] = [[1e308] * len(r) for r in d["layers"][2]["w"]]
    ok, reason = snapshot_gate.check_snapshot(_mut(f), SIZES)
    assert not ok and "policy" in reason


def test_probabilities_use_a_max_shifted_softmax_over_legal_actions_only():
    p = snapshot_gate.legal_probabilities([1e3, 0.0, -1e3, 5.0], [True, True, False, True])
    assert abs(sum(p) - 1) < 1e-12 and len(p) == 3
    d = _mut(lambda d: d["layers"][2]["b"].__setitem__(0, 700.0))
    assert snapshot_gate.check_snapshot(d, SIZES)[0]


def test_gate_has_no_competence_threshold():
    d = _mut(lambda d: [l.update(w=[[0.0] * len(r) for r in l["w"]]) for l in d["layers"]])
    assert snapshot_gate.check_snapshot(d, SIZES)[0]


# -------------------------------------------------------------- wiring into the trainer
def _cfg(tmp_path, **kw):
    return train_tr3.TR3Config(out_dir=tmp_path, max_iters=kw.pop("max_iters", 7), max_frames=20,
                               final_eval_seeds=0, eval_episodes=0, workers=1, hidden=(8, 8),
                               episodes_per_iter=2, snapshot_every=5, diagnostics=False,
                               opponent_mix=(("baseline-4-spk1", 1.0), ("snapshot", 1.0)),
                               redistribute_no_snapshot=True, **kw)


def test_tr3_config_turns_the_gate_on_and_tr2_config_has_none():
    assert train_tr3.TR3Config().snapshot_integrity is True
    assert not hasattr(train.TrainConfig(), "snapshot_integrity")
    assert train._gate_on(train_tr3.TR3Config()) and not train._gate_on(train.TrainConfig())


def test_a_valid_snapshot_is_admitted_and_counted_zero_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(ppo, "update", lambda *a, **k: {})
    s = train.train(_cfg(tmp_path))
    rows = [json.loads(x) for x in (tmp_path / "log.jsonl").read_text().splitlines()]
    assert rows[5]["snapshot_pool_size"] == 1 and rows[5]["opponent_redistributed"] == 0
    assert all(r["snapshots_rejected"] == 0 for r in rows) and s["snapshots_rejected"] == 0
    assert json.loads((tmp_path / "config.json").read_text())["snapshot_integrity"] is True


def test_an_invalid_snapshot_is_not_admitted_logged_and_the_draw_redistributes(tmp_path, monkeypatch):
    real = ppo.actor_dict
    calls = {"u": 0, "bad": 0}

    def upd(*a, **k):
        calls["u"] += 1
        return {}

    def bad_once(params):                      # provenance also calls actor_dict; corrupt only the 5th-update snapshot
        d = real(params)
        if calls["u"] == 5 and not calls["bad"]:
            calls["bad"] = 1
            d["layers"][0]["w"][0][0] = float("nan")
        return d
    monkeypatch.setattr(ppo, "update", upd)
    monkeypatch.setattr(ppo, "actor_dict", bad_once)
    s = train.train(_cfg(tmp_path, max_iters=8))
    rows = [json.loads(x) for x in (tmp_path / "log.jsonl").read_text().splitlines()]
    assert [r["snapshot_pool_size"] for r in rows] == [0] * 8                # never admitted
    # #287: normal pre-snapshot redistribution (updates 1-5) is a different key from invalid-snapshot fallback
    assert [r["opponent_redistributed"] for r in rows] == [2] * 5 + [0] * 3
    assert [r["opponent_invalid_fallback"] for r in rows] == [0] * 5 + [2] * 3
    assert rows[7]["invalid_fallback_episodes_total"] == 6
    assert all(r["opponent_substituted"] == {} for r in rows)               # never a silent substitute
    assert rows[5]["snapshots_rejected"] == 1 and s["snapshots_rejected"] == 1
    ev = [json.loads(x) for x in (tmp_path / "snapshot_rejections.jsonl").read_text().splitlines()]
    assert len(ev) == 1 and ev[0]["update"] == 5 and "finite" in ev[0]["reason"]


def test_gate_off_for_a_tr2_style_run_changes_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(ppo, "update", lambda *a, **k: {})
    train.train(train.TrainConfig(out_dir=tmp_path, max_iters=6, max_frames=20, final_eval_seeds=0,
                                  eval_episodes=0, workers=1, hidden=(8, 8), episodes_per_iter=2,
                                  diagnostics=False, opponent_mix=(("baseline", 1.0), ("snapshot", 1.0))))
    row = json.loads((tmp_path / "log.jsonl").read_text().splitlines()[5])
    assert "snapshots_rejected" not in row and not (tmp_path / "snapshot_rejections.jsonl").exists()
    assert "snapshot_integrity" not in json.loads((tmp_path / "config.json").read_text())


# ------------------------------------------------ #287: persistence stops training
def test_persistence_limits_are_stated_constants():
    assert snapshot_gate.MAX_CONSECUTIVE_INVALID == 2 and snapshot_gate.NO_VALID_BY_UPDATE == 15


def _bad_always(monkeypatch):
    real = ppo.actor_dict
    st = {"u": 0}

    def upd(*a, **k):
        st["u"] += 1
        return {}

    def bad(params):
        d = real(params)
        d["layers"][0]["w"][0][0] = float("nan")
        return d
    monkeypatch.setattr(ppo, "update", upd)
    monkeypatch.setattr(ppo, "actor_dict", bad)


def test_two_consecutive_invalid_snapshots_stop_training_with_a_clear_error(tmp_path, monkeypatch):
    _bad_always(monkeypatch)
    with pytest.raises(train.TrainingError, match="2 consecutive invalid snapshots"):
        train.train(_cfg(tmp_path, max_iters=30))
    s = json.loads((tmp_path / "summary.json").read_text())
    assert s["stopped"] == "snapshot_invalid_persistent" and s["updates"] == 10
    assert s["snapshots_rejected"] == 2 and s["weights_sha256"] is None
    assert not (tmp_path / "weights.json").exists()


def test_a_valid_snapshot_resets_the_consecutive_count(tmp_path, monkeypatch):
    real = ppo.actor_dict
    st = {"u": 0, "n": 0}

    def upd(*a, **k):
        st["u"] += 1
        return {}

    def flaky(params):                           # reject the snapshots after updates 5 and 15 only
        d = real(params)
        if st["u"] in (5, 15) and st["n"] < 99:
            d["layers"][0]["w"][0][0] = float("nan")
        return d
    monkeypatch.setattr(ppo, "update", upd)
    monkeypatch.setattr(ppo, "actor_dict", flaky)
    s = train.train(_cfg(tmp_path, max_iters=16))
    assert s["snapshots_rejected"] == 2 and s["stopped"] == "max_iters"


def test_no_valid_snapshot_by_update_15_stops_training_even_if_snapshots_are_rare(tmp_path, monkeypatch):
    _bad_always(monkeypatch)
    with pytest.raises(train.TrainingError, match="no valid snapshot by update 15"):
        train.train(dataclasses.replace(_cfg(tmp_path, max_iters=30), snapshot_every=100))
    assert json.loads((tmp_path / "summary.json").read_text())["updates"] == 15


# ------------------------------------------- TR-2 config behaviour unchanged (#286, item 3)
def test_tr2_mix_first_update_draws_and_rollouts_match_the_pre_change_trainer():
    """Goldens computed on the pre-TR-3 trainer (experiment/scroll@25f7f06, extracted with git archive) with the
    same script: TR-2 mix, seed 0, empty pool, 16 episodes, 120 frames, init params (251-16-16-9) seed 0."""
    import hashlib
    from tools.rl import env
    mix = (("baseline", 25.0), ("baseline-disguise", 15.0), ("baseline-weapon", 10.0),
           ("baseline-lurk", 20.0), ("snapshot", 30.0))
    cfg = train.TrainConfig(opponent_mix=mix, episodes_per_iter=16, max_frames=120, seed=0, workers=1)
    rng, rng2 = np.random.default_rng(0), np.random.default_rng(0 ^ train.MIX_STREAM_XOR)
    params = ppo.init_params((N_FEATURES, 16, 16, len(MACRO_SLOTS)), 0)
    plans, counts, unavailable = train._plan(cfg, [], rng, 0, rng2)
    kinds = [p["opponent"]["kind"] for p in plans]
    assert hashlib.sha256(json.dumps(kinds).encode()).hexdigest()[:16] == "263aff7a70bd05c0"
    assert counts == {"baseline": 9, "snapshot": 0, "baseline-disguise": 2, "baseline-weapon": 1, "baseline-lurk": 4}
    assert unavailable == {"snapshot": 5}
    reward = env.RewardConfig(shaping=cfg.shaping)
    eps = [env.play_episode(params=params, reward=reward, max_frames=cfg.max_frames, diagnostics=False, **p)
           for p in plans]
    h = hashlib.sha256()
    for e in eps:
        h.update(json.dumps([e["actions"], e["rewards"], e["terminal"], e["opponent"]], default=str).encode())
    assert h.hexdigest()[:16] == "30e5bb0966f9df96"
