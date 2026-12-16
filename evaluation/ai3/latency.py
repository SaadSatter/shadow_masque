"""AI3 Gate 2: the 0.04 s budget through the production path (ai_trio.make_seat_rival behind
server.rival.TimeLimitedRival), seat B, against the Default scripted baseline in seat A, one call per tick as
the server makes them. Run with and without background CPU load (the caller starts the load).
Usage: python -m evaluation.ai3.latency [--games N] [--tag label]"""
from __future__ import annotations

import argparse
import json
import statistics
import time

from agents.versus_baseline import make_baseline
from pop import arena
from pop.versus import VersusEpisode
from server import ai_trio
from server.rival import DEFAULT_BUDGET_S, TimeLimitedRival
from evaluation.ai3.duels import fresh_pairs, MATCH_SEED


def one(choice, pair, seed, pace=False):
    ep = VersusEpisode(arena.situation("A"), {"A": pair[0], "B": pair[1]}, 0, 3600, arena.GUARD_POSTS)
    ep.reset(seed)
    base = make_baseline()
    base.reset(seed)
    inner = ai_trio.make_seat_rival(choice)
    inner.reset(seed)
    rival = TimeLimitedRival(inner, DEFAULT_BUDGET_S)
    times, due = [], 0
    n = 0
    while ep.outcome()["status"] == "ongoing":
        frame = ep.outcome()["frames"]
        if frame % 6 == 0:
            legal = tuple(ep.legal_actions("A"))
            if legal:
                act = base.decide(ep.observe("A"), legal)
                if act:
                    ep.step("A", act)
        t = time.perf_counter()
        obs, legal = ep.observe("B"), ep.legal_actions("B")
        act = rival(obs, legal)
        dt = time.perf_counter() - t
        if n % 6 == 0:
            times.append(dt)
        n += 1
        if act is not None:
            ep.step("B", act)
        ep.tick()
        if pace:
            time.sleep(max(0.0, 1 / 12 - (time.perf_counter() - t)))
    rival.close()
    return dict(times=times, slow=rival.slow, fallback_log=len(inner.fallback_log),
                fallbacks=inner.fallbacks, outcome=ep.outcome()["reason"], frames=ep.outcome()["frames"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--games", type=int, default=6)
    ap.add_argument("--tag", default="")
    ap.add_argument("--pace", action="store_true", help="sleep to 12 Hz like the server")
    ap.add_argument("--choices", nargs="*", default=list(ai_trio.CHOICES))
    a = ap.parse_args()
    pairs = fresh_pairs()
    out = {}
    for choice in a.choices:
        times, slow, fbl, fb, frames = [], 0, 0, 0, 0
        for i in range(a.games):
            r = one(choice, pairs[i], MATCH_SEED + i, a.pace)
            times += r["times"]; slow += r["slow"]; fbl += r["fallback_log"]; fb += r["fallbacks"]; frames += r["frames"]
        times.sort()
        q = lambda p: times[min(len(times) - 1, int(p * len(times)))]
        out[choice] = dict(decisions=len(times), frames=frames, median_ms=round(1000 * statistics.median(times), 2),
                           p95_ms=round(1000 * q(.95), 2), p99_ms=round(1000 * q(.99), 2), max_ms=round(1000 * times[-1], 2),
                           over_budget=sum(t > DEFAULT_BUDGET_S for t in times), slow_replaced=slow,
                           fallback_log_entries=fbl, controller_failures=fb)
    print(a.tag, json.dumps(out))


if __name__ == "__main__":
    main()
