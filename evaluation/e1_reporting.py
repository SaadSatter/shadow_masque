"""Reporting helpers for the revised E1 protocol (docs/final/evaluation/PROTOCOL-E1-revised.md).

Pure functions on result rows. Nothing here plays a game or opens a file. They implement D1
(what counts as a trial), D2 (start-level table, exact interval, exploratory sign test, labelled
cluster Wilson) and D7 (stalemate = `draw:time_up`, aborts separate). They never replace the sealed
H7 decision (`evaluation/h7_decision.py`); the H7 supplement is printed beside it.

A row: `{"start", "seat" (the subject seat, A or B), "opponent", "result" (win | draw | loss |
aborted), "state_hash" (the final-state hash), "reason" (for a draw: "time_up" or "draw:time_up"
is a stalemate, anything else, or no reason, is another draw), "stochastic" (True when something
consumes the seed)}`.

Units (D1). A *condition* is (start, seat, opponent). Rows of one deterministic condition with the
same state hash are *duplicate executions* and count once. Rows of a condition marked stochastic
are *replicates* and all count. The *start* is the cluster. Rows of a deterministic condition with
different hashes are flagged, never averaged.
"""

from __future__ import annotations

import math
from collections import defaultdict

from .stats import wilson

RESULTS = ("win", "draw", "loss", "aborted")
CLUSTER_LABEL = ("approximate sensitivity summary, not a formally valid cluster-adjusted "
                 "binomial interval")
H7_DECIDER = "sealed Wilson interval on score/16 (unchanged)"
REFERENCE_LABEL = "symmetry reference"
MIN_STARTS_FOR_INTERVAL = 8
MIN_NONNEUTRAL_FOR_SIGN = 5
TIME_UP = ("time_up", "draw:time_up")


def _key(r: dict) -> tuple:
    return (r["start"], r["seat"], r.get("opponent", "baseline-4"))


def _group(rows) -> dict[tuple, list[dict]]:
    out: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        if r["result"] not in RESULTS:
            raise ValueError(f"bad result {r['result']!r} in {r}")
        out[_key(r)].append(r)
    return dict(out)


def _units(group: list[dict]) -> list[dict]:
    """The rows that count: all of a stochastic condition's rows, one row per distinct state of a
    deterministic one. Repeated rows with no state hash cannot be told apart and are refused."""
    if any(r.get("stochastic") for r in group):
        return list(group)
    if len(group) > 1 and any("state_hash" not in r for r in group):
        raise ValueError(f"{_key(group[0])}: repeated rows need a state_hash to be told apart")
    seen: dict = {}
    for r in group:
        seen.setdefault(r.get("state_hash"), r)
    return list(seen.values())


# ---------------------------------------------------------------------------- D1
def execution_kinds(rows) -> dict:
    groups = _group(rows)
    starts = {k[0] for k in groups}
    replicates = duplicates = 0
    nondet: list = []
    for k, g in groups.items():
        if any(r.get("stochastic") for r in g):
            replicates += len(g) - 1
            continue
        units = _units(g)
        duplicates += len(g) - len(units)
        if len(units) > 1:
            nondet.append(k)
    return {"independent_starts": len(starts), "conditions": len(groups),
            "stochastic_replicates": replicates, "duplicate_deterministic_executions": duplicates,
            "rows": sum(len(g) for g in groups.values()), "nondeterministic_conditions": nondet}


def condition_table(rows) -> list[dict]:
    out = []
    for k, g in sorted(_group(rows).items()):
        units = _units(g)
        n = len(units)
        c = {r: sum(1 for u in units if u["result"] == r) for r in RESULTS}
        out.append({"start": k[0], "seat": k[1], "opponent": k[2], "n_rows": len(g), "n_units": n,
                    "stochastic": any(r.get("stochastic") for r in g),
                    "wins": c["win"], "draws": c["draw"], "losses": c["loss"], "aborted": c["aborted"],
                    "win_fraction": c["win"] / n, "draw_fraction": c["draw"] / n,
                    "loss_fraction": c["loss"] / n, "aborted_fraction": c["aborted"] / n})
    return out


# ---------------------------------------------------------------------------- D2
def _value(row: dict) -> float:
    return {"win": 1.0, "draw": 0.5, "loss": 0.0}[row["result"]]


def start_table(rows) -> list[dict]:
    """One line per start: its condition results in seat order and its class. Net = wins minus
    losses over the start's units (a stochastic condition contributes its mean)."""
    by_start: dict[str, list] = defaultdict(list)
    for (start, seat, opp), g in sorted(_group(rows).items()):
        by_start[start].append((seat, opp, _units(g)))
    out = []
    for start, conds in sorted(by_start.items()):
        units = [u for _, _, us in conds for u in us]
        results = [u["result"] for _, _, us in conds for u in us]
        net = sum((1 if u["result"] == "win" else -1 if u["result"] == "loss" else 0) / len(us)
                  for _, _, us in conds for u in us)
        if any(r == "aborted" for r in results):
            cls = "aborted"
        else:
            cls = "net positive" if net > 1e-12 else "net negative" if net < -1e-12 else "neutral"
        score = sum(_value(u) / len(us) for _, _, us in conds for u in us if u["result"] != "aborted")
        # D1: a deterministic condition whose rows end in different states is flagged, never averaged:
        # "class" keeps the plain mean for the table, "summary_class" is what the start-level counts use.
        flagged = [(start, seat, opp) for seat, opp, us in conds
                   if len(us) > 1 and not any(u.get("stochastic") for u in us)]
        summary_cls = "aborted" if cls == "aborted" else "flagged" if flagged else cls
        out.append({"start": start, "results": results, "seats": [s for s, _, us in conds for _ in us],
                    "net": net, "score": score, "n_conditions": len(conds), "class": cls,
                    "flagged_conditions": flagged, "summary_class": summary_cls})
    return out


def clopper_pearson(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """Exact two-sided interval for k of n by bisection on the binomial tail."""
    if not 0 <= k <= n:
        raise ValueError("need 0 <= k <= n")
    if n == 0:
        return 0.0, 1.0

    def upper_tail(p):               # P(X >= k)
        return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))

    def lower_tail(p):               # P(X <= k)
        return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(0, k + 1))

    def solve(f, target, rising):
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo + hi) / 2
            if (f(mid) < target) == rising:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    low = 0.0 if k == 0 else solve(upper_tail, alpha / 2, True)
    high = 1.0 if k == n else solve(lower_tail, alpha / 2, False)
    return low, high


def sign_test(pos: int, neg: int) -> dict:
    """Exploratory one-sided exact sign test on non-neutral starts against the symmetry reference
    (ties dropped). Not run on fewer than 5 non-neutral starts."""
    n = pos + neg
    out = {"label": "exploratory", "positive": pos, "negative": neg, "n": n}
    if n < MIN_NONNEUTRAL_FOR_SIGN:
        return {**out, "p_one_sided": None, "note": f"fewer than {MIN_NONNEUTRAL_FOR_SIGN} non-neutral starts: not tested"}
    p = sum(math.comb(n, i) for i in range(pos, n + 1)) / 2**n
    return {**out, "p_one_sided": p, "note": "one-sided, H0: positive and negative starts equally likely"}


def cluster_wilson(start_scores: list[float]) -> dict:
    """Wilson on the mean score share with n = the number of starts (each start's score/games, in
    [0, 1], fractional). Labelled: it is an approximation, not a valid cluster binomial interval."""
    n = len(start_scores)
    total = sum(start_scores)
    return {"label": CLUSTER_LABEL, "n_starts": n, "score_share": total / n if n else None,
            "interval": wilson(total, n) if n else None}


def start_level_summary(rows) -> dict:
    """Start counts. An aborted start (D7) and a start with a flagged nondeterministic condition (D1)
    are counted apart and are never "not net negative": they stay in the denominator of the exact
    intervals as failures, so they cannot flatter them."""
    table = start_table(rows)
    n = len(table)
    cnt = lambda c: sum(1 for t in table if t["summary_class"] == c)      # noqa: E731
    pos, neg, aborted, flagged = cnt("net positive"), cnt("net negative"), cnt("aborted"), cnt("flagged")
    not_neg = n - neg - aborted - flagged
    out = {"n_starts": n, "net_positive": pos, "net_negative": neg, "neutral": cnt("neutral"),
           "aborted": aborted, "flagged_nondeterministic": flagged,
           "not_net_negative": not_neg, "table": table,
           "exact_not_net_negative": None, "exact_net_positive": None, "cluster_wilson": None,
           "sign_test": sign_test(pos, neg)}
    if n >= MIN_STARTS_FOR_INTERVAL:
        out["exact_not_net_negative"] = clopper_pearson(not_neg, n)
        out["exact_net_positive"] = clopper_pearson(pos, n)
        shares = [t["score"] / t["n_conditions"] for t in table]
        out["cluster_wilson"] = cluster_wilson(shares)
    return out


# ---------------------------------------------------------------------------- D7
def stalemate_table(rows) -> dict:
    """Over conditions (duplicate deterministic executions once, replicates all)."""
    units = [u for g in _group(rows).values() for u in _units(g)]
    c = {"wins": 0, "losses": 0, "draw_time_up": 0, "draw_other": 0, "aborted": 0}
    for u in units:
        r = u["result"]
        if r == "win":
            c["wins"] += 1
        elif r == "loss":
            c["losses"] += 1
        elif r == "aborted":
            c["aborted"] += 1
        elif u.get("reason") in TIME_UP:
            c["draw_time_up"] += 1
        else:
            c["draw_other"] += 1
    n = len(units)
    return {**c, "conditions": n, "time_up_share": c["draw_time_up"] / n if n else None,
            "decisive_only": {"wins": c["wins"], "losses": c["losses"], "n": c["wins"] + c["losses"],
                              "label": "description only; draws excluded; sealed scoring D=0.5 unchanged"}}


# ---------------------------------------------------------------------------- H7
def h7_supplement(policy_games: list[dict], reference_games: list[dict] | None = None) -> dict:
    """The section 3 supplement for the sealed H7 rows (`{"start", "subject_seat", "result"}`,
    optionally `"reason"`). Printed beside the sealed decision; it decides nothing. The H7 reference
    rate for stalemates is computed from H7's own reference games, never quoted from V7."""
    def rows_of(games):
        return [{"start": g["start"], "seat": g["subject_seat"], "opponent": "baseline-4",
                 "result": g["result"], "state_hash": f"{g['start']}|{g['subject_seat']}",
                 **({"reason": g["reason"]} if g.get("reason") else {})} for g in games]
    rows = rows_of(policy_games)
    summary = start_level_summary(rows)
    return {"decider": H7_DECIDER, "reference_label": REFERENCE_LABEL, "start_level": summary,
            "cluster_wilson": summary["cluster_wilson"] or cluster_wilson(
                [t["score"] / t["n_conditions"] for t in summary["table"]]),
            "stalemate": stalemate_table(rows),
            "reference_stalemate": stalemate_table(rows_of(reference_games)) if reference_games else None}
