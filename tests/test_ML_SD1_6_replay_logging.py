"""ML-SD1-6: reproducible self-play logging. Written before the code.

No optimiser step is ever taken: `ppo.update` is replaced by a deterministic perturbation stub
(it moves the weights so snapshots differ, it learns nothing). Games are short (`max_frames`) and
run in-process (workers=1)."""
from __future__ import annotations

import hashlib
import json

import numpy as np
import pytest

from tools.rl import ppo, provenance, replay, train


@pytest.fixture
def stub_update(monkeypatch):
    def fake(params, batch, lr, clip, epochs, minibatch, vf, ent, seed, max_norm=0.5):
        rng = np.random.default_rng(seed + 12345)
        for w, b in params["actor"]:
            w += rng.standard_normal(w.shape) * 0.05
        return {"loss": 0.0}
    monkeypatch.setattr(ppo, "update", fake)


def _cfg(tmp_path, name, **kw):
    base = dict(seed=3, out_dir=tmp_path / name, workers=1, max_iters=4, episodes_per_iter=4,
                max_frames=240, eval_episodes=0, final_eval_seeds=0, snapshot_every=1,
                snapshot_prob=1.0, diagnostics=False)
    prov = kw.pop("provenance", True)
    base.update(kw)
    cfg = train.TrainConfig(**base)
    cfg.provenance = prov
    return cfg


def _rows(out):
    rows = [json.loads(l) for l in (out / "log.jsonl").read_text().splitlines()]
    for r in rows:
        r.pop("elapsed_s")
    return rows


def _games(out):
    return [json.loads(l) for l in (out / "games.jsonl").read_text().splitlines()]


def test_logging_on_equals_sealed_behaviour(tmp_path, stub_update, monkeypatch):
    states = {}
    real = train._plan

    def spy(cfg, pool, rng, episodes, rng2=None):
        out = real(cfg, pool, rng, episodes, rng2)
        states.setdefault(str(cfg.out_dir), []).append(
            (json.dumps(rng.bit_generator.state, default=str),
             [(p["starts"], p["seed"], p["opponent"]["kind"], p["rng_seed"]) for p in out[0]]))
        return out
    monkeypatch.setattr(train, "_plan", spy)
    off = train.train(_cfg(tmp_path, "off", provenance=False))
    on = train.train(_cfg(tmp_path, "on", provenance=True))
    assert states[str(tmp_path / "off")] == states[str(tmp_path / "on")]       # RNG stream and plan
    assert _rows(tmp_path / "off") == _rows(tmp_path / "on")                    # every logged metric
    assert off["weights_sha256"] == on["weights_sha256"]
    assert (tmp_path / "off" / "weights.json").read_bytes() == (tmp_path / "on" / "weights.json").read_bytes()
    assert not (tmp_path / "off" / "games.jsonl").exists()
    assert not (tmp_path / "off" / "snapshots").exists()
    assert (tmp_path / "on" / "games.jsonl").exists()


def test_provenance_does_not_touch_the_sampling_stream_over_1000_draws():
    cfg = train.TrainConfig(seed=5)
    outs = []
    for log in (False, True):
        rng = np.random.default_rng(cfg.seed)
        pool, episodes, seq = [], 0, []
        for u in range(1, 71):                       # 70 updates x 16 = 1120 draws
            plans, mix = train.plan_opponents(cfg, pool, rng, episodes)
            if log:
                for p in plans:
                    provenance.opponent_sha(p["opponent"])      # must not consume rng
            seq.append((plans, mix, json.dumps(rng.bit_generator.state, default=str)))
            episodes += 16
            if u % 5 == 0:
                pool.append(ppo.actor_dict(ppo.init_params((4, 4, 3), u)))
        outs.append(seq)
    assert outs[0] == outs[1]
    assert sum(len(s[0]) for s in outs[0]) >= 1000


def test_snapshot_store_is_content_addressed(tmp_path, stub_update):
    out = tmp_path / "run"
    train.train(_cfg(tmp_path, "run"))
    files = sorted((out / "snapshots").glob("*.json"))
    assert files
    for f in files:
        assert hashlib.sha256(f.read_bytes()).hexdigest() == f.stem
    events = [json.loads(l) for l in (out / "snapshots.jsonl").read_text().splitlines()]
    assert [e["update"] for e in events] == [1, 2, 3, 4]                       # snapshot_every=1
    for e in events:
        assert (out / "snapshots" / f"{e['sha256']}.json").exists()
    # the last pool snapshot is the exported weights
    assert events[-1]["sha256"] == json.loads((out / "summary.json").read_text())["weights_sha256"]


def test_every_training_game_has_a_complete_record(tmp_path, stub_update):
    out = tmp_path / "run"
    train.train(_cfg(tmp_path, "run"))
    games = _games(out)
    assert len(games) == 16
    need = {"update", "episode", "seed", "rng_seed", "pair_id", "starts", "learner_first", "learner_seat",
            "opponent_kind", "opponent_snapshot_sha256", "learner_sha256", "max_frames", "time_limit",
            "macro_decisions", "seat_decisions", "frames", "outcome", "final_snapshot_sha256", "trace_sha256"}
    for g in games:
        assert need <= set(g)
        assert g["seed"] == 3 * 100003 + g["episode"] and g["rng_seed"] == 3 * 7919 + g["episode"]
        assert (g["opponent_kind"] == "snapshot") == (g["opponent_snapshot_sha256"] is not None)
        assert (out / "snapshots" / f"{g['learner_sha256']}.json").exists()
    assert {g["opponent_kind"] for g in games} == {"baseline", "snapshot"}
    assert [g["update"] for g in games[:4]] == [1] * 4 and games[0]["opponent_kind"] == "baseline"


def test_10_of_10_logged_games_replay_to_the_same_trace_hash(tmp_path, stub_update):
    out = tmp_path / "run"
    train.train(_cfg(tmp_path, "run"))
    games = _games(out)
    pick = [g for g in games if g["opponent_kind"] == "baseline"][:3] + \
           [g for g in games if g["opponent_kind"] == "snapshot"][:7]
    assert len(pick) == 10
    res = [replay.replay_game(out, g) for g in pick]
    assert all(r["ok"] for r in res), res


def test_replay_reports_a_tampered_snapshot_and_a_wrong_hash(tmp_path, stub_update):
    out = tmp_path / "run"
    train.train(_cfg(tmp_path, "run"))
    g = next(x for x in _games(out) if x["opponent_kind"] == "snapshot")
    r = replay.replay_game(out, dict(g, trace_sha256="0" * 64))
    assert not r["ok"] and "trace_sha256" in r["mismatch"]
    f = out / "snapshots" / f"{g['opponent_snapshot_sha256']}.json"
    f.write_text(f.read_text().replace("0.", "1.", 1))
    r = replay.replay_game(out, g)
    assert not r["ok"] and "snapshot_file_sha256" in r["mismatch"]


def test_specialist_and_substituted_opponents_are_logged(tmp_path, stub_update):
    cfg = _cfg(tmp_path, "mix", max_iters=2,
               opponent_mix=(("baseline-disguise", 0.5), ("snapshot", 0.5)))
    train.train(cfg)
    games = _games(tmp_path / "mix")
    assert {g["opponent_kind"] for g in games} <= {"baseline", "baseline-disguise", "snapshot"}
    for g in games[:3]:
        assert replay.replay_game(tmp_path / "mix", g)["ok"]


def test_default_config_logs_provenance():
    from dataclasses import asdict
    assert train.TrainConfig().provenance is True
    assert "provenance" not in asdict(train.TrainConfig())          # sealed config shape
