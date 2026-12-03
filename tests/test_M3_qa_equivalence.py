"""M3 QA (independent): logging-only claim. Own harness, own digests (not the ML agent's).

No learning: `ppo.update` is replaced by a recorder that hashes its whole input (batch, hyper
parameters, per-update seed, live params). Hashes cover every task (all keys except the new
`diagnostics` flag), every episode field that existed before M3, and the trainer's RNG draws
(opponent and snapshot choice are visible in each task's opponent dict).
GOLDEN values were produced by running this very file on aa2c0dd (no M3 code)."""
from __future__ import annotations

import hashlib
import json
import pickle

import numpy as np
import pytest

from tools.rl import env, ppo, train

OLD_EP_KEYS = ("features", "masks", "actions", "logps", "values", "rewards", "terminal", "outcome",
               "status", "frames", "snapshot_sha", "learner_seat", "fallbacks", "policy_errors",
               "opponent")


def _h(obj) -> str:
    return hashlib.sha256(pickle.dumps(obj, protocol=4)).hexdigest()


def _norm(x):
    if isinstance(x, np.ndarray):
        return ("nd", x.dtype.str, x.shape, x.tobytes())
    if isinstance(x, dict):
        return tuple((k, _norm(v)) for k, v in sorted(x.items(), key=lambda kv: str(kv[0])))
    if isinstance(x, (list, tuple)):
        return tuple(_norm(v) for v in x)
    return x


def run_harness(tmp, monkeypatch, **over):
    seen, upd = [], []
    real_run = train._run

    def rec(task):
        ep = real_run(task)
        t = {k: v for k, v in task.items() if k != "diagnostics"}
        seen.append((bool(task.get("greedy")), _h(_norm(t)), _h(_norm({k: ep[k] for k in OLD_EP_KEYS}))))
        return ep

    def fake_update(params, batch, lr, clip, epochs, mb, vf, ent, seed):
        upd.append(_h(_norm([batch, lr, clip, epochs, mb, vf, ent, seed, params])))
        return {}

    monkeypatch.setattr(train, "_run", rec)
    monkeypatch.setattr(ppo, "update", fake_update)
    cfg = dict(seed=3, total_seconds=300, episodes_per_iter=5, workers=1, max_iters=4, max_frames=300,
               out_dir=tmp, hidden=(8, 8), eval_episodes=3, snapshot_every=1, final_eval_seeds=0)
    cfg.update(over)
    summary = train.train(train.TrainConfig(**cfg))
    rows = [json.loads(l) for l in (tmp / "log.jsonl").read_text().splitlines()]
    old_rows = [{k: v for k, v in r.items() if k not in ("elapsed_s", "diag")} for r in rows]
    return {"train": _h([t for g, *t in seen if not g]), "greedy": _h([t for g, *t in seen if g]),
            "updates": _h(upd), "rows": _h(old_rows), "n_greedy": sum(g for g, *_ in seen),
            "summary_keys": sorted(summary)}


GOLDEN = {"train": "cdfe4339f0a4df6aabe8babc2928c8a459a33cb3cdac6152733ecd954bea62fa", "greedy": "7b1660ace3e3073e8bda9058fa32f60d2f8ceefeef40fafda09ae7e9eefac9f5", "updates": "dea23b90cee03ef40e14f51b4a619bee494eda32941303bf1324429d1816b099", "rows": "3414462daa6094aec592d40004cee20e86dca934ca43edef1b0c6a1257cfe849"}


def _cmp(res, keys=("train", "greedy", "updates", "rows")):
    for k in keys:
        assert res[k] == GOLDEN[k], k


def test_default_matches_aa2c0dd(tmp_path, monkeypatch):
    _cmp(run_harness(tmp_path, monkeypatch))


@pytest.mark.skipif(not hasattr(train.TrainConfig, "diagnostics"), reason="pre-M3 code")
def test_diagnostics_off_matches_aa2c0dd(tmp_path, monkeypatch):
    _cmp(run_harness(tmp_path, monkeypatch, diagnostics=False))


@pytest.mark.skipif(not hasattr(train.TrainConfig, "broad_eval_every"), reason="pre-M3 code")
def test_broad_eval_on_leaves_training_stream_and_optimiser_inputs_identical(tmp_path, monkeypatch):
    r = run_harness(tmp_path, monkeypatch, broad_eval_every=2, broad_eval_seeds=1)
    _cmp(r, ("train", "updates", "rows"))          # old log keys equal (no broad errors expected)
    assert r["n_greedy"] == 4 * 3 + 2 * 64         # per-update eval plus 2 broad passes of 64


@pytest.mark.skipif(not hasattr(train.TrainConfig, "diagnostics"), reason="pre-M3 code")
def test_play_episode_old_fields_identical_with_and_without_diagnostics():
    params = ppo.init_params((train.N_FEATURES, 8, 8, len(train.MACRO_SLOTS)), seed=2)
    for i, (pair, seat, first) in enumerate(env.TRAIN_COMBOS[:64:9]):
        for greedy in (False, True):
            kw = dict(params=params, opponent=env.baseline_opponent(), starts=env.TRAIN_STARTS[pair],
                      seed=40 + i, learner_seat=seat, rng_seed=7 + i, max_frames=240,
                      learner_first=first, greedy=greedy)
            a, b = env.play_episode(**kw), env.play_episode(**kw, diagnostics=False)
            assert _h(_norm({k: a[k] for k in OLD_EP_KEYS})) == _h(_norm({k: b[k] for k in OLD_EP_KEYS}))
