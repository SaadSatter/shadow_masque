"""Summarise run.py outputs (new vs old engine). Wilson 95 percent intervals, point estimates only."""
import json, sys
from collections import Counter, defaultdict
from math import sqrt
def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z*z/n; c = p + z*z/(2*n); h = z*sqrt(p*(1-p)/n + z*z/(4*n*n))
    return ((c-h)/d, (c+h)/d)
new = json.load(open(sys.argv[1])); old = json.load(open(sys.argv[2]))
def tot(d):
    t = Counter(); [t.update(r["sweep"]) for r in d["rows"]]; return t
for name, d in (("NEW 899c1f7 (deeb1b3a)", new), ("OLD 6df17609", old)):
    rs = d["rows"]
    print(name, "games", len(rs), "aborted/non-terminal", sum(r["aborted"] or r["reason"].startswith("abort") for r in rs),
          "status", dict(Counter(r["status"] for r in rs)), "fallbacks", sum(r["fb"] for r in rs),
          "replay", Counter(str(x["match"]) for x in d["replay"]), "wall_s", round(d["wall_s"]))
    print("  sweep counters"); [print("   ", k, v) for k, v in sorted(tot(d).items())]
    print("  reasons", dict(Counter(r["reason"] for r in rs).most_common(8)))
def table(d):
    c = defaultdict(Counter)
    for r in d["rows"]: c[(r["foc"], r["opp"])][r["result"]] += 1
    return c
tn, to = table(new), table(old)
names = ["default", "hunter", "disarmer", "skirmisher", "tr3"]
print("\nfocal-vs-opp win% (draw%) new | old | games identical (final hash)")
oldby = {(r["foc"], r["opp"], r["p"], r["seat"], r["first"], r["seed"]): r for r in old["rows"]}
for f in names:
    for o in names:
        n = tn[(f, o)]; m = to[(f, o)]; N = sum(n.values())
        same = sum(oldby[(r["foc"], r["opp"], r["p"], r["seat"], r["first"], r["seed"])]["final"] == r["final"]
                   for r in new["rows"] if r["foc"] == f and r["opp"] == o)
        lo, hi = wilson(n["win"], N); lo2, hi2 = wilson(m["win"], N)
        print(f"{f:10s} v {o:10s} n={N} new W{n['win']/N:5.1%} [{lo:.2f},{hi:.2f}] D{n['draw']/N:5.1%} L{n['loss']/N:5.1%} | "
              f"old W{m['win']/N:5.1%} [{lo2:.2f},{hi2:.2f}] D{m['draw']/N:5.1%} L{m['loss']/N:5.1%} | identical {same}/{N}")
print("\ndisarm counters per focal controller (rows where that controller is focal; counter is both seats)")
for lab, d in (("new", new), ("old", old)):
    by = defaultdict(Counter)
    for r in d["rows"]:
        by[r["foc"]]["games"] += 1
        for k, v in r["sweep"].items(): by[r["foc"]][k] += v
    for f in names: print(lab, f, dict(by[f]))
diff = [r for r in new["rows"] if oldby[(r["foc"], r["opp"], r["p"], r["seat"], r["first"], r["seed"])]["final"] != r["final"]]
print("games with different final hash:", len(diff), "of", len(new["rows"]))
print("  by pair:", dict(Counter((r["foc"], r["opp"]) for r in diff)))
print("  result flips:", sum(oldby[(r["foc"], r["opp"], r["p"], r["seat"], r["first"], r["seed"])]["result"] != r["result"] for r in diff))
