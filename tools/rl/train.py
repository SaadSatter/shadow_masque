"""PPO trainer for the Shadow Masque rival (docs/final/RL_POLICY.md, task T07).

    python -m tools.rl.train --out tools/rl/logs/run-0 --seed 0 --seconds 5100

Opponents per episode: the scripted baseline, or an earlier snapshot of the
learner (a 50/50 mix once a snapshot exists). The learner's seat, start pair
and which start it takes cycle every episode. Starts: env.TRAIN_STARTS (T28-prep, 16 pairs).
Every update is logged to `<out>/log.jsonl`. Training stops at the time cap or
`max_iters`; the final weights are exported as they are (no checkpoint is
picked by score). Rollouts run on 1..N forked worker processes.
"""

from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np

from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
from agents.rl.policy import file_sha256, load_net, make_rl_rival
from agents.rl.tr3 import VOCAB_TR2, VOCAB_TR3, make_tr3_rival
from tools.rl import diagnostics as diag
from tools.rl import env, ppo
from tools.rl import provenance as prov
from tools.rl import snapshot_gate


class TrainingError(RuntimeError):
    """A policy or encoder error during training (T07-E4): the run stops instead of
    continuing on silent WAITs that look like a policy which likes to wait."""


@dataclass
class TrainConfig:
    # ML-SD1-6: games.jsonl + snapshot store; logging only, no RNG, no reward. Deliberately a plain class
    # attribute, not a dataclass field: the config, config.json and the CLI keep their sealed shape
    # (tests compare asdict(cfg) with the pre-M2 trainer). Switch off per instance: `cfg.provenance = False`.
    provenance = True

    seed: int = 0
    total_seconds: float = 5100.0          # 85 min; the course cap is 90
    episodes_per_iter: int = 16
    workers: int = 2
    max_iters: int | None = None
    max_frames: int | None = None          # None: full 5-minute duels
    out_dir: Path | str = "tools/rl/logs/run-0"
    hidden: tuple = (64, 64)
    gamma: float = 0.995
    lam: float = 0.95
    lr: float = 5e-4
    clip: float = 0.2
    epochs: int = 4
    minibatch: int = 256
    vf: float = 0.5
    ent: float = 0.01
    snapshot_every: int = 5                # updates between snapshots added to the pool
    snapshot_pool: int = 6
    snapshot_prob: float = 0.5
    eval_episodes: int = 8                 # greedy episodes vs the baseline per update
    final_eval_seeds: int = 2              # seeds per distinct combo, pure-Python final check
    #   (T28-prep: 64 distinct combos x 2 seeds = 128 episodes, the cost of the old 32 x 4)
    shaping: bool = True
    fail_on_policy_error: bool = True      # decision #47; False only for diagnosis
    diagnostics: bool = True               # M3: extra `diag` log key; logging only, no RNG, no reward
    broad_eval_every: int = 0              # M3 (ML-D1): updates between wider greedy evals; 0 = never (sealed default)
    broad_eval_seeds: int = 2              # seeds per distinct combo (64 combos) in a wider eval
    opponent_mix: tuple = ()               # M2 hook: ((kind, weight), ...); () = the sealed snapshot_prob rule
    #   Non-empty draws from a second RNG stream. Kinds: OPPONENT_KINDS and env.SPK_KINDS (nothing else is wired).


# M2/M5: opponent kinds the trainer can build (the T43 `baseline-disguise` and T44 `baseline-weapon`
# specialists were wired in M5, decision #202 item 6). Naming any other kind in `opponent_mix` raises.
# The default rule (`opponent_mix == ()`) only ever uses the first two.
# TR-2-I added `baseline-lurk` (agents/lurk_baseline.py); no sealed or TR-1 mix names it, so their draws are unchanged.
OPPONENT_KINDS = ("baseline", "snapshot", "baseline-disguise", "baseline-weapon", "baseline-lurk")
SEALED_KINDS = ("baseline", "snapshot")
# M5 (decision #203, "do not silently redistribute unavailable opponent weights"). Stated once, written
# to config.json and printed when it first applies; every update logs what it did.
NO_SNAPSHOT_RULE = ("snapshot weight is not redistributed: while the pool is empty a draw of `snapshot` is "
                    "played by baseline-4 (`baseline`), the sealed no-snapshot opponent; the other weights "
                    "are never renormalised. Each update logs opponent_sampled (the draw), opponent_mix "
                    "(what was played), opponent_substituted and snapshot_pool_size.")
# TR3-D6 (#284): selected by `redistribute_no_snapshot`, a field of `tools.rl.train_tr3.TR3Config` only (a subclass,
# read here with getattr, so `TrainConfig`, its asdict and `build_parser` are byte-identical to TR-2); a documented departure from the TR-2 rule above.
REDISTRIBUTE_RULE = ("snapshot weight is redistributed proportionally across the other kinds while the pool is "
                     "empty (the draw uses the non-snapshot weights rescaled to sum to 1; one random() per "
                     "episode, as always); once the pool is non-empty the full weights apply. Departure from "
                     "TR-2 (#284). A snapshot that fails the integrity gate (tools/rl/snapshot_gate.py, #286) is not admitted; "
                     "the pool stays as it was and these rules apply to the next draws. Each update logs opponent_redistributed (episodes drawn this way), "
                     "opponent_mix, opponent_sampled and snapshot_pool_size.")
MIX_STREAM_XOR = 0x4D325F4D4958               # second stream: default_rng(seed ^ this); "M2_MIX"


def _redistribute(cfg) -> bool:
    return bool(getattr(cfg, "redistribute_no_snapshot", False))


def _vocab(cfg):
    """TR3-WIRE: the action vocabulary of this run. `vocab` is a TR3Config field only (absent from TrainConfig, as
    `redistribute_no_snapshot` is), so TrainConfig, its asdict and every TR-2 run keep the 8-macro, 251-feature vocabulary."""
    name = getattr(cfg, "vocab", "tr2")
    if name not in ("tr2", "tr3"):
        raise ValueError(f"vocab must be 'tr2' or 'tr3', got {name!r}")
    return VOCAB_TR3 if name == "tr3" else VOCAB_TR2


def _actor(params, vocab) -> dict:
    """The actor dict; the TR-2 call is exactly the old one (`ppo.actor_dict(params)`)."""
    return ppo.actor_dict(params) if vocab is VOCAB_TR2 else ppo.actor_dict(params, vocab.slots)


def _gate_on(cfg) -> bool:
    """TR3-D6-r2 (#286): the snapshot integrity gate; a TR3Config field only, absent from TrainConfig."""
    return bool(getattr(cfg, "snapshot_integrity", False))


def validate_sampling(cfg: "TrainConfig") -> None:
    if not 0.0 <= cfg.snapshot_prob <= 1.0:
        raise ValueError(f"snapshot_prob must be in [0, 1], got {cfg.snapshot_prob}")
    if cfg.snapshot_pool < 1:
        raise ValueError(f"snapshot_pool must be >= 1, got {cfg.snapshot_pool}")
    if cfg.snapshot_every < 1:
        raise ValueError(f"snapshot_every must be >= 1, got {cfg.snapshot_every}")
    for kind, w in cfg.opponent_mix:
        if kind not in OPPONENT_KINDS + env.SPK_KINDS + env.KICK_KINDS:
            raise ValueError(f"opponent kind {kind!r} is not wired "
                             f"(known: {', '.join(OPPONENT_KINDS + env.SPK_KINDS + env.KICK_KINDS)})")
        if w < 0:
            raise ValueError(f"opponent_mix weight for {kind} must be >= 0, got {w}")
    if cfg.opponent_mix and sum(w for _, w in cfg.opponent_mix) <= 0:
        raise ValueError("opponent_mix weights must sum to more than 0")
    if _redistribute(cfg) and sum(w for k, w in cfg.opponent_mix if k != "snapshot") <= 0:
        raise ValueError("redistribute_no_snapshot needs a positive non-snapshot weight in opponent_mix")
    _vocab(cfg)
    if any(k in env.KICK_KINDS for k, w in cfg.opponent_mix if w > 0) and getattr(cfg, "vocab", "tr2") != "tr3":
        raise ValueError("the kicking opponent is a TR-3 (training-only) kind: it needs vocab='tr3'")


def _plan(cfg: "TrainConfig", pool: list, rng, episodes: int, rng2=None):
    """Per-update task planning (factored out of train() in M2). Returns (plans, mix, unavailable).

    Each plan holds opponent, starts, seed, learner_seat, rng_seed, learner_first; train() adds the
    parameters, reward and flags. Default (`opponent_mix == ()`): exactly the pre-M2 rule, with the
    same draws from `rng` in the same order (one `random()` per episode once the pool exists, one
    `integers` per snapshot game); `unavailable` is {}. Non-default mix: every draw comes from `rng2`;
    `rng` is untouched. The kind is drawn from the full weight list whether or not a snapshot exists
    (M5); a drawn `snapshot` with an empty pool is played by baseline-4 and counted in `unavailable`
    (NO_SNAPSHOT_RULE). `mix` counts what was played, keyed by OPPONENT_KINDS."""
    plans = []
    unavailable: dict = {}
    if cfg.opponent_mix:
        mix = {k: 0 for k in OPPONENT_KINDS}
        mix.update({k: 0 for k, _ in cfg.opponent_mix if k in env.SPK_KINDS + env.KICK_KINDS})     # TR3-D6: only the named ones
        if rng2 is None:
            raise ValueError("opponent_mix needs the second RNG stream (rng2)")
        validate_sampling(cfg)
        kinds = [k for k, _ in cfg.opponent_mix]
        weights = np.array([w for _, w in cfg.opponent_mix], dtype=float)
        cum = np.cumsum(weights / weights.sum())
        if _redistribute(cfg):          # TR3-D6: the same list with snapshot at weight 0
            ns = np.array([0.0 if k == "snapshot" else w for k, w in cfg.opponent_mix], dtype=float)
            cum_empty = np.cumsum(ns / ns.sum())
        else:
            cum_empty = cum
    else:
        mix = {k: 0 for k in SEALED_KINDS}
    for k in range(cfg.episodes_per_iter):
        i = episodes + k
        starts, seat, first = _combo(i)
        if cfg.opponent_mix:
            c = cum if pool else cum_empty
            kind = kinds[min(int(np.searchsorted(c, rng2.random(), side="right")), len(kinds) - 1)]
            if kind == "snapshot" and not pool:
                unavailable[kind] = unavailable.get(kind, 0) + 1
                opp = env.baseline_opponent()
            elif kind == "snapshot":
                opp = env.snapshot_opponent(pool[int(rng2.integers(len(pool)))])
            elif kind == "baseline":
                opp = env.baseline_opponent()
            else:
                opp = env.specialist_opponent(kind)
        else:
            use_snap = bool(pool) and rng.random() < cfg.snapshot_prob
            opp = env.snapshot_opponent(pool[int(rng.integers(len(pool)))]) if use_snap \
                else env.baseline_opponent()
        mix[opp["kind"]] += 1
        plans.append(dict(opponent=opp, starts=starts, seed=cfg.seed * 100003 + i, learner_seat=seat,
                          rng_seed=cfg.seed * 7919 + i, learner_first=first))
    return plans, mix, unavailable


def plan_opponents(cfg: "TrainConfig", pool: list, rng, episodes: int, rng2=None):
    """(plans, mix) as before M5; see `_plan`."""
    plans, mix, _ = _plan(cfg, pool, rng, episodes, rng2)
    return plans, mix


def _run(task):
    return env.play_episode(**task)


def _combo(i):
    p, seat, first = env.TRAIN_COMBOS[i % len(env.TRAIN_COMBOS)]
    return env.TRAIN_STARTS[p], seat, first


def _records(eps, idxs):
    """Diagnostic records for episodes played on combo indexes `idxs` (main process only)."""
    out = []
    for ep, i in zip(eps, idxs):
        pair = env.TRAIN_COMBOS[i % len(env.TRAIN_COMBOS)][0]
        out.append(diag.episode_record(ep, pair, ep["learner_seat"], env.TRAIN_KINDS[pair]))
    return out


def broad_eval_tasks(params, seeds: int, max_frames):
    """Greedy episodes vs the baseline: every distinct combo of the 16 pairs (seat x which start)
    once per dev seed. Seeds 901_000 + s, apart from the per-update eval seed 900_000."""
    combos = list(dict.fromkeys(env.TRAIN_COMBOS))
    idxs, tasks = [], []
    for s in range(seeds):
        for c in combos:
            k = env.TRAIN_COMBOS.index(c)
            starts, seat, first = _combo(k)
            idxs.append(k)
            tasks.append(dict(params=params, opponent=env.baseline_opponent(), starts=starts,
                              seed=901_000 + s, learner_seat=seat, rng_seed=0, max_frames=max_frames,
                              learner_first=first, reward=env.RewardConfig(shaping=False),
                              greedy=True))
    return tasks, idxs


def _git_head() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True,
                              timeout=10).stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def _error_total(episodes) -> int:
    return int(sum(e["policy_errors"] for e in episodes))


def _swallowed(rival) -> int:
    """Inference errors the exported-policy controller swallowed (agents/rl/policy.py)."""
    return int(rival.policy_errors())


def _final_errors(n: int) -> dict:
    """The exported-policy error fields (decision #47: any error fails the check)."""
    return {"policy_errors": int(n), "failed": n > 0}


def _game_records(plog, cfg, update, base, plans, eps, learner_sha) -> list:
    """ML-SD1-6: one provenance record per training game of this update (logging only)."""
    recs = []
    for k, (p, ep) in enumerate(zip(plans, eps)):
        i = base + k
        if "trace_sha256" not in ep:          # a stubbed episode (tests); nothing to replay
            continue
        pair = env.TRAIN_COMBOS[i % len(env.TRAIN_COMBOS)][0]
        recs.append(prov.game_record(
            update=update, episode=i, plan=p, pair_index=pair, pair_id=env.TRAIN_IDS[pair],
            opp_sha=prov.opponent_sha(p["opponent"], plog.cache), learner_sha=learner_sha,
            max_frames=cfg.max_frames, time_limit=3600, ep=ep))
    return recs


def _batch(episodes, gamma, lam):
    xs, ms, acts, lps, advs, rets = [], [], [], [], [], []
    for ep in episodes:
        if not ep["actions"]:
            continue
        adv, ret = ppo.gae(np.array(ep["rewards"]), np.array(ep["values"]), 0.0, gamma, lam)
        xs.append(ep["features"]); ms.append(ep["masks"]); acts += ep["actions"]
        lps += ep["logps"]; advs.append(adv); rets.append(ret)
    if not advs:                      # every episode was empty (e.g. all inference errors)
        return None
    adv = np.concatenate(advs)
    adv = (adv - adv.mean()) / (adv.std() + 1e-8)
    return {"x": np.concatenate(xs), "mask": np.concatenate(ms), "a": np.array(acts),
            "logp": np.array(lps), "adv": adv, "ret": np.concatenate(rets)}


def final_check(path, sha, seeds: int, vocab=VOCAB_TR2) -> dict:
    """The exported weights, loaded through the pure-Python path, against the
    baseline on the tuning starts (every combo, `seeds` seeds each)."""
    from pop.versus import VersusEpisode
    from pop.versus_runner import VersusRunner
    from agents.versus_baseline import make_baseline
    from pop import arena
    w = d = l = 0
    errors = 0
    # Every DISTINCT combo once per seed (a repeated combo would replay one game): the 32 combos of
    # the 8 midterm-era pairs, then the combos of the 8 T28-prep ledge pairs.
    plan = [(env.TUNING_STARTS[p], seat, first)
            for i in range(len(env.COMBOS)) for (p, seat, first) in [env.COMBOS[i]]]
    plan += [(env.TRAIN_STARTS[p], seat, first)
             for (p, seat, first) in dict.fromkeys(env.TRAIN_COMBOS) if p >= len(env.TUNING_STARTS)]
    for starts, seat, first in plan:
        for s in range(seeds):
            a, b = starts
            mine, theirs = (a, b) if first else (b, a)
            other = "B" if seat == "A" else "A"
            place = {seat: mine, other: theirs}
            rival = make_rl_rival(path, sha) if vocab is VOCAB_TR2 else make_tr3_rival(path, sha)
            res = VersusRunner(lambda: VersusEpisode(arena.situation("A"), place, 0, 3600,
                                                     arena.GUARD_POSTS),
                               {seat: rival, other: make_baseline()}, copy_mode="json",
                               threaded=False, clock=lambda: 0.0).run(10_000 + s)
            errors += _swallowed(rival)          # inference errors the shipped path answered with WAIT
            r = env.terminal_reward(res["outcome"]["reason"], seat)
            w += r > 0; l += r < 0; d += r == 0
    n = w + d + l
    return {"episodes": n, "wins": int(w), "draws": int(d), "losses": int(l),
            "win_rate": w / n if n else None, **_final_errors(errors)}


def train(cfg: TrainConfig) -> dict:
    validate_sampling(cfg)
    out = Path(cfg.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    conf = asdict(cfg)
    if cfg.opponent_mix:
        conf["opponent_rule"] = REDISTRIBUTE_RULE if _redistribute(cfg) else NO_SNAPSHOT_RULE   # M5; TR3-D6
    (out / "config.json").write_text(json.dumps(conf, default=str, indent=1))
    vocab = _vocab(cfg)
    sizes = (vocab.n_features,) + tuple(cfg.hidden) + (len(vocab.slots),)
    params = ppo.init_params(sizes, cfg.seed)
    reward = env.RewardConfig(shaping=cfg.shaping)
    rng = np.random.default_rng(cfg.seed)
    rng2 = np.random.default_rng(cfg.seed ^ MIX_STREAM_XOR) if cfg.opponent_mix else None   # M2
    pool: list[dict] = []
    ctx = mp.get_context("fork")
    pw = ctx.Pool(cfg.workers) if cfg.workers > 1 else None
    mapper = (lambda tasks: pw.map(_run, tasks, chunksize=1)) if pw else (lambda t: [_run(x) for x in t])
    t0 = time.time()
    steps = episodes = update = 0
    log_f = (out / "log.jsonl").open("w")
    plog = None
    if cfg.provenance:                                           # ML-SD1-6: logging only
        from pop.versus_runner import GAME_VERSION
        plog = prov.ProvenanceLog(out, _git_head(), GAME_VERSION)
    stopped = "time_cap"
    policy_errors = 0
    warned = False
    rejected = 0                                    # TR3-D6-r2: snapshots refused by the integrity gate
    consecutive = 0                                 # #287: invalid snapshots in a row
    fallback_total = 0                              # #287: episodes drawn by the invalid-snapshot fallback
    halt_why = ""
    try:
        while True:
            if cfg.max_iters is not None and update >= cfg.max_iters:
                stopped = "max_iters"
                break
            if time.time() - t0 >= cfg.total_seconds:
                break
            plans, mix, unavailable = _plan(cfg, pool, rng, episodes, rng2)
            tasks = [dict(params=params, reward=reward, max_frames=cfg.max_frames,
                          diagnostics=cfg.diagnostics, **p) for p in plans]
            if plog is not None:
                learner_sha = plog.learner(_actor(params, vocab))   # the weights that play this update
            base = episodes
            eps = mapper(tasks)
            if plog is not None:
                plog.games(_game_records(plog, cfg, update + 1, base, plans, eps, learner_sha))
            episodes += len(eps)
            steps += sum(len(e["actions"]) for e in eps)
            errs = _error_total(eps)
            if errs and cfg.fail_on_policy_error:
                # Stop before the update: a rollout that hit an error is not trained on.
                update += 1
                log_f.write(json.dumps({"update": update, "steps": steps, "episodes": episodes,
                                        "policy_errors": errs, "stopped": "policy_error",
                                        "elapsed_s": round(time.time() - t0, 1)}) + "\n")
                log_f.flush()
                policy_errors += errs
                stopped = "policy_error"
                break
            batch = _batch(eps, cfg.gamma, cfg.lam)
            # An empty batch (only possible with fail_on_policy_error off) skips the update.
            stats = {} if batch is None else ppo.update(
                params, batch, cfg.lr, cfg.clip, cfg.epochs, cfg.minibatch, cfg.vf, cfg.ent,
                seed=cfg.seed * 31 + update)
            update += 1
            returns = [sum(e["rewards"]) for e in eps]
            vs_base = [e for e in eps if e["opponent"] == "baseline"]
            train_wr = (sum(e["terminal"] > 0 for e in vs_base) / len(vs_base)) if vs_base else None
            ev, eval_errs = None, 0
            if cfg.eval_episodes:
                etasks = []
                for k in range(cfg.eval_episodes):
                    starts, seat, first = _combo(k)
                    etasks.append(dict(params=params, opponent=env.baseline_opponent(),
                                       starts=starts, seed=900_000 + k // len(env.TRAIN_COMBOS),
                                       learner_seat=seat, rng_seed=0, max_frames=cfg.max_frames,
                                       learner_first=first, reward=env.RewardConfig(shaping=False),
                                       greedy=True, diagnostics=cfg.diagnostics))
                evs = mapper(etasks)
                eval_errs = _error_total(evs)
                ev = {"wins": sum(e["terminal"] > 0 for e in evs),
                      "draws": sum(e["terminal"] == 0 for e in evs),
                      "losses": sum(e["terminal"] < 0 for e in evs), "n": len(evs)}
            extra = {}
            if cfg.opponent_mix:             # M5: additive keys, only for a non-default mix
                sampled = dict(mix)
                for k, n in unavailable.items():
                    sampled[k] += n
                    sampled["baseline"] -= n
                extra["opponent_sampled"] = sampled
                extra["opponent_substituted"] = dict(unavailable)
                extra["snapshot_pool_size"] = len(pool)
                if _redistribute(cfg):            # TR3-D6, additive, only with the flag
                    # #287: normal pre-snapshot redistribution (no snapshot yet attempted) and the fallback after an
                    # invalid snapshot are different keys; they never count the same episode.
                    fb = (not pool) and rejected > 0 and _gate_on(cfg)
                    extra["opponent_redistributed"] = len(eps) if (not pool and not fb) else 0
                    if _gate_on(cfg):
                        fallback_total += len(eps) if fb else 0
                        extra["opponent_invalid_fallback"] = len(eps) if fb else 0
                        extra["invalid_fallback_episodes_total"] = fallback_total
                if unavailable and not warned:
                    warned = True
                    print(f"opponent mix: no snapshot in the pool at update {update}; {NO_SNAPSHOT_RULE}",
                          file=sys.stderr)
            if _gate_on(cfg):                     # TR3-D6-r2, additive, only with the gate
                extra["snapshots_rejected"] = rejected
                extra["snapshots_rejected_consecutive"] = consecutive
            if cfg.diagnostics:
                # M3: alongside, never replacing. Stochastic = the training rollouts (sampled
                # policy, all opponents); greedy = the per-update argmax eval above (baseline).
                extra["diag"] = {"stochastic_train": diag.aggregate(_records(eps, range(base, base + len(eps))))}
                if ev is not None:
                    grecs = _records(evs, range(len(evs)))
                    extra["diag"]["greedy_eval"] = diag.aggregate(grecs)
                    extra["diag"]["greedy_eval"]["duplicates"] = diag.duplicate_label(grecs)
                if cfg.broad_eval_every and update % cfg.broad_eval_every == 0:
                    btasks, bidx = broad_eval_tasks(params, cfg.broad_eval_seeds, cfg.max_frames)
                    bevs = mapper([dict(t, diagnostics=True) for t in btasks])
                    berrs = _error_total(bevs)
                    eval_errs += berrs
                    brecs = _records(bevs, bidx)
                    extra["diag"]["broad_greedy_eval"] = diag.aggregate(brecs, by_pair=True)
                    extra["diag"]["broad_greedy_eval"]["duplicates"] = diag.duplicate_label(brecs)
                    extra["diag"]["broad_greedy_eval"]["policy_errors"] = berrs
            row = {"update": update, "steps": steps, "episodes": episodes,
                   "mean_return": float(np.mean(returns)),
                   "mean_terminal": float(np.mean([e["terminal"] for e in eps])),
                   "train_win_rate_vs_baseline": train_wr,
                   "win_rate_vs_baseline_tuning": None if ev is None else ev["wins"] / ev["n"],
                   "eval_vs_baseline_tuning": ev, "opponent_mix": mix,
                   "fallbacks": int(sum(e["fallbacks"] for e in eps)),
                   "policy_errors": errs + eval_errs, "eval_policy_errors": eval_errs,
                   "elapsed_s": round(time.time() - t0, 1), **{k: round(v, 5) for k, v in stats.items()}, **extra}
            log_f.write(json.dumps(row) + "\n"); log_f.flush()
            policy_errors += row["policy_errors"]
            if eval_errs and cfg.fail_on_policy_error:       # #47 covers the evaluation episodes too
                stopped = "policy_error"
                break
            if update % cfg.snapshot_every == 0:
                cand = _actor(params, vocab)
                ok, reason = (True, "ok")
                if _gate_on(cfg):
                    ok, reason = snapshot_gate.check_snapshot(cand, sizes)
                if ok:
                    consecutive = 0
                    pool.append(cand)
                    pool = pool[-cfg.snapshot_pool:]
                    if plog is not None:
                        plog.snapshot_added(update, pool[-1], len(pool))
                else:
                    rejected += 1
                    consecutive += 1
                    with (out / "snapshot_rejections.jsonl").open("a") as rf:
                        rf.write(json.dumps({"update": update, "reason": reason, "pool_size": len(pool),
                                             "rejected_total": rejected}) + "\n")
                    print(f"SNAPSHOT REJECTED at update {update}: {reason}; not admitted to the pool "
                          f"({rejected} rejected so far).", file=sys.stderr)
                    if consecutive >= snapshot_gate.MAX_CONSECUTIVE_INVALID:
                        halt_why = (f"{consecutive} consecutive invalid snapshots (limit "
                                       f"{snapshot_gate.MAX_CONSECUTIVE_INVALID}); last: {reason}")
            if _gate_on(cfg) and not pool and not halt_why and update >= snapshot_gate.NO_VALID_BY_UPDATE:
                halt_why = (f"no valid snapshot by update {snapshot_gate.NO_VALID_BY_UPDATE} "
                               f"({rejected} rejected)")
            if halt_why:
                stopped = "snapshot_invalid_persistent"
                break
    finally:
        log_f.close()
        if plog is not None:
            plog.close()
        if pw:
            pw.close(); pw.join()
    if stopped in ("policy_error", "snapshot_invalid_persistent"):
        summary = {"commit": _git_head(), "seed": cfg.seed, "updates": update, "episodes": episodes,
                   "steps": steps, "wall_seconds": round(time.time() - t0, 1), "stopped": stopped,
                   "policy_errors": policy_errors, "weights_sha256": None,
                   "checkpoint_chosen_by_score": False,
                   "final_check_vs_baseline_tuning_pure_python": None}
        if stopped == "snapshot_invalid_persistent":
            summary["snapshots_rejected"] = rejected
            (out / "summary.json").write_text(json.dumps(summary, indent=1))
            raise TrainingError(f"persistent snapshot validation failure at update {update}: {halt_why}. "
                                f"The run was stopped for investigation and no weights were exported. "
                                f"See {out / 'snapshot_rejections.jsonl'} and {out / 'log.jsonl'}.")
        (out / "summary.json").write_text(json.dumps(summary, indent=1))
        raise TrainingError(f"policy or encoder error: {policy_errors} error(s) in update "
                            f"{update}; the run was stopped and no weights were exported. "
                            f"See {out / 'log.jsonl'}.")
    sha = (ppo.export_json(params, out / "weights.json") if vocab is VOCAB_TR2
           else ppo.export_json(params, out / "weights.json", vocab.slots))
    final = final_check(out / "weights.json", sha, cfg.final_eval_seeds, vocab) if cfg.final_eval_seeds else None
    if final and final["failed"]:
        stopped = "final_check_policy_error"             # #47: an error in the shipped path fails the check
        policy_errors += final["policy_errors"]
        # #50: weights that failed the shipped-path check must not sit under the shipping name.
        (out / "weights.json").replace(out / "weights.failed.json")
    failed = stopped == "final_check_policy_error"
    summary = {"commit": _git_head(), "seed": cfg.seed, "updates": update, "episodes": episodes,
               "steps": steps, "wall_seconds": round(time.time() - t0, 1), "stopped": stopped,
               "policy_errors": policy_errors, "weights_sha256": sha, "checkpoint_chosen_by_score": False,
               **({"snapshots_rejected": rejected} if _gate_on(cfg) else {}),
               "weights_file": "weights.failed.json" if failed else "weights.json",
               "weights_failed": failed,
               "final_check_vs_baseline_tuning_pure_python": final}
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    return summary


def parse_mix(text: str) -> tuple:
    """`baseline=0.6,snapshot=0.4` -> (("baseline", 0.6), ("snapshot", 0.4)); "" -> ()."""
    out = []
    for part in filter(None, (p.strip() for p in text.split(","))):
        kind, _, w = part.partition("=")
        out.append((kind.strip(), float(w)))
    return tuple(out)


def build_parser() -> argparse.ArgumentParser:
    d = TrainConfig()                                    # every default comes from the config
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="tools/rl/logs/run-0")
    ap.add_argument("--seed", type=int, default=d.seed)
    ap.add_argument("--seconds", type=float, default=d.total_seconds)
    ap.add_argument("--workers", type=int, default=d.workers)
    ap.add_argument("--no-shaping", action="store_true")
    ap.add_argument("--no-diagnostics", action="store_true")
    ap.add_argument("--broad-eval-every", type=int, default=d.broad_eval_every)
    ap.add_argument("--broad-eval-seeds", type=int, default=d.broad_eval_seeds)
    ap.add_argument("--snapshot-prob", type=float, default=d.snapshot_prob)
    ap.add_argument("--snapshot-pool", type=int, default=d.snapshot_pool)
    ap.add_argument("--snapshot-every", type=int, default=d.snapshot_every)
    ap.add_argument("--opponent-mix", type=parse_mix, default=d.opponent_mix,
                    help="kind=weight,... (non-default; second RNG stream); kinds: " + ", ".join(OPPONENT_KINDS + env.SPK_KINDS + env.KICK_KINDS))
    return ap


def config_from_args(a) -> TrainConfig:
    return TrainConfig(seed=a.seed, total_seconds=a.seconds, workers=a.workers,
                       out_dir=a.out, shaping=not a.no_shaping,
                       diagnostics=not a.no_diagnostics,
                       broad_eval_every=a.broad_eval_every,
                       broad_eval_seeds=a.broad_eval_seeds,
                       snapshot_prob=a.snapshot_prob, snapshot_pool=a.snapshot_pool,
                       snapshot_every=a.snapshot_every, opponent_mix=a.opponent_mix)


def main() -> None:
    a = build_parser().parse_args()
    try:
        summary = train(config_from_args(a))
    except TrainingError as e:
        print(f"TRAINING STOPPED: {e}", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(summary, indent=1))
    if summary["stopped"] == "final_check_policy_error":
        print("TRAINING FAILED THE FINAL CHECK: the exported policy raised inference errors.",
              file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
