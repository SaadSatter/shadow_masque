"""M5 measurements for the opponent distribution (no learning: a fixed, freshly initialised policy;
`ppo.update` is never called).

    PYTHONPATH=. python -m tools.rl.m5_measure --out tools/rl/logs/m5/measure.json

1. sampling: effective opponent frequencies per update and over the first N updates, for a mix, with the
   trainer's snapshot timing (first snapshot after update `snapshot_every`);
2. divergence: for every distinct training combo (pair x seat x start slot) and several learner streams, the
   same stochastic learner plays baseline-4, baseline-disguise and baseline-weapon; paired comparison of
   outcome, final-state hash, the first opponent decision whose input differs from baseline-4's, and the
   opponent's macro shares;
3. throughput: seconds per episode and frames per episode by opponent kind.
The learner is the update-0 PPO network sampled stochastically ("PPO-like" at the start of training). It
says nothing about a trained learner; see the report."""
from __future__ import annotations

import argparse
import json
import time
from collections import Counter
from pathlib import Path

import numpy as np

from agents.rl.encoder import MACRO_SLOTS, N_FEATURES
from tools.rl import env, ppo, train

PROPOSED = (("baseline", 25.0), ("baseline-disguise", 15.0), ("baseline-weapon", 10.0), ("snapshot", 50.0))


def sampling(mix=PROPOSED, updates=100, seed=0, snapshot_every=5, pool_max=6) -> dict:
    cfg = train.TrainConfig(seed=seed, opponent_mix=mix, snapshot_every=snapshot_every)
    rng, rng2 = np.random.default_rng(seed), np.random.default_rng(seed ^ train.MIX_STREAM_XOR)
    pool, episodes = [], 0
    played, drawn, subst = Counter(), Counter(), Counter()
    per_update = []
    for u in range(1, updates + 1):
        plans, m, un = train._plan(cfg, pool, rng, episodes, rng2)
        episodes += cfg.episodes_per_iter
        played.update(m)
        for k, n in m.items():
            drawn[k] += n
        for k, n in un.items():
            drawn[k] += n
            drawn["baseline"] -= n
            subst[k] += n
        per_update.append({"update": u, "pool": len(pool), "played": dict(m), "substituted": dict(un)})
        if u % snapshot_every == 0:
            pool = (pool + [{"sizes": [1], "layers": []}])[-pool_max:]
    n = episodes
    wsum = sum(w for _, w in mix)
    return {"updates": updates, "episodes": n, "episodes_per_update": cfg.episodes_per_iter,
            "weights": {k: w / wsum for k, w in mix},
            "expected_per_update_with_pool": {k: round(cfg.episodes_per_iter * w / wsum, 2) for k, w in mix},
            "expected_per_update_without_pool": {
                k: round(cfg.episodes_per_iter * (w / wsum + (sum(x for j, x in mix if j == "snapshot") / wsum
                                                              if k == "baseline" else 0)
                                                  - (w / wsum if k == "snapshot" else 0)), 2) for k, w in mix},
            "played_share": {k: round(played[k] / n, 4) for k in train.OPPONENT_KINDS},
            "drawn_share": {k: round(drawn[k] / n, 4) for k in train.OPPONENT_KINDS},
            "substituted_episodes": dict(subst),
            "updates_without_snapshot": sum(1 for r in per_update if r["pool"] == 0),
            "first_update_with_snapshot": next((r["update"] for r in per_update if r["pool"]), None),
            "per_update_first_8": per_update[:8]}


class _Capture:
    """Patch env.make_opponent so the opponent controller of each episode can be read afterwards."""

    def __init__(self):
        self.last = None
        self._orig = env.make_opponent

    def __enter__(self):
        def wrap(opp):
            self.last = self._orig(opp)
            return self.last
        env.make_opponent = wrap
        return self

    def __exit__(self, *a):
        env.make_opponent = self._orig


def _opp(kind):
    return env.baseline_opponent() if kind == "baseline" else env.specialist_opponent(kind)


def divergence(streams=4, max_frames=None, hidden=(64, 64)) -> dict:
    params = ppo.init_params((N_FEATURES,) + tuple(hidden) + (len(MACRO_SLOTS),), 0)
    combos = list(dict.fromkeys(env.TRAIN_COMBOS))
    kinds = ("baseline", "baseline-disguise", "baseline-weapon")
    rows = []
    macro = {k: Counter() for k in kinds}
    secs, frames = {k: [] for k in kinds}, {k: [] for k in kinds}
    with _Capture() as cap:
        for (pair, seat, first) in combos:
            for r in range(streams):
                seed = 1_000 + r
                res = {}
                for k in kinds:
                    t = time.time()
                    ep = env.play_episode(params, _opp(k), env.TRAIN_STARTS[pair], seed, seat, 7_000 + r,
                                          max_frames=max_frames, learner_first=first)
                    secs[k].append(time.time() - t); frames[k].append(ep["frames"])
                    log = cap.last.log
                    macro[k].update(x["macro"] for x in log)
                    res[k] = (ep, [x["input"] for x in log])
                base_ep, base_in = res["baseline"]
                for k in kinds[1:]:
                    ep, ins = res[k]
                    n = min(len(ins), len(base_in))
                    first_div = next((i for i in range(n) if ins[i] != base_in[i]), None)
                    if first_div is None and len(ins) != len(base_in):
                        first_div = n
                    rows.append({"kind": k, "pair": pair, "group": env.TRAIN_KINDS[pair], "seat": seat,
                                 "first": first, "stream": r,
                                 "outcome_differs": ep["outcome"] != base_ep["outcome"],
                                 "state_differs": ep["snapshot_sha"] != base_ep["snapshot_sha"],
                                 "result": ep["terminal"], "base_result": base_ep["terminal"],
                                 "first_divergence_decision": first_div})
    out = {"learner": "update-0 network (hidden %s), stochastic" % (tuple(hidden),),
           "combos": len(combos), "streams": streams, "games_per_kind": len(combos) * streams,
           "max_frames": max_frames, "per_kind": {}, "macro_share": {}, "throughput": {}}
    for k in kinds:
        tot = sum(macro[k].values()) or 1
        out["macro_share"][k] = {m: round(c / tot, 4) for m, c in sorted(macro[k].items())}
        out["throughput"][k] = {"mean_seconds_per_episode": round(float(np.mean(secs[k])), 4),
                                "mean_frames_per_episode": round(float(np.mean(frames[k])), 1)}
    for k in kinds[1:]:
        rs = [r for r in rows if r["kind"] == k]

        def share(pred, rs=rs):
            return round(sum(1 for r in rs if pred(r)) / len(rs), 4)

        fd = [r["first_divergence_decision"] for r in rs if r["first_divergence_decision"] is not None]
        by_group = {}
        for g in sorted({r["group"] for r in rs}):
            gr = [r for r in rs if r["group"] == g]
            by_group[g] = {"games": len(gr), "state_differs": round(sum(r["state_differs"] for r in gr) / len(gr), 4),
                           "outcome_differs": round(sum(r["outcome_differs"] for r in gr) / len(gr), 4)}
        out["per_kind"][k] = {
            "games": len(rs), "state_differs_from_baseline4": share(lambda r: r["state_differs"]),
            "outcome_differs_from_baseline4": share(lambda r: r["outcome_differs"]),
            "opponent_input_diverges": share(lambda r: r["first_divergence_decision"] is not None),
            "first_divergence_decision": ({"n": len(fd), "min": min(fd), "median": float(np.median(fd)),
                                           "max": max(fd)} if fd else None),
            "results_wdl": {"win": sum(r["result"] > 0 for r in rs), "draw": sum(r["result"] == 0 for r in rs),
                            "loss": sum(r["result"] < 0 for r in rs)},
            "baseline4_results_wdl": {"win": sum(r["base_result"] > 0 for r in rs),
                                      "draw": sum(r["base_result"] == 0 for r in rs),
                                      "loss": sum(r["base_result"] < 0 for r in rs)},
            "by_group": by_group}
    return out


def snapshot_throughput(episodes=8) -> dict:
    params = ppo.init_params((N_FEATURES, 64, 64, len(MACRO_SLOTS)), 0)
    snap = env.snapshot_opponent(ppo.actor_dict(params))
    secs = []
    for i in range(episodes):
        pair, seat, first = env.TRAIN_COMBOS[i]
        t = time.time()
        env.play_episode(params, snap, env.TRAIN_STARTS[pair], 1_000 + i, seat, 7_000 + i, learner_first=first)
        secs.append(time.time() - t)
    return {"episodes": episodes, "mean_seconds_per_episode": round(float(np.mean(secs)), 4)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="tools/rl/logs/m5/measure.json")
    ap.add_argument("--streams", type=int, default=4)
    ap.add_argument("--updates", type=int, default=100)
    a = ap.parse_args()
    res = {"sampling": sampling(updates=a.updates), "divergence": divergence(a.streams),
           "snapshot_throughput": snapshot_throughput()}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "sampling"}, indent=1))
    s = res["sampling"]
    print(json.dumps({k: v for k, v in s.items() if k != "per_update_first_8"}, indent=1))


if __name__ == "__main__":
    main()
