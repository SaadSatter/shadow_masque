"""Local PPO fine-tuning and seat-balanced TR-4 evaluation."""

from __future__ import annotations

import argparse
from collections import Counter
from functools import lru_cache
import json
from multiprocessing import get_context
from pathlib import Path
import subprocess

from agents.rl.tr3 import MACRO_SLOTS_TR3, load_net_tr3
from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusRunner
from server import baseline_trio
from sm_tr4 import Pursuit
from sm_playtest import TR3_SHA256, TR3_WEIGHTS, _surface_policy_errors, _tr3_rival
from tools.rl import env, ppo, snapshot_gate
from tools.rl.provenance import trace_sha256
from tools.rl.train import _batch

HISTORICAL_OPPONENTS = (
    "baseline-4-spk1",
    "baseline-disguise-spk1",
    "baseline-weapon-spk4",
    "baseline-lurk-spk1",
    "tr3",
)
PLAYABLE_OPPONENTS = ("default", *baseline_trio.CHOICES, "tr3")
EXTENDED_OPPONENTS = ("default", *baseline_trio.CHOICES, "baseline-lurk-spk1", "tr3")
ROSTERS = {"playable": PLAYABLE_OPPONENTS, "historical": HISTORICAL_OPPONENTS}
EVALUATION_ROSTERS = {"extended": EXTENDED_OPPONENTS, **ROSTERS}
DEVELOPMENT_SEED = 451162
TRAINING_WEIGHTS = (1, 1, 1, 1, 6)


class ArrayActor:
    """NumPy inference for training and checkpoint selection. Evaluation can use Net."""

    def __init__(self, net):
        import numpy as np

        self.params = {"actor": [[np.asarray(w), np.asarray(b)] for w, b in net.layers]}

    def act(self, features, mask):
        import numpy as np

        logits = ppo.actor_logits(self.params, [features])[0]
        return int(np.argmax(np.where(mask, logits, -np.inf)))


@lru_cache(maxsize=4)
def _array_actor(path, sha):
    return ArrayActor(load_net_tr3(path, sha))


def _policy(path, sha, accelerated):
    controller = _tr3_rival(None, path, sha)
    if accelerated:
        controller.policy_macro.net = _array_actor(path, sha)
    return controller


def _opponent(name, accelerated):
    if name == "tr3":
        return _policy(TR3_WEIGHTS, TR3_SHA256, accelerated)
    if name == "default":
        from web.spike_backed import make_spike_backed_baseline

        return make_spike_backed_baseline()
    if name in baseline_trio.CHOICES:
        return baseline_trio.make_controller(name)
    return env.make_opponent(env.specialist_opponent(name))


def _duel(learner, opponent, starts, seat, first, seed, on_frame=None):
    other = "B" if seat == "A" else "A"
    mine, theirs = starts if first else starts[::-1]
    placement = {seat: mine, other: theirs}

    def episode():
        return VersusEpisode(arena.situation("A"), placement, 0, 3600, arena.GUARD_POSTS)

    return VersusRunner(
        episode, {seat: learner, other: opponent}, decision_every=env.EVERY,
        copy_mode="json", threaded=False, clock=lambda: 0.0, on_frame=on_frame,
    ).run(seed)


def _evaluate_game(task):
    weights, sha, accelerated, pursuit, name, start_id, starts, seat, first, seed = task
    learner = _policy(weights, sha, accelerated)
    if pursuit:
        learner = Pursuit(learner)
    opponent = _opponent(name, accelerated)
    result = _duel(learner, opponent, starts, seat, first, seed)
    return {
        "opponent": name, "start": start_id, "seat": seat, "first_slot": first, "seed": seed,
        "status": result["status"], "winner": result["winner_seat"], "frames": result["frames"],
        "death_reasons": {seat: rival["terminal"] for seat, rival in result["final_snapshot"]["rivals"].items()},
        "seats": result["seats"], "trace_sha256": trace_sha256(result["traces"]),
        "final_sha256": result["final_snapshot_sha256"],
    }


def _summary(rows, opponents):
    summary = {}
    for name in opponents:
        counts = Counter(wins=0, draws=0, losses=0, aborted=0, fallbacks=0, reset_errors=0)
        for row in rows:
            if row["opponent"] != name:
                continue
            counts["fallbacks"] += sum(s["fallbacks"] for s in row["seats"].values())
            counts["reset_errors"] += sum(s["reset_error"] is not None for s in row["seats"].values())
            if row["status"].startswith("aborted:"):
                counts["aborted"] += 1
            elif row["winner"] is None:
                counts["draws"] += 1
            else:
                counts["wins" if row["winner"] == row["seat"] else "losses"] += 1
        summary[name] = dict(counts)
    return summary


def evaluate(args, pool):
    opponents = EVALUATION_ROSTERS[args.roster]
    if args.starts is None:
        starts = dict(zip(env.TRAIN_IDS, env.TRAIN_STARTS))
        split = "development"
    else:
        starts = json.loads(args.starts.read_text())
        split = "separate-starts"
    tasks = [
        (args.weights, args.sha256, args.accelerated, args.pursuit, name, start_id, pair, seat, first, args.seed)
        for name in opponents for start_id, pair in starts.items()
        for seat in ("A", "B") for first in (True, False)
    ]
    rows = pool.map(_evaluate_game, tasks, chunksize=1)
    summary = _summary(rows, opponents)
    report = {
        "split": split, "roster": args.roster,
        "weights_sha256": args.sha256, "inference": "numpy" if args.accelerated else "stdlib",
        "engine_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "pursuit": args.pursuit, "tr3_sha256": TR3_SHA256, "frame_limit": 3600, "starts": starts, "summary": summary, "games": rows,
    }
    with args.out.open("x") as output:
        json.dump(report, output, indent=2)
    print(json.dumps(summary, indent=2))


def _rollout(task):
    params, name, pair_index, seat, first, seed, draw_reward = task
    other = "B" if seat == "A" else "A"
    policy = env.TrainPolicy(params, seed)
    learner = policy.vocab.controller(policy, name="ppo-finetune", kind="policy",
                                      decision_every=env.EVERY, macro_every=1)
    _surface_policy_errors(learner, policy)
    shaper = env._Shaper(seat, other, policy, env.RewardConfig(disguise=0.0))
    result = _duel(learner, _opponent(name, True), env.TRAIN_STARTS[pair_index], seat, first, seed, shaper)
    if (not policy.steps or result["status"].startswith("aborted:")
            or any(s["fallbacks"] or s["reset_error"] for s in result["seats"].values())):
        raise RuntimeError(f"failed PPO rollout for {name}, seed {seed}: {result['status']} {result['seats']}")
    terminal = env.terminal_reward(result["outcome"]["reason"], seat)
    policy.steps[-1]["r"] += policy.pending + (terminal if terminal else draw_reward)
    fields = {"features": "x", "masks": "mask", "actions": "a", "logps": "logp",
              "values": "v", "rewards": "r"}
    import numpy as np

    episode = {key: [step[field] for step in policy.steps] for key, field in fields.items()}
    episode["features"] = np.array(episode["features"])
    episode["masks"] = np.array(episode["masks"])
    return episode, int(terminal), result["frames"]


def train(args, pool):
    import numpy as np

    initial = load_net_tr3(args.weights, args.sha256)
    params = ppo.init_params(initial.sizes, args.seed)
    params["actor"] = [[np.array(w), np.array(b)] for w, b in initial.layers]
    session = np.random.default_rng(args.seed)
    args.out.mkdir(parents=True, exist_ok=False)
    settings = {k: str(v) if isinstance(v, Path) else v for k, v in vars(args).items()}
    (args.out / "config.json").write_text(json.dumps(settings, indent=2))
    schedule = np.repeat(ROSTERS[args.roster], TRAINING_WEIGHTS)
    checkpoints = []
    with (args.out / "training.jsonl").open("x") as log:
        for update in range(1, args.updates + 1):
            opponents = session.permutation(np.tile(schedule, 2))
            tasks = []
            for index, name in enumerate(opponents):
                pair = int(session.integers(len(env.TRAIN_STARTS)))
                seat = "AB"[index % 2]
                first = bool(session.integers(2))
                seed = int(session.integers(2**31))
                tasks.append((params, str(name), pair, seat, first, seed, args.draw_reward))
            episodes, outcomes, frames = zip(*pool.map(_rollout, tasks, chunksize=1))
            batch = _batch(episodes, 0.998, 0.95)
            stats = ppo.update(params, batch, args.lr, 0.2, 3, 256, 0.5, 0.003, args.seed + update)
            row = {"update": update, "episodes": len(episodes), "steps": len(batch["a"]),
                   "frames": sum(frames), "wins": outcomes.count(1), "draws": outcomes.count(0),
                   "losses": outcomes.count(-1), "policy_errors": 0, "fallbacks": 0, **stats}
            if update % args.save_every == 0 or update == args.updates:
                ok, reason = snapshot_gate.check_snapshot(ppo.actor_dict(params, MACRO_SLOTS_TR3), initial.sizes)
                if not ok:
                    raise RuntimeError(f"invalid PPO checkpoint: {reason}")
                path = args.out / f"update-{update:03d}.json"
                row["sha256"] = ppo.export_json(params, path, MACRO_SLOTS_TR3)
                checkpoints.append(path.name)
            log.write(json.dumps(row) + "\n")
            log.flush()
            print(json.dumps(row), flush=True)
    (args.out / "completed.json").write_text(json.dumps({"checkpoints": checkpoints}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    for mode in ("train", "evaluate"):
        sub = modes.add_parser(mode)
        sub.add_argument("--weights", type=Path, required=True)
        sub.add_argument("--sha256", required=True)
        sub.add_argument("--out", type=Path, required=True)
        sub.add_argument("--workers", type=int, default=4)
        sub.add_argument("--seed", type=int, default=DEVELOPMENT_SEED if mode == "evaluate" else 719)
        if mode == "evaluate":
            sub.add_argument("--roster", choices=tuple(EVALUATION_ROSTERS), default="extended")
            sub.add_argument("--starts", type=Path)
            sub.add_argument("--pursuit", action="store_true", help="use the TR-4 navigation and combat controller")
            sub.add_argument("--accelerated", action="store_true", help="NumPy inference for development")
        else:
            sub.add_argument("--roster", choices=tuple(ROSTERS), default="playable")
            sub.add_argument("--updates", type=int, default=40)
            sub.add_argument("--save-every", type=int, default=10)
            sub.add_argument("--lr", type=float, default=0.00005)
            sub.add_argument("--draw-reward", type=float, default=-0.65)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("--workers must be positive")
    if args.mode == "train" and (args.updates < 1 or args.save_every < 1 or not 0 < args.lr < 1
                                 or not -1 <= args.draw_reward <= 0):
        parser.error("training requires positive update and save counts, 0 < lr < 1 and draw reward in [-1, 0]")
    if args.out.exists():
        parser.error("--out already exists")
    load_net_tr3(args.weights, args.sha256)
    with get_context("spawn").Pool(args.workers) as pool:
        (train if args.mode == "train" else evaluate)(args, pool)


if __name__ == "__main__":
    main()
