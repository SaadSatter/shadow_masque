"""Read-only COUNTS for the T28-prep start distribution (Step A, decision #169).

What it does: builds the 30 x 6 world tile grid, a map-only movement graph (no engine, no policy,
no run log), the stratum and reachability of every walkable cell, and the sets U (cells already
used). `check_proposal.py` imports this module and checks the PROPOSED training set against H6 and
the remaining H7 / validation pool. Nothing here hash-orders, picks, writes or seals any H7 or
validation start.
Run from the repository root: python3 evaluation/t28prepdist/reach_counts.py
"""
import json
import sys
from collections import defaultdict

sys.path.insert(0, ".")
from evaluation import manifest, spec  # noqa: E402
from pop import arena  # noqa: E402
from pop.window import build_world  # noqa: E402
from tools.rl.env import TUNING_STARTS  # noqa: E402

W = build_world(arena.LINKS)
org = dict(W.origins)
WIDTH, HEIGHT = W.width, W.height
SPACE, WALL, SPIKES = ".", "#", "^"


def wc(r, row, c):
    return (org[r][0] + c, org[r][1] + row)


# ---- world tile grid ------------------------------------------------------------------------
tile = {}
back = {}
for r in arena.ROOMS:
    for row in range(3):
        for c in range(10):
            x, y = wc(r, row, c)
            tile[(x, y)] = arena.ROOMS[r][row][c]
            back[(x, y)] = (r, row, c)


def T(x, y):
    if y < 0:
        return WALL
    if y >= HEIGHT:
        return "below"
    if x < 0 or x >= WIDTH or (x, y) not in tile:
        return WALL
    return tile[(x, y)]


def supported(x, y):
    return T(x, y) not in (SPACE, WALL, "below")


def standable(x, y):          # a cell a rival can stand on and survive (spikes kill)
    return supported(x, y) and T(x, y) != SPIKES


def blocks(x, y):
    return T(x, y) == WALL


# ---- movement graph (directed). "nojump": walk, step-off fall, hang-drop, climb up. -------
def fall_end(x, y, hang):
    """Where a fall that starts at (x, y) ends; None if it kills (3+ rows, spikes, off-world)."""
    rows = 0
    while True:
        y += 1
        rows += 1
        if T(x, y) == "below":
            return None
        if supported(x, y):
            break
    if T(x, y) == SPIKES or rows - hang >= 3:
        return None
    return (x, y)


def edges(n, jumps):
    x, y = n
    out = set()
    for d in (-1, 1):
        nx = x + d
        if 0 <= nx < WIDTH and not blocks(nx, y):
            if supported(nx, y):
                if T(nx, y) != SPIKES:
                    out.add((nx, y))
            else:                                   # step off an edge: fall (2 rows hurts)
                e = fall_end(nx, y, 0)
                if e and e[1] - y <= 2:
                    out.add(e)
                e = fall_end(nx, y, 1)              # hang from the ledge, then drop (one row less)
                if e:
                    out.add(e)
            if T(x, y - 1) == SPACE and not blocks(nx, y - 1) and supported(nx, y - 1) \
                    and T(nx, y - 1) != SPIKES:
                out.add((nx, y - 1))                # climb up onto the ledge ahead and above
        if jumps:
            for span in (3, 4):
                tgt = None
                for i in range(1, span + 1):
                    cx = x + d * i
                    if not (0 <= cx < WIDTH) or blocks(cx, y):
                        break
                    tgt = cx
                if tgt is not None and standable(tgt, y):
                    out.add((tgt, y))
    out.discard(n)
    return out


nodes = [k for k in tile if standable(*k)]
G = {}
for lvl in ("nojump", "jump"):
    g = {n: edges(n, lvl == "jump") for n in nodes}
    G[lvl] = {n: {m for m in es if m in g} for n, es in g.items()}


def reach(g, s):
    seen, stack = {s}, [s]
    while stack:
        for m in g[stack.pop()]:
            if m not in seen:
                seen.add(m)
                stack.append(m)
    return seen


def scc_of(g, s):
    rev = defaultdict(set)
    for a, bs in g.items():
        for b in bs:
            rev[b].add(a)
    seen, stack = {s}, [s]
    while stack:
        for m in rev[stack.pop()]:
            if m not in seen:
                seen.add(m)
                stack.append(m)
    return reach(g, s) & seen


# ---- floor cells (the evaluation spec's test), strata, used sets --------------------------
floor = {wc(r, row, c): (r, row, c) for r in arena.ROOMS for row in range(3) for c in range(10)
         if spec._floor_ok(r, row, c)}
STRATUM = {0: "upper", 1: "mid", 2: "ground"}          # by the room row of the cell


def strat(cell):
    return STRATUM[floor[cell][1]]


def post_t(g):
    r, row, (c0, c1) = g[0], g[1], g[2]
    return (wc(r, row, c0)[1], wc(r, row, c0)[0], wc(r, row, c1)[0])


src = defaultdict(set)
for pair in TUNING_STARTS:
    for s in pair:
        src["training"].add(wc(*s[:3]))
for v in arena.STARTS.values():
    src["default"].add(wc(*v[:3]))
P = {post_t(g) for g in arena.GUARD_POSTS.values()}
for sc in manifest.load_tuning().values():
    for st in sc.starts:
        for r in st.rivals.values():
            src["scenario"].add(wc(*r[:3]))
        for g in st.guards.values():
            P.add(post_t((g[0], g[1], g[2])))
for st in json.load(open("evaluation/heldout/H6.json"))["scenarios"][0]["starts"]:
    for r in st["rivals"].values():
        src["H6"].add(wc(*r[:3]))
    for g in st["guards"].values():
        P.add(post_t(g))
U_old = set().union(*src.values())

A0 = wc(*arena.STARTS["A"][:3])
B0 = wc(*arena.STARTS["B"][:3])
TRUNK = {lvl: scc_of(G[lvl], A0) for lvl in G}


def classify(lvl, c):
    """strong: mutually reachable with the trunk; out: can leave to the trunk, cannot be
    re-entered from it; in: reached from the trunk, cannot return; none: neither."""
    if c in TRUNK[lvl]:
        return "strong"
    if reach(G[lvl], c) & TRUNK[lvl]:
        return "out"
    if c in reach(G[lvl], A0):
        return "in"
    return "none"


if __name__ == "__main__":
    print("world", WIDTH, "x", HEIGHT, "| walkable floor cells:", len(floor),
          "| standable nodes:", len(nodes))
    print("strata of floor cells:", {s: sum(1 for c in floor if strat(c) == s) for s in STRATUM.values()})
    print("used cells U_old:", len(U_old), {k: len(v) for k, v in sorted(src.items())},
          "(sources overlap)")
    print("U_old by stratum:", {s: sum(1 for c in U_old if strat(c) == s) for s in STRATUM.values()})
    print("used posts P:", len(P))
    for lvl in ("nojump", "jump"):
        cls = {c: classify(lvl, c) for c in floor}
        print(f"\n[{lvl}] trunk = SCC of default start A: {len(TRUNK[lvl])} nodes; default B in trunk:",
              B0 in TRUNK[lvl])
        for k in ("strong", "out", "in", "none"):
            cs = [c for c in floor if cls[c] == k]
            print(f"  {k:6}: {len(cs):3}", {s: sum(1 for c in cs if strat(c) == s) for s in STRATUM.values()})
        print("  U_old cells not strong:", sorted(c for c in U_old if cls[c] != "strong"))
        free = set(floor) - U_old
        print("  free cells (floor, not in U_old):", len(free),
              {k: sum(1 for c in free if cls[c] == k) for k in ("strong", "out", "in", "none")})
        print("  free strong by stratum:",
              {s: sum(1 for c in free if cls[c] == "strong" and strat(c) == s) for s in STRATUM.values()})
