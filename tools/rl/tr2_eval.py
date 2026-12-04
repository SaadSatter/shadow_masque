"""TR-2 criteria script (task TR-2-I; proposals/TR-2-intervention.md r2, decisions #210, #211).

The smallest tool that measures what the TR-2 criteria need, on the 80 development conditions
(64 training combos and 16 V7 duels, 40 distinct starts, two seats each). It plays a checkpoint on the
existing `VersusRunner` (greedy as shipped, or seeded sampling), records per game what the trusted
engine state shows, and compares a candidate with the TR-1 control:

  discovery   first sight of the RIVAL specifically (`kind == "rival"` in the seat's own observation, an
              undisguised rival; a guard or a disguised rival is not one), and who closed the distance
              before it (`initiation_class`); a WAIT-only probe makes every sighting the learner's own.
  decisive    W/D/L, and the per-start draw rate in the sampled arm with the headroom rule.
  combat      losses, previously successful starts, hearts lost and win length on paired wins.

Evaluation only. It never trains, never calls `ppo.update`, never writes `agents/rl/weights/**` and refuses
any held-out or H7 path. The policy sees only its own observation; positions and hearts are read by this
trusted observer from the engine snapshot (as `diagnostics.py` and the SD-1 replay do) and never reach it.
Rows are resumable JSON lines. A run that projects above ten minutes needs a quoted `--approval` (#208).

    python -m tools.rl.tr2_eval plan
    python -m tools.rl.tr2_eval run --block greedy-b4 --weights W.json --sha HEX --out DIR [--reps K]
    python -m tools.rl.tr2_eval report --control DIR [--candidate DIR]
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
import time
import warnings
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from agents.disguise_baseline import make_disguise_baseline
from agents.lurk_baseline import make_lurk_baseline, make_wait_only
from agents.macros import MacroController
from agents.rl.policy import INVALID_FOR_ENCODER, PolicyMacro, load_net
from agents.rl.sampling import SeededSampler
from agents.versus_baseline import make_baseline
from agents.weapon_baseline import make_weapon_baseline
from evaluation.spec import episode_factory, load_scenario_file
from evaluation.stats import wilson
from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import EpisodeView, VersusLimits, VersusRunner
from pop.window import build_world
from tools.rl import env

ROOT = Path(__file__).resolve().parent.parent.parent
V7_PATH = ROOT / "evaluation" / "scenarios" / "validation_b.json"
EVERY = 6
LIMIT_FRAMES = 3600
GREEDY_SEED = 10_000                       # the seed TR-1A and SD-1 used (same trace hashes)
SAMPLED_SEEDS = tuple(range(60_000, 60_020))   # fresh: not in training, TR-XR/XF/XP (30000-30015, 40000-40031, 50000, 50001)
TEMPERATURE = 1.0
PROBLEM_STARTS = ("p04f", "p11l", "V7-1", "V7-5")
BUDGET_S = 600.0
INIT_WINDOW = 60                           # frames before first sight in which approach is compared
WORLD = build_world(arena.situation("A").links)

# --- frozen thresholds (proposal r2, section 6; every one is a post-hoc proposal for Saad) ------------
# Values were set from the TR-1 control measured by this tool (reports/TR-2-I-ml-agent.md), before any TR-2 row exists.
DISC_STARTS_REQUIRED = 27                  # WAIT-only probe: >= 27 of the 36 testable starts sight more seats than TR-1
DISC_V7_REQUIRED = 6                       # ... of which at least 6 of the 8 V7 starts (all 8 are testable)
INIT_MIN_SHARE = 0.385                     # learner-initiated share of sighted sampled baseline-4 games: TR-1 0.285 + 10 points
HEADROOM_MIN = Fraction(1, 5)              # draws: a start has headroom when the control's draw rate is >= 20%
DRAW_HALVING = Fraction(1, 2)              # a start passes when the candidate rate < half the control rate
DRAW_STARTS_REQUIRED = 3                   # of the 4 problem starts (all of those with headroom), one of them a V7 start
NEW_FAIL_RISE = Fraction(1, 10)            # a previously successful start fails at +10 points draw+loss
NEW_FAIL_ALLOWED = 2                       # at most 2 failing starts (about 0.9 expected by chance at n 40, 35 starts)
LOSSES_TRAIN, LOSSES_V7 = 1, 2             # greedy baseline-4 losses allowed: of 64 and of 16 (TR-1: 0 and 1)
HEARTS_MEAN_TOL = 0.15                     # paired wins: candidate mean hearts lost < control + 0.15 (TR-1: about 0.55)
HEARTS_SHARE_TOL = 0.05                    # paired wins: share losing >= 2 hearts < control + 5 points (TR-1: about 9%)
LENGTH_TOL = 1.25                          # paired wins: mean win length <= 1.25 x control (TR-1: about 840 frames)


class RefusedError(ValueError):
    """A refusal (held-out path, run-1 weights, missing hash, unapproved runtime)."""


def refuse_h7_path(path) -> None:
    p = Path(path)
    if any(part.lower() == "heldout" for part in p.parts) or p.name in ("H6.json", "H7.json", "ledger.jsonl"):
        raise RefusedError(f"refused: {path} is an H7 (held-out) path; this tool never touches H7")


def load_checkpoint(path, sha256):
    """(net, sha). The expected SHA-256 is mandatory and checked at load; run-1 weights are refused."""
    refuse_h7_path(path)
    if not sha256:
        raise RefusedError("an expected weights SHA-256 is required")
    sha = str(sha256).lower()
    if sha in INVALID_FOR_ENCODER:
        raise RefusedError("run-1 weights are INVALID_FOR_ENCODER; a scroll-line checkpoint is required")
    net = load_net(path, sha)
    if not getattr(net, "encoder_valid", True):
        raise RefusedError("weights are not valid for this encoder")
    return net, sha


# ------------------------------------------------------------------ conditions and blocks
@dataclass(frozen=True)
class Cond:
    set: str                 # "train" | "V7"
    start: str               # p04f (pair 4, first order) | V7-1
    seat: str                # the seat the checkpoint plays
    pair: int | None = None
    first: bool | None = None
    starts: tuple | None = None

    @property
    def cid(self) -> str:
        return f"{self.set}/{self.start}/{self.seat}"


def conditions() -> list[Cond]:
    """The 80 SD-1 development conditions: 64 distinct training combos (16 pairs, 2 seats, 2 orders)
    and 16 V7 duels (8 starts, 2 seats)."""
    train = [(env.TUNING_STARTS[p], seat, first, p) for (p, seat, first) in dict.fromkeys(env.COMBOS)]
    train += [(env.TRAIN_STARTS[p], seat, first, p) for (p, seat, first) in dict.fromkeys(env.TRAIN_COMBOS)
              if p >= len(env.TUNING_STARTS)]
    out = [Cond("train", f"p{p:02d}{'f' if first else 'l'}", seat, p, first, starts)
           for starts, seat, first, p in train]
    sc = load_scenario_file(V7_PATH)["V7"]
    out += [Cond("V7", st.id, seat) for st in sc.starts for seat in ("A", "B")]
    return out


def _factory(c: Cond):
    if c.set == "V7":
        return episode_factory(load_scenario_file(V7_PATH)["V7"], c.start)
    a, b = c.starts
    mine, theirs = (a, b) if c.first else (b, a)
    other = "B" if c.seat == "A" else "A"
    place = {c.seat: mine, other: theirs}
    return lambda: VersusEpisode(arena.situation("A"), place, 0, LIMIT_FRAMES, arena.GUARD_POSTS)


OPPONENTS = {"b4": lambda: make_baseline("opp"), "dis": make_disguise_baseline, "wpn": make_weapon_baseline,
             "lurk": make_lurk_baseline, "wait": make_wait_only}


@dataclass(frozen=True)
class Game:
    block: str
    cond: Cond
    opp: str
    arm: str                 # "G" greedy | "S1" sampled at T = 1.0
    seed: int

    @property
    def gid(self) -> str:
        return f"{self.cond.cid}/{self.opp}/{self.arm}/{self.seed}"


# block: (opponents, which conditions, arm)
BLOCKS = {
    "greedy-b4": (("b4",), "all", "G"),                    # the 80 conditions
    "greedy-wait": (("wait",), "all", "G"),                # WAIT-only probe (discovery)
    "greedy-lurk": (("lurk",), "all", "G"),                # lurker stratum, diagnostic
    "greedy-spec": (("dis", "wpn"), "train", "G"),         # the two specialists on the 64 training combos
    "sampled-problem": (("b4", "dis", "wpn"), "problem", "S1"),   # 4 starts x 2 seats x 3 opponents
    "sampled-collateral": (("b4",), "collateral", "S1"),   # the other 36 starts, baseline-4 only
    "sampled-lurk": (("lurk",), "all", "S1"),              # 80 conditions x 2 replicates (diagnostic)
}
REPS_DEFAULT = {"sampled-problem": 20, "sampled-collateral": 20, "sampled-lurk": 2}


def plan_block(name: str, reps: int | None = None) -> list[Game]:
    opps, which, arm = BLOCKS[name]
    conds = conditions()
    if which == "train":
        conds = [c for c in conds if c.set == "train"]
    elif which == "problem":
        conds = [c for c in conds if c.start in PROBLEM_STARTS]
    elif which == "collateral":
        conds = [c for c in conds if c.start not in PROBLEM_STARTS]
    if arm == "G":
        seeds = (GREEDY_SEED,)
    else:
        seeds = SAMPLED_SEEDS[:reps or REPS_DEFAULT[name]]
    return [Game(name, c, o, arm, s) for c in conds for o in opps for s in seeds]


# ------------------------------------------------------------------ one game
def cell_distance(a, b) -> int:
    """World-cell distance used for approach: columns plus four per row (SD-1 convention). Rooms are
    placed on one world plane (`pop.window.build_world`), so a cross-room pair has a defined distance."""
    return abs(a[0] - b[0]) + 4 * abs(a[1] - b[1])


def initiation_class(pos: dict, t1: int) -> str:
    """Who closed the distance in the INIT_WINDOW frames before first sight at frame `t1`.

    `pos[frame] = (learner_xy, opponent_xy)`. With t0 = max(0, t1 - 60) and d0 the distance at t0:
      approach_learner  = d0 - dist(learner(t1), opponent(t0))   (the opponent held where it was)
      approach_opponent = d0 - dist(learner(t0), opponent(t1))   (the learner held where it was)
    "learner" when approach_learner > approach_opponent, "opponent" when less, "tie" when equal (including
    both zero and a sighting at frame 0), "undefined" when a needed position is unknown."""
    t0 = max(0, t1 - INIT_WINDOW)
    a0, a1 = pos.get(t0), pos.get(t1)
    if a0 is None or a1 is None or None in (a0[0], a0[1], a1[0], a1[1]):
        return "undefined"
    d0 = cell_distance(a0[0], a0[1])
    ap_l = d0 - cell_distance(a1[0], a0[1])
    ap_o = d0 - cell_distance(a0[0], a1[1])
    return "learner" if ap_l > ap_o else "opponent" if ap_l < ap_o else "tie"


class _Probe(PolicyMacro):
    """PolicyMacro that notes, from the seat's own observation, the first decision it holds a rival."""

    def __init__(self, net, clock, sampler=None):
        super().__init__(net, sampler=sampler)
        self.clock, self.first_sight = clock, None

    def choose(self, obs, legal, status):
        if self.first_sight is None and any(f["kind"] == "rival" for f in obs["figures"]):
            self.first_sight = self.clock["f"]
        return super().choose(obs, legal, status)


def _xy(kid):
    return WORLD.to_world((kid["room"], kid["row"], kid["col"]))


def result_of(reason, seat: str) -> str:
    if reason is None:
        return "aborted"
    if reason.startswith("won:"):
        return "win" if reason.endswith(seat) else "loss"
    return "draw"


def play_game(g: Game, net, sha: str, max_frames: int | None = None) -> dict:
    c, seat = g.cond, g.cond.seat
    other = "B" if seat == "A" else "A"
    clock = {"f": 0}
    pos, hp = {}, []

    def note(frame, snap):
        ka, kb = snap["rivals"][seat]["kid"], snap["rivals"][other]["kid"]
        pos[frame] = (_xy(ka), _xy(kb))
        hp.append((ka["hp"], kb["hp"]))

    def on_frame(frame, view):
        clock["f"] = frame
        if frame % EVERY == 0:
            note(frame, view.snapshot())

    make, first_episode = _factory(c), []

    def factory():                                  # frame 0 is not reported by on_frame: read it once here
        ep = make()
        if not first_episode:
            first_episode.append(1)
            note(0, EpisodeView(ep).snapshot())
        return ep

    sampler = None if g.arm == "G" else SeededSampler(TEMPERATURE, seat)
    probe = _Probe(net, clock, sampler)
    ctrl = MacroController(probe, name=f"ppo-{sha[:8]}", kind="policy", decision_every=EVERY, macro_every=1)
    t0 = time.perf_counter()
    runner = VersusRunner(factory, {seat: ctrl, other: OPPONENTS[g.opp]()}, decision_every=EVERY,
                          limits=VersusLimits(max_frames=max_frames), copy_mode="json", threaded=False,
                          on_frame=on_frame, clock=lambda: 0.0)
    res = runner.run(g.seed)
    aborted = res["runner_terminal"] is not None
    reason = res["outcome"]["reason"]
    fs = probe.first_sight
    lost = sum(max(0, a[0] - b[0]) for a, b in zip(hp, hp[1:]))
    opp_lost = sum(max(0, a[1] - b[1]) for a, b in zip(hp, hp[1:]))
    return {"gid": g.gid, "block": g.block, "set": c.set, "start": c.start, "seat": seat, "opp": g.opp,
            "arm": g.arm, "seed": g.seed,
            "result": "aborted" if aborted else result_of(reason, seat),
            "reason": None if aborted else reason, "frames": res["frames"],
            "sighted": fs is not None, "first_sight": fs,
            "init": None if fs is None else initiation_class(pos, fs),
            "hearts_lost": lost, "opp_hearts_lost": opp_lost,
            "state_hash": res["final_snapshot_sha256"], "policy_errors": probe.errors,
            "fallbacks": {s: res["seats"][s]["fallbacks"] for s in ("A", "B")},
            "wall_s": round(time.perf_counter() - t0, 4)}


def load_rows(path) -> list[dict]:
    p = Path(path)
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def run_games(games, net, sha, out_path, max_frames=None, budget_s: float | None = None) -> list[dict]:
    """Play `games`, appending one JSON line each; games already in the file are not replayed."""
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = load_rows(out)
    done = {r["gid"] for r in rows}
    t0 = time.perf_counter()
    with out.open("a") as fh:
        for g in games:
            if g.gid in done:
                continue
            if budget_s is not None and time.perf_counter() - t0 > budget_s:
                raise RefusedError(f"budget of {budget_s:.0f} s reached after {len(rows)} rows; the run stops")
            r = play_game(g, net, sha, max_frames)
            fh.write(json.dumps(r, sort_keys=True) + "\n")
            fh.flush()
            rows.append(r)
    by = {r["gid"]: r for r in rows}
    return [by[g.gid] for g in games if g.gid in by]


def project_runtime(per_game_s: float, counts: dict) -> dict:
    total = sum(counts.values())
    return {"per_game_s": per_game_s, "games": dict(counts), "total_games": total,
            "total_s": round(total * per_game_s, 3), "over_budget": total * per_game_s > BUDGET_S}


def require_runtime_approval(projection: dict, approval) -> None:
    if projection["over_budget"] and not (approval and str(approval).strip()):
        raise RefusedError(f"projected {projection['total_s']:.0f} s exceeds the 600 s cap (#208): "
                           "a quoted approval is required (--approval)")


# ------------------------------------------------------------------ analysis
def _by(rows, *keys):
    d = defaultdict(list)
    for r in rows:
        d[tuple(r[k] for k in keys)].append(r)
    return d


def _median(xs):
    return statistics.median(xs) if xs else None


def discovery_table(control, cand) -> dict:
    """WAIT-only probe, greedy, per start: how many of its 2 seat conditions held a sight of the rival.
    A start is testable (has headroom) when the control sighted fewer than 2 seats AND no control game on it
    ended unaided, i.e. a win with no sight of the rival (the WAIT-only seat died on its own, within about 100
    frames, so nothing could be found). It improves when the candidate sighted more seats, worsens when fewer.
    Training and V7 starts are separate. Verdict: pass when at least 27 testable starts improve, 6 of them V7."""
    def score(rows):
        out = {}
        for (start,), rs in _by(rows, "start").items():
            unaided = any(r["result"] == "win" and not r["sighted"] for r in rs)
            out[start] = (sum(bool(r["sighted"]) for r in rs), rs[0]["set"], unaided)
        return out
    a, b = score(control), score(cand)
    starts, summary = [], {"train": {"headroom": 0, "improved": 0, "worsened": 0},
                           "V7": {"headroom": 0, "improved": 0, "worsened": 0}}
    for s in sorted(set(a) & set(b)):
        (sa, kind, unaided), (sb, _, _) = a[s], b[s]
        head, ch = sa < 2 and not unaided, sb - sa
        starts.append({"start": s, "set": kind, "control": sa, "candidate": sb, "headroom": head,
                       "unaided_end": unaided, "change": ch})
        summary[kind]["headroom"] += head
        summary[kind]["improved"] += head and ch > 0
        summary[kind]["worsened"] += head and ch < 0
    ca, cb = {r["gid"]: r for r in control}, {r["gid"]: r for r in cand}
    joint = [g for g in ca if g in cb and ca[g]["sighted"] and cb[g]["sighted"]]
    imp = summary["train"]["improved"] + summary["V7"]["improved"]
    verdict = "pass" if imp >= DISC_STARTS_REQUIRED and summary["V7"]["improved"] >= DISC_V7_REQUIRED else "fail"
    return {"starts": starts, "train": summary["train"], "V7": summary["V7"], "improved_total": imp,
            "verdict": verdict,
            "first_sight_joint": {"n": len(joint), "tr1_median": _median([ca[g]["first_sight"] for g in joint]),
                                  "tr2_median": _median([cb[g]["first_sight"] for g in joint])}}


def initiation_share(rows) -> dict:
    sighted = [r for r in rows if r["sighted"]]
    c = Counter(r["init"] for r in sighted)
    n = len(sighted)
    lo, hi = wilson(c["learner"], n)
    return {"learner": c["learner"], "opponent": c["opponent"], "tie": c["tie"], "undefined": c["undefined"],
            "sighted": n, "never_sighted": len(rows) - n, "n": len(rows),
            "share": c["learner"] / n if n else None, "wilson": (round(lo, 4), round(hi, 4))}


def initiation_pass(control: dict, cand: dict) -> bool:
    """Learner-initiated share of sighted games: at least 0.385 and the Wilson intervals do not overlap."""
    return bool(control["share"] is not None and cand["share"] is not None
                and cand["share"] >= INIT_MIN_SHARE and cand["wilson"][0] > control["wilson"][1])


def start_draw_rate(rows, start: str) -> float:
    """Draw rate of a start, both seats equally weighted (a seat with no games is skipped)."""
    seat_rates = []
    for (seat,), rs in sorted(_by([r for r in rows if r["start"] == start], "seat").items()):
        seat_rates.append(sum(r["result"] == "draw" for r in rs) / len(rs))
    return sum(seat_rates) / len(seat_rates) if seat_rates else float("nan")


def _frac_rate(rows, start, pred) -> Fraction:
    rates = [Fraction(sum(pred(r) for r in rs), len(rs)) for _, rs in sorted(_by(
        [r for r in rows if r["start"] == start], "seat").items())]
    return sum(rates) / len(rates) if rates else Fraction(0)


def draw_criterion(control, cand) -> dict:
    """Sampled arm, baseline-4, the four problem starts. Headroom: control draw rate >= 20%. A start passes
    with headroom when the candidate rate is below half the control rate. Verdict: pass when >= 3 starts
    pass and at least one is a V7 start; 'not testable' when fewer than 3 starts have headroom."""
    rows = []
    for s in PROBLEM_STARTS:
        c_rows = [r for r in control if r["start"] == s and r["opp"] == "b4" and r["arm"] == "S1"]
        k_rows = [r for r in cand if r["start"] == s and r["opp"] == "b4" and r["arm"] == "S1"]
        if not c_rows or not k_rows:
            continue
        cr, kr = _frac_rate(c_rows, s, lambda r: r["result"] == "draw"), _frac_rate(
            k_rows, s, lambda r: r["result"] == "draw")
        head = cr >= HEADROOM_MIN
        n_c, n_k = Counter(r["seat"] for r in c_rows), Counter(r["seat"] for r in k_rows)
        rows.append({"start": s, "set": c_rows[0]["set"], "control_rate": float(cr), "candidate_rate": float(kr),
                     "headroom": head, "pass": bool(head and kr < DRAW_HALVING * cr),
                     "n_control": dict(n_c), "n_candidate": dict(n_k)})
    heads = sum(r["headroom"] for r in rows)
    passed = sum(r["pass"] for r in rows)
    v7 = sum(r["pass"] for r in rows if r["set"] == "V7")
    verdict = ("not testable" if heads < DRAW_STARTS_REQUIRED
               else "pass" if passed >= DRAW_STARTS_REQUIRED and v7 >= 1 else "fail")
    return {"starts": rows, "headroom_starts": heads, "passed_starts": passed, "v7_passed": v7,
            "verdict": verdict}


def paired_wins(control, cand):
    """Games (same id) that both checkpoints won: [(control_row, candidate_row), ...]."""
    cb = {r["gid"]: r for r in cand if r["result"] == "win"}
    return [(r, cb[r["gid"]]) for r in control if r["result"] == "win" and r["gid"] in cb]


def combat_summary(control, cand) -> dict:
    pw = paired_wins(control, cand)
    n = len(pw)
    if not n:
        return {"n_paired": 0, "fails": []}
    h1, h2 = [a["hearts_lost"] for a, _ in pw], [b["hearts_lost"] for _, b in pw]
    f1, f2 = [a["frames"] for a, _ in pw], [b["frames"] for _, b in pw]
    m1, m2 = sum(h1) / n, sum(h2) / n
    s1, s2 = sum(h >= 2 for h in h1) / n, sum(h >= 2 for h in h2) / n
    ratio = (sum(f2) / n) / (sum(f1) / n)
    fails = []
    if m2 - m1 >= HEARTS_MEAN_TOL - 1e-9:
        fails.append("hearts_mean")
    if s2 - s1 >= HEARTS_SHARE_TOL - 1e-9:
        fails.append("hearts_share_ge2")
    if ratio > LENGTH_TOL:
        fails.append("win_length")
    lo1, hi1 = wilson(sum(h >= 2 for h in h1), n)
    lo2, hi2 = wilson(sum(h >= 2 for h in h2), n)
    return {"n_paired": n, "tr1_mean_hearts": m1, "tr2_mean_hearts": m2, "mean_hearts_diff": m2 - m1,
            "tr1_share_ge2": s1, "tr2_share_ge2": s2, "share_ge2_diff": s2 - s1,
            "share_ge2_wilson": {"tr1": (round(lo1, 4), round(hi1, 4)), "tr2": (round(lo2, 4), round(hi2, 4))},
            "tr1_mean_frames": sum(f1) / n, "tr2_mean_frames": sum(f2) / n,
            "tr1_median_frames": _median(f1), "tr2_median_frames": _median(f2),
            "length_ratio_mean": ratio, "fails": fails}


def failing_starts(control, cand, success_starts) -> dict:
    """Previously successful starts (greedy TR-1 won both seats): fails when its sampled draw+loss rate,
    both seats equally weighted, rises by 10 points or more over the control on the same seeds."""
    bad = lambda r: r["result"] != "win"
    out = []
    for s in sorted(success_starts):
        c_rows = [r for r in control if r["start"] == s and r["arm"] == "S1"]
        k_rows = [r for r in cand if r["start"] == s and r["arm"] == "S1"]
        if not c_rows or not k_rows:
            continue
        cr, kr = _frac_rate(c_rows, s, bad), _frac_rate(k_rows, s, bad)
        if kr - cr >= NEW_FAIL_RISE:
            out.append({"start": s, "control_rate": float(cr), "candidate_rate": float(kr),
                        "control_draw_loss": [sum(r["result"] == "draw" for r in c_rows),
                                              sum(r["result"] == "loss" for r in c_rows), len(c_rows)],
                        "candidate_draw_loss": [sum(r["result"] == "draw" for r in k_rows),
                                                sum(r["result"] == "loss" for r in k_rows), len(k_rows)]})
    return {"failing": out, "n_failing": len(out), "allowed": NEW_FAIL_ALLOWED,
            "pass": len(out) <= NEW_FAIL_ALLOWED}


def greedy_loss_check(rows) -> dict:
    tl = sum(r["result"] == "loss" for r in rows if r["set"] == "train")
    vl = sum(r["result"] == "loss" for r in rows if r["set"] == "V7")
    return {"train_losses": tl, "train_limit": LOSSES_TRAIN, "v7_losses": vl, "v7_limit": LOSSES_V7,
            "pass": tl <= LOSSES_TRAIN and vl <= LOSSES_V7}


def outcome_counts(rows) -> dict:
    c = Counter(r["result"] for r in rows)
    return {"win": c["win"], "draw": c["draw"], "loss": c["loss"], "aborted": c["aborted"], "n": len(rows)}


def success_starts(greedy_rows) -> set:
    """Starts the control won on both seats in the greedy baseline-4 table."""
    return {s for (s,), rs in _by([r for r in greedy_rows if r["opp"] == "b4"], "start").items()
            if len(rs) == 2 and all(r["result"] == "win" for r in rs)}


def blocks_in(rows, name):
    return [r for r in rows if r["block"] == name]


def evaluate(control, cand) -> dict:
    """All TR-2 criteria on two row sets (control = TR-1, candidate = TR-2), same blocks and seeds."""
    gc, gk = blocks_in(control, "greedy-b4"), blocks_in(cand, "greedy-b4")
    sp_c = blocks_in(control, "sampled-problem") + blocks_in(control, "sampled-collateral")
    sp_k = blocks_in(cand, "sampled-problem") + blocks_in(cand, "sampled-collateral")
    sb_c = [r for r in sp_c if r["opp"] == "b4"]
    sb_k = [r for r in sp_k if r["opp"] == "b4"]
    out = {"discovery_wait": discovery_table(blocks_in(control, "greedy-wait"), blocks_in(cand, "greedy-wait")),
           "initiation_control": initiation_share(sb_c), "initiation_candidate": initiation_share(sb_k),
           "draws": draw_criterion(sp_c, sp_k),
           "greedy_outcomes": {"control": outcome_counts(gc), "candidate": outcome_counts(gk)},
           "greedy_losses": greedy_loss_check(gk), "combat_greedy": combat_summary(gc, gk),
           "combat_sampled": combat_summary(sb_c, sb_k),
           "failing_starts": failing_starts(blocks_in(control, "sampled-collateral"),
                                            blocks_in(cand, "sampled-collateral"), success_starts(gc))}
    ic, ik = out["initiation_control"], out["initiation_candidate"]
    out["initiation_pass"] = initiation_pass(ic, ik)
    out["lurker_diagnostic"] = {"greedy": outcome_counts(blocks_in(cand, "greedy-lurk")),
                                "sampled": outcome_counts(blocks_in(cand, "sampled-lurk")),
                                "control_greedy": outcome_counts(blocks_in(control, "greedy-lurk")),
                                "control_sampled": outcome_counts(blocks_in(control, "sampled-lurk"))}
    combat_fails = out["combat_sampled"].get("fails", []) + out["combat_greedy"].get("fails", [])
    out["verdicts"] = {"discovery_wait_only": out["discovery_wait"]["verdict"],
                       "learner_initiated_share": "pass" if out["initiation_pass"] else "fail",
                       "draws_problem_starts": out["draws"]["verdict"],
                       "greedy_losses": "pass" if out["greedy_losses"]["pass"] else "fail",
                       "previously_successful_starts": "pass" if out["failing_starts"]["pass"] else "fail",
                       "hearts_and_length": "pass" if not combat_fails else "fail: " + ", ".join(sorted(set(combat_fails)))}
    return out


# ------------------------------------------------------------------ report on measured values
def measure_summary(rows) -> dict:
    """What one checkpoint's rows show (used for the TR-1 control measurement)."""
    out = {}
    for name in sorted({r["block"] for r in rows}):
        rs = blocks_in(rows, name)
        out[name] = {"outcomes": outcome_counts(rs), "initiation": initiation_share(rs),
                     "sighted": sum(r["sighted"] for r in rs),
                     "first_sight_median": _median([r["first_sight"] for r in rs if r["sighted"]]),
                     "hearts_lost_mean_on_wins": (lambda w: sum(r["hearts_lost"] for r in w) / len(w) if w else None)(
                         [r for r in rs if r["result"] == "win"]),
                     "share_ge2_on_wins": (lambda w: sum(r["hearts_lost"] >= 2 for r in w) / len(w) if w else None)(
                         [r for r in rs if r["result"] == "win"]),
                     "win_frames_mean": (lambda w: sum(r["frames"] for r in w) / len(w) if w else None)(
                         [r for r in rs if r["result"] == "win"]),
                     "wall_s": round(sum(r["wall_s"] for r in rs), 1), "games": len(rs)}
    return out


# ------------------------------------------------------------------ command line
def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan", help="print the blocks and game counts")
    r = sub.add_parser("run", help="play one block (resumable)")
    r.add_argument("--block", required=True, choices=sorted(BLOCKS))
    r.add_argument("--weights", required=True)
    r.add_argument("--sha", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--reps", type=int, default=None)
    r.add_argument("--per-game-s", type=float, default=0.45, help="projection basis (measured: see report)")
    r.add_argument("--approval", default=None, help="the quoted approval text for a run over 10 minutes")
    rep = sub.add_parser("report", help="measure one directory, or compare a candidate with a control")
    rep.add_argument("--control", required=True)
    rep.add_argument("--candidate", default=None)
    return ap


def _read_dir(d) -> list[dict]:
    rows = []
    for p in sorted(Path(d).glob("*.jsonl")):
        rows += load_rows(p)
    return rows


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    warnings.simplefilter("ignore")
    if a.cmd == "plan":
        counts = {b: len(plan_block(b)) for b in BLOCKS}
        print(json.dumps({"blocks": counts, "total": sum(counts.values()),
                          "projection_0.40s": project_runtime(0.40, counts)}, indent=1))
        return 0
    if a.cmd == "run":
        refuse_h7_path(a.out)
        games = plan_block(a.block, a.reps)
        proj = project_runtime(a.per_game_s, {a.block: len(games)})
        require_runtime_approval(proj, a.approval)
        net, sha = load_checkpoint(a.weights, a.sha)
        rows = run_games(games, net, sha, Path(a.out) / f"{a.block}.jsonl",
                         budget_s=None if a.approval else BUDGET_S)
        print(json.dumps({"block": a.block, "games": len(rows), "projection": proj,
                          "summary": measure_summary(rows)[a.block]}, indent=1))
        return 0
    control = _read_dir(a.control)
    print(json.dumps(measure_summary(control) if not a.candidate else evaluate(control, _read_dir(a.candidate)),
                     indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
