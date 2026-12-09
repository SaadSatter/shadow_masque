"""Summarise evaluation/results/tr3_act_eval/matches*.json into the Gate 2 tables (markdown on stdout)."""
import json
from collections import defaultdict
from pathlib import Path

from evaluation.stats import wilson

D = Path(__file__).resolve().parent / "results" / "tr3_act_eval"
OPPS = ["tr2", "spk4", "b4", "dis", "lurk"]


def pct(a, n):
    lo, hi = wilson(a, n)
    return f"{a}/{n} = {100 * a / n:.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]" if n else "n/a"


def won(x):
    return x["reason"] == "won:" + x["seat"]


def lost(x):
    return x["reason"].startswith("won:") and not won(x)


def main():
    r = json.load(open(D / "matches.json"))
    print("| opponent | games | W/L/D | win rate (all rows) | win rate (32 distinct starts) | configs where seeds changed result |")
    print("| --- | --- | --- | --- | --- | --- |")
    for o in OPPS:
        rs = [x for x in r if x["opp"] == o]
        g = defaultdict(list)
        for x in rs:
            g[(x["p"], x["seat"], x["first"])].append(x)
        n, w, l = len(rs), sum(map(won, rs)), sum(map(lost, rs))
        frac = sum(sum(map(won, v)) / len(v) for v in g.values())
        varied = sum(1 for v in g.values() if len({(y["reason"], y["frames"], json.dumps(y["kick"], sort_keys=True)) for y in v}) > 1)
        print(f"| {o} | {n} | {w}/{l}/{n - w - l} | {pct(w, n)} | {pct(round(frac), len(g))} (mean fraction {frac:.1f}) | {varied} of {len(g)} |")
    print()
    print("| opponent | kicker seat | games | wins | kick attempts | knockdowns of the rival | knockdown / attempt | guard knockdowns | disarms by kick | disarms other | damage after kick (60 f) |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for o in OPPS:
        for seat in ("A", "B", "both"):
            rs = [x for x in r if x["opp"] == o and (seat == "both" or x["seat"] == seat)]
            k = {f: sum(x["kick"][f] for x in rs) for f in rs[0]["kick"]}
            att = k["kick_attempts"]
            print(f"| {o} | {seat} | {len(rs)} | {sum(map(won, rs))} | {att} | {k['kick_knockdowns']} | "
                  f"{pct(k['kick_knockdowns'], att)} | {k['kick_guard_knockdowns']} | {k['disarms_by_kick']} | {k['disarms_other']} | {k['damage_after_kick']} |")
    print()
    print("Games with at least one rival knockdown, and of those how many the kicker won:")
    for o in OPPS:
        rs = [x for x in r if x["opp"] == o]
        kd = [x for x in rs if x["kick"]["kick_knockdowns"]]
        print(f"- {o}: {len(kd)} games with a rival knockdown, kicker won {sum(map(won, kd))}; without: {len(rs) - len(kd)} games, won {sum(map(won, [x for x in rs if not x['kick']['kick_knockdowns']]))}")
    print()
    print("Damage window review (all five opponents, 160 x 5 rows each; total over the 64 rival knockdowns):")
    for w in (12, 30, 60, 120, 600):
        rr = json.load(open(D / f"matches_w{w}.json"))
        print(f"- window {w} frames: damage {sum(x['kick']['damage_after_kick'] for x in rr)} (knockdowns {sum(x['kick']['kick_knockdowns'] for x in rr)})")


main()
