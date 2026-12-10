"""TR3-FT (#298): `python -m tools.rl_ft.train_tr3_ft`, the TR-3 warm-start fine-tune entry point.

One approved fine-tune of the TR-3 actor (decision #298). It is a wrapper: it changes nothing in
`tools/rl/**`, `agents/rl/**`, `pop/**` or `evaluation/**`. For the duration of one `train.train(cfg)` call it
replaces three module attributes and restores them in a `finally`:

* `ppo.init_params`  : the critic and Adam state are the normal fresh ones; the actor layers are overwritten with
  the float64 arrays of a TR-3 `weights.json`, loaded by path and SHA-256 (refused on any mismatch).
* `ppo.update`       : the first `critic_warmup_updates` calls fit the critic only (private Adam state, discarded
  afterwards); the actor is a separate MLP from the critic (no shared layer), so it is never read for a gradient
  and never written: its weights and outputs stay bit-identical. Later calls are the original PPO update.
* `train._batch`     : every episode that ended `draw:time_up` (a genuine time-up, not a runner abort) has
  `time_up_draw` subtracted from its last reward before GAE. The episode dicts the trainer logs from are not
  modified, so `mean_return`, `mean_terminal`, the diagnostics and the games log count a draw as a draw.

Everything else (opponent plan, redistribution, snapshot integrity gate and stop rules, logging, final check,
export) is the existing trainer. The run writes a new directory and refuses an existing one.
"""
from __future__ import annotations

import contextlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from agents.rl import tr3 as T3
from agents.rl.policy import WeightsError
from tools.rl import ppo, train, train_tr3

FT_MIX = (("baseline-lurk-spk1", 30.0), ("baseline-4-spk1", 14.0), ("baseline-disguise-spk1", 10.0),
          ("baseline-weapon-spk4", 14.0), ("baseline-kick-v1", 10.0), ("snapshot", 22.0))
FT_MIX_ARG = ",".join(f"{k}={int(w)}" for k, w in FT_MIX)
FT_OUT = "tools/rl/logs/tr3-ft-run-1"
EVENTS_FILE = "ft_events.jsonl"          # per update: warm-up or not, time-ups penalised, penalty total (log.jsonl is unchanged)
ACTOR_SIZES = (T3.N_FEATURES_TR3, 64, 64, len(T3.MACRO_SLOTS_TR3))


@dataclass
class TR3FTConfig(train_tr3.TR3Config):
    seed: int = 1
    total_seconds: float = 1200.0
    lr: float = 2e-4
    init_weights: str = ""               # path of the TR-3 weights.json (read only)
    init_sha256: str = ""                # its SHA-256; a mismatch refuses the run
    critic_warmup_updates: int = 10      # value-only updates with the actor frozen
    time_up_draw: float = 0.25           # reward subtracted once per genuine draw:time_up, training reward only


# ------------------------------------------------------------------ warm start
def load_warm_start(path, sha256: str) -> list:
    """The actor layers of a TR-3 weights file as float64 [w, b] arrays. Refuses: no hash, hash mismatch,
    wrong format, sizes or macros (the TR-3 loader's checks, `agents.rl.tr3.load_net_tr3`)."""
    T3.load_net_tr3(path, sha256)                      # raises WeightsError on every mismatch
    data = json.loads(Path(path).read_text())
    return [[np.array(l["w"], dtype=float), np.array(l["b"], dtype=float)] for l in data["layers"]]


# ------------------------------------------------------------------ the time-up draw penalty
def is_genuine_time_up(ep: dict) -> bool:
    """`draw:time_up` reached by the duel clock; a runner abort (`status` "aborted:...") never counts."""
    return ep.get("outcome") == "draw:time_up" and not str(ep.get("status", "")).startswith("aborted")


def apply_time_up_draw(episodes, d: float):
    """Copies of the episodes with `d` subtracted from the last reward of each genuine time-up; the inputs
    are never modified. Returns (episodes, number penalised)."""
    out, n = [], 0
    for ep in episodes:
        if d and ep["actions"] and ep["rewards"] and is_genuine_time_up(ep):
            rewards = list(ep["rewards"])
            rewards[-1] -= d
            ep = {**ep, "rewards": rewards}
            n += 1
        out.append(ep)
    return out, n


# ------------------------------------------------------------------ critic-only warm-up
def critic_only_update(params, batch, lr, epochs, minibatch, vf, seed, max_norm=0.5) -> dict:
    """The PPO update's minibatch loop with the critic term only. A private Adam state counts its own steps
    (`ppo._adam` advances `t` only on the actor call) and is dropped on return; the actor is untouched."""
    rng = np.random.default_rng(seed)
    n = len(batch["a"])
    private = {"opt": {"t": 0, "m": {}, "v": {}}}
    loss, count = 0.0, 0
    for _ in range(epochs):
        order = rng.permutation(n)
        for s in range(0, n, minibatch):
            idx = order[s:s + minibatch]
            x, ret = batch["x"][idx], batch["ret"][idx]
            m = len(idx)
            cacts = ppo._forward(params["critic"], x)
            v = cacts[-1][:, 0]
            gv = (vf * (v - ret) / m)[:, None]
            private["opt"]["t"] += 1
            ppo._adam(private, "critic", params["critic"], ppo._backward(params["critic"], cacts, gv), lr, max_norm)
            loss += float(0.5 * ((v - ret) ** 2).mean())
            count += 1
    return {"policy_loss": 0.0, "value_loss": loss / max(count, 1), "entropy": 0.0, "clip_frac": 0.0}


# ------------------------------------------------------------------ the wrappers
_INSTALLED = False


@contextlib.contextmanager
def installed(cfg: TR3FTConfig):
    """Install the three wrappers for one `train.train(cfg)` call; restore the originals on exit, also on error."""
    global _INSTALLED
    if _INSTALLED:
        raise RuntimeError("the TR3-FT wrappers are already installed")
    if getattr(cfg, "vocab", "") != "tr3":
        raise ValueError("TR3-FT is a TR-3 (vocab 'tr3') fine-tune")
    if cfg.critic_warmup_updates < 0 or cfg.time_up_draw < 0:
        raise ValueError("critic_warmup_updates and time_up_draw must be >= 0")
    actor0 = load_warm_start(cfg.init_weights, cfg.init_sha256)       # refuse before anything is replaced
    orig_init, orig_update, orig_batch = ppo.init_params, ppo.update, train._batch
    state = {"calls": 0, "penalised": 0, "episodes": 0}

    def init_params(sizes, seed):
        if tuple(int(s) for s in sizes) != ACTOR_SIZES:
            raise WeightsError(f"warm start needs sizes {ACTOR_SIZES}, got {tuple(sizes)}")
        params = orig_init(sizes, seed)
        params["actor"] = [[w.copy(), b.copy()] for w, b in actor0]
        return params

    def batch(episodes, gamma, lam):
        eps, state["penalised"] = apply_time_up_draw(episodes, cfg.time_up_draw)
        state["episodes"] = len(episodes)
        return orig_batch(eps, gamma, lam)

    def update(params, b, lr, clip, epochs, minibatch, vf, ent, seed, max_norm=0.5):
        state["calls"] += 1
        warm = state["calls"] <= cfg.critic_warmup_updates
        stats = (critic_only_update(params, b, lr, epochs, minibatch, vf, seed, max_norm) if warm
                 else orig_update(params, b, lr, clip, epochs, minibatch, vf, ent, seed, max_norm))
        with (Path(cfg.out_dir) / EVENTS_FILE).open("a") as f:
            f.write(json.dumps({"update_call": state["calls"], "critic_only": warm,
                                "episodes": state["episodes"], "time_up_penalised": state["penalised"],
                                "time_up_draw": cfg.time_up_draw,
                                "penalty_total": round(state["penalised"] * cfg.time_up_draw, 6)}) + "\n")
        return stats

    ppo.init_params, ppo.update, train._batch = init_params, update, batch
    _INSTALLED = True
    try:
        yield state
    finally:
        ppo.init_params, ppo.update, train._batch = orig_init, orig_update, orig_batch
        _INSTALLED = False


def run(cfg: TR3FTConfig) -> dict:
    with installed(cfg):
        return train.train(cfg)


# ------------------------------------------------------------------ command line
def build_parser():
    ap = train_tr3.build_parser()
    ap.set_defaults(out=FT_OUT, seed=1, seconds=1200.0, vocab="tr3", broad_eval_every=25, broad_eval_seeds=1,
                    opponent_mix=train.parse_mix(FT_MIX_ARG), redistribute_no_snapshot=True)
    ap.add_argument("--init-weights", required=True, help="the TR-3 weights.json to warm-start the actor from (read only)")
    ap.add_argument("--init-sha256", required=True, help="its SHA-256; a mismatch refuses the run")
    ap.add_argument("--critic-warmup-updates", type=int, default=10)
    ap.add_argument("--time-up-draw", type=float, default=0.25,
                    help="reward subtracted once per genuine draw:time_up game (training reward only)")
    return ap


def config_from_args(a) -> TR3FTConfig:
    base = train_tr3.config_from_args(a)
    return TR3FTConfig(**{**base.__dict__, "lr": 2e-4, "init_weights": str(a.init_weights),
                          "init_sha256": a.init_sha256, "critic_warmup_updates": a.critic_warmup_updates,
                          "time_up_draw": a.time_up_draw})


def main(argv=None) -> None:
    a = build_parser().parse_args(argv)
    if Path(a.out).exists():     # like #290: a fine-tune never overwrites or reuses an output directory
        print(f"REFUSED: --out {a.out} already exists; choose a new directory.", file=sys.stderr)
        sys.exit(2)
    cfg = config_from_args(a)
    try:
        load_warm_start(cfg.init_weights, cfg.init_sha256)
    except (WeightsError, OSError, ValueError, KeyError) as e:
        print(f"REFUSED: warm-start weights {cfg.init_weights}: {e}", file=sys.stderr)
        sys.exit(2)
    try:
        summary = run(cfg)
    except train.TrainingError as e:
        print(f"TRAINING STOPPED: {e}", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(summary, indent=1))
    if summary["stopped"] == "final_check_policy_error":
        print("TRAINING FAILED THE FINAL CHECK: the exported policy raised inference errors.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
