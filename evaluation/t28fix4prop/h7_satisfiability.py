"""Read-only satisfiability COUNT for the proposed H7 world rule (T28-fix4-prop re-review).

Counts candidates only. It does not hash-order, pick, write or seal any start, so no H7 or
validation start is generated. It reads arena layouts, tuning starts, tuning scenario starts and
the cells and posts of H6 (the rule's inputs U and P). No policy, result or run log is read.
Run from the repository root: python3 evaluation/t28fix4prop/h7_satisfiability.py
"""
import json
import sys

sys.path.insert(0, ".")
from evaluation import manifest, spec  # noqa: E402
from pop import arena  # noqa: E402
from pop.window import build_world  # noqa: E402
from tools.rl.env import TUNING_STARTS  # noqa: E402

W = build_world(arena.LINKS)
org = dict(W.origins)


def wc(r, row, c):
    return (org[r][0] + c, org[r][1] + row)


floor = {}
for r in arena.ROOMS:
    for row in range(3):
        for c in range(10):
            if spec._floor_ok(r, row, c):
                floor[wc(r, row, c)] = (r, row, c)
print("world", W.width, "x", W.height, "| walkable floor cells:", len(floor),
      "| of 180 cells; row 2 of rooms only:", sum(1 for v in floor.values() if v[1] == 2))


def post_t(g):
    r, row, (c0, c1) = g[0], g[1], g[2]
    return (wc(r, row, c0)[1], wc(r, row, c0)[0], wc(r, row, c1)[0])


U = {wc(*s[:3]) for pair in TUNING_STARTS for s in pair}
U |= {wc(*v[:3]) for v in arena.STARTS.values()}
P = {post_t(g) for g in arena.GUARD_POSTS.values()}
for sc in manifest.load_tuning().values():
    for st in sc.starts:
        U |= {wc(*r[:3]) for r in st.rivals.values()}
        P |= {post_t((g[0], g[1], g[2])) for g in st.guards.values()}
for st in json.load(open("evaluation/heldout/H6.json"))["scenarios"][0]["starts"]:
    U |= {wc(*r[:3]) for r in st["rivals"].values()}
    P |= {post_t(g) for g in st["guards"].values()}
print("used cells U:", len(U), "| used posts P:", len(P))

cand = set(floor) - U
print("\nrival cell candidates (floor, not in U):", len(cand))
nb = {a: sum(1 for b in cand if b != a and abs(b[0] - a[0]) >= 9) for a in cand}
v = sorted(nb.values())
print("B options per A (|dcol|>=9): min", v[0], "median", v[len(v) // 2], "max", v[-1],
      "| A with zero:", sum(1 for x in v if x == 0))
left = [a for a in cand if a[0] <= 10]
right = [a for a in cand if a[0] >= 19]
print("candidates col<=10:", len(left), " col>=19:", len(right),
      "-> disjoint pairs guaranteed (any left with any right is >=9 apart):", min(len(left), len(right)),
      "(need 8 for H7, 8 more for validation batch b = 16)")
print("candidates by room:", {r: sum(1 for a in cand if floor[a][0] == r) for r in arena.ROOMS})
print("candidates by world row:", {r: sum(1 for a in cand if a[1] == r) for r in range(6)})
print("max separation attainable in-world: 29; pairs with sep>=9 exist for every column <=20 or >=9")


def spans(pool, within_room):
    res = set()
    for (c0, row) in pool:
        for w in (2, 3, 4):
            cells = [(c0 + i, row) for i in range(w)]
            if all(x in pool for x in cells):
                if within_room and len({floor[x][0] for x in cells}) > 1:
                    continue
                res.add((row, c0, c0 + w - 1))
    return res


s_any, s_room = spans(set(floor), False), spans(set(floor), True)
print("\npost spans of 2-4 floor cells: any:", len(s_any), "| within one room:", len(s_room),
      "| straddle two rooms (engine tuples are room-local, cannot be expressed):", len(s_any - s_room))
new = s_room - P
print("new within-room spans (not in P):", len(new), "by world row:",
      {r: sum(1 for s in new if s[0] == r) for r in range(6)})
# 32 guards needed (2 per start, 16 starts incl. validation batch): conflicts exclude rival cells and
# need >=5 columns from rivals on same or adjacent rows, and guard 2 >=9 columns from guard 1.
print("distinct new spans needed: 32 (16 starts x 2 guards), H7 and batch b share none")
rows = {}
for s in new:
    rows.setdefault(s[0], []).append(s)
print("rows with new spans:", {r: len(x) for r, x in sorted(rows.items())})
# can two spans exist 9 columns apart (guard 2 vs guard 1)? count spans pairs with gap >= 9
ok = sum(1 for a in new for b in new if b[1] - a[2] >= 9 or a[1] - b[2] >= 9)
print("ordered span pairs with columns >=9 apart (ignores 'from guard 1's span' edge definition):", ok)
