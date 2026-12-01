"""Separation and pool-size proof for the proposed training set (T28-prep Step A).

Counts only. It does not hash-order, pick, write or seal any H7 or validation start. The H7 pool
here is the plain set difference "walkable floor cell, strongly connected, not used"; the actual H7
rule (Step B) applies its own ordering to it later.
Run from the repository root (after propose_training_set.py): python3 evaluation/t28prepdist/check_separation.py
"""
import json
import sys
from collections import Counter

sys.path.insert(0, ".")
from evaluation.t28prepdist import reach_counts as R  # noqa: E402

dist = json.load(open("evaluation/t28prepdist/train_distribution.json"))
pairs = dist["pairs"]
cell = lambda s: R.wc(*s[:3])  # noqa: E731
T_cells = {cell(s) for p in pairs for s in p["starts"]}
T_new = T_cells - R.src["training"]
H6 = R.src["H6"]
SC = R.src["scenario"]

print("pairs:", len(pairs), Counter(p["kind"] for p in pairs), "| cells in T:", len(T_cells),
      "| new cells:", len(T_new))

# --- 1. every training cell is a valid, connected start ---
bad = [c for c in T_new if c not in R.floor or R.classify("nojump", c) != "strong"]
print("NEW training cells not floor or not strongly connected (no-jump level):", bad)
assert not bad
old_nj = sorted(c for c in R.src["training"] if R.classify("nojump", c) != "strong")
print("OLD training cells that need a jump (spike cut-off, rooms 4 and 5 bottom row):", old_nj)
bad_j = [c for c in T_cells if R.classify("jump", c) != "strong"]
assert not bad_j
for p in pairs:                                   # both rivals in one strongly connected component
    a, b = (cell(s) for s in p["starts"])
    assert a != b and a in R.TRUNK["jump"] and b in R.TRUNK["jump"], p["id"]
print("every pair: two distinct cells, each in the trunk component at the jump level: OK;",
      "pairs with both cells strong WITHOUT jumps:",
      sum(1 for p in pairs if all(cell(s) in R.TRUNK["nojump"] for s in p["starts"])), "of", len(pairs))

# --- 2. strict separation from H6 (cells), scenarios do not matter for the claim ---
print("T intersect H6 cells:", sorted(T_cells & H6), "| new cells intersect H6:", sorted(T_new & H6))
assert not (T_new & H6) and not (T_new & R.U_old)
print("new training cells intersect any used cell (training, default, scenario, H6):",
      sorted(T_new & R.U_old))
old_T_vs_H6 = sorted(R.src["training"] & H6)
print("OLD training cells intersect H6 (must be empty, T07-fix1):", old_T_vs_H6)
assert not old_T_vs_H6

# --- 3. share of start slots by stratum, weighted ---
slots = Counter()
for p in pairs:
    for s in p["starts"]:
        slots[R.strat(cell(s))] += p["weight"]
tot = sum(slots.values())
print("weighted start slots by stratum:", {k: f"{v} ({100*v/tot:.0f}%)" for k, v in sorted(slots.items())},
      "| total", tot)
units = sum(p["weight"] for p in pairs)
print("pair-weight units:", units, "| combos in one round-robin cycle (x4):", units * 4)
print("weight share by kind:", {k: f"{100*sum(p['weight'] for p in pairs if p['kind']==k)/units:.0f}%"
                                for k in sorted({p['kind'] for p in pairs})})
seps = [abs(cell(p["starts"][0])[0] - cell(p["starts"][1])[0]) for p in pairs]
print("column separation of pairs: >=9:", sum(1 for s in seps if s >= 9), "of", len(seps),
      "| weighted share >=9:", f"{100*sum(p['weight'] for p, s in zip(pairs, seps) if s >= 9)/units:.0f}%")

# --- 4. what is left for H7 and validation batch (b) ---
for lvl in ("nojump",):
    free0 = {c for c in R.floor if c not in R.U_old and R.classify(lvl, c) == "strong"}
    pool = free0 - T_new
    print(f"\npool before T_new: {len(free0)} | after: {len(pool)}")
    print("pool by stratum:", {s: sum(1 for c in pool if R.strat(c) == s) for s in R.STRATUM.values()})
    print("pool by world row:", {y: sum(1 for c in pool if c[1] == y) for y in range(6)})
    print("pool by room:", {r: sum(1 for c in pool if R.floor[c][0] == r) for r in sorted(R.arena.ROOMS)})
    L = [c for c in pool if c[0] <= 10]
    Rr = [c for c in pool if c[0] >= 19]
    nb = sorted(sum(1 for b in pool if abs(b[0] - a[0]) >= 9) for a in pool)
    print("disjoint 9-column pairs guaranteed (col<=10 vs col>=19):", min(len(L), len(Rr)),
          "(L", len(L), "R", len(Rr), ") | need 16 (H7 8 + batch b 8)")
    print("B options per A (>=9 cols): min", nb[0], "median", nb[len(nb) // 2], "max", nb[-1])
    # keep-out S2: no H7/validation cell within 1 column on the same world row of any training cell
    near = {c for c in pool if any((t[1] == c[1] and abs(t[0] - c[0]) <= 1) for t in T_cells)}
    pool2 = pool - near
    L2 = [c for c in pool2 if c[0] <= 10]
    R2 = [c for c in pool2 if c[0] >= 19]
    print(f"S2 (also keep out +-1 column, same world row, of any training cell): removes {len(near)}"
          f" -> pool {len(pool2)} | by stratum", {s: sum(1 for c in pool2 if R.strat(c) == s)
                                                for s in R.STRATUM.values()},
          "| L", len(L2), "R", len(R2), "-> disjoint pairs", min(len(L2), len(R2)))
    nb2 = sorted(sum(1 for b in pool2 if abs(b[0] - a[0]) >= 9) for a in pool2)
    print("   B options per A: min", nb2[0], "median", nb2[len(nb2) // 2], "max", nb2[-1])
    # distance of each pool cell to the nearest training cell on the same world row
    def dist_row(c):
        ds = [abs(t[0] - c[0]) for t in T_cells if t[1] == c[1]]
        return min(ds) if ds else None
    d = Counter(("none on row" if dist_row(c) is None else
                 "1" if dist_row(c) == 1 else "2-3" if dist_row(c) <= 3 else ">=4") for c in pool)
    print("pool cells by distance to the nearest training cell on the same world row:", dict(d))
    print("pool cells that sit in the same room and room row as a training cell:",
          sum(1 for c in pool if any(R.floor[t][:2] == R.floor[c][:2] for t in T_cells)), "of", len(pool))

# --- 5. guard posts: training keeps the default two posts; counts left for H7 ---
print("\ntraining guard posts: the default two only (arena.GUARD_POSTS); used posts P:", len(R.P))
print("training cells on a world row with a default guard post (row 5):",
      sum(1 for c in T_cells if c[1] == 5), "| new ledge cells on rows 3-4 and 0-2:",
      Counter(c[1] for c in T_new))
