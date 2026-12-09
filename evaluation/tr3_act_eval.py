"""TR3-ACT-eval (Gate 2): evaluation harness for the TR-3 kicking bot and TR-3 vocabulary.

Offline, no training, no network, no held-out file. Starts are the 8 TUNING_STARTS ground pairs
(`tools/rl/env.py`), the tuning split. Modes (JSON on stdout):

  parity   legacy controllers only (works unchanged on d312a56): outcome, frames, decision chain and
           final-state hash per game, so two commits can be compared line by line.
  matches  baseline-kick-v1 against TR-2, spk4, baseline-4, disguise and lurk, seat-swapped, several
           seeds, with KickMeter counts alongside the result.
  phases   explicit early / middle / late flip-cancellation kicks by a probe driver (engine legal list
           only) and the kick bot's own press log.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter

from agents.modes import make_controller
from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner

EVERY = 6


def tuning_starts():
    from tools.rl import env
    return env.TUNING_STARTS


def make(name: str):
    if name == "lurk":
        from agents.lurk_baseline import make_lurk_baseline
        return make_lurk_baseline()
    return make_controller(name)


# controller label -> make_controller / lurk name
LEGACY = {"tr2": "ai", "b4": "baseline-4-spk1", "dis": "baseline-disguise-spk1", "spk1": "baseline-weapon-spk1",
          "spk2": "baseline-weapon-spk2", "spk3": "baseline-weapon-spk3", "spk4": "baseline-weapon-spk4",
          "lurk": "lurk", "base": "baseline", "wpn": "baseline-weapon", "disold": "baseline-disguise"}


def combos():
    """8 pairs x seat x which start the focal seat takes = 32."""
    return [(p, seat, first) for p in range(len(tuning_starts())) for seat in "AB" for first in (True, False)]


def play(focal, opp, p, seat, first, seed, meter=None, frames=3600):
    a, b = tuning_starts()[p]
    mine, theirs = (a, b) if first else (b, a)
    other = "B" if seat == "A" else "A"
    starts = {seat: mine, other: theirs}

    def base():
        return VersusEpisode(arena.situation("A"), starts, 0, frames, arena.GUARD_POSTS)

    factory = base
    if meter is not None:
        from agents.rl.tr3 import metered_episode_factory
        factory = metered_episode_factory(base, meter)
    res = VersusRunner(factory, {seat: focal, other: opp}, decision_every=EVERY,
                       limits=VersusLimits(max_frames=frames), copy_mode="json", threaded=False,
                       clock=lambda: 0.0).run(seed)
    chain = hashlib.sha256()
    inputs = {s: Counter() for s in "AB"}
    for s in "AB":
        for r in res["traces"][s]:
            chain.update((r["obs_sha256"] + r["legal_sha256"] + str(r["input"]) + str(r.get("source"))).encode())
            inputs[s][r["input"]] += 1
    o = res["outcome"]
    return {"seat": seat, "other": other, "frames": res["frames"], "reason": o.get("reason"),
            "winner": (o.get("reason") or "").split(":")[1] if str(o.get("reason")).startswith("won:") else None, "outcome": json.dumps(o, sort_keys=True, default=str),
            "status": str(res["status"]), "chain": chain.hexdigest(), "final": res["final_snapshot_sha256"],
            "fallbacks": {s: res["seats"][s]["fallbacks"] for s in "AB"},
            "inputs": {s: dict(inputs[s]) for s in "AB"}}


def run_parity(args):
    focals = args.focals.split(",")
    opps = args.opps.split(",")
    rows = []
    for f in focals:
        for o in opps:
            for (p, seat, first) in combos():
                g = play(make(LEGACY[f]), make(LEGACY[o]), p, seat, first, args.seed)
                rows.append({"id": f"{f}-v-{o}/p{p}/{seat}/{int(first)}", "frames": g["frames"], "reason": g["reason"],
                             "winner": g["winner"], "outcome": g["outcome"], "chain": g["chain"], "final": g["final"],
                             "fb": g["fallbacks"]})
    json.dump(rows, sys.stdout)


def run_matches(args):
    from agents.rl import tr3
    from agents.rl.tr3 import KickMeter
    if args.window:
        tr3.KICK_DAMAGE_WINDOW = args.window         # evaluation only: review of the 60-frame window
    rows = []
    for o in args.opps.split(","):
        for seed in range(args.seed, args.seed + args.seeds):
            for (p, seat, first) in combos():
                m = KickMeter()
                kb = make("baseline-kick-v1")
                g = play(kb, make(LEGACY[o]), p, seat, first, seed, meter=m)
                me = seat
                rows.append({"opp": o, "seed": seed, "p": p, "seat": seat, "first": first, "frames": g["frames"],
                             "reason": g["reason"], "winner": g["winner"], "kick": m.counts[me],
                             "opp_kick": m.counts[g["other"]], "flips": kb.executor.flips,
                             "kick_log": kb.executor.kick_log, "fallbacks": g["fallbacks"], "status": g["status"],
                             "inputs": g["inputs"][me]})
    json.dump(rows, sys.stdout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("parity", "matches"))
    ap.add_argument("--focals", default="tr2,b4,dis,spk1,spk2,spk3,spk4,lurk,base")
    ap.add_argument("--opps", default="b4,spk4,dis,lurk")
    ap.add_argument("--seed", type=int, default=10_000)
    ap.add_argument("--seeds", type=int, default=3)
    ap.add_argument("--window", type=int, default=0)
    args = ap.parse_args()
    {"parity": run_parity, "matches": run_matches}[args.mode](args)


if __name__ == "__main__":
    main()
