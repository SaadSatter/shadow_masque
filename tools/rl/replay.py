"""ML-SD1-6: re-create logged training games from `games.jsonl` and the snapshot store.

    python -m tools.rl.replay <run dir> [--n 10] [--update U --episode E] [--only-snapshot]

Each replay re-hashes the stored weights files it uses (a file whose bytes do not hash to its name
is reported, not played), re-runs the game with the logged seed, start, seat, opponent and learner
weights, and compares `trace_sha256`, `final_snapshot_sha256`, `frames`, `outcome` and the decision
counts with the log. No optimiser step, no RNG of its own: only the logged seeds are used.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

from tools.rl import env
from tools.rl import provenance as prov


def _load(out: Path, sha: str, mismatch: list):
    path = out / prov.SNAPSHOT_DIR / f"{sha}.json"
    if not path.exists():
        mismatch.append("snapshot_file_missing")
        return None
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != sha:
        mismatch.append("snapshot_file_sha256")
        return None
    return json.loads(data)


def params_from_net(net: dict) -> dict:
    """Trainer-style params from a stored actor. The critic only produces the recorded value, never an
    action, so a zero critic gives the same trace."""
    sizes = tuple(net["sizes"])
    actor = [[np.array(l["w"], dtype=float), np.array(l["b"], dtype=float)] for l in net["layers"]]
    csizes = sizes[:-1] + (1,)
    critic = [[np.zeros((a, b)), np.zeros(b)] for a, b in zip(csizes, csizes[1:])]
    return {"sizes": sizes, "actor": actor, "critic": critic}


def replay_game(run_dir, rec: dict) -> dict:
    """Replay one games.jsonl record. Returns {"ok", "mismatch": [field...], "got": {...}}."""
    out = Path(run_dir)
    mismatch: list = []
    learner = _load(out, rec["learner_sha256"], mismatch)
    if rec["opponent_kind"] == "snapshot":
        net = _load(out, rec["opponent_snapshot_sha256"], mismatch)
        opponent = env.snapshot_opponent(net) if net is not None else None
    elif rec["opponent_kind"] == "baseline":
        opponent = env.baseline_opponent()
    else:
        opponent = env.specialist_opponent(rec["opponent_kind"])
    if learner is None or opponent is None:
        return {"ok": False, "mismatch": mismatch, "got": {}}
    ep = env.play_episode(
        params_from_net(learner), opponent, tuple(tuple(s) for s in rec["starts"]), rec["seed"],
        rec["learner_seat"], rec["rng_seed"], max_frames=rec["max_frames"],
        learner_first=rec["learner_first"], reward=env.RewardConfig(shaping=False), greedy=False,
        time_limit=rec["time_limit"], diagnostics=False)
    got = {"trace_sha256": ep["trace_sha256"], "final_snapshot_sha256": ep["snapshot_sha"],
           "frames": ep["frames"], "outcome": ep["outcome"], "macro_decisions": len(ep["actions"]),
           "seat_decisions": ep["seat_decisions"]}
    mismatch += [k for k, v in got.items() if rec[k] != v]
    return {"ok": not mismatch, "mismatch": mismatch, "got": got}


def read_games(run_dir) -> list:
    return [json.loads(l) for l in (Path(run_dir) / "games.jsonl").read_text().splitlines() if l.strip()]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--n", type=int, default=10, help="replay the first N matching games")
    ap.add_argument("--update", type=int)
    ap.add_argument("--episode", type=int)
    ap.add_argument("--only-snapshot", action="store_true")
    a = ap.parse_args(argv)
    games = read_games(a.run_dir)
    if a.update is not None:
        games = [g for g in games if g["update"] == a.update]
    if a.episode is not None:
        games = [g for g in games if g["episode"] == a.episode]
    if a.only_snapshot:
        games = [g for g in games if g["opponent_kind"] == "snapshot"]
    games = games[:a.n]
    ok = 0
    for g in games:
        r = replay_game(a.run_dir, g)
        ok += r["ok"]
        print(json.dumps({"update": g["update"], "episode": g["episode"], "opponent": g["opponent_kind"],
                          "ok": r["ok"], "mismatch": r["mismatch"], "trace_sha256": g["trace_sha256"]}))
    print(f"{ok} of {len(games)} replayed to the logged hashes")
    return 0 if games and ok == len(games) else 1


if __name__ == "__main__":
    sys.exit(main())
