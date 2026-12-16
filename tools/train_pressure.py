"""Fine-tune pursuit against evasive and fighting rivals with costly time-ups."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import product
import json
from multiprocessing import get_context
from pathlib import Path

import numpy as np

from sm_playtest import (TR4_MELEE_SHA256, TR4_MELEE_WEIGHTS, TR4_SHA256, TR4_THROW_SHA256,
                         TR4_THROW_WEIGHTS, TR4_WEIGHTS)
from sm_pressure import PressurePursuit
from sm_tactics import ACTIONS, load_actor
from tools.evading_rival import EvadingRival
from tools.rl import env, ppo
from tools.rl.provenance import trace_sha256
from tools.rl.train import _batch
from tools.train_tactics import COMBAT_STARTS, SIZES, RolloutActor, _opponent, _policy, _rival, _run

MIX = ("evader-2", "evader-3", "evader-4", "tactics", "tactics", "snapshot",
       "snapshot", "baseline-hunter", "baseline-disarmer", "baseline-skirmisher")
EVAL_OPPONENTS = ("tactics", "evader-3", "baseline-hunter", "baseline-skirmisher")


def _throw_actor():
    return load_actor(TR4_THROW_WEIGHTS, TR4_THROW_SHA256)


def _fighter(name, snapshot=None, break_loops=True):
    if name == "snapshot":
        return PressurePursuit(_policy(TR4_WEIGHTS, TR4_SHA256, True),
                               RolloutActor(snapshot, 0, greedy=True), throw_actor=_throw_actor(),
                               break_loops=break_loops)
    if name == "tactics" or name.startswith("evader-"):
        melee = load_actor(TR4_MELEE_WEIGHTS, TR4_MELEE_SHA256)
        inner = _rival(melee, throw_actor=_throw_actor())
        return EvadingRival(inner, gap=int(name[-1])) if name.startswith("evader-") else inner
    return _opponent(name, True)


def _game(task):
    params, snapshot, name, pair, seat, first, seed, draw_reward, break_loops = task
    actor = RolloutActor(params, seed)
    learner = PressurePursuit(_policy(TR4_WEIGHTS, TR4_SHA256, True), actor, throw_actor=_throw_actor(),
                              break_loops=break_loops)
    outcome, result, metrics = _run(learner, _fighter(name, snapshot, break_loops), pair, seat, first, seed, actor, True)
    actor.credit(outcome if outcome else draw_reward)
    return actor.batch() if actor.steps else None, int(outcome), result["status"], metrics


def train(args, pool):
    args.out.mkdir(parents=True, exist_ok=False)
    rng = np.random.default_rng(args.seed)
    actor = load_actor(args.initial, args.initial_sha256)
    params = ppo.init_params(SIZES, args.seed)
    params["actor"] = [[np.array(w), np.array(b)] for w, b in actor.layers]
    snapshot = {"actor": [[w.copy(), b.copy()] for w, b in params["actor"]]}
    with (args.out / "train.jsonl").open("x") as log:
        for update in range(1, args.updates + 1):
            tasks = []
            ordered = rng.permutation(np.tile(MIX, 2))
            for i, name in enumerate(ordered):
                starts = env.TRAIN_STARTS if (i + update) % 4 == 0 else COMBAT_STARTS
                pair = starts[int(rng.integers(len(starts)))]
                tasks.append((params, snapshot, str(name), pair, "AB"[i % 2],
                              bool(rng.integers(2)), int(rng.integers(2**31)), -0.85, not args.legacy_routes))
            results = pool.map(_game, tasks, chunksize=1)
            batch = _batch([episode for episode, *_ in results if episode is not None], 0.995, 0.95)
            if batch is None:
                raise RuntimeError("PPO batch had no tactical choices")
            stats = ppo.update(params, batch, 0.00035, 0.2, 4, 128, 0.5, 0.012, args.seed + update)
            counts = Counter()
            for _, outcome, status, metrics in results:
                counts[{1: "wins", 0: "draws", -1: "losses"}[outcome]] += 1
                counts["time_ups"] += int(status == "draw:time_up")
                counts.update(metrics)
            row = {"update": update, "games": len(tasks), "choices": len(batch["a"]),
                   "fallbacks": 0, **counts, **stats}
            if update % 5 == 0 or update == args.updates:
                row["sha256"] = ppo.export_json(params, args.out / f"update-{update:03}.json", ACTIONS)
                snapshot = {"actor": [[w.copy(), b.copy()] for w, b in params["actor"]]}
            log.write(json.dumps(row) + "\n")
            log.flush()
            print(json.dumps(row), flush=True)


def _measure(task):
    path, sha, use_pressure, name, key, pair, seat, first, seed, break_loops = task
    melee = load_actor(path, sha) if path else load_actor(TR4_MELEE_WEIGHTS, TR4_MELEE_SHA256)
    if use_pressure:
        learner = PressurePursuit(_policy(TR4_WEIGHTS, TR4_SHA256, True), melee, throw_actor=_throw_actor(),
                                  break_loops=break_loops)
    else:
        learner = _rival(melee, throw_actor=_throw_actor())
    outcome, result, counts = _run(learner, _fighter(name), pair, seat, first, seed)
    return {"opponent": name, "start": key, "seat": seat, "first_slot": first, "seed": seed,
            "outcome": int(outcome), "status": result["status"], "frames": result["frames"],
            "fallbacks": 0, "trace_sha256": trace_sha256(result["traces"]), "metrics": counts}


def evaluate(args, pool):
    starts = (list(json.loads(args.starts.read_text()).items()) if args.starts
              else list(enumerate(COMBAT_STARTS)))
    opponents = args.opponents.split(",")
    tasks = [(args.weights, args.sha256, bool(args.weights or args.route_only), name, key, pair, seat, first, args.seed,
              not args.legacy_routes)
             for name, (key, pair), seat, first in product(opponents, starts, "AB", (True, False))]
    rows = pool.map(_measure, tasks, chunksize=1)
    summary = {name: Counter() for name in opponents}
    for row in rows:
        counts = summary[row["opponent"]]
        counts[{1: "wins", 0: "draws", -1: "losses"}[row["outcome"]]] += 1
        counts["time_ups"] += int(row["status"] == "draw:time_up")
        counts.update(row["metrics"])
        counts["frames"] += row["frames"]
    with args.out.open("x") as out:
        json.dump({"checkpoint": args.sha256 or TR4_MELEE_SHA256, "routes": bool(args.weights or args.route_only),
                   "summary": summary, "starts": dict(starts), "games": rows}, out, indent=2)
    print(json.dumps(summary, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    training, evaluation = modes.add_parser("train"), modes.add_parser("evaluate")
    for command in (training, evaluation):
        command.add_argument("--out", required=True, type=Path)
        command.add_argument("--seed", type=int, default=76742)
        command.add_argument("--workers", type=int, default=5)
        command.add_argument("--legacy-routes", action="store_true")
    training.add_argument("--updates", type=int, default=30)
    training.add_argument("--initial", type=Path, default=TR4_MELEE_WEIGHTS)
    training.add_argument("--initial-sha256", default=TR4_MELEE_SHA256)
    evaluation.add_argument("--weights", type=Path)
    evaluation.add_argument("--sha256")
    evaluation.add_argument("--route-only", action="store_true")
    evaluation.add_argument("--starts", type=Path)
    evaluation.add_argument("--opponents", default=",".join(EVAL_OPPONENTS))
    args = parser.parse_args()
    if args.workers < 1 or args.out.exists():
        parser.error("choose a positive worker count and an unused output path")
    if args.mode == "train" and args.updates < 1:
        parser.error("choose a positive update count")
    if args.mode == "evaluate" and bool(args.weights) != bool(args.sha256):
        parser.error("provide both a checkpoint and its SHA-256")
    with get_context("spawn").Pool(args.workers) as pool:
        (train if args.mode == "train" else evaluate)(args, pool)


if __name__ == "__main__":
    main()
