"""AI3 Gate 2 seat-swapped duels on arena starts that Saad's TR-4 work did not use.

Evaluation Specialist harness. It changes no gameplay, trainer or weights. Starts: a fresh pool drawn with
`START_SEED` from supported floor cells of the arena, excluding every cell that appears in the TR-4
start files, the training distribution and TUNING_STARTS. H6 and H7 files are never read or run here.
Usage: python -m evaluation.ai3.duels X Y [--workers N] [--out file.json]
"""
from __future__ import annotations

import argparse
import json
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace

from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner

START_SEED = 6061977            # fresh, not Saad's 4098277
MATCH_SEED = 31337001
PAIRS = 24
ROOT = Path(__file__).resolve().parent.parent.parent
FLOORS = {"_", "P", "t"}        # plain floor, pillar, torch: supported, not spikes/loose/gates/plates
SEP_COLS, KEEPOUT = 9, 5
ORIGINS = None


def _origins():
    global ORIGINS
    if ORIGINS is None:
        from evaluation.e1_variants import _ORIGINS
        ORIGINS = _ORIGINS
    return ORIGINS


def used_cells() -> set:
    cells = set()
    for f in (ROOT / "docs/final/evaluation/tr4").rglob("*.json"):
        d = json.loads(f.read_text())
        s = d.get("starts") if isinstance(d, dict) and "starts" in d else d
        if isinstance(s, dict) and all(isinstance(v, list) for v in s.values()):
            for pair in s.values():
                try:
                    for st in pair:
                        cells.add(tuple(st[:3]))
                except TypeError:
                    pass
    from tools.rl import env
    for pair in list(env.TRAIN_STARTS) + list(env.TUNING_STARTS):
        for st in pair:
            cells.add(tuple(st[:3]))
    return cells


def _world(room, row, col):
    x0, y0 = _origins()[room]
    return x0 + col, y0 + row


def rules_ok(a, b) -> bool:
    (ax, ay), (bx, by) = _world(*a[:3]), _world(*b[:3])
    if abs(ax - bx) < SEP_COLS:
        return False
    for room, row, (c0, c1), _f in arena.GUARD_POSTS.values():
        gx0, gy = _world(room, row, c0)
        gx1 = gx0 + (c1 - c0)
        for x, y in ((ax, ay), (bx, by)):
            if y == gy and gx0 <= x <= gx1:
                return False
            if abs(y - gy) <= 1 and (0 if gx0 <= x <= gx1 else min(abs(x - gx0), abs(x - gx1))) < KEEPOUT:
                return False
    return True


def fresh_pairs():
    used = used_cells()
    pool = sorted((r, row, c) for r, rows in arena.ROOMS.items() for row, line in enumerate(rows)
                  for c, ch in enumerate(line) if ch in FLOORS and (r, row, c) not in used)
    rng = random.Random(START_SEED)
    out = []
    while len(out) < PAIRS:
        a, b = rng.sample(pool, 2)
        sa, sb = (*a, rng.choice((1, -1))), (*b, rng.choice((1, -1)))
        if rules_ok(sa, sb):
            out.append((sa, sb))
    return out


def controller(name):
    if name == "default":
        from agents.versus_baseline import make_baseline
        return make_baseline()
    from server import ai_trio
    return ai_trio.make_controller("ai-" + name)


def play(task):
    x, y, x_seat, x_first, pair, seed = task
    sa, sb = pair
    mine, theirs = (sa, sb) if x_first else (sb, sa)
    y_seat = "B" if x_seat == "A" else "A"
    place = {x_seat: mine, y_seat: theirs}
    factory = lambda: VersusEpisode(arena.situation("A"), place, 0, 3600, arena.GUARD_POSTS)
    ctrls = {x_seat: controller(x), y_seat: controller(y)}
    runner = VersusRunner(factory, ctrls, copy_mode="json", threaded=False,
                          limits=VersusLimits(timeout_s=60))
    res = runner.run(seed)
    ws = res["winner_seat"]
    outcome = "X" if ws == x_seat else ("Y" if ws == y_seat else "draw")
    reason = res["outcome"]["reason"]
    fb = {s: res["seats"][s]["fallbacks"] for s in "AB"}
    return dict(x_seat=x_seat, x_first=x_first, seed=seed, outcome=outcome, reason=reason,
                frames=res["frames"], status=res["status"], fallbacks=fb, trace=res["final_snapshot_sha256"][:12])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("x"); ap.add_argument("y")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--pairs", type=int, default=PAIRS)
    ap.add_argument("--out")
    a = ap.parse_args()
    pairs = fresh_pairs()[:a.pairs]
    tasks = []
    for i, pair in enumerate(pairs):
        for seat in "AB":
            for first in (True, False):
                tasks.append((a.x, a.y, seat, first, pair, MATCH_SEED + i))
    with ProcessPoolExecutor(a.workers) as ex:
        games = list(ex.map(play, tasks))
    c = {k: sum(g["outcome"] == k for g in games) for k in ("X", "Y", "draw")}
    timeouts = sum("time" in str(g["reason"]) or g["frames"] >= 3600 for g in games)
    summary = dict(x=a.x, y=a.y, games=len(games), x_wins=c["X"], y_wins=c["Y"], draws=c["draw"],
                   timeouts=timeouts, fallbacks=sum(sum(g["fallbacks"].values()) for g in games),
                   aborted=sum(g["status"].startswith("aborted") for g in games),
                   reasons={r: sum(g["reason"] == r for g in games) for r in {g["reason"] for g in games}})
    print(json.dumps(summary))
    if a.out:
        Path(a.out).write_text(json.dumps(dict(summary=summary, pairs=pairs, games=games), indent=1))


if __name__ == "__main__":
    main()
