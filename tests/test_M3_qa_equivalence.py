"""M3 QA (independent): logging-only claim. Own harness, own digests (not the ML agent's).

No learning: `ppo.update` is replaced by a recorder that hashes its whole input (batch, hyper
parameters, per-update seed, live params). Hashes cover every task (all keys except the new
`diagnostics` flag), every episode field that existed before M3, and the trainer's RNG draws
(opponent and snapshot choice are visible in each task's opponent dict).
GOLDEN values were produced by running this very file on aa2c0dd (no M3 code). CI-T-c1: network
floats (logps, values, adv, ret, params, log-row floats) are rounded to 6 decimals via
`_m3_portable`; every discrete field stays bit-exact, so the goldens hold across platforms."""
from __future__ import annotations

import hashlib
import json
import pickle

import numpy as np
import pytest
from _m3_portable import canon, round_floats

from tools.rl import env, ppo, train

OLD_EP_KEYS = ("features", "masks", "actions", "logps", "values", "rewards", "terminal", "outcome",
               "status", "frames", "snapshot_sha", "learner_seat", "fallbacks", "policy_errors",
               "opponent")


def _h(obj) -> str:
    return hashlib.sha256(pickle.dumps(obj, protocol=4)).hexdigest()


def _norm(x):
    # Discrete fields bit-exact, network floats rounded (see _m3_portable); CI-T-c1.
    return canon(x)


def run_harness(tmp, monkeypatch, **over):
    seen, upd = [], []
    real_run = train._run

    def rec(task):
        ep = real_run(task)
        t = {k: v for k, v in task.items() if k != "diagnostics"}
        seen.append((bool(task.get("greedy")), _h(_norm(t)), _h(_norm({k: ep[k] for k in OLD_EP_KEYS}))))
        return ep

    def fake_update(params, batch, lr, clip, epochs, mb, vf, ent, seed):
        upd.append(_h(_norm([batch, lr, clip, epochs, mb, vf, ent, seed, {"params": params}])))
        return {}

    monkeypatch.setattr(train, "_run", rec)
    monkeypatch.setattr(ppo, "update", fake_update)
    cfg = dict(seed=3, total_seconds=300, episodes_per_iter=5, workers=1, max_iters=4, max_frames=300,
               out_dir=tmp, hidden=(8, 8), eval_episodes=3, snapshot_every=1, final_eval_seeds=0)
    cfg.update(over)
    summary = train.train(train.TrainConfig(**cfg))
    rows = [json.loads(l) for l in (tmp / "log.jsonl").read_text().splitlines()]
    old_rows = [round_floats({k: v for k, v in r.items() if k not in ("elapsed_s", "diag")}) for r in rows]
    return {"train": _h([t for g, *t in seen if not g]), "greedy": _h([t for g, *t in seen if g]),
            "updates": _h(upd), "rows": _h(old_rows), "n_greedy": sum(g for g, *_ in seen),
            "summary_keys": sorted(summary)}


# PT-5-impl (R-V-PT5, decision #266 D4): "train" and "updates" regenerated at 9f13b87 because the
# seeded 300-frame training episodes cross a gate that bars mid-move; no rule is asserted here.
# "greedy" and "rows" are unchanged. Historical values, at aa2c0dd:
#   "train":   8686a987cef166f441802c32c2dc673c4187825dda0a7560e14062e0cf39eb64
#   "updates": 09b0eac564fe9efc32c7dc1f3a7df1cb8d37554f703763c7ee235ed1eb567ae1
# PT-6-impl (R-V-PT6a to c, decision #266 D4): all four digests regenerated at the PT-6 commit
# because the seeded 300-frame training episodes include spike deaths and shorter games; no rule is
# asserted here. Historical values, at 9f13b87 (PT-5) for train and updates, at aa2c0dd for the rest:
#   "greedy":  2bc2b8e28fecc33a40bed8a49dc1cc4af894368370b34ce2638eb651ab1a84d6
#   "rows":    57710421db05c0af988b6448f15aeef76bbe872c7b1808a5cb99f56b820d5fc7
#   "train" (9f13b87):   f40a1a96ed96b626ef6f0b5e8c3457c74289ccfb1a2b5f0c316ad53bfc80b94d
#   "updates" (9f13b87): e10cc9bf1d8b28c88efc933569722e1d1d67b0f9b999c9c659af6177c7b7f560
# PT-7-p1-impl (R-V12, R-V-PT7a, decision #266 D4): "train", "updates" and "rows" regenerated at the
# PT-7 part 1 engine commit because the seeded 300-frame training episodes include knockdowns that
# are now protected and a kick or sweep that now rolls; "greedy" is unchanged. No rule is asserted
# here. Historical values, at the PT-6 merge (be6afaf):
#   "train":   2282069f6a24d16bcf91951bae7baf72d75af9291f2c61b47439a297e5758d63
#   "updates": bcbffcdafc8320c5cc4b71b92a33e774312e377536e316600b7435a37ed8e853
#   "rows":    856ca6857d91d767960c5227a170e87216630c7e8c4e0c7033bf40b0a1408d0f
# PT-7-p2-impl (R-V16 two hearts, #264.3, #266 D4): "train", "updates" and "rows" regenerated at the
# PT-7 part 2 engine commit because the seeded 300-frame episodes now include a guard hit that does
# not down the guard; "greedy" is unchanged. No rule is asserted here. Historical values, at PT-7 p1
# (e94b5d0):
#   "train":   a22a9c413fadef2697b1417049d1d35445ec01766ac2dc66198ad4cd7d388503
#   "updates": d72995c3748c9727ad4544c2b8d7f489bbb7bf9e71e040187712a33255353d30
#   "rows":    e8e6d23e447145732fc6cce93ce904f2053dbe24fc13f8e288e4ef767e304500
GOLDEN = {"train": "c82a06998f85e25a9414a0669f70052e8c29b067bd8ba2d8eab51b9c6964a77a", "greedy": "6c3ee5fbeb66846d2f58df70e1de48be2015f1ef5c9140e63e92e17c22b474cb", "updates": "c77074920bbccc2597d8296231b5c314be3a453d798580924b4a79e7d26e1db9", "rows": "a73faeb33f26330155fac9255c34bf4a191ec6d961dda94672c12efb59d82675"}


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
