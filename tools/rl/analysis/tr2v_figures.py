"""TR-2-V: reproducible figures from existing logs (read-only; no training, no games).

Inputs are files that already exist outside git: the matched-comparison rows
``TR2-cmp/{tr1,tr2}/*.jsonl`` and a training run's ``games.jsonl``. The module
runs no engine, no policy and no replay. Every function is pure over parsed
rows so the test can use small synthetic fixtures.

Usage:
  python -m tools.rl.analysis.tr2v_figures cmp   <TR2-cmp dir>
  python -m tools.rl.analysis.tr2v_figures train <games.jsonl>
"""
from __future__ import annotations

import collections
import glob
import json
import sys

RESULTS = ("win", "draw", "loss")


def load_rows(directory):
    rows = []
    for path in sorted(glob.glob(directory.rstrip("/") + "/*.jsonl")):
        with open(path, encoding="utf-8") as fh:
            rows += [json.loads(line) for line in fh if line.strip()]
    return rows


def wdl(rows):
    c = collections.Counter(r["result"] for r in rows)
    return {"win": c["win"], "draw": c["draw"], "loss": c["loss"],
            "aborted": c["aborted"], "n": len(rows)}


def block_summary(rows):
    """W/D/L per (block, opponent); draws split by whether the learner ever sighted the rival."""
    out = {}
    for key in sorted({(r["block"], r["opp"]) for r in rows}):
        sub = [r for r in rows if (r["block"], r["opp"]) == key]
        d = wdl(sub)
        d["draw_sighted"] = sum(1 for r in sub if r["result"] == "draw" and r["sighted"])
        d["draw_never_sighted"] = sum(1 for r in sub if r["result"] == "draw" and not r["sighted"])
        out["%s/%s" % key] = d
    return out


def draws_by_condition(rows, block):
    """Every draw in a block (greedy blocks: one game per condition)."""
    return sorted(
        ({"start": r["start"], "seat": r["seat"], "opp": r["opp"], "sighted": bool(r["sighted"]),
          "first_sight": r.get("first_sight"), "frames": r["frames"], "gid": r["gid"]}
         for r in rows if r["block"] == block and r["result"] == "draw"),
        key=lambda d: (d["start"], d["seat"], d["opp"], d["gid"]))


def _cond_counts(rows):
    d = collections.defaultdict(collections.Counter)
    for r in rows:
        d[(r["block"], r["start"], r["seat"], r["opp"])][r["result"]] += 1
    return d


def regressions(t1, t2):
    """Conditions where TR-2 has more draws or more losses than TR-1.

    A condition is (block, start, seat, opponent): one game in a greedy block,
    20 replicates in a sampled block. Raises if the two sets are not matched.
    """
    a, b = _cond_counts(t1), _cond_counts(t2)
    if set(a) != set(b):
        raise ValueError("TR-1 and TR-2 condition sets differ")
    out = []
    for key in sorted(a):
        c1, c2 = a[key], b[key]
        n1, n2 = sum(c1.values()), sum(c2.values())
        if n1 != n2:
            raise ValueError("unmatched condition %r: %d vs %d games" % (key, n1, n2))
        dd, dl = c2["draw"] - c1["draw"], c2["loss"] - c1["loss"]
        if dd > 0 or dl > 0:
            out.append({"block": key[0], "start": key[1], "seat": key[2], "opp": key[3], "n": n1,
                        "tr1": {k: c1[k] for k in RESULTS}, "tr2": {k: c2[k] for k in RESULTS},
                        "d_draw": dd, "d_loss": dl})
    return out


def learner_result(game):
    if game["outcome"].startswith("draw"):
        return "draw"
    return "win" if game["outcome"].split(":")[1] == game["learner_seat"] else "loss"


def _fmt(c):
    n = sum(c.values())
    return {"win": c["win"], "draw": c["draw"], "loss": c["loss"], "n": n,
            "draw_share": round(c["draw"] / n, 4) if n else None}


def training_tables(games):
    """Learner W/D/L per opponent kind, seat and start pair; self-play by 500-update window."""
    by_opp = collections.defaultdict(collections.Counter)
    by_pair = collections.defaultdict(collections.Counter)
    by_seat = collections.defaultdict(collections.Counter)
    by_window = collections.defaultdict(collections.Counter)
    for g in games:
        res = learner_result(g)
        by_opp[g["opponent_kind"]][res] += 1
        by_pair[(g["opponent_kind"], g["pair_id"], g["learner_seat"])][res] += 1
        by_seat[(g["opponent_kind"], g["learner_seat"])][res] += 1
        if g["opponent_kind"] == "snapshot":
            by_window[(g["update"] - 1) // 500][res] += 1
    return {
        "by_opponent": {k: _fmt(v) for k, v in sorted(by_opp.items())},
        "by_opponent_seat": {"%s/%s" % k: _fmt(v) for k, v in sorted(by_seat.items())},
        "by_opponent_pair_seat": {"%s/%s/%s" % k: _fmt(v) for k, v in sorted(by_pair.items())},
        "selfplay_by_500_updates": {"%d-%d" % (k * 500 + 1, k * 500 + 500): _fmt(v)
                                    for k, v in sorted(by_window.items())},
    }


GREEDY_BLOCKS = ("greedy-b4", "greedy-spec", "greedy-wait", "greedy-lurk")


def main(argv):
    if len(argv) != 3 or argv[1] not in ("cmp", "train"):
        print(__doc__)
        return 2
    if argv[1] == "cmp":
        base = argv[2].rstrip("/")
        t1, t2 = load_rows(base + "/tr1"), load_rows(base + "/tr2")
        out = {"tr1_blocks": block_summary(t1), "tr2_blocks": block_summary(t2),
               "tr1_greedy_draws": {b: draws_by_condition(t1, b) for b in GREEDY_BLOCKS},
               "tr2_greedy_draws": {b: draws_by_condition(t2, b) for b in GREEDY_BLOCKS},
               "regressions": regressions(t1, t2)}
    else:
        with open(argv[2], encoding="utf-8") as fh:
            games = [json.loads(line) for line in fh if line.strip()]
        out = training_tables(games)
    json.dump(out, sys.stdout, indent=1, sort_keys=True)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
