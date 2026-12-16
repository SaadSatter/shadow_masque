"""Train and measure TR-4's tactical PPO policy on the authoritative duel engine."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import product
import json
from multiprocessing import get_context
from pathlib import Path

import numpy as np

from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusRunner
from sm_playtest import TR4_SHA256, TR4_WEIGHTS
from sm_tactics import ACTIONS, FEATURES, TacticalPursuit, load_actor
from sm_tr4 import Pursuit
from tools.rl import env, ppo
from tools.rl.provenance import trace_sha256
from tools.rl.train import _batch
from tools.train_tr4 import EXTENDED_OPPONENTS, _opponent, _policy

SIZES = (FEATURES, 32, 32, len(ACTIONS))
# Supported arena cells on ordinary floors, near gaps, and across spikes.
COMBAT_STARTS = (
    ((1, 0, 2, 1), (1, 0, 6, -1)),
    ((1, 2, 2, 1), (1, 2, 6, -1)),
    ((2, 0, 3, 1), (2, 0, 7, -1)),
    ((2, 2, 1, 1), (2, 2, 3, -1)),
    ((3, 0, 3, 1), (3, 0, 6, -1)),
    ((3, 2, 4, 1), (3, 2, 8, -1)),
    ((4, 2, 4, 1), (4, 2, 8, -1)),
    ((5, 2, 1, 1), (5, 2, 5, -1)),
    ((6, 0, 2, 1), (6, 0, 6, -1)),
    ((6, 2, 5, 1), (6, 2, 9, -1)),
)
TRAIN_OPPONENTS = ("current", "snapshot", "baseline-hunter", "baseline-skirmisher",
                   "baseline-disarmer", "baseline-weapon-spk4", "tr3")


class RolloutActor:
    def __init__(self, params, seed, greedy=False):
        self.params = params
        self.rng = np.random.default_rng(seed)
        self.greedy = greedy
        self.steps = []

    def act(self, observation, legal):
        x, mask = np.array(observation), np.array(legal)
        logits = ppo.actor_logits(self.params, x[None])
        if self.greedy:
            return int(np.argmax(np.where(mask, logits[0], -np.inf)))
        logps = ppo._masked_log_softmax(logits, mask[None])[0]
        probs = np.exp(logps) * mask
        chosen = int(self.rng.choice(len(mask), p=probs / probs.sum()))
        value = float(ppo.critic_value(self.params, x[None])[0])
        self.steps.append((x, mask, chosen, logps[chosen], value, 0.0))
        return chosen

    def credit(self, reward):
        if self.steps:
            last = self.steps[-1]
            self.steps[-1] = (*last[:-1], last[-1] + reward)

    def batch(self):
        xs, masks, actions, logps, values, rewards = zip(*self.steps)
        return {"features": np.array(xs), "masks": np.array(masks), "actions": list(actions),
                "logps": list(logps), "values": list(values), "rewards": list(rewards)}


class CombatMeter:
    """Runner-owned event measurement. Controllers never receive the duel or its metrics."""

    def __init__(self, seat, actor=None, guarded=False):
        self.seat, self.actor = seat, actor
        self.guarded = guarded
        self.counts = Counter()
        self.threw = False

    def credit(self, reward):
        if self.actor is not None:
            self.actor.credit(reward)

    def episode(self, starts):
        episode = VersusEpisode(arena.situation("A"), starts, 0, 3600, arena.GUARD_POSTS)
        original_reset = episode.reset

        def reset(seed):
            initial = original_reset(seed)
            duel = episode._duel
            release, hit = duel.release_sword, duel._hit

            def measured_release(thrower, height):
                if thrower.seat == self.seat:
                    self.threw = True
                    self.counts["throws"] += 1
                    if self.guarded:
                        self.credit(-0.18)
                return release(thrower, height)

            def measured_hit(victim, direction, reason):
                before = victim.kid.hp
                hit(victim, direction, reason)
                damage = before - victim.kid.hp
                if damage <= 0:
                    return
                if victim.seat == self.seat:
                    self.counts["damage_taken"] += damage
                    self.credit((-0.28 if self.guarded and self.threw else -0.14) * damage)
                elif reason in ("died:stabbed", "died:thrown_sword"):
                    self.counts["combat_damage"] += damage
                    self.counts["throw_hits"] += int(reason == "died:thrown_sword")
                    self.credit((0.26 if reason == "died:thrown_sword" else 0.16) * damage)

            duel.release_sword = measured_release
            duel._hit = measured_hit
            return initial

        original_tick = episode.tick

        def tick():
            rival = episode._duel.rivals[self.seat]
            before = rival.sword
            original_tick()
            if self.threw and before == "none" and rival.sword != "none":
                self.threw = False
                self.counts["rearmed"] += 1
                self.credit(0.16 if self.guarded else 0.08)

        episode.reset, episode.tick = reset, tick
        return episode


def _rival(actor=None, accelerated=True, guarded=False, throw_actor=None):
    macro = _policy(TR4_WEIGHTS, TR4_SHA256, accelerated)
    return TacticalPursuit(macro, actor, guarded, throw_actor) if actor is not None else Pursuit(macro)


def _run(learner, opponent, pair, seat, first, seed, actor=None, guarded=False):
    other = "B" if seat == "A" else "A"
    own, opposing = pair if first else pair[::-1]
    meter = CombatMeter(seat, actor, guarded)
    result = VersusRunner(lambda: meter.episode({seat: own, other: opposing}),
                          {seat: learner, other: opponent},
                          copy_mode="json", threaded=False, clock=lambda: 0.0).run(seed)
    if result["status"].startswith("aborted:") or any(
        row["fallbacks"] or row["reset_error"] for row in result["seats"].values()
    ):
        raise RuntimeError(f"invalid measured duel {seed}: {result['seats']}")
    outcome = env.terminal_reward(result["status"], seat)
    return outcome, result, dict(meter.counts)


def _rollout(task):
    params, snapshot, opponent, pair, seat, first, seed, guarded = task
    actor = RolloutActor(params, seed)
    if opponent == "snapshot":
        rival = _rival(RolloutActor(snapshot, seed, greedy=True), guarded=guarded)
    elif opponent == "current":
        rival = _rival()
    else:
        rival = _opponent(opponent, True)
    outcome, _, metrics = _run(_rival(actor, guarded=guarded), rival, pair, seat, first, seed, actor, guarded)
    actor.credit(outcome if outcome else -0.4)
    return actor.batch() if actor.steps else None, outcome, metrics


def train(args, pool):
    args.out.mkdir(parents=True, exist_ok=False)
    rng = np.random.default_rng(args.seed)
    params = ppo.init_params(SIZES, args.seed)
    snapshot = {"actor": [[w.copy(), b.copy()] for w, b in params["actor"]]}
    with (args.out / "training.jsonl").open("x") as log:
        for update in range(1, args.updates + 1):
            games = []
            for i in range(28):
                opponent = TRAIN_OPPONENTS[i % len(TRAIN_OPPONENTS)]
                starts = COMBAT_STARTS if i % 7 != 6 else env.TRAIN_STARTS
                pair = starts[int(rng.integers(len(starts)))]
                games.append((params, snapshot, opponent, pair, "AB"[i % 2], bool((i // 2) % 2),
                              int(rng.integers(2**31)), args.guarded))
            results = pool.map(_rollout, games, chunksize=1)
            batch = _batch([episode for episode, _, _ in results if episode is not None], 0.99, 0.95)
            if batch is None:
                raise RuntimeError("no tactical transitions")
            stats = ppo.update(params, batch, 0.0008, 0.2, 4, 128, 0.5, 0.018, args.seed + update)
            counts = Counter()
            for _, result, metrics in results:
                counts[{1: "wins", 0: "draws", -1: "losses"}[result]] += 1
                counts.update(metrics)
            row = {"update": update, "episodes": len(games), "transitions": len(batch["a"]),
                   "policy_errors": 0, "fallbacks": 0, **counts, **stats}
            if update % 5 == 0 or update == args.updates:
                name = f"update-{update:03d}.json"
                row["sha256"] = ppo.export_json(params, args.out / name, ACTIONS)
                snapshot = {"actor": [[w.copy(), b.copy()] for w, b in params["actor"]]}
            log.write(json.dumps(row) + "\n")
            log.flush()
            print(json.dumps(row), flush=True)


def _evaluation(task):
    path, digest, throw_path, throw_sha, opponent, start_id, pair, seat, first, seed, accelerated, guarded = task
    actor = load_actor(path, digest) if path else None
    throw_actor = load_actor(throw_path, throw_sha) if throw_path else None
    other = _rival(accelerated=accelerated) if opponent == "current" else _opponent(opponent, accelerated)
    learner = _rival(actor, accelerated, guarded, throw_actor)
    outcome, result, metrics = _run(learner, other, pair, seat, first, seed)
    return {"opponent": opponent, "start": start_id, "seat": seat, "first": first, "seed": seed,
            "score": int(outcome), "frames": result["frames"], "aborts": 0, "fallbacks": 0,
            "trace_sha256": trace_sha256(result["traces"]), "metrics": metrics}


def evaluate(args, pool):
    if args.starts:
        starts = list(json.loads(args.starts.read_text()).items())
    elif args.combat:
        starts = list(enumerate(COMBAT_STARTS))
    else:
        starts = list(zip(env.TRAIN_IDS, env.TRAIN_STARTS))
    opponents = args.opponents.split(",")
    tasks = [(args.weights, args.sha256, args.throw_weights, args.throw_sha256,
              opponent, key, pair, seat, first, args.seed, args.accelerated, args.guarded)
             for opponent, (key, pair), seat, first in product(opponents, starts, "AB", (True, False))]
    rows = pool.map(_evaluation, tasks, chunksize=1)
    summary = {opponent: Counter() for opponent in opponents}
    for row in rows:
        c = summary[row["opponent"]]
        c[{1: "wins", 0: "draws", -1: "losses"}[row["score"]]] += 1
        c.update(row["metrics"])
    report = {"tactics_sha256": args.sha256, "throw_sha256": args.throw_sha256,
              "tr4_sha256": TR4_SHA256, "guarded": args.guarded,
              "starts": dict(starts), "summary": summary, "games": rows}
    with args.out.open("x") as output:
        json.dump(report, output, indent=2)
    print(json.dumps(summary, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    training, evaluation = modes.add_parser("train"), modes.add_parser("evaluate")
    for command in (training, evaluation):
        command.add_argument("--out", required=True, type=Path)
        command.add_argument("--seed", type=int, default=802771)
        command.add_argument("--workers", type=int, default=5)
        command.add_argument("--guarded", action="store_true",
                             help="learn when to throw while retaining existing melee decisions")
    training.add_argument("--updates", type=int, default=40)
    evaluation.add_argument("--weights", type=Path)
    evaluation.add_argument("--sha256")
    evaluation.add_argument("--throw-weights", type=Path)
    evaluation.add_argument("--throw-sha256")
    evaluation.add_argument("--combat", action="store_true")
    evaluation.add_argument("--accelerated", action="store_true")
    evaluation.add_argument("--starts", type=Path)
    evaluation.add_argument("--opponents", default=",".join(("current", *EXTENDED_OPPONENTS)))
    args = parser.parse_args()
    if args.workers < 1 or args.out.exists():
        parser.error("choose a positive worker count and an unused output path")
    if args.mode == "train" and args.updates < 1:
        parser.error("choose a positive update count")
    if args.mode == "evaluate" and bool(args.weights) != bool(args.sha256):
        parser.error("weights and SHA-256 must be supplied together")
    if args.mode == "evaluate" and (bool(args.throw_weights) != bool(args.throw_sha256)
                                   or args.throw_weights and not args.weights):
        parser.error("throw evaluation requires both hash-verified checkpoints")
    with get_context("spawn").Pool(args.workers) as pool:
        (train if args.mode == "train" else evaluate)(args, pool)


if __name__ == "__main__":
    main()
