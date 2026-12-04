"""TR-1A: read-only analysis of a finished training run's artifacts (no training, no writes there).

    python3 -I docs/final/orchestration/reports/tr1a/analyze_log.py RUN_DIR OUT.json

Reads config.json, summary.json, log.jsonl (SHA-256s are checked by the caller / the report).
Computes: requested vs actual opponent counts, per-opponent W/D/L in windows, broad-check series,
termination breakdown, macro shares, loop/wait indicators. Only the standard library is used.
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

OPPS = ("baseline", "baseline-disguise", "baseline-weapon", "snapshot")
WINDOW = 25   # updates per window (>= 10, #204)


def load(run):
    run = Path(run)
    return (json.loads((run / "config.json").read_text()),
            json.loads((run / "summary.json").read_text()),
            [json.loads(l) for l in (run / "log.jsonl").read_text().splitlines() if l.strip()])


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


def opponent_distribution(cfg, log):
    req = {k: v for k, v in cfg["opponent_mix"]}
    tot = sum(req.values())
    sampled, played, subst = Counter(), Counter(), Counter()
    for r in log:
        sampled.update(r["opponent_sampled"]); played.update(r["opponent_mix"]); subst.update(r["opponent_substituted"])
    n = sum(played.values())
    pre = [r for r in log if r["snapshot_pool_size"] == 0]
    post = [r for r in log if r["snapshot_pool_size"] > 0]

    def freq(rows, key):
        c = Counter()
        for r in rows:
            c.update(r[key])
        n_ = sum(c.values())
        return {k: {"count": c[k], "share": c[k] / n_ if n_ else None} for k in OPPS}
    return {"requested_pct": {k: req[k] / tot for k in req}, "episodes": n,
            "sampled": {k: {"count": sampled[k], "share": sampled[k] / n} for k in OPPS},
            "played": {k: {"count": played[k], "share": played[k] / n} for k in OPPS},
            "substituted_episodes": dict(subst), "substituted_updates": [r["update"] for r in log if r["opponent_substituted"]],
            "first_update_with_pool": next((r["update"] for r in log if r["snapshot_pool_size"] > 0), None),
            "pool_empty_updates": len(pre), "pool_empty_played": freq(pre, "opponent_mix"),
            "pool_nonempty_played": freq(post, "opponent_mix"), "pool_nonempty_sampled": freq(post, "opponent_sampled"),
            "final_pool_size": log[-1]["snapshot_pool_size"]}


def per_opponent_windows(log, window=WINDOW):
    out = []
    for i in range(0, len(log), window):
        rows = log[i:i + window]
        cell = {"updates": f"{rows[0]['update']}-{rows[-1]['update']}", "n_updates": len(rows)}
        for o in OPPS:
            w = d = l = 0
            st = tu = ab = 0
            for r in rows:
                c = r["diag"]["stochastic_train"]["by_opponent"].get(o)
                if c:
                    w += c["wins"]; d += c["draws"]; l += c["losses"]
                    st += c.get("stalemates", 0); ab += c.get("aborts", 0)
            n = w + d + l
            cell[o] = {"n": n, "W": w, "D": d, "L": l, "win_rate": w / n if n else None,
                       "stalemates": st, "aborts": ab}
        out.append(cell)
    return out


def per_opponent_total(log):
    t = {}
    for o in OPPS:
        w = d = l = st = ab = 0
        ends = Counter()
        for r in log:
            c = r["diag"]["stochastic_train"]["by_opponent"].get(o)
            if c:
                w += c["wins"]; d += c["draws"]; l += c["losses"]; st += c.get("stalemates", 0)
                ab += c.get("aborts", 0); ends.update(c["ends"])
        n = w + d + l
        t[o] = {"n": n, "W": w, "D": d, "L": l, "stalemates": st, "aborts": ab, "ends": dict(ends)}
    return t


def window_series(log, window=WINDOW):
    out = []
    for i in range(0, len(log), window):
        rows = log[i:i + window]
        ev = [r["eval_vs_baseline_tuning"] for r in rows]
        ends = Counter()
        for r in rows:
            ends.update(r["diag"]["stochastic_train"]["all"]["ends"])
        out.append({"updates": f"{rows[0]['update']}-{rows[-1]['update']}",
                    "train_win_rate": mean(r["train_win_rate_vs_baseline"] for r in rows if r["train_win_rate_vs_baseline"] is not None),
                    "mean_terminal": mean(r["mean_terminal"] for r in rows),
                    "mean_return": mean(r["mean_return"] for r in rows),
                    "greedy_eval8_win": sum(e["wins"] for e in ev) / sum(e["n"] for e in ev),
                    "greedy_eval8_W_D_L": [sum(e[k] for e in ev) for k in ("wins", "draws", "losses")],
                    "entropy": mean(r["entropy"] for r in rows), "value_loss": mean(r["value_loss"] for r in rows),
                    "train_ends": dict(ends)})
    return out


def broad(log):
    out = []
    for r in log:
        b = r["diag"].get("broad_greedy_eval")
        if not b:
            continue
        a = b["all"]
        out.append({"update": r["update"], "n": a["n"], "W": a["wins"], "D": a["draws"], "L": a["losses"],
                    "stalemates": a["stalemates"], "stalemate_share": a["stalemates"] / a["n"],
                    "no_rival_sight_time_up": a["no_rival_sight_time_up"],
                    "time_up_after_sight": a["time_up_after_sight"], "aborts": a["aborts"],
                    "mean_frames": a["mean_frames"], "wait_share": a["wait_share"],
                    "macro_share": a["macro_share"], "max_same_macro_run": a["max_same_macro_run"],
                    "max_same_position_run": a["max_same_position_run"],
                    "mean_first_rival_sight_frame": a["mean_first_rival_sight_frame"],
                    "by_group": {g: {k: c[k] for k in ("n", "wins", "draws", "losses", "stalemates")}
                                 for g, c in b["by_group"].items()},
                    "by_seat": {g: {k: c[k] for k in ("n", "wins", "draws", "losses", "stalemates")}
                                for g, c in b["by_seat"].items()},
                    "by_slot": {g: {k: c[k] for k in ("n", "wins", "draws", "losses", "stalemates")}
                                for g, c in b["by_slot"].items()},
                    "draw_pairs": {p: c["draws"] for p, c in b["by_pair"].items() if c["draws"]},
                    "loss_pairs": {p: c["losses"] for p, c in b["by_pair"].items() if c["losses"]},
                    "duplicates": b["duplicates"]})
    return out


def loops(log):
    """Where the in-training stochastic games ended (all opponents) and loop indicators."""
    tot = Counter()
    for r in log:
        tot.update(r["diag"]["stochastic_train"]["all"]["ends"])
    sp = defaultdict(list)
    for r in log:
        a = r["diag"]["stochastic_train"]["all"]
        sp["wait"].append(a["wait_share"]); sp["same_macro_run"].append(a["max_same_macro_run"])
        sp["same_pos_run"].append(a["max_same_position_run"])
    return {"train_game_ends_total": dict(tot),
            "first20_vs_last20": {k: [mean(v[:20]), mean(v[-20:])] for k, v in sp.items()}}


def macro_use(log, lo, hi):
    c = Counter(); n = 0
    for r in log[lo:hi]:
        a = r["diag"]["stochastic_train"]["all"]
        for k, v in a["macro_share"].items():
            c[k] += v * a["n"]
        n += a["n"]
    return {k: v / n for k, v in sorted(c.items())}


def main(run, out):
    cfg, summ, log = load(run)
    res = {"updates": len(log), "episodes": summ["episodes"], "steps": summ["steps"],
           "wall_seconds": summ["wall_seconds"], "last_elapsed_s": log[-1]["elapsed_s"],
           "mean_s_per_update": log[-1]["elapsed_s"] / len(log),
           "elapsed_at": {u: log[u - 1]["elapsed_s"] for u in (1, 5, 6, 25, 100, 300, len(log))},
           "steps_per_update_first20_last20": [mean(r["steps"] for r in log[:20]), mean(r["steps"] for r in log[-20:])],
           "opponents": opponent_distribution(cfg, log),
           "per_opponent_total": per_opponent_total(log),
           "per_opponent_windows": per_opponent_windows(log),
           "series": window_series(log), "broad": broad(log), "loops": loops(log),
           "macro_use_first20": macro_use(log, 0, 20), "macro_use_last20": macro_use(log, -20, None),
           "first20_last20_train_win": [mean(r["train_win_rate_vs_baseline"] for r in log[:20] if r["train_win_rate_vs_baseline"] is not None),
                                        mean(r["train_win_rate_vs_baseline"] for r in log[-20:] if r["train_win_rate_vs_baseline"] is not None)],
           "first20_last20_greedy8": [mean(r["win_rate_vs_baseline_tuning"] for r in log[:20]),
                                      mean(r["win_rate_vs_baseline_tuning"] for r in log[-20:])],
           "first20_opponent_played": dict(sum((Counter(r["opponent_mix"]) for r in log[:20]), Counter())),
           "last20_opponent_played": dict(sum((Counter(r["opponent_mix"]) for r in log[-20:]), Counter())),
           "first20_baseline_only_train_win": None}
    # train win rate per update counts which opponents? compare with baseline-only train win in windows
    def base_only(rows):
        w = n = 0
        for r in rows:
            c = r["diag"]["stochastic_train"]["by_opponent"].get("baseline")
            if c:
                w += c["wins"]; n += c["n"]
        return {"wins": w, "n": n, "rate": w / n if n else None}
    res["baseline4_only_train_win_first20_last20"] = [base_only(log[:20]), base_only(log[-20:])]
    res["baseline4_only_train_win_first20_updates6plus"] = base_only(log[5:25])
    Path(out).write_text(json.dumps(res, indent=1))
    print("ok", len(log))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
