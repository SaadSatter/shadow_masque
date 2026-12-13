"""Training diagnostics (task M3). Logging only.

Nothing here touches the trainer's random generators, rewards or the observation: the probe reads
the learner's own observation (what the shipped rival sees) and the sampling probabilities the
policy has already computed. Aggregation runs in the main process from the returned episodes
(M1-eval N5), never inside workers.

Terms. "Stochastic" is the policy sampled as in training; "greedy" is argmax as shipped.
An end is one of win, loss, time_up (`draw:time_up`), both_died, or aborted (the runner's
`max_frames` cap). `no_rival_sight_time_up` counts time-up draws in which the learner never saw an
undisguised rival (`kind == "rival"` in its own observation): the clearest stalemate signature
available without reading hidden state. `first_rival_sight_frame` is (decision index - 1) x 6, an
approximation. Proxies, not measures: `armed_lost` stands in for sword throws (there is no throw
macro), `armed_gained` for pick-ups and retrievals; `own_hp_lost` is read from the learner's own
observation; reward component totals come from the shaper and exist only when shaping is on.
"""

from __future__ import annotations

from collections import Counter

import numpy as np

from agents.rl.tr3 import MACRO_SLOTS_TR3     # TR3-WIRE: prefix-compatible superset of the TR-2 slots (names unchanged)

EVERY = 6


class EpisodeProbe:
    """Per-episode counters fed by `TrainPolicy` (one `see` per runner decision)."""

    def __init__(self) -> None:
        self.decisions = 0
        self.first_sight = None          # decision index (1-based) of the first undisguised rival in view
        self.last_sight = None           # M3-F: decision index of the most recent sighting
        self.in_view = 0                 # M3-F: decisions with an undisguised rival in view
        self.unseen_run = self.max_unseen_run = 0   # M3-F: consecutive decisions without one
        self.ent_sum = 0.0
        self.ent_n = 0
        self.last_pos = None
        self.pos_set = set()
        self.same_pos_run = self.max_same_pos_run = self.same_pos_total = 0
        self.last_macro = None
        self.macro_run = self.max_macro_run = 0
        self.disguise_gained = self.armed_gained = self.armed_lost = 0
        self.hp_lost = 0
        self._dis = self._armed = self._hp = None

    def see(self, obs) -> None:
        self.decisions += 1
        me = obs["me"]
        if any(f["kind"] == "rival" for f in obs["figures"]):
            if self.first_sight is None:
                self.first_sight = self.decisions
            self.last_sight = self.decisions
            self.in_view += 1
            self.unseen_run = 0
        else:
            self.unseen_run += 1
            self.max_unseen_run = max(self.max_unseen_run, self.unseen_run)
        pos = (tuple(obs.get("view") or ()), me["row"], me["col"])
        self.pos_set.add(pos)
        if pos == self.last_pos:
            self.same_pos_run += 1
            self.same_pos_total += 1
            self.max_same_pos_run = max(self.max_same_pos_run, self.same_pos_run)
        else:
            self.same_pos_run = 0
        self.last_pos = pos
        dis, armed, hp = bool(me["disguised"]), bool(me["armed"]), me["hp"]
        if self._dis is not None:
            self.disguise_gained += dis and not self._dis
            self.armed_gained += armed and not self._armed
            self.armed_lost += self._armed and not armed
            self.hp_lost += max(0, self._hp - hp)
        self._dis, self._armed, self._hp = dis, armed, hp

    def chose(self, slot: int, entropy: float) -> None:
        self.ent_sum += entropy
        self.ent_n += 1
        if slot == self.last_macro:
            self.macro_run += 1
        else:
            self.macro_run, self.last_macro = 1, slot
        self.max_macro_run = max(self.max_macro_run, self.macro_run)

    def summary(self) -> dict:
        return {"decisions": self.decisions, "choices": self.ent_n,
                "mean_entropy": (self.ent_sum / self.ent_n) if self.ent_n else None,
                "first_rival_sight_decision": self.first_sight,
                "last_rival_sight_decision": self.last_sight, "rival_in_view_decisions": self.in_view,
                "max_unseen_gap_decisions": self.max_unseen_run,
                "distinct_positions": len(self.pos_set), "same_position_decisions": self.same_pos_total,
                "max_same_position_run": self.max_same_pos_run, "max_same_macro_run": self.max_macro_run,
                "disguise_gained": int(self.disguise_gained), "armed_gained": int(self.armed_gained),
                "armed_lost": int(self.armed_lost), "own_hp_lost": int(self.hp_lost)}


def episode_record(ep: dict, pair: int, seat: str, group: str) -> dict:
    """One flat record from a returned episode (the `diag` key plus existing fields)."""
    d = ep.get("diag") or {}
    reason, t = ep["outcome"], ep["terminal"]
    if ep["status"].startswith("aborted"):
        end = "aborted"
    elif reason == "draw:time_up":
        end = "time_up"
    elif reason == "draw:both_died":
        end = "both_died"
    else:
        end = "win" if t > 0 else "loss"
    sight = d.get("first_rival_sight_decision")
    last = d.get("last_rival_sight_decision")
    gap = d.get("max_unseen_gap_decisions")
    n_dec = d.get("decisions")
    first = d.get("learner_first")
    slot = "unknown" if first is None else "first" if first else "second"
    rec = {k: v for k, v in d.items() if k != "shaping"}
    rec.update({"opponent": ep["opponent"], "pair": pair, "group": group, "seat": seat,
                "result": "win" if t > 0 else "loss" if t < 0 else "draw", "end": end,
                "steps": len(ep["actions"]), "frames": ep["frames"], "actions": Counter(ep["actions"]),
                "seen_rival": sight is not None, "slot": slot,
                "frames_since_rival_seen": None if last is None else ep["frames"] - (last - 1) * EVERY,
                "max_unseen_gap_frames": None if gap is None else gap * EVERY,
                "rival_in_view_share": (round(d["rival_in_view_decisions"] / n_dec, 4)
                                        if n_dec and "rival_in_view_decisions" in d else None),
                "first_rival_sight_frame": None if sight is None else (sight - 1) * EVERY,
                "sight_to_end_frames": None if sight is None else ep["frames"] - (sight - 1) * EVERY,
                "shaping": d.get("shaping", {})})
    return rec


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 4) if xs else None


def dist(xs) -> dict | None:
    """Descriptive distribution (n, min, quartiles, max, mean) of the non-missing values."""
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return None
    q = np.percentile(xs, [25, 50, 75])
    return {"n": len(xs), "min": xs[0], "p25": round(float(q[0]), 1), "median": round(float(q[1]), 1),
            "p75": round(float(q[2]), 1), "max": xs[-1], "mean": round(sum(xs) / len(xs), 1)}


def cell(recs: list[dict], detail: bool) -> dict:
    n = len(recs)
    out = {"n": n,
           "wins": sum(r["result"] == "win" for r in recs),
           "draws": sum(r["result"] == "draw" for r in recs),
           "losses": sum(r["result"] == "loss" for r in recs),
           "mean_steps": _mean(r["steps"] for r in recs), "mean_frames": _mean(r["frames"] for r in recs),
           "ends": dict(sorted(Counter(r["end"] for r in recs).items())),
           "no_rival_sight_time_up": sum(r["end"] == "time_up" and not r["seen_rival"] for r in recs),
           # M3-F. Stalemate = `draw:time_up` only; the runner's max_frames abort is counted apart
           # (both are "draws" in W/D/L). time_up_after_sight closes the N3 blind spot above.
           "stalemates": sum(r["end"] == "time_up" for r in recs),
           "aborts": sum(r["end"] == "aborted" for r in recs),
           "time_up_after_sight": sum(r["end"] == "time_up" and r["seen_rival"] for r in recs)}
    if detail and n:
        hist = Counter()
        for r in recs:
            hist.update(r["actions"])
        total = sum(hist.values()) or 1
        out["macro_share"] = {MACRO_SLOTS_TR3[a]: round(c / total, 4) for a, c in sorted(hist.items())}
        out["wait_share"] = round(sum(c for a, c in hist.items() if MACRO_SLOTS_TR3[a] == "WAIT") / total, 4)
        sight = [r for r in recs if r["seen_rival"]]
        out["seen_rival_episodes"] = len(sight)
        out["frames_since_rival_seen"] = dist(r["frames_since_rival_seen"] for r in recs)
        out["max_unseen_gap_frames"] = dist(r["max_unseen_gap_frames"] for r in recs)
        out["mean_rival_in_view_share"] = _mean(r["rival_in_view_share"] for r in recs)
        out["mean_first_rival_sight_frame"] = _mean(r["first_rival_sight_frame"] for r in sight)
        out["mean_sight_to_end_frames"] = _mean(r["sight_to_end_frames"] for r in sight)
        for k in ("mean_entropy", "distinct_positions", "same_position_decisions",
                  "max_same_position_run", "max_same_macro_run"):
            out[k] = _mean(r.get(k) for r in recs)
        for k in ("disguise_gained", "armed_gained", "armed_lost", "own_hp_lost"):
            out[k + "_total"] = sum(r.get(k, 0) for r in recs)
        sh = Counter()
        for r in recs:
            sh.update(r["shaping"])
        out["shaping_totals"] = {k: round(v, 5) for k, v in sorted(sh.items())}
    return out


def _by(recs, key, detail=False):
    return {str(k): cell([r for r in recs if r[key] == k], detail)
            for k in sorted({r[key] for r in recs})}


def aggregate(recs: list[dict], by_pair: bool = False) -> dict:
    """Cells keyed by opponent, pair group (ground-ground, ground-ledge, ledge-ledge), seat, and
    opponent x group; `by_pair` (the 16 pair indexes) only for the wider evaluation."""
    pairs = sorted({(r["opponent"], r["group"]) for r in recs})
    out = {"all": cell(recs, True), "by_opponent": _by(recs, "opponent", True),
           "by_group": _by(recs, "group"), "by_seat": _by(recs, "seat"),
           "by_slot": _by(recs, "slot"),
           "by_opponent_group": {f"{o}|{g}": cell([r for r in recs if r["opponent"] == o and r["group"] == g], False)
                                 for o, g in pairs}}
    if by_pair:
        out["by_pair"] = _by(recs, "pair")
        out["by_pair_slot"] = {f"{p}|{o}": cell([r for r in recs if r["pair"] == p and r["slot"] == o], False)
                                for p, o in sorted({(r["pair"], r["slot"]) for r in recs})}
    return out


def duplicate_label(recs: list[dict]) -> dict:
    """E1 rule E1-1. Greedy play against the scripted baseline is deterministic, so a game repeated
    on the same (pair, seat, start slot) is a duplicate, not independent evidence."""
    combos = {(r["pair"], r["seat"], r["slot"]) for r in recs}
    return {"games": len(recs), "distinct_combos": len(combos), "repeated_games": len(recs) - len(combos),
            "note": "deterministic repeated evaluation: repeats and re-evaluations at a fixed dev seed "
                    "are duplicates, not independent evidence"}


def paired_table(greedy_recs: list[dict], sampled_recs: list[dict]) -> dict:
    """M4-FA, Option F gap: greedy and sampled results on the same (opponent, pair group) conditions
    side by side, never pooled. The training rollouts are sampled over a different mix than the
    greedy eval (M4-E E2), so only conditions present in both are comparable; the rest are listed,
    not dropped. Keys are `opponent|group`, as in `aggregate`."""
    def by(recs):
        keys = sorted({f"{r['opponent']}|{r['group']}" for r in recs})
        return {k: cell([r for r in recs if f"{r['opponent']}|{r['group']}" == k], False) for k in keys}
    g, s = by(greedy_recs), by(sampled_recs)
    return {"matched": {k: {"greedy": g[k], "sampled": s[k]} for k in sorted(g.keys() & s.keys())},
            "greedy_only": sorted(g.keys() - s.keys()), "sampled_only": sorted(s.keys() - g.keys()),
            "note": "separate columns, no pooled row; a draw is draw:time_up unless `aborts` says otherwise"}
