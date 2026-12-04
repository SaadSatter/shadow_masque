"""ML-SD1-6 Gate 2 (evaluation): bounded NON-LEARNING checks. No optimiser step (update stubbed
with a seeded perturbation), no training run, no H7, no held-out read."""
from __future__ import annotations

import json

import numpy as np
import pytest

from tools.rl import env, ppo, replay, train


def _cfg(tmp, name, **kw):
    base = dict(seed=53, out_dir=tmp / name, workers=2, max_iters=3, episodes_per_iter=4, max_frames=600,
                eval_episodes=0, final_eval_seeds=0, snapshot_every=1, snapshot_prob=0.7, diagnostics=True)
    base.update(kw)
    return train.TrainConfig(**base)


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("evalsd16")
    mp = pytest.MonkeyPatch()

    def fake(params, batch, lr, clip, epochs, minibatch, vf, ent, seed, max_norm=0.5):
        rng = np.random.default_rng(seed * 31 + 3)
        for w, b in params["actor"]:
            w += rng.standard_normal(w.shape) * 0.09
            b += rng.standard_normal(b.shape) * 0.02
        return {"loss": 0.0}
    mp.setattr(ppo, "update", fake)
    try:
        train.train(_cfg(tmp, "w2", workers=2))
        train.train(_cfg(tmp, "w1", workers=1))
    finally:
        mp.undo()
    return tmp


def test_workers_2_games_replay_and_match_workers_1(runs):
    g2, g1 = replay.read_games(runs / "w2"), replay.read_games(runs / "w1")
    assert len(g2) == 12
    bad = [(g["episode"], replay.replay_game(runs / "w2", g)["mismatch"]) for g in g2]
    assert all(not m for _, m in bad), bad
    key = lambda g: (g["update"], g["episode"], g["trace_sha256"], g["final_snapshot_sha256"], g["learner_sha256"])
    assert [key(g) for g in g2] == [key(g) for g in g1]
    assert any(g["opponent_kind"] == "snapshot" for g in g2)


def test_replay_with_diagnostics_keeps_the_trace_and_exposes_sighting(runs):
    """The SD-1 blind spot needs 'was the rival sighted, how long did the learner stay put'. games.jsonl
    does not store it; a replay with the probe on can, with the same trace hash."""
    d_ = runs / "w2"
    for g in replay.read_games(d_):
        learner = replay._load(d_, g["learner_sha256"], [])
        opp = (env.snapshot_opponent(replay._load(d_, g["opponent_snapshot_sha256"], []))
               if g["opponent_kind"] == "snapshot" else env.baseline_opponent())
        ep = env.play_episode(
            replay.params_from_net(learner), opp, tuple(tuple(s) for s in g["starts"]), g["seed"],
            g["learner_seat"], g["rng_seed"], max_frames=g["max_frames"], learner_first=g["learner_first"],
            reward=env.RewardConfig(shaping=False), greedy=False, time_limit=g["time_limit"], diagnostics=True)
        assert ep["trace_sha256"] == g["trace_sha256"]
        assert {"first_rival_sight_decision", "max_same_position_run", "rival_in_view_decisions"} <= set(ep["diag"])


def test_games_rows_carry_no_diag_and_there_is_no_eval_log(runs):
    g = replay.read_games(runs / "w2")[0]
    assert "diag" not in g
    assert not list((runs / "w2").glob("*eval*games*"))
    assert "provenance" not in json.loads((runs / "w2" / "config.json").read_text())
