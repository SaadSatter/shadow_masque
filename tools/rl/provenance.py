"""ML-SD1-6: per-game provenance and a content-addressed snapshot store (logging only).

Nothing here draws from an RNG, changes a reward, or touches a sampled opponent. A run with
`TrainConfig.provenance` writes, next to `log.jsonl`:

    snapshots/<sha256>.json   the actor of every pool snapshot AND the learner's actor at the
                              start of every update (the weights that played that update's games);
                              the file name is the SHA-256 of its bytes (same text as weights.json)
    snapshots.jsonl           one line per snapshot entering the pool: update, sha256, pool_size
    games.jsonl               one line per training rollout game (see `game_record`)
    provenance.json           how seeds are derived, the code commit, the replay command

`python -m tools.rl.replay <run dir>` re-creates games from these files and checks the hashes.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

SNAPSHOT_DIR = "snapshots"
FORMAT = "sm-provenance-1"
SEED_RULES = {"seed": "cfg.seed * 100003 + episode", "rng_seed": "cfg.seed * 7919 + episode",
              "start": "TRAIN_COMBOS[episode % len(TRAIN_COMBOS)] = (pair index, learner seat, learner_first)",
              "episode": "0-based index over training rollout games (16 per update by default)",
              "trace_sha256": "sha256 of the per-seat decision traces (frame, input, source, fallback_reason, "
                              "obs_sha256, legal_sha256; latency and controller names excluded)"}


def canonical_text(net: dict) -> str:
    """The exact text `ppo.export_json` writes for an actor dict."""
    return json.dumps(net, sort_keys=True, separators=(",", ":"))


def net_sha(net: dict) -> str:
    return hashlib.sha256(canonical_text(net).encode()).hexdigest()


def opponent_sha(opp: dict, cache: dict | None = None) -> str | None:
    """SHA-256 of a snapshot opponent's weights, None for a scripted opponent. `cache` maps id(net)
    to (net, sha) so a pool entry is hashed once (the net is kept so the id cannot be reused)."""
    if opp["kind"] != "snapshot":
        return None
    net = opp["net"]
    if cache is not None:
        hit = cache.get(id(net))
        if hit is not None and hit[0] is net:
            return hit[1]
    sha = net_sha(net)
    if cache is not None:
        cache[id(net)] = (net, sha)
    return sha


def trace_sha256(traces: dict) -> str:
    """Hash of the decisions both seats made. Excludes `latency_ms`, which is wall-clock."""
    keep = ("frame", "input", "source", "fallback_reason", "obs_sha256", "legal_sha256")
    flat = {seat: [[rec[k] for k in keep] for rec in recs] for seat, recs in sorted(traces.items())}
    return hashlib.sha256(json.dumps(flat, separators=(",", ":")).encode()).hexdigest()


class SnapshotStore:
    def __init__(self, out_dir) -> None:
        self.dir = Path(out_dir) / SNAPSHOT_DIR
        self.dir.mkdir(parents=True, exist_ok=True)
        self.bytes_written = 0

    def put(self, net: dict, sha: str | None = None) -> str:
        text = canonical_text(net)
        sha = sha or hashlib.sha256(text.encode()).hexdigest()
        path = self.dir / f"{sha}.json"
        if not path.exists():                                   # content addressed: write once
            tmp = path.with_suffix(".tmp")
            tmp.write_text(text)
            os.replace(tmp, path)
            self.bytes_written += len(text)
        return sha

    def path(self, sha: str) -> Path:
        return self.dir / f"{sha}.json"


def game_record(*, update: int, episode: int, plan: dict, pair_index: int, pair_id: str,
                opp_sha: str | None, learner_sha: str, max_frames, time_limit: int, ep: dict) -> dict:
    """One line of games.jsonl. `ep` is a `play_episode(..., provenance=True)` result."""
    return {"update": update, "episode": episode, "seed": plan["seed"], "rng_seed": plan["rng_seed"],
            "pair_index": pair_index, "pair_id": pair_id, "starts": [list(s) for s in plan["starts"]],
            "learner_first": bool(plan["learner_first"]), "learner_seat": plan["learner_seat"],
            "opponent_kind": plan["opponent"]["kind"], "opponent_snapshot_sha256": opp_sha,
            "learner_sha256": learner_sha, "max_frames": max_frames, "time_limit": time_limit,
            "macro_decisions": len(ep["actions"]), "seat_decisions": ep["seat_decisions"],
            "frames": ep["frames"], "outcome": ep["outcome"], "status": ep["status"],
            "final_snapshot_sha256": ep["snapshot_sha"], "trace_sha256": ep["trace_sha256"]}


class ProvenanceLog:
    """Owns the store and the two jsonl files of one run (main process only)."""

    def __init__(self, out_dir, commit: str, game_version: str) -> None:
        out = Path(out_dir)
        self.store = SnapshotStore(out)
        (out / "provenance.json").write_text(json.dumps(
            {"format": FORMAT, "commit": commit, "game_version": game_version, "derivation": SEED_RULES,
             "replay": f"python -m tools.rl.replay {out}"}, indent=1))
        self.games_f = (out / "games.jsonl").open("w")
        self.snaps_f = (out / "snapshots.jsonl").open("w")
        self.cache: dict = {}

    def learner(self, net: dict) -> str:
        return self.store.put(net)

    def snapshot_added(self, update: int, net: dict, pool_size: int) -> str:
        sha = self.store.put(net)
        self.cache[id(net)] = (net, sha)                       # the pool entry is hashed once
        self.snaps_f.write(json.dumps({"update": update, "sha256": sha, "pool_size": pool_size}) + "\n")
        self.snaps_f.flush()
        return sha

    def games(self, records) -> None:
        for r in records:
            self.games_f.write(json.dumps(r) + "\n")
        self.games_f.flush()

    def close(self) -> None:
        self.games_f.close()
        self.snaps_f.close()
