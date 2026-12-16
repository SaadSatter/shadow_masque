"""Learn throw timing from paired Monte Carlo duels against the same opponent."""

from __future__ import annotations

import argparse
from itertools import product
import json
from multiprocessing import get_context
from pathlib import Path

import numpy as np

from sm_playtest import TR4_SHA256, TR4_WEIGHTS
from sm_tactics import ACTIONS, FEATURES, TacticalPursuit, load_actor
from tools.rl import ppo
from tools.train_tactics import COMBAT_STARTS, _opponent, _policy, _rival, _run


class FirstOpportunity:
    def __init__(self, take):
        self.take = take
        self.features = None

    def act(self, features, mask):
        if self.features is not None:
            return 0
        self.features = features
        return len(ACTIONS) - 1 if self.take else 0


def _pair(task):
    melee_path, melee_sha, name, start, seat, first, seed = task
    melee = load_actor(melee_path, melee_sha)
    results = []
    for take in (False, True):
        option = FirstOpportunity(take)
        player = TacticalPursuit(_policy(TR4_WEIGHTS, TR4_SHA256, True), melee, throw_actor=option)
        rival = _rival() if name == "current" else _opponent(name, True)
        outcome, result, metrics = _run(player, rival, COMBAT_STARTS[start], seat, first, seed)
        results.append({"outcome": outcome, "combat": metrics, "features": option.features,
                        "frames": result["frames"]})
    decline, take = results
    if decline["features"] != take["features"]:
        raise RuntimeError("paired duels diverged before the first throw opportunity")
    return {"opponent": name, "start": start, "seat": seat, "first": first,
            "seed": seed, "decline": decline, "take": take}


def train(args):
    opponents = ("current", "baseline-hunter", "baseline-skirmisher", "baseline-disarmer")
    tasks = [(args.melee, args.sha256, name, start, seat, first, seed)
             for name, start, seat, first, seed in product(opponents, range(len(COMBAT_STARTS)),
                                                           "AB", (True, False), (802771, 924511))]
    args.out.mkdir(parents=True, exist_ok=False)
    with get_context("spawn").Pool(args.workers) as pool:
        rows = pool.map(_pair, tasks, chunksize=1)
    features, returns = [], []
    for row in rows:
        decline, take = row["decline"], row["take"]
        if decline["features"] is None:
            continue
        # Terminal advantage dominates. Break ties using net damage and
        # whether the player was able to rearm after a throw.
        def utility(result):
            stats = result["combat"]
            return (result["outcome"] + 0.08 * stats.get("combat_damage", 0)
                    - 0.08 * stats.get("damage_taken", 0)
                    - 0.12 * (stats.get("throws", 0) - stats.get("rearmed", 0)))
        features.append(decline["features"])
        returns.append(utility(take) - utility(decline))

    x = np.column_stack((np.array(features), np.ones(len(features))))
    reg = np.eye(FEATURES + 1) * 1.5
    reg[-1, -1] = 0.01
    coefficients = np.linalg.solve(x.T @ x + reg, x.T @ np.array(returns))
    model = ppo.init_params((FEATURES, len(ACTIONS)), 0)
    weights, bias = model["actor"][0]
    weights.fill(0.0)
    bias.fill(0.0)
    weights[:, -1] = coefficients[:-1]
    bias[-1] = coefficients[-1] - args.margin
    digest = ppo.export_json(model, args.out / "throw.json", ACTIONS)
    with (args.out / "comparison.json").open("x") as out:
        json.dump({"melee_sha256": args.sha256, "throw_sha256": digest, "margin": args.margin,
                   "comparisons": len(rows), "opportunities": len(features),
                   "positive_returns": sum(v > 0 for v in returns), "games": rows}, out)
    print("paired engagements", len(rows), "throw opportunities", len(features),
          "positive returns", sum(v > 0 for v in returns),
          "selected throws", int((x @ coefficients > args.margin).sum()), "sha256", digest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--melee", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--margin", type=float, default=0.10)
    train(parser.parse_args())


if __name__ == "__main__":
    main()
