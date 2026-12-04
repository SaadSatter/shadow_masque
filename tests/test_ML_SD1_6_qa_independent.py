"""ML-SD1-6 QA: independent bounded non-learning harness (no optimiser step, no training run).
Different seed and settings from the worker's tests."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from dataclasses import asdict, fields
from pathlib import Path

import numpy as np
import pytest

from tools.rl import ppo, replay, train

ROOT = Path(__file__).resolve().parent.parent


def _cfg(tmp, name, prov=True, **kw):
    base = dict(seed=29, out_dir=tmp / name, workers=1, max_iters=6, episodes_per_iter=4, max_frames=500,
                eval_episodes=0, final_eval_seeds=0, snapshot_every=1, snapshot_prob=0.7, diagnostics=False)
    base.update(kw)
    c = train.TrainConfig(**base)
    c.provenance = prov
    return c


@pytest.fixture(scope="module")
def run(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("qa")
    mp = pytest.MonkeyPatch()

    def fake(params, batch, lr, clip, epochs, minibatch, vf, ent, seed, max_norm=0.5):
        rng = np.random.default_rng(seed * 31 + 7)
        for w, b in params["actor"]:
            w += rng.standard_normal(w.shape) * 0.11
            b += rng.standard_normal(b.shape) * 0.03
        return {"loss": 0.0}
    mp.setattr(ppo, "update", fake)
    try:
        train.train(_cfg(tmp, "on"))
        train.train(_cfg(tmp, "off", prov=False))
    finally:
        mp.undo()
    return tmp


def _rows(d):
    rows = [json.loads(l) for l in (d / "log.jsonl").read_text().splitlines()]
    for r in rows:
        r.pop("elapsed_s")
    return rows


def _snap_game(d):
    return next(g for g in replay.read_games(d) if g["opponent_kind"] == "snapshot")


def test_on_off_identical_rows_and_weights(run):
    assert _rows(run / "on") == _rows(run / "off")
    assert (run / "on" / "weights.json").read_bytes() == (run / "off" / "weights.json").read_bytes()
    assert not (run / "off" / "games.jsonl").exists() and not (run / "off" / "snapshots").exists()


def test_config_shape_unchanged_and_toggle_is_per_instance():
    assert "provenance" not in {f.name for f in fields(train.TrainConfig)}
    assert "provenance" not in asdict(train.TrainConfig())
    b = train.TrainConfig()
    b.provenance = False
    assert train.TrainConfig().provenance is True


def test_games_cover_snapshots_and_all_replay(run):
    games = replay.read_games(run / "on")
    assert len(games) == 24
    snap = [g for g in games if g["opponent_kind"] == "snapshot"]
    assert len(snap) >= 3
    bad = [(g["episode"], replay.replay_game(run / "on", g)["mismatch"]) for g in games[:12] + snap]
    assert all(not m for _, m in bad), bad


def test_cli_replay_10_of_10_and_snapshot_only(run):
    r = subprocess.run([sys.executable, "-m", "tools.rl.replay", str(run / "on"), "--n", "10"],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0 and "10 of 10 replayed" in r.stdout, r.stdout + r.stderr
    r = subprocess.run([sys.executable, "-m", "tools.rl.replay", str(run / "on"), "--n", "10", "--only-snapshot"],
                       cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_snapshot_files_content_addressed(run):
    files = list((run / "on" / "snapshots").glob("*.json"))
    assert files
    for f in files:
        assert hashlib.sha256(f.read_bytes()).hexdigest() == f.stem
    shas = {json.loads(l)["sha256"] for l in (run / "on" / "snapshots.jsonl").read_text().splitlines()}
    assert shas <= {f.stem for f in files}


def test_tamper_edited_snapshot_detected(run, tmp_path):
    d = tmp_path / "t1"
    shutil.copytree(run / "on", d)
    g = _snap_game(d)
    p = d / "snapshots" / f"{g['opponent_snapshot_sha256']}.json"
    net = json.loads(p.read_text())
    net["layers"][0]["w"][0][0] += 0.5
    p.write_text(json.dumps(net, sort_keys=True, separators=(",", ":")))
    r = replay.replay_game(d, g)
    assert not r["ok"] and "snapshot_file_sha256" in r["mismatch"]
    q = d / "snapshots" / f"{g['learner_sha256']}.json"
    q.write_bytes(q.read_bytes() + b" ")
    assert "snapshot_file_sha256" in replay.replay_game(d, g)["mismatch"]


def test_tamper_missing_snapshot_detected(run, tmp_path):
    d = tmp_path / "t2"
    shutil.copytree(run / "on", d)
    g = _snap_game(d)
    (d / "snapshots" / f"{g['opponent_snapshot_sha256']}.json").unlink()
    r = replay.replay_game(d, g)
    assert not r["ok"] and "snapshot_file_missing" in r["mismatch"]
    assert replay.main([str(d), "--n", "50"]) != 0


@pytest.mark.parametrize("field,val", [("rng_seed", 99999), ("learner_first", None),
                                       ("trace_sha256", "0" * 64), ("frames", 1), ("outcome", "x"),
                                       ("final_snapshot_sha256", "0" * 64),
                                       ("seat_decisions", {"A": 1, "B": 1})])
def test_tamper_edited_games_row_detected(run, field, val):
    g = dict(_snap_game(run / "on"))
    g[field] = (not g[field]) if field == "learner_first" else val
    assert not replay.replay_game(run / "on", g)["ok"], field


def test_swapped_opponent_sha_detected(run):
    snaps = [g for g in replay.read_games(run / "on") if g["opponent_kind"] == "snapshot"]
    g = dict(snaps[0])
    other = next((x["opponent_snapshot_sha256"] for x in snaps
                  if x["opponent_snapshot_sha256"] != g["opponent_snapshot_sha256"]), None)
    assert other, "need two distinct opponent snapshots"
    g["opponent_snapshot_sha256"] = other
    assert not replay.replay_game(run / "on", g)["ok"]


@pytest.mark.xfail(strict=True, reason="QA-1 (minor): the logged engine `seed` has no effect on the replayed trace")
def test_tamper_edited_seed_detected(run):
    games = replay.read_games(run / "on")
    undetected = [g["episode"] for g in games if replay.replay_game(run / "on", dict(g, seed=g["seed"] + 1))["ok"]]
    assert not undetected
