import json, sys
from collections import Counter
sys.path.insert(0, ".")
from evaluation import tr2_eval as ev
SCR = "/private/tmp/claude-501/-Users-saadsatter-Classes-AI-Pract-Building-Games-princeofpersia-reconstruction/cb3e2471-03af-4c1e-a5de-658b7376571d/scratchpad/tr1final"
rows = ev._read_dir(SCR)
print(len(rows))
print("=== per-block wall (sum of game wall_s)")
for b in sorted({r["block"] for r in rows}):
    rs = [r for r in rows if r["block"] == b]
    t = sum(r["wall_s"] for r in rs)
    print(b, len(rs), round(t, 1), round(t / len(rs), 3), dict(Counter(r["result"] for r in rs)))
print("total", len(rows), round(sum(r["wall_s"] for r in rows), 1))
g = [r for r in rows if r["block"] == "greedy-b4"]
w = [r for r in rows if r["block"] == "greedy-wait"]
print("loss check", ev.greedy_loss_check(g), "success starts", len(ev.success_starts(g)))
print("wait", Counter((r["result"], r["sighted"]) for r in w))
d = ev.discovery_table(w, w)
print("headroom", d["train"], d["V7"], [s["start"] for s in d["starts"] if s["unaided_end"]])
for b in ("greedy-b4", "greedy-lurk", "sampled-lurk", "greedy-spec", "sampled-collateral", "sampled-problem"):
    rs = [r for r in rows if r["block"] == b]
    ini = ev.initiation_share(rs)
    wn = [r for r in rs if r["result"] == "win"]
    print(b, ev.outcome_counts(rs), "init", ini["learner"], ini["sighted"], round(ini["share"], 3) if ini["share"] is not None else None,
          "hearts", round(sum(r["hearts_lost"] for r in wn) / max(1, len(wn)), 3),
          "ge2", round(sum(r["hearts_lost"] >= 2 for r in wn) / max(1, len(wn)), 3),
          "frames", round(sum(r["frames"] for r in wn) / max(1, len(wn)), 1))
sp = [r for r in rows if r["block"] == "sampled-problem"]
for opp in ("b4", "dis", "wpn"):
    for s in ev.PROBLEM_STARTS:
        rs = [r for r in sp if r["start"] == s and r["opp"] == opp]
        print(opp, s, dict(Counter(r["result"] for r in rs)), round(ev.start_draw_rate(rs, s), 3))
sb = [r for r in sp if r["opp"] == "b4"] + [r for r in rows if r["block"] == "sampled-collateral"]
ini = ev.initiation_share(sb)
print("init sampled b4 all", ini)
wn = [r for r in sb if r["result"] == "win"]
print("sampled b4 wins", len(wn), sum(r["hearts_lost"] for r in wn) / len(wn), sum(r["hearts_lost"] >= 2 for r in wn) / len(wn), sum(r["frames"] for r in wn) / len(wn))
print("state hashes greedy-b4 sample", [r["state_hash"][:8] for r in g[:3]])
