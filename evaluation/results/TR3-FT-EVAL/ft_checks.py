"""TR3-FT-EVAL extra C7 checks (Gate 2 section 4 (a)-(d)) plus time-up fractions by opponent. Read-only.
    PYTHONPATH=. python evaluation/results/TR3-FT-EVAL/ft_checks.py RUN_DIR
"""
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

R = Path(sys.argv[1])


def rd(n):
    return [json.loads(x) for x in (R / n).read_text().splitlines() if x.strip()]


ev, games, log, snaps = rd("ft_events.jsonl"), rd("games.jsonl"), rd("log.jsonl"), rd("snapshots.jsonl")
TR3 = "7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab"
out = {}
out["weights_sha_differs_from_tr3"] = hashlib.sha256((R / "weights.json").read_bytes()).hexdigest() != TR3
out["ft_event_rows"] = len(ev)
out["critic_only_first10_then_false"] = ([e["critic_only"] for e in ev[:10]] == [True] * 10
                                         and all(not e["critic_only"] for e in ev[10:]))
out["penalty_total_eq_0.25_x_penalised"] = all(abs(e["penalty_total"] - 0.25 * e["time_up_penalised"]) < 1e-9 for e in ev)
tu = Counter(g["update"] for g in games if g["outcome"] == "draw:time_up")
pen = [e["time_up_penalised"] for e in ev]
upd = [tu.get(r["update"], 0) for r in log]
out["penalised_equals_games_time_up_per_update"] = (pen == upd) if len(ev) == len(log) else f"len mismatch {len(ev)} vs {len(log)}"
out["time_up_total_games"] = sum(tu.values())
out["penalised_total"] = sum(pen)


def frac(rs):
    n = len(rs)
    t = sum(g["outcome"] == "draw:time_up" for g in rs)
    return [t, n, round(t / n, 3)] if n else None


out["time_up_first100_updates"] = frac([g for g in games if g["update"] <= 100])
out["time_up_last100_updates"] = frac([g for g in games if g["update"] > len(log) - 100])
by = defaultdict(list)
for g in games:
    by[g["opponent_kind"]].append(g)
out["time_up_by_opponent"] = {k: frac(v) for k, v in sorted(by.items())}
lk = by["baseline-lurk-spk1"]
out["lurk_time_up_first100_last100"] = [frac([g for g in lk if g["update"] <= 100]),
                                        frac([g for g in lk if g["update"] > len(log) - 100])]
out["snapshot_dupes"] = len(snaps) - len({s["sha256"] for s in snaps})
out["first_snapshots_are_tr3"] = [s["sha256"] == TR3 for s in snaps[:3]]
print(json.dumps(out, indent=1))
