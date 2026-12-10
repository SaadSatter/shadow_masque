"""TR3-FT (#298): the warm-start fine-tune wrapper, tools/rl_ft/train_tr3_ft.py.

Covers the #298 QA list: the loaded weights reproduce TR-3; the actor (parameters and outputs) is unchanged during
the critic-only warm-up; the time-up penalty is applied exactly once per genuine time-up and nowhere else; the existing
trainer is unchanged (TR-2 and TR-3 rollout digests, no residue after the wrappers, manifest c4a0034e). No training:
the only optimiser steps are on synthetic stub batches (a stubbed rollout function), never on a game.
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pytest

from agents.rl import encoder as E1
from agents.rl import tr3 as T3
from agents.rl.policy import WeightsError
from evaluation import tr3_criteria as C
from evaluation import tr3_thresholds as TH
from tools.rl import env, ppo, snapshot_gate, train, train_tr3
from tools.rl_ft import train_tr3_ft as FT

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests/fixtures/tr3_ft/tr3-run-1-weights.json"
TR3_SHA = "7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab"
SIZES = (T3.N_FEATURES_TR3, 64, 64, len(T3.MACRO_SLOTS_TR3))
MAN = ROOT / "evaluation/results/TR3-CRITERIA/PROTOCOL_MANIFEST.json"
RC4 = ROOT / "evaluation/results/TR3-CRITERIA/tr2_control_rc4.jsonl"


def _cfg(tmp_path, **kw):
    c = FT.TR3FTConfig(out_dir=tmp_path / "ft", workers=1, init_weights=str(FIXTURE), init_sha256=TR3_SHA,
                       vocab="tr3", eval_episodes=0, final_eval_seeds=0, diagnostics=False, **kw)
    c.provenance = False
    (tmp_path / "ft").mkdir(exist_ok=True)
    return c


def _batch(n=96, seed=0):
    rng = np.random.default_rng(seed)
    mask = np.ones((n, SIZES[-1]), bool)
    mask[:, T3.MACRO_SLOTS_TR3.index("RIG_TRAP")] = False
    return {"x": rng.uniform(-1, 1, (n, SIZES[0])), "mask": mask, "a": rng.integers(0, 3, n),
            "logp": np.full(n, -1.5), "adv": rng.standard_normal(n), "ret": rng.standard_normal(n)}


def _flat(layers):
    return [a.copy() for w, b in layers for a in (w, b)]


# ------------------------------------------------------------------ 1. the loader
def test_the_fixture_is_the_tr3_weights_by_sha():
    assert hashlib.sha256(FIXTURE.read_bytes()).hexdigest() == TR3_SHA


def test_loaded_actor_reexports_to_the_same_bytes(tmp_path):
    p = ppo.init_params(SIZES, 1)
    p["actor"] = FT.load_warm_start(FIXTURE, TR3_SHA)
    sha = ppo.export_json(p, tmp_path / "w.json", T3.MACRO_SLOTS_TR3)
    assert sha == TR3_SHA and (tmp_path / "w.json").read_bytes() == FIXTURE.read_bytes()


def test_loaded_weights_reproduce_the_tr3_outputs_on_a_probe_set():
    xs, masks = snapshot_gate.probe_set("tr3")
    net = T3.load_net_tr3(FIXTURE, TR3_SHA)                       # the shipped pure-Python path
    p = ppo.init_params(SIZES, 1)
    p["actor"] = FT.load_warm_start(FIXTURE, TR3_SHA)
    for x, m in zip(xs, masks):
        ref = np.array(net.logits(list(x)))
        got = ppo.actor_logits(p, np.asarray(x)[None])[0]
        assert np.allclose(ref, got, rtol=0, atol=1e-9)
        assert int(np.argmax(np.where(m, got, -np.inf))) == net.act(list(x), list(m))


def test_wrapped_init_params_keeps_the_seeded_critic_and_fresh_adam(tmp_path):
    cfg = _cfg(tmp_path)
    fresh = ppo.init_params(SIZES, cfg.seed)
    with FT.installed(cfg):
        p = ppo.init_params(SIZES, cfg.seed)
    assert all(np.array_equal(a, b) for a, b in zip(_flat(p["critic"]), _flat(fresh["critic"])))
    assert p["opt"] == {"t": 0, "m": {}, "v": {}}
    assert all(np.array_equal(a, b) for a, b in zip(_flat(p["actor"]), _flat(FT.load_warm_start(FIXTURE, TR3_SHA))))


def test_loader_refuses_a_wrong_missing_or_malformed_file(tmp_path):
    with pytest.raises(WeightsError):
        FT.load_warm_start(FIXTURE, "0" * 64)
    with pytest.raises(WeightsError):
        FT.load_warm_start(FIXTURE, "")
    data = json.loads(FIXTURE.read_text())
    for name, edit in (("sizes", lambda d: d.update(sizes=[251, 64, 64, 9])),
                       ("macros", lambda d: d.update(macros=d["macros"][:-1])),
                       ("format", lambda d: d.update(format="other"))):
        d = json.loads(json.dumps(data)); edit(d)
        f = tmp_path / f"{name}.json"
        text = json.dumps(d, sort_keys=True, separators=(",", ":")); f.write_text(text)
        with pytest.raises(WeightsError):
            FT.load_warm_start(f, hashlib.sha256(text.encode()).hexdigest())
    with pytest.raises(OSError):
        FT.load_warm_start(tmp_path / "missing.json", TR3_SHA)


def test_installing_with_a_bad_sha_replaces_nothing(tmp_path):
    cfg = _cfg(tmp_path); cfg.init_sha256 = "1" * 64
    before = (ppo.init_params, ppo.update, train._batch)
    with pytest.raises(WeightsError):
        with FT.installed(cfg):
            pass
    assert (ppo.init_params, ppo.update, train._batch) == before


def test_a_non_tr3_vocab_or_hidden_size_is_refused(tmp_path):
    cfg = _cfg(tmp_path); cfg.vocab = "tr2"
    with pytest.raises(ValueError):
        with FT.installed(cfg):
            pass
    with FT.installed(_cfg(tmp_path)):
        with pytest.raises(WeightsError):
            ppo.init_params((T3.N_FEATURES_TR3, 32, 32, 11), 1)


# ------------------------------------------------------------------ 2. no residue
def test_originals_are_restored_after_a_normal_exit_and_after_an_exception(tmp_path):
    orig = (ppo.init_params, ppo.update, train._batch)
    with FT.installed(_cfg(tmp_path)):
        assert (ppo.init_params, ppo.update, train._batch) != orig
    assert (ppo.init_params, ppo.update, train._batch) == orig
    with pytest.raises(RuntimeError, match="boom"):
        with FT.installed(_cfg(tmp_path)):
            raise RuntimeError("boom")
    assert (ppo.init_params, ppo.update, train._batch) == orig
    with FT.installed(_cfg(tmp_path)):                              # not stuck "installed"
        pass


def test_double_install_is_refused(tmp_path):
    with FT.installed(_cfg(tmp_path)):
        with pytest.raises(RuntimeError):
            with FT.installed(_cfg(tmp_path)):
                pass


# ------------------------------------------------------------------ 3. warm-up: actor frozen, critic fits
def test_actor_parameters_and_outputs_are_unchanged_during_the_warmup(tmp_path):
    cfg = _cfg(tmp_path, critic_warmup_updates=3)
    xs, _ = snapshot_gate.probe_set("tr3")
    with FT.installed(cfg):
        p = ppo.init_params(SIZES, cfg.seed)
        a0, c0 = _flat(p["actor"]), _flat(p["critic"])
        out0 = [ppo.actor_logits(p, np.asarray(x)[None]).copy() for x in xs]
        for k in range(3):
            stats = ppo.update(p, _batch(seed=k), 2e-4, 0.2, 4, 32, 0.5, 0.01, seed=k)
            assert stats["policy_loss"] == 0.0 and stats["value_loss"] > 0
            assert all(np.array_equal(a, b) for a, b in zip(a0, _flat(p["actor"])))      # bit-identical
            assert all(np.array_equal(o, ppo.actor_logits(p, np.asarray(x)[None])) for o, x in zip(out0, xs))
        assert any(not np.array_equal(a, b) for a, b in zip(c0, _flat(p["critic"])))     # the critic moved
        assert p["opt"] == {"t": 0, "m": {}, "v": {}}                                     # no actor Adam state touched
        ppo.update(p, _batch(seed=9), 2e-4, 0.2, 4, 32, 0.5, 0.01, seed=9)               # call 4: the original update
        assert any(not np.array_equal(a, b) for a, b in zip(a0, _flat(p["actor"])))
        assert p["opt"]["t"] > 0


def test_after_the_warmup_the_update_is_the_original_ppo_update(tmp_path):
    cfg = _cfg(tmp_path, critic_warmup_updates=0)
    b = _batch(seed=4)
    ref = ppo.init_params(SIZES, cfg.seed); ref["actor"] = FT.load_warm_start(FIXTURE, TR3_SHA)
    ref_stats = ppo.update(ref, b, 2e-4, 0.2, 4, 32, 0.5, 0.01, seed=5)
    with FT.installed(cfg):
        p = ppo.init_params(SIZES, cfg.seed)
        stats = ppo.update(p, b, 2e-4, 0.2, 4, 32, 0.5, 0.01, seed=5)
    assert stats == ref_stats
    assert all(np.array_equal(a, c) for a, c in zip(_flat(p["actor"]) + _flat(p["critic"]),
                                                   _flat(ref["actor"]) + _flat(ref["critic"])))


def test_critic_adam_in_the_warmup_has_the_right_bias_correction():
    """Two full-batch steps against a by-hand Adam (t = 1 then 2), the clip scale included."""
    b = _batch(n=40, seed=2)
    p = ppo.init_params(SIZES, 3)
    ref = [[w.copy(), bb.copy()] for w, bb in p["critic"]]
    lr, vf, mx = 2e-4, 0.5, 0.5
    m = {}; v = {}
    for t in (1, 2):
        acts = ppo._forward(ref, b["x"])
        g = ppo._backward(ref, acts, (vf * (acts[-1][:, 0] - b["ret"]) / 40)[:, None])
        flat = [a for gw, gb in g for a in (gw, gb)]
        scale = min(1.0, mx / (np.sqrt(sum(float((a ** 2).sum()) for a in flat)) + 1e-12))
        for i, ((w, bb), (gw, gb)) in enumerate(zip(ref, g)):
            for j, (par, gr) in enumerate(((w, gw), (bb, gb))):
                gr = gr * scale
                m[i, j] = 0.9 * m.get((i, j), 0) + 0.1 * gr
                v[i, j] = 0.999 * v.get((i, j), 0) + 0.001 * gr * gr
                par -= lr * (m[i, j] / (1 - 0.9 ** t)) / (np.sqrt(v[i, j] / (1 - 0.999 ** t)) + 1e-8)
    FT.critic_only_update(p, b, lr, epochs=2, minibatch=40, vf=vf, seed=0)
    assert all(np.allclose(a, c, rtol=0, atol=1e-12) for a, c in zip(_flat(p["critic"]), _flat(ref)))


# ------------------------------------------------------------------ 4. the penalty
def _ep(outcome, status=None, rewards=(0.0, 0.1, 0.0), terminal=0.0, actions=(1, 2, 3)):
    n = len(actions)
    rng = np.random.default_rng(1)
    return {"actions": list(actions), "rewards": list(rewards), "values": [0.0] * n, "logps": [-1.0] * n,
            "features": rng.uniform(size=(n, 4)), "masks": np.ones((n, 3), bool), "outcome": outcome,
            "status": status or outcome, "terminal": terminal}


CASES = {"win": ("won:A", None, 1.0), "loss": ("won:B", None, -1.0), "both_died": ("draw:both_died", None, 0.0),
         "abort_cap": ("draw:time_up", "aborted:max_frames", 0.0), "abort_none": (None, "aborted:max_frames", 0.0)}


@pytest.mark.parametrize("name", sorted(CASES))
def test_only_a_genuine_time_up_is_penalised(name):
    outcome, status, term = CASES[name]
    ep = _ep(outcome, status, terminal=term)
    out, n = FT.apply_time_up_draw([ep], 0.25)
    assert n == 0 and out[0]["rewards"] == ep["rewards"]


def test_a_time_up_loses_exactly_d_on_its_last_reward_once_and_is_not_mutated():
    ep = _ep("draw:time_up", "draw:time_up", rewards=(0.0, 0.1, 0.05))
    snap = json.dumps(ep["rewards"])
    eps = [ep, _ep("won:A", terminal=1.0), _ep("draw:time_up", "draw:time_up", rewards=(0.0, 0.0, 0.0))]
    out, n = FT.apply_time_up_draw(eps, 0.25)
    assert n == 2
    assert out[0]["rewards"] == [0.0, 0.1, 0.05 - 0.25] and out[2]["rewards"] == [0.0, 0.0, -0.25]
    assert out[1] is eps[1] and json.dumps(ep["rewards"]) == snap            # input untouched: logs count a draw as a draw
    assert out[0]["terminal"] == 0.0 and out[0]["outcome"] == "draw:time_up"
    again, n2 = FT.apply_time_up_draw(out, 0.0)                              # d = 0: identical lists
    assert n2 == 0 and again[0]["rewards"] == out[0]["rewards"]


def test_an_empty_time_up_episode_is_skipped_and_d_zero_reproduces_batch_exactly(tmp_path):
    eps = [_ep("draw:time_up", "draw:time_up"), _ep("won:A", terminal=1.0), _ep("draw:time_up", "draw:time_up", rewards=(), actions=())]
    out, n = FT.apply_time_up_draw(eps, 0.25)
    assert n == 1 and out[2]["rewards"] == []
    ref = train._batch(eps, 0.995, 0.95)
    with FT.installed(_cfg(tmp_path, time_up_draw=0.0)):
        got = train._batch(eps, 0.995, 0.95)
    assert all(np.array_equal(ref[k], got[k]) for k in ref)


def test_the_wrapped_batch_equals_the_original_on_hand_penalised_episodes(tmp_path):
    eps = [_ep("draw:time_up", "draw:time_up"), _ep("won:A", terminal=1.0), _ep("won:B", terminal=-1.0)]
    manual = [dict(eps[0], rewards=[0.0, 0.1, -0.25]), eps[1], eps[2]]
    ref = train._batch(manual, 0.995, 0.95)
    with FT.installed(_cfg(tmp_path)):
        got = train._batch(eps, 0.995, 0.95)
    assert all(np.array_equal(ref[k], got[k]) for k in ref)
    assert eps[0]["rewards"] == [0.0, 0.1, 0.0]


def test_real_episodes_a_genuine_time_up_is_penalised_and_a_runner_abort_is_not():
    pol = ppo.init_params(SIZES, 0)
    kw = dict(params=pol, opponent=env.baseline_opponent(), starts=env.TRAIN_STARTS[0], seed=3, learner_seat="A",
              rng_seed=1, diagnostics=False)
    up = env.play_episode(time_limit=60, **kw)                                # the duel clock expires
    cap = env.play_episode(max_frames=30, **kw)                               # the runner's safety cap
    assert up["outcome"] == "draw:time_up" and not up["status"].startswith("aborted")
    assert cap["status"].startswith("aborted")
    out, n = FT.apply_time_up_draw([up, cap], 0.25)
    assert n == 1 and out[0]["rewards"][-1] == pytest.approx(up["rewards"][-1] - 0.25) and out[1]["rewards"] == cap["rewards"]


# ------------------------------------------------------------------ 5. stubbed end-to-end (synthetic data, no game)
def _stub(monkeypatch):
    """Replace the rollout worker with synthetic episodes; no game is played."""
    def run(task):
        rng = np.random.default_rng(task["seed"])
        n = 3
        mask = np.ones((n, 11), bool); mask[:, T3.MACRO_SLOTS_TR3.index("RIG_TRAP")] = False
        up = task["seed"] % 2 == 0
        return {"features": rng.uniform(-1, 1, (n, SIZES[0])), "masks": mask, "actions": [0, 1, 2],
                "logps": [-2.0] * n, "values": [0.0] * n, "rewards": [0.0, 0.0, 0.0 if up else 1.0],
                "outcome": "draw:time_up" if up else "won:A", "status": "draw:time_up" if up else "won:A",
                "terminal": 0.0 if up else 1.0, "frames": 3600, "snapshot_sha": None, "learner_seat": "A",
                "fallbacks": 0, "policy_errors": 0, "opponent": task["opponent"]["kind"]}
    monkeypatch.setattr(train, "_run", run)


def test_stubbed_run_warmup_leaves_the_exported_actor_equal_to_tr3_then_it_moves(tmp_path, monkeypatch):
    _stub(monkeypatch)
    cfg = _cfg(tmp_path, max_iters=10, redistribute_no_snapshot=True, opponent_mix=FT.FT_MIX)
    s = FT.run(cfg)
    assert s["updates"] == 10 and s["weights_sha256"] == TR3_SHA                    # ten warm-up updates, actor exactly TR-3
    ev = [json.loads(l) for l in (tmp_path / "ft" / FT.EVENTS_FILE).read_text().splitlines()]
    assert [e["critic_only"] for e in ev] == [True] * 10
    log = [json.loads(l) for l in (tmp_path / "ft" / "log.jsonl").read_text().splitlines()]
    assert len(log) == 10
    (tmp_path / "b").mkdir()
    s2 = FT.run(_cfg(tmp_path / "b", max_iters=12, redistribute_no_snapshot=True, opponent_mix=FT.FT_MIX))
    assert s2["updates"] == 12 and s2["weights_sha256"] != TR3_SHA                 # updates 11 and 12 move the actor


def test_stubbed_run_logs_count_a_time_up_as_a_draw_and_record_the_penalty_separately(tmp_path, monkeypatch):
    _stub(monkeypatch)
    cfg = _cfg(tmp_path, max_iters=2, opponent_mix=FT.FT_MIX, redistribute_no_snapshot=True)
    FT.run(cfg)
    log = [json.loads(l) for l in (tmp_path / "ft" / "log.jsonl").read_text().splitlines()]
    ev = [json.loads(l) for l in (tmp_path / "ft" / FT.EVENTS_FILE).read_text().splitlines()]
    for r, e in zip(log, ev):
        n_up = e["time_up_penalised"]
        assert 0 < n_up < 16 and e["penalty_total"] == pytest.approx(0.25 * n_up)
        assert r["mean_terminal"] == pytest.approx((16 - n_up) / 16)               # draws are still 0 in the terminal count
        assert r["mean_return"] == pytest.approx((16 - n_up) / 16)                  # and the logged return has no penalty
    conf = json.loads((tmp_path / "ft" / "config.json").read_text())
    assert conf["time_up_draw"] == 0.25 and conf["critic_warmup_updates"] == 10 and conf["lr"] == 2e-4
    assert conf["init_sha256"] == TR3_SHA and conf["fail_on_policy_error"] is True and conf["snapshot_integrity"] is True


# ------------------------------------------------------------------ 6. entry point, config, command
def test_defaults_are_the_approved_configuration(tmp_path):
    a = FT.build_parser().parse_args(["--init-weights", str(FIXTURE), "--init-sha256", TR3_SHA])
    cfg = FT.config_from_args(a)
    assert (cfg.seed, cfg.total_seconds, cfg.lr, cfg.workers, cfg.episodes_per_iter) == (1, 1200.0, 2e-4, 2, 16)
    assert (cfg.clip, cfg.epochs, cfg.minibatch, cfg.vf, cfg.ent, cfg.gamma, cfg.lam) == (0.2, 4, 256, 0.5, 0.01, 0.995, 0.95)
    assert (cfg.snapshot_every, cfg.snapshot_pool, cfg.hidden) == (5, 6, (64, 64))
    assert (cfg.critic_warmup_updates, cfg.time_up_draw, cfg.vocab) == (10, 0.25, "tr3")
    assert cfg.redistribute_no_snapshot and cfg.snapshot_integrity and cfg.fail_on_policy_error
    assert str(cfg.out_dir) == "tools/rl/logs/tr3-ft-run-1" and (cfg.broad_eval_every, cfg.broad_eval_seeds) == (25, 1)
    assert dict(cfg.opponent_mix) == {"baseline-lurk-spk1": 30, "baseline-4-spk1": 14, "baseline-disguise-spk1": 10,
                                      "baseline-weapon-spk4": 14, "baseline-kick-v1": 10, "snapshot": 22}
    assert sum(w for _, w in cfg.opponent_mix) == 100
    train.validate_sampling(cfg)


def test_the_mix_passes_the_c7_realised_mix_check_function():
    assert set(dict(FT.FT_MIX)) == set(T3.TR3_MIX)
    TH.mix_check([], mix=dict(FT.FT_MIX))                 # the existing check accepts a mix argument


def test_the_kicker_is_train_only_and_no_held_out_c2_opponent_is_in_the_mix():
    man = json.loads(MAN.read_text())
    assert "baseline-kick-v1" in json.dumps(man["training_only_opponents"])
    c2_out = {"baseline-4", "baseline-disguise", "baseline-lurk", "baseline-weapon", "baseline-4-spk2", "baseline-4-spk3",
              "baseline-disguise-spk2", "baseline-disguise-spk3", "baseline-lurk-spk2", "baseline-lurk-spk3",
              "baseline-weapon-spk2", "baseline-weapon-spk3", "baseline-weapon-spk1"}
    assert not ({k for k, _ in FT.FT_MIX} & c2_out)


def test_refuses_an_existing_out_dir_a_wrong_sha_and_a_missing_sha(tmp_path, capsys):
    existing = tmp_path / "exists"; existing.mkdir()
    with pytest.raises(SystemExit) as e:
        FT.main(["--out", str(existing), "--init-weights", str(FIXTURE), "--init-sha256", TR3_SHA])
    assert e.value.code == 2 and "already exists" in capsys.readouterr().err
    new = tmp_path / "new"
    with pytest.raises(SystemExit) as e:
        FT.main(["--out", str(new), "--init-weights", str(FIXTURE), "--init-sha256", "0" * 64])
    assert e.value.code == 2 and "REFUSED" in capsys.readouterr().err and not new.exists()
    with pytest.raises(SystemExit) as e:
        FT.main(["--out", str(new), "--init-weights", str(FIXTURE)])
    assert e.value.code == 2 and not new.exists()


def test_the_report_command_parses_to_the_default_configuration():
    f = ROOT / "docs/final/orchestration/reports/TR3-FT-IMPL-ml-agent.md"
    if not f.exists():
        pytest.skip("report not written yet")
    text = f.read_text()
    block = re.search(r"```sh\n(uv run .*?)```", text, re.S).group(1).replace("\\\n", " ")
    argv = block.split("tools.rl_ft.train_tr3_ft", 1)[1].split()
    a = FT.build_parser().parse_args(argv)
    default = FT.build_parser().parse_args(["--init-weights", a.init_weights, "--init-sha256", TR3_SHA])
    assert FT.config_from_args(a) == FT.config_from_args(default)
    assert a.init_sha256 == TR3_SHA and a.out == "tools/rl/logs/tr3-ft-run-1" and not Path(a.out).exists()
    assert a.init_weights == "tools/rl/logs/tr3-run-1/weights.json" or a.init_weights.endswith("tr3-run-1/weights.json")


# ------------------------------------------------------------------ 7. existing behaviour unchanged
_EP_DIGEST_TR2 = "4447b7599c76d3f60e29506228ff5f76e96dcca55cb441fca0bb71d642532bd5"
_EP_DIGEST_TR3 = "7be4893e22433528ea9df3d54895e7ee1cdf4ef581d9e43b3fca929c9415849c"


def _digest(sizes, kinds, seed=7, built=None):
    out = []
    for kind in kinds:
        p = built[kind] if built else ppo.init_params(sizes, seed)
        opp = env.baseline_opponent() if kind == "baseline" else env.specialist_opponent(kind)
        ep = env.play_episode(p, opp, env.TRAIN_STARTS[1], 5, "B", 9, max_frames=600, diagnostics=True)
        out.append([ep["actions"], ep["logps"], ep["rewards"], ep["snapshot_sha"], ep["trace_sha256"],
                    hashlib.sha256(ep["features"].tobytes()).hexdigest(), ep["diag"], ep["outcome"], ep["status"]])
    return hashlib.sha256(json.dumps(out, sort_keys=True, default=str).encode()).hexdigest()


def test_tr2_and_tr3_rollout_digests_are_those_of_the_base_trainer_with_and_without_the_wrappers(tmp_path):
    tr2 = ((E1.N_FEATURES, 64, 64, len(E1.MACRO_SLOTS)), ["baseline", "baseline-weapon"])
    tr3 = (SIZES, ["baseline", "baseline-lurk-spk1", "baseline-kick-v1"])
    assert _digest(*tr2) == _EP_DIGEST_TR2 and _digest(*tr3) == _EP_DIGEST_TR3        # digests pinned at 7996dc5
    b2 = {k: ppo.init_params(tr2[0], 7) for k in tr2[1]}
    b3 = {k: ppo.init_params(tr3[0], 7) for k in tr3[1]}
    with FT.installed(_cfg(tmp_path)):                                                  # play_episode is not wrapped
        assert _digest(*tr2, built=b2) == _EP_DIGEST_TR2 and _digest(*tr3, built=b3) == _EP_DIGEST_TR3
    assert _digest(*tr2) == _EP_DIGEST_TR2


def test_a_default_trainer_call_is_unaffected_by_an_earlier_wrapped_run(tmp_path, monkeypatch):
    _stub(monkeypatch)
    FT.run(_cfg(tmp_path, max_iters=2, opponent_mix=FT.FT_MIX, redistribute_no_snapshot=True))
    b = _batch(seed=1); p = ppo.init_params(SIZES, 5); q = ppo.init_params(SIZES, 5)
    a0 = _flat(p["actor"])
    ppo.update(p, b, 5e-4, 0.2, 4, 32, 0.5, 0.01, seed=1)
    assert any(not np.array_equal(x, y) for x, y in zip(a0, _flat(p["actor"])))         # a plain update moves the actor at once
    assert train._batch.__module__ == "tools.rl.train" and ppo.init_params.__module__ == "tools.rl.ppo"
    assert not any(v for v in q["opt"]["m"].values())


def test_the_protocol_manifest_still_matches_and_the_new_files_are_outside_it():
    text = json.dumps(TH.manifest(RC4), indent=1, sort_keys=True) + "\n"
    assert text == MAN.read_text()
    assert hashlib.sha256(text.encode()).hexdigest().startswith("c4a0034e")
    code = json.loads(MAN.read_text())["code_sha256"]
    listed = {f for part in code.values() if isinstance(part, dict) for f in part}
    assert not any("rl_ft" in f or "TR3_FT" in f for f in listed)
    assert sum(len(v) for k, v in code.items() if k != "tools_rl") == 72           # the 72 non-tools/rl files
    assert len(code["tools_rl"]) == 11


def test_tr2_and_tr3_trainer_files_are_not_imported_with_a_hook():
    for f in ("train.py", "ppo.py", "env.py", "train_tr3.py"):
        text = (ROOT / "tools/rl" / f).read_text()
        assert "rl_ft" not in text and "time_up_draw" not in text and "critic_warmup" not in text


# ------------------------------------------------------------------ 8. source scans
def test_new_files_have_no_heldout_engine_or_network_access():
    src = (ROOT / "tools/rl_ft/train_tr3_ft.py").read_text()
    assert "heldout" not in src.lower() and "--live" not in src and "h7" not in src.lower().replace("sha", "")
    mods = set()
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.ImportFrom) and n.module:
            mods.add(n.module)
        elif isinstance(n, ast.Import):
            mods.update(a.name for a in n.names)
    assert not {m for m in mods if m.split(".")[0] in {"pygame", "evaluation", "socket", "urllib", "requests", "pop"}}
    assert "agents/rl/weights" not in src
