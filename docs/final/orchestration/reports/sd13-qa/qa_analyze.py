import json, sys
from collections import Counter
d = json.load(open(sys.argv[1])); G = d["games"]
print("identical", d["identical_to_sd1"])
L = [(g, e) for g in G for s in g["seats"].values() if s["role"] == "learner" for e in s["eps"]]
S = [(g, e) for g in G for s in g["seats"].values() if s["role"] == "scripted" for e in s["eps"]]
print("learner BLEND eps", len(L), "scripted", len(S))
print("ends learner", Counter(e["end"] for g, e in L))
print("turn-phase reached by end", Counter((e["end"], e["turn_n"] > 0) for g, e in L))
print("separator: (end, issue_mf) for eps reaching turn", sorted(Counter((e["end"], e["issue_mf"]) for g, e in L if e["turn_n"]).items(), key=str))
to = [e for g, e in L if e["end"] == "timeout"]
print("timeouts", len(to), "decisions inside", sum(e["n"] for e in to), "turn decisions", sum(e["turn_n"] for e in to),
      "lr turned", sum(e["lr_turned"] for e in to), "flips", sum(e["flips"] for e in to), "turned_seen", sum(e["turned_seen"] for e in to))
print("games w/ learner timeout", len({g["id"] for g, e in L if e["end"] == "timeout"}), "of", len(G))
print("scripted ends", Counter(e["end"] for g, e in S), "by opp", Counter((g["opp"], e["end"]) for g, e in S))
b4 = [g for g in G if g["opp"] == "b4"]
tmo = lambda g: sum(e["end"] == "timeout" for e in g["seats"][g["seat"]]["eps"])
bt = [g for g in b4 if tmo(g)]
key = lambda g: (g["pair"], g["start"]) if g["set"] == "train" else g["start"]
print("b4 games", len(b4), "with timeout", len(bt))
print("distinct b4 starts (pair,start)", len({key(g) for g in b4}), "with timeout", len({key(g) for g in bt}))
print("distinct b4 starts ignoring seat, by start label only", len({g["start"] for g in b4}), "with timeout", len({g["start"] for g in bt}))
dr = [g for g in b4 if g["result"] == "draw" and tmo(g)]
print("b4 draws with timeout (id, frames in timeout eps, BLEND eps, timeouts)",
      [(g["id"], sum(e["n"] for e in g["seats"][g["seat"]]["eps"] if e["end"] == "timeout") * 6,
        len(g["seats"][g["seat"]]["eps"]), tmo(g)) for g in dr])
print("all b4 draws", [g["id"] for g in b4 if g["result"] == "draw"])
print("post-issue decisions in timeouts", sum(e["post_n"] for e in to), "of which last_result turned", sum(e["post_lr_turned"] for e in to),
      "consecutive pairs", sum(e["post_pairs"] for e in to), "facing flips", sum(e["post_flips"] for e in to))
print("post-issue excl. final (timeout) decision:", sum(e["post_n"] - 1 for e in to))
print("steps mod 3 x end", sorted(Counter((e["steps"] % 3, e["end"]) for g, e in L if e["turn_n"] or e["end"] != "replaced" or True).items()))
print("walk-only replaced (no issue):", sum(1 for g, e in L if e["end"] == "replaced" and e["turn_n"] == 0))
print("turn issued then replaced before any later decision:", sum(1 for g, e in L if e["end"] == "replaced" and e["turn_n"] > 0 and e["post_n"] == 0))
