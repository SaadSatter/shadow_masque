"""QA: independent recount of the SD-1 report's headline numbers from the REGENERATED derived data.

    python3 recount.py REGEN_DIR

REGEN_DIR holds sd1_games.json and sd1_picks.json written by a fresh `sd1_replay.py all` run (not the
committed files). Counting logic here is written separately from sd1_analyze.py.
"""
import json
import sys
from collections import Counter

d = sys.argv[1]
games = json.load(open(f"{d}/sd1_games.json"))["games"]
P = json.load(open(f"{d}/sd1_picks.json"))
cols = P["cols"]
ix = {c: i for i, c in enumerate(cols)}
rows = P["rows"]

print("games", len(games), Counter((g["opp"], g["result"]) for g in games))
print("opp/set", Counter((g["set"], g["opp"]) for g in games))

# never-sighted draws
b4 = [g for g in games if g["opp"] == "b4" and g["set"] in ("train", "V7", "val", "V")]
print("sets seen", sorted({g["set"] for g in games}))
b4 = [g for g in games if g["opp"] == "b4"]
print("b4 games", len(b4))
d4 = [g for g in b4 if g["result"] == "draw"]
print("b4 draws", len(d4), "never sighted", sum(g["first_sight"] is None or g["me"].get("never_sighted") for g in d4))
alld = [g for g in games if g["result"] == "draw" and g["opp"] != "self"]
print("draw rows vs scripted opponents", len(alld),
      "never sighted", sum(g["me"].get("never_sighted", False) for g in alld))
print("distinct draw trace hashes vs scripted", len({g["trace_hash"] for g in alld}))
print("starts of b4 draws", sorted({(g["start"], g["seat"]) for g in d4}))
# distinct b4 games: report says 80 distinct b4 games (64 + 16)
print("non-self games", Counter(g["opp"] for g in games))
print("losses", [g["id"] for g in games if g["result"] == "loss"], "count", sum(g["result"] == "loss" for g in games))

# picks
tot = len(rows)
nofig = [r for r in rows if r[ix["live_figures"]] == 0]
print("picks total", tot, "no live figure", len(nofig))
c = Counter(r[ix["macro"]] for r in nofig)
print("argmax among no-figure picks", dict(c))
print("SEARCH share", c["SEARCH"] / len(nofig))
ms = P["macro_slots"]
mean = {m: sum(r[ix["p_all"]][i] for r in nofig) / len(nofig) for i, m in enumerate(ms)}
print("mean prob among no-figure picks", {k: round(v, 3) for k, v in mean.items()})
sp = sorted(r[ix["p_search"]] for r in nofig)
print("SEARCH prob median / p99 / max", sp[len(sp) // 2], sp[int(len(sp) * .99)], sp[-1])
inview = [r for r in rows if r[ix["live_figures"]] > 0]
print("in view picks", len(inview))
pt = sorted(r[ix["ptop"]] for r in inview)
print("median ptop in view", pt[len(pt) // 2])
pt2 = sorted(r[ix["ptop"]] for r in nofig)
print("median ptop no figure", pt2[len(pt2) // 2], "share >=0.99", sum(x >= .99 for x in pt2) / len(pt2))

# SWEEP clash
wins = [g for g in games if g["result"] == "win"]
clash = [g for g in wins if g["me"]["inputs"].get("SWEEP", 0) >= 20 and g["other"]["inputs"].get("SWEEP", 0) >= 20]
print("wins", len(wins), "mutual SWEEP>=20", len(clash))
cl4 = [g for g in clash if g["opp"] == "b4"]
print("b4 wins", sum(g["opp"] == "b4" for g in wins), "clash among them", len(cl4),
      "distinct starts", len({(g["start"]) for g in cl4}))
print("learner THROW games", sum(g["me"].get("inputs_thrown", 0) > 0 for g in games),
      "sword lost games", sum(g["me"]["sword_events"]["lost"] > 0 for g in games if "sword_events" in g["me"]))
print("policy_errors", sum(g["policy_errors"] for g in games), "fallbacks", sum(g["fallbacks"] for g in games))
