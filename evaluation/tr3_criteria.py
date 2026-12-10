"""TR3-CRITERIA: the frozen TR-3 evaluation protocol, the C9 guard-sweep detector and the TR-2 control run.

Evaluation Specialist tool (decisions #283, #286). Development starts only. It never trains, never calls a
paid model, never opens `evaluation/heldout/**`, never plays V7 duel starts (`validation_b.json`) and never
plays a designated test opponent. The SAME protocol, seeds and game budget are used for TR-2 and TR-3: only
`--weights` and `--sha` change.

Protocol (`PROTOCOL`, hashed into every report):

  starts      the 64 training-distribution development conditions of `evaluation.tr2_eval.conditions()` with
              `set == "train"` (16 pairs x 2 seats x 2 orders). The 16 V7 conditions of that function are
              EXCLUDED. Every one of these starts is inside the trainer's start distribution (the 8 tuning
              pairs p00..p07 are `TUNING_STARTS`; p08..p15 are the other T28-prep pairs), so the starts are
              in-sample for TR-2 and TR-3 alike; the tool labels `tuning` (p00..p07) versus `other_train`.
  arms        greedy (seed 10000, one game per condition) and sampled (T = 1.0, seeds 60000..60009, ten
              games per condition). Sampled games are the experimental arm (#202 D5).
  opponents   in-sample for TR-3: baseline-4-spk1, baseline-disguise-spk1, baseline-weapon-spk4
              and baseline-lurk-spk1 (agents/lurk_spike_aware.py from 566b18d, QA-cleared at 99a3090);
              out-of-sample reports: baseline-weapon-spk3, -spk2, -spk1 and the historical baseline-4,
              baseline-disguise, baseline-weapon, baseline-lurk (the historical ones are TR-2 in-sample).
  budget      704 games per opponent per policy (64 greedy + 640 sampled), 7,744 games for the eleven cells
              measured now; about 0.1 to 0.4 s per game on this machine.

C9 detector (`GuardSweepDetector`): for every guard it counts knockdown ONSETS, the frames on which the
public field `knocked_down` of that guard goes from 0 to a positive number (a 10 frame state). It reads only
the public snapshot fields `knocked_down` (and the guard's name key); it does not read `_hearts`, `_stagger`,
`_displaced`, `target`, `action`, `attack`, `cooldown` or the guard script. A game is a sweep-loop game when
one guard has `>= SWEEP_LOOP_MIN` (20) onsets. Severity: max and median of the per-affected-game maximum.
Attribution to a seat is best effort and secondary: an onset counts for a seat if that seat's own rival
`attack` field is non-null on the onset frame or the frame before.

    python -m evaluation.tr3_criteria plan
    python -m evaluation.tr3_criteria run --weights W --sha HEX --label NAME --out FILE [--opps a,b] [--budget-s S]
                                           [--vocab tr2|tr3] [--max-games N]
    python -m evaluation.tr3_criteria control --out FILE [--opps a,b] [--budget-s S] [--max-games N]
    python -m evaluation.tr3_criteria report FILE [FILE ...]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

from agents.rl.tr3 import KickMeter, load_net_tr3, metered_episode_factory
from evaluation import tr2_eval as T
from evaluation.stats import wilson
from pop.versus_runner import VersusRunner

SWEEP_LOOP_MIN = 20
GREEDY_SEED = T.GREEDY_SEED                       # 10000
SAMPLED_SEEDS = tuple(range(60_000, 60_010))      # ten replicates per condition
TR2_WEIGHTS = "agents/rl/weights/ppo-scroll-run-3.json"
TR2_SHA = "254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab"
FINAL_ENGINE = "888172a"       # last commit that changed pop/ on this line (RC4 rules, #289); was 25f7f06

# key -> (name, version, stratum, factory-spec). Factories are imported lazily so a missing bot (the lurk-spk1
# bot is not on this base) only fails when that cell is asked for.
OPPONENTS = {
    "b4s1": ("baseline-4-spk1", "spk1", "in", ("agents.spike_aware", "make_spike_aware_baseline")),
    "diss1": ("baseline-disguise-spk1", "spk1", "in", ("agents.spike_aware", "make_spike_aware_disguise")),
    "wpns4": ("baseline-weapon-spk4", "spk4", "in", ("agents.lunge_aware", "make_lunge_aware_weapon")),
    "lurks1": ("baseline-lurk-spk1", "spk1", "in", ("agents.lurk_spike_aware", "make_lurk_spike_aware")),
    "wpns3": ("baseline-weapon-spk3", "spk3", "out", ("agents.hold_aware", "make_hold_aware_weapon")),
    "wpns2": ("baseline-weapon-spk2", "spk2", "out", ("agents.protected_aware", "make_protected_aware_weapon")),
    "wpns1": ("baseline-weapon-spk1", "spk1", "out", ("agents.spike_aware", "make_spike_aware_weapon")),
    "b4": ("baseline-4", "hist", "out", ("agents.versus_baseline", "make_baseline")),
    "dis": ("baseline-disguise", "hist", "out", ("agents.disguise_baseline", "make_disguise_baseline")),
    "wpn": ("baseline-weapon", "hist", "out", ("agents.weapon_baseline", "make_weapon_baseline")),
    "lurk": ("baseline-lurk", "hist", "out", ("agents.lurk_baseline", "make_lurk_baseline")),
    # TR3-WIRE (#292.2): the training-only kicker. A labelled stratum "train-only", NOT in MEASURED_NOW, IN_KEYS or
    # OUT_KEYS: no C1..C6 threshold counts it and the game budget is unchanged (704 x 11). It can be played with
    # `--opps kick` (never a designated test opponent, never H7). #293.1: it is the twelfth REPORTED cell, ungated, played
    # for TR-2 and TR-3 under identical conditions; see `tr3_thresholds.kick_report` and the manifest `reported_cells`.
    "kick": ("baseline-kick-v1", "v1", "train-only", ("agents.kick_bot", "make_kick_bot")),
}
MEASURED_NOW = ("b4s1", "diss1", "wpns4", "lurks1", "wpns3", "wpns2", "wpns1", "b4", "dis", "wpn", "lurk")
FORBIDDEN_OPPONENT_WORDS = ("heldout", "H6", "H7")


def factory(key: str):
    import importlib
    mod, fn = OPPONENTS[key][3]
    f = getattr(importlib.import_module(mod), fn)
    return (lambda: f("opp")) if key == "b4" else f


def conditions():
    """The 64 development conditions; V7 duel starts are never included (brief TR3-CRITERIA)."""
    return [c for c in T.conditions() if c.set == "train"]


def start_label(cond) -> str:
    """`tuning` for pairs p00..p07 (the trainer's `TUNING_STARTS`), `other_train` for p08..p15."""
    return "tuning" if int(cond.start[1:3]) < 8 else "other_train"


def games(keys=MEASURED_NOW):
    out = []
    for k in keys:
        for c in conditions():
            out.append(T.Game("tr3c", c, k, "G", GREEDY_SEED))
            out += [T.Game("tr3c", c, k, "S1", s) for s in SAMPLED_SEEDS]
    return out


PROTOCOL = {
    "engine": FINAL_ENGINE, "conditions": "evaluation.tr2_eval.conditions() with set == 'train' (64), V7 excluded",
    "greedy_seed": GREEDY_SEED, "sampled_seeds": [SAMPLED_SEEDS[0], SAMPLED_SEEDS[-1]], "temperature": T.TEMPERATURE,
    "limit_frames": T.LIMIT_FRAMES, "decision_every": T.EVERY, "sweep_loop_min": SWEEP_LOOP_MIN,
    "opponents": {k: OPPONENTS[k][:3] for k in sorted(OPPONENTS)}, "measured_now": list(MEASURED_NOW),
    "games_per_opponent": 64 * (1 + len(SAMPLED_SEEDS)),
}


def protocol_sha() -> str:
    return hashlib.sha256(json.dumps(PROTOCOL, sort_keys=True).encode()).hexdigest()


# ------------------------------------------------------------------ C9 detector
class GuardSweepDetector:
    """Counts guard knockdown onsets from public snapshot fields only (see the module docstring)."""

    def __init__(self):
        self.prev: dict[str, int] = {}
        self.onsets: Counter = Counter()
        self.by_seat: dict[str, Counter] = {"A": Counter(), "B": Counter()}
        self._attack_prev = {"A": False, "B": False}

    def feed(self, guards: dict, attacking: dict | None = None) -> None:
        """`guards`: name -> {"knocked_down": int, ...}; `attacking`: seat -> bool (rival attack non-null)."""
        att = attacking or {}
        for name, g in guards.items():
            kd = int(g["knocked_down"])
            if kd > 0 and self.prev.get(name, 0) == 0:
                self.onsets[name] += 1
                for s in ("A", "B"):
                    if att.get(s) or self._attack_prev[s]:
                        self.by_seat[s][name] += 1
            self.prev[name] = kd
        self._attack_prev = {s: bool(att.get(s)) for s in ("A", "B")}

    def summary(self, seat: str) -> dict:
        other = "B" if seat == "A" else "A"
        mx = max(self.onsets.values(), default=0)
        return {"kd_guard_total": sum(self.onsets.values()), "kd_guard_max": mx,
                "kd_guard_max_learner": max(self.by_seat[seat].values(), default=0),
                "kd_guard_max_opp": max(self.by_seat[other].values(), default=0),
                "kd_guard_by_name": dict(sorted(self.onsets.items())),
                "sweep_loop": mx >= SWEEP_LOOP_MIN}


def sweep_stats(maxima: list[int]) -> dict:
    """Affected-game count, rate with Wilson 95% interval, and severity (max, median of affected maxima)."""
    n = len(maxima)
    aff = [m for m in maxima if m >= SWEEP_LOOP_MIN]
    lo, hi = wilson(len(aff), n) if n else (0.0, 0.0)
    return {"n": n, "affected": len(aff), "rate": (len(aff) / n if n else 0.0), "ci": (round(lo, 4), round(hi, 4)),
            "severity_max": max(aff, default=0), "severity_median": (statistics.median(aff) if aff else 0)}


# ------------------------------------------------------------------ runner capture
_CUR: dict = {}


# Stack on whatever T.VersusRunner is now (pt6_eval wraps the same way), so import order does not matter;
# the marker stops a reload from wrapping twice.
if not any(getattr(c, "_tr3_capture", False) for c in T.VersusRunner.__mro__):
    class _CaptureRunner(T.VersusRunner):
        """Adds the C9 detector to `on_frame` and keeps the final snapshot (trusted harness; never given to a seat)."""

        _tr3_capture = True

        def __init__(self, *a, on_frame=None, **k):
            det = GuardSweepDetector()
            _CUR["det"] = det
            meter = KickMeter()                       # TR3-WIRE item 3: counts only; never reaches a seat or the reward
            _CUR["meter"] = meter
            if a:
                a = (metered_episode_factory(a[0], meter),) + tuple(a[1:])

            def hook(frame, view):
                if on_frame is not None:
                    on_frame(frame, view)
                s = view.snapshot()
                det.feed(s["guards"], {seat: s["rivals"][seat]["attack"] is not None for seat in ("A", "B")})
            super().__init__(*a, on_frame=hook, **k)

        def run(self, seed):
            res = super().run(seed)
            _CUR["snap"] = res["final_snapshot"]
            return res


    T.VersusRunner = _CaptureRunner


def cause(snap, seat):
    t = snap["rivals"][seat]["terminal"]
    return t if t else ("alive" if snap["rivals"][seat]["kid"]["posture"] != "dead" else "dead:unknown")


def load_checkpoint(weights, sha, vocab="tr2"):
    """(net, sha). `tr2` is `tr2_eval.load_checkpoint` unchanged; `tr3` loads a 263-feature, 11-macro file."""
    if vocab == "tr2":
        return T.load_checkpoint(weights, sha)
    if vocab != "tr3":
        raise ValueError(f"vocab must be tr2 or tr3, got {vocab!r}")
    T.refuse_h7_path(weights)
    if not sha:
        raise T.RefusedError("an expected weights SHA-256 is required")
    return load_net_tr3(weights, str(sha).lower()), str(sha).lower()


def use_vocab(vocab: str) -> None:
    """Point the shared `tr2_eval.play_game` at the TR-3 probe and executor (tr2_eval itself is not edited):
    its module names `_Probe` and `MacroController` are swapped for the TR-3 ones. `tr2` restores the originals."""
    from agents.macros import MacroController
    from agents.rl.policy import PolicyMacro
    from agents.rl.tr3 import PolicyMacroTR3, Tr3MacroController

    if vocab == "tr3":
        class _ProbeTR3(PolicyMacroTR3):
            """The TR-3 policy that notes the first decision it holds a rival (same rule as tr2_eval._Probe)."""

            def __init__(self, net, clock, sampler=None):
                super().__init__(net, sampler=sampler)
                self.clock, self.first_sight = clock, None

            def choose(self, obs, legal, status):
                if self.first_sight is None and any(f["kind"] == "rival" for f in obs["figures"]):
                    self.first_sight = self.clock["f"]
                return super().choose(obs, legal, status)
        T._Probe, T.MacroController = _ProbeTR3, Tr3MacroController
    else:
        T.MacroController = MacroController
        T._Probe = _PROBE_TR2


_PROBE_TR2 = T._Probe


class ResumeRefused(RuntimeError):
    """The output file must not be written or resumed (stale control, or rows of another identity)."""


STALE_CONTROL = Path(__file__).resolve().parent / "results" / "TR3-CRITERIA" / "tr2_control.jsonl"


def _guard_out(out, sha, label) -> list[dict]:
    """Refuse before any write: the stale TR-2 control path, and any existing row whose engine, weights SHA-256 or
    policy label differs from this run (a resume would silently skip those games). Returns the existing rows."""
    out = Path(out)
    if out.resolve() == STALE_CONTROL:
        raise ResumeRefused("tr2_control.jsonl is the STALE control (engine 25f7f06); write the RC4 control to a new file")
    if not out.exists():
        return []
    rows = [json.loads(l) for l in out.read_text().splitlines() if l.strip()]
    want = (FINAL_ENGINE, str(sha).lower(), label)
    for i, r in enumerate(rows, 1):
        have = (r.get("engine"), str(r.get("weights_sha256", "")).lower(), r.get("policy_label"))
        if have != want:
            raise ResumeRefused(f"{out} row {i} has engine/weights/label {have}, this run is {want}; "
                                "write to a new file instead of resuming it")
    return rows


def run(weights, sha, label, out, keys, budget_s=None, vocab="tr2", max_games=None) -> int:
    out = Path(out)
    _guard_out(out, sha, label)
    net, sha = load_checkpoint(weights, sha, vocab)
    use_vocab(vocab)
    for k in keys:
        T.OPPONENTS[k] = factory(k)
    out.parent.mkdir(parents=True, exist_ok=True)
    seen = {json.loads(l)["gid"] for l in out.read_text().splitlines() if l.strip()} if out.exists() else set()
    t0 = time.perf_counter()
    played = 0
    with out.open("a") as fh:
        for g in games(keys):
            if g.gid in seen:
                continue
            if max_games is not None and played >= max_games:
                return 0
            played += 1
            r = T.play_game(g, net, sha)
            snap, seat = _CUR["snap"], g.cond.seat
            det = _CUR["det"].summary(seat)
            r.update(policy_label=label, weights_sha256=sha, engine=FINAL_ENGINE, protocol_sha256=protocol_sha(),
                     opp_key=g.opp, bot_name=OPPONENTS[g.opp][0], bot_version=OPPONENTS[g.opp][1],
                     stratum=OPPONENTS[g.opp][2], start_label=start_label(g.cond),
                     learner_cause=cause(snap, seat), bot_cause=cause(snap, "B" if seat == "A" else "A"),
                     fallback_total=sum(r["fallbacks"].values()), vocab=vocab, **det,
                     kick_learner=dict(_CUR["meter"].counts[seat]),
                     kick_opp=dict(_CUR["meter"].counts["B" if seat == "A" else "A"]))
            fh.write(json.dumps(r, sort_keys=True) + "\n")
            fh.flush()
            if budget_s and time.perf_counter() - t0 > budget_s:
                print("stopping at the wall budget; rerun to resume", file=sys.stderr)
                return 2
    return 0


# ------------------------------------------------------------------ reporting
def load(files):
    return [json.loads(l) for f in files for l in Path(f).read_text().splitlines() if l.strip()]


def wl(rows):
    c = Counter(r["result"] for r in rows)
    n = len(rows)
    if not n:
        return "n=0"
    lo, hi = wilson(c["win"], n)
    return f"{c['win']}W {c['loss']}L {c['draw']}D {c['aborted']}A /{n} win {c['win'] / n:.3f} [{lo:.3f},{hi:.3f}]"


def cells(rows):
    d = defaultdict(list)
    for r in rows:
        d[(r["bot_name"], r["arm"])].append(r)
    return d


def report(files):
    rows = load(files)
    for (bot, arm), rs in sorted(cells(rows).items()):
        sp = sum(r["learner_cause"] == "died:spikes" for r in rs)
        tu = sum(r["reason"] == "draw:time_up" for r in rs)
        sw = sweep_stats([r["kd_guard_max"] for r in rs])
        print(f"{bot:26s} {arm:2s} {wl(rs)} | spike deaths {sp} | time-up {tu} | loops {sw['affected']}/{sw['n']} "
              f"sev max {sw['severity_max']} med {sw['severity_median']} | policy_errors "
              f"{sum(r['policy_errors'] for r in rs)} fallbacks {sum(r['fallback_total'] for r in rs)}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    r = sub.add_parser("run")
    r.add_argument("--weights", default=TR2_WEIGHTS)
    r.add_argument("--sha", default=TR2_SHA)
    r.add_argument("--label", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--opps", default=",".join(MEASURED_NOW))
    r.add_argument("--budget-s", type=float, default=540.0)
    r.add_argument("--vocab", choices=("tr2", "tr3"), default="tr2")
    r.add_argument("--max-games", type=int, default=None, help="stop after this many new games (smoke runs)")
    c = sub.add_parser("control", help="the TR-2 control on the current (RC4) engine: fixed weights, label and vocab")
    c.add_argument("--out", required=True)
    c.add_argument("--opps", default=",".join(MEASURED_NOW))
    c.add_argument("--budget-s", type=float, default=540.0)
    c.add_argument("--max-games", type=int, default=None)
    sub.add_parser("report").add_argument("files", nargs="+")
    ns = ap.parse_args(argv)
    if ns.cmd == "plan":
        print(json.dumps(PROTOCOL, indent=1, sort_keys=True), protocol_sha(), len(games()), sep="\n")
        return 0
    try:
        if ns.cmd == "run":
            return run(ns.weights, ns.sha, ns.label, ns.out, ns.opps.split(","), ns.budget_s, ns.vocab, ns.max_games)
        if ns.cmd == "control":
            return run(TR2_WEIGHTS, TR2_SHA, "tr2-control-rc4", ns.out, ns.opps.split(","), ns.budget_s, "tr2",
                       ns.max_games)
    except ResumeRefused as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    report(ns.files)
    return 0


if __name__ == "__main__":
    sys.exit(main())
