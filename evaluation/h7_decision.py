"""The frozen H7 decision rule (decision #182; docs/final/evaluation/PROTOCOL.md section 3.3).

Pure functions on result rows. Nothing here runs a game, reads a policy, a checkpoint, a
log or the sealed H7 file; it only turns 16 policy results and the 16 matched baseline results
into FAIL, ACCEPT or INCONCLUSIVE. The numbers below are the ones written in PROTOCOL.md 3.3
(a test compares them) and are frozen at the seal.

A *game* row is `{"start": id, "subject_seat": "A" | "B", "result": "win" | "draw" | "loss" |
"aborted", "policy_errors": int}`, with the result seen from the subject seat: the policy's seat
in the policy run, and the seat that the policy takes in the same game in the baseline-4 mirror
(the reference). H7 has 8 starts, each played in both seat orders (#181): 16 games.
"""

from __future__ import annotations

from collections import Counter

from .stats import wilson

N_STARTS = 8
N_GAMES = 16
FAIL_UPPER_BELOW = 0.5          # FAIL if the Wilson 95 % upper bound of the score share is below this
ACCEPT_LOWER_AT_LEAST = 0.25    # ACCEPT also needs the Wilson 95 % lower bound at or above this
ACCEPT_MIN_WINS = 4             # ACCEPT also needs at least this many wins (#185: no draws-only ACCEPT)
STRATUM_MIN_STARTS = 4          # a stratum is reported with an interval only from this many starts

WORDING = ("ACCEPT does not establish statistical superiority over the baseline: it says the "
           "policy was not worse than baseline-4 (path margin 1) on these starts by the "
           "pre-registered bar, on unseen starting configurations of a known, fixed map.")
EFFECTIVE_N_NOTE = (
    "Unit of analysis: 8 independent start configurations, 16 total games (each start in both "
    "seat orders). The two games of one start share the start and the controllers are "
    "deterministic, so the effective n is between 8 and 16, not 16. The Wilson interval is "
    "computed over the 16 games (the n the thresholds were set for) and is therefore optimistic; "
    "the bar is chosen to be a 'not collapsing' bar for that reason, not a superiority test.")
INSUFFICIENT = "insufficient sample, no claim"

_RESULTS = ("win", "draw", "loss", "aborted")


class ProtocolError(ValueError):
    """The rows do not form the 16 games of H7. Raised, never repaired."""


def _validate(games: list[dict], label: str) -> dict[tuple[str, str], dict]:
    keyed: dict[tuple[str, str], dict] = {}
    for g in games:
        if g["result"] not in _RESULTS or g["subject_seat"] not in ("A", "B"):
            raise ProtocolError(f"{label}: bad row {g}")
        key = (g["start"], g["subject_seat"])
        if key in keyed:
            raise ProtocolError(f"{label}: game {key} appears twice")
        keyed[key] = g
    starts = {s for s, _ in keyed}
    if len(keyed) != N_GAMES or len(starts) != N_STARTS or any(
            (s, seat) not in keyed for s in starts for seat in "AB"):
        raise ProtocolError(f"{label}: need {N_STARTS} starts in both seat orders "
                            f"({N_GAMES} games), got {len(keyed)} games over {len(starts)} starts")
    return keyed


def tally(games: list[dict]) -> dict:
    c = Counter(g["result"] for g in games)
    w, d, l, ab = c["win"], c["draw"], c["loss"], c["aborted"]
    return {"wins": w, "draws": d, "losses": l, "aborted": ab, "wins_minus_losses": w - l,
            "score": w + 0.5 * d}


def decide(policy_games: list[dict], reference_games: list[dict],
           strata: dict[str, str] | None = None) -> dict:
    """FAIL, ACCEPT or INCONCLUSIVE, with every number that decided it.

    FAIL: any policy error, any aborted game, or a Wilson 95 % upper bound of the policy's
    score share below FAIL_UPPER_BELOW. ACCEPT: not FAIL, wins minus losses at least the
    reference's on the same 16 games, the Wilson lower bound at least ACCEPT_LOWER_AT_LEAST, and
    at least ACCEPT_MIN_WINS wins (#185).
    INCONCLUSIVE: neither. A reference over different games is a ProtocolError.
    """
    pol, ref = _validate(policy_games, "policy"), _validate(reference_games, "reference")
    if set(pol) != set(ref):
        raise ProtocolError("the reference must be the same 16 games (start and seat)")
    t, r = tally(policy_games), tally(reference_games)
    errors = sum(int(g.get("policy_errors", 0)) for g in policy_games)
    lo, hi = wilson(t["score"], N_GAMES)
    reasons = []
    if errors:
        reasons.append("policy_error")
    if t["aborted"]:
        reasons.append("aborted_game")
    if hi < FAIL_UPPER_BELOW:
        reasons.append("upper_bound_below_0.5")
    checks = {"wins_minus_losses_ok": t["wins_minus_losses"] >= r["wins_minus_losses"],
              "lower_bound_ok": lo >= ACCEPT_LOWER_AT_LEAST,
              "min_wins_ok": t["wins"] >= ACCEPT_MIN_WINS}
    if reasons:
        outcome = "FAIL"
    elif all(checks.values()):
        outcome, reasons = "ACCEPT", ["met_the_pre_registered_bar"]
    else:
        outcome = "INCONCLUSIVE"
        reasons = [k for k, v in checks.items() if not v]
    out = {"outcome": outcome, "reasons": reasons, "accept_checks": checks,
           "wins": t["wins"], "draws": t["draws"], "losses": t["losses"], "aborted": t["aborted"],
           "n_games": N_GAMES, "n_starts": N_STARTS, "score": t["score"],
           "score_share": t["score"] / N_GAMES, "wilson": (lo, hi), "wilson_n": N_GAMES,
           "policy_errors": errors, "reference": r, "wording": WORDING,
           "effective_n_note": EFFECTIVE_N_NOTE}
    if strata is not None:
        out["strata"] = stratum_report(policy_games, strata)
    return out


def start_stratum(cell_strata: tuple[str, str]) -> str:
    """'ground' only when both rivals start on the ground floor (room row 2), else 'ledge'."""
    return "ground" if all(s == "ground" for s in cell_strata) else "ledge"


def stratum_report(policy_games: list[dict], strata: dict[str, str]) -> dict:
    """Policy results by stratum (start id -> 'ground' | 'ledge'). A stratum with fewer than
    STRATUM_MIN_STARTS starts is counted but gets no interval and no claim. Never decides the
    outcome."""
    out: dict[str, dict] = {}
    for name in sorted(set(strata.values())):
        starts = {s for s, v in strata.items() if v == name}
        rows = [g for g in policy_games if g["start"] in starts]
        t = tally(rows)
        entry = {"starts": len(starts), "games": len(rows), "wins": t["wins"], "draws": t["draws"],
                 "losses": t["losses"]}
        if len(starts) >= STRATUM_MIN_STARTS:
            entry["claim"] = "reported"
            entry["score_share"] = t["score"] / len(rows)
            entry["wilson"] = wilson(t["score"], len(rows))
        else:
            entry["claim"] = INSUFFICIENT
        out[name] = entry
    return out
