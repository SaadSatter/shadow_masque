"""TR3-FT-EVAL training record: read-only over a train_tr3 run folder.

    PYTHONPATH=. python evaluation/results/TR3-FT-EVAL/training_record.py RUN_DIR > training_record.json
"""
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

from evaluation import tr3_thresholds as TH
from tools.rl_ft.train_tr3_ft import FT_MIX

R = Path(sys.argv[1])


def rd(n):
    return [json.loads(l) for l in (R / n).read_text().splitlines() if l.strip()]


log, games, snaps = rd("log.jsonl"), rd("games.jsonl"), rd("snapshots.jsonl")
out = {}
out["summary"] = json.loads((R / "summary.json").read_text())
out["weights_sha256"] = hashlib.sha256((R / "weights.json").read_bytes()).hexdigest()
out["failed_marker_present"] = (R / "weights.failed.json").exists()
out["updates"], out["episodes_log"], out["games_rows"] = len(log), log[-1]["episodes"], len(games)   # episodes and steps in log.jsonl are cumulative
out["update_numbers_contiguous"] = [r["update"] for r in log] == list(range(1, len(log) + 1))
out["steps_sum"] = log[-1]["steps"]
out["episodes_per_update_all_16"] = all(b["episodes"] - a["episodes"] == 16 for a, b in zip(log, log[1:])) and log[0]["episodes"] == 16
ph = {"pool_empty": Counter(), "pool_nonempty": Counter()}
nup = Counter()
for r in log:
    k = "pool_empty" if r["snapshot_pool_size"] == 0 else "pool_nonempty"
    ph[k].update(r["opponent_sampled"])
    nup[k] += 1
out["phases"] = {k: {"updates": nup[k], "episodes": sum(c.values()),
                     "drawn": {a: b for a, b in c.items() if b},
                     "share_pct": {a: round(100 * b / sum(c.values()), 2) for a, b in c.items() if b}}
                 for k, c in ph.items() if sum(c.values())}
out["games_by_opponent_kind"] = dict(Counter(g["opponent_kind"] for g in games))
out["redistributed_total"] = sum(r["opponent_redistributed"] for r in log)
out["redistributed_updates"] = [r["update"] for r in log if r["opponent_redistributed"]]
out["invalid_fallback_sum"] = sum(r["opponent_invalid_fallback"] for r in log)
out["invalid_fallback_episodes_total_last"] = log[-1]["invalid_fallback_episodes_total"]
out["substituted_nonempty_updates"] = [r["update"] for r in log if r["opponent_substituted"]]
out["policy_errors_sum"] = sum(r["policy_errors"] for r in log) + sum(r["eval_policy_errors"] for r in log)
out["fallbacks_sum"] = sum(r["fallbacks"] for r in log)
out["snapshots_rejected_max"] = max(r["snapshots_rejected"] for r in log)
out["snapshots_rejected_consecutive_max"] = max(r["snapshots_rejected_consecutive"] for r in log)
miss = [s for s in snaps if not (R / "snapshots" / f"{s['sha256']}.json").exists()]
bad = [s for s in snaps if not (s in miss)
       and hashlib.sha256((R / "snapshots" / f"{s['sha256']}.json").read_bytes()).hexdigest() != s["sha256"]]
out["snapshots"] = {"registered": len(snaps), "unique": len({s["sha256"] for s in snaps}), "missing_files": len(miss),
                    "hash_mismatch": len(bad), "max_pool": max(s["pool_size"] for s in snaps),
                    "first_update": snaps[0]["update"], "spacing": sorted({b["update"] - a["update"] for a, b in zip(snaps, snaps[1:])}),
                    "files_in_dir": len(os.listdir(R / "snapshots"))}
out["first_nonempty_pool_update"] = next(r["update"] for r in log if r["snapshot_pool_size"] > 0)
el = [r["elapsed_s"] for r in log]
first, last = log[:50], log[-50:]
out["throughput"] = {"elapsed_last_update_s": el[-1], "updates_per_min": round(60 * len(log) / el[-1], 2),
                     "steps_per_s": round(out["steps_sum"] / el[-1], 1), "episodes_per_s": round(out["episodes_log"] / el[-1], 2),
                     "mean_steps_per_episode_first_50_updates": round(log[49]["steps"] / log[49]["episodes"], 1),
                     "mean_steps_per_episode_last_50_updates": round((log[-1]["steps"] - log[-51]["steps"]) / (log[-1]["episodes"] - log[-51]["episodes"]), 1),
                     "first_update_elapsed_s": el[0]}


def won(x):
    return x["outcome"] == "won:" + x["learner_seat"]


def lost(x):
    return x["outcome"].startswith("won:") and not won(x)


B = 172
curves = []
for i in range(0, len(log), B):
    blk = log[i:i + B]
    g = [x for x in games if blk[0]["update"] <= x["update"] <= blk[-1]["update"]]
    by = defaultdict(lambda: [0, 0, 0])
    for x in g:
        b = by[x["opponent_kind"]]
        b[0] += 1
        b[1] += won(x)
        b[2] += lost(x)
    curves.append({"updates": f"{blk[0]['update']}-{blk[-1]['update']}", "episodes": len(g),
                   "train_win_rate": round(sum(won(x) for x in g) / len(g), 3),
                   "train_loss_rate": round(sum(lost(x) for x in g) / len(g), 3),
                   "by_opponent_win_rate": {k: [v[0], round(v[1] / v[0], 3)] for k, v in sorted(by.items())},
                   "mean_terminal": round(sum(r["mean_terminal"] for r in blk) / len(blk), 3),
                   "mean_entropy": round(sum(r["entropy"] for r in blk) / len(blk), 3),
                   "mean_value_loss": round(sum(r["value_loss"] for r in blk) / len(blk), 3),
                   "eval_vs_baseline_tuning_win_rate": round(sum(r["win_rate_vs_baseline_tuning"] for r in blk) / len(blk), 3)})
out["curves"] = curves
out["outcome_kinds"] = dict(Counter(x["outcome"].split(":")[0] for x in games))
out["c7_mix_check"] = TH.mix_check(log, mix=dict(FT_MIX))
print(json.dumps(out, indent=1))
