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

from agents.rl.encoder import MACRO_SLOTS

EVERY = 6


class EpisodeProbe:
    """Per-episode counters fed by `TrainPolicy` (one `see` per runner decision)."""

    def __init__(self) -> None:
        self.decisions = 0
        self.first_sight = None          # decision index (1-based) of the first undisguised rival in view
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
        if self.first_sight is None and any(f["kind"] == "rival" for f in obs["figures"]):
            self.first_sight = self.decisions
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
    rec = {k: v for k, v in d.items() if k != "shaping"}
    rec.update({"opponent": ep["opponent"], "pair": pair, "group": group, "seat": seat,
                "result": "win" if t > 0 else "loss" if t < 0 else "draw", "end": end,
                "steps": len(ep["actions"]), "frames": ep["frames"], "actions": Counter(ep["actions"]),
                "seen_rival": sight is not None,
                "first_rival_sight_frame": None if sight is None else (sight - 1) * EVERY,
                "sight_to_end_frames": None if sight is None else ep["frames"] - (sight - 1) * EVERY,
                "shaping": d.get("shaping", {})})
    return rec


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 4) if xs else None


def cell(recs: list[dict], detail: bool) -> dict:
    n = len(recs)
    out = {"n": n,
           "wins": sum(r["result"] == "win" for r in recs),
           "draws": sum(r["result"] == "draw" for r in recs),
           "losses": sum(r["result"] == "loss" for r in recs),
           "mean_steps": _mean(r["steps"] for r in recs), "mean_frames": _mean(r["frames"] for r in recs),
           "ends": dict(sorted(Counter(r["end"] for r in recs).items())),
           "no_rival_sight_time_up": sum(r["end"] == "time_up" and not r["seen_rival"] for r in recs)}
    if detail and n:
        hist = Counter()
        for r in recs:
            hist.update(r["actions"])
        total = sum(hist.values()) or 1
        out["macro_share"] = {MACRO_SLOTS[a]: round(c / total, 4) for a, c in sorted(hist.items())}
        out["wait_share"] = round(sum(c for a, c in hist.items() if MACRO_SLOTS[a] == "WAIT") / total, 4)
        sight = [r for r in recs if r["seen_rival"]]
        out["seen_rival_episodes"] = len(sight)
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
           "by_opponent_group": {f"{o}|{g}": cell([r for r in recs if r["opponent"] == o and r["group"] == g], False)
                                 for o, g in pairs}}
    if by_pair:
        out["by_pair"] = _by(recs, "pair")
    return out
