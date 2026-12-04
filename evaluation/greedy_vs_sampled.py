"""Greedy-versus-sampled experiment runner, TR-XR (decision #205, Option 1 only).

Implements `proposals/TR-X-greedy-vs-sampled.md@769e06c` (with the revisions of
`reports/TR-X-review.md@d7061a5`): baseline-4 only, 1,584 games, arms G (greedy, the shipped path,
`sampler=None`), S1 (T = 1.0) and S05 (T = 0.5), seeds 30000 to 30015, the tuning table (32
conditions, in-sample) and the V7 validation table (16 conditions) kept separate, one frozen
checkpoint for every arm.

What this module is not. It does not train, does not change the shipped inference path (greedy stays
the default and nothing here switches it), never reads anything under `evaluation/heldout/**` (no
H7), and refuses every opponent other than baseline-4. It is a dev/validation harness: it reads
`evaluation/scenarios/validation_b.json` (a dev file, not H7) and the in-code `TUNING_STARTS`.

Sub-commands (`python -m evaluation.greedy_vs_sampled <cmd> --help`):
    plan    print game counts and a runtime projection (no game is played)
    gate    the replay gate on a small slice; writes gate.json (sampled rows stay unreadable without it)
    smoke   bounded smoke test: the gate plus a few real games, measures per-game cost
    run     one table of the experiment (needs a passed gate; over-10-minute projection needs a quoted
            approval; the V7 table needs the tuning table written and committed first)
    report  build the section 6 tables from the written rows
    digest  internal: hashes of games, used by the fresh-process replay item

Nothing here is run by the test suite at full scale; the tests use a random-init net and a few games.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import statistics
import subprocess
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from agents.macros import MacroController
from agents.rl.policy import INVALID_FOR_ENCODER, PolicyMacro, file_sha256, load_net, make_rl_rival
from agents.rl.sampling import SeededSampler, derive_seed, sample_index
from agents.versus_baseline import make_baseline
from evaluation import e1_reporting as e1
from evaluation.spec import episode_factory, load_scenario_file
from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner, digest, replay as runner_replay
from tools.rl import env as rl_env

ROOT = Path(__file__).resolve().parent.parent
VALIDATION_PATH = ROOT / "evaluation" / "scenarios" / "validation_b.json"
SCENARIO_FILES = {"tuning.json": ROOT / "evaluation" / "scenarios" / "tuning.json",
                  "validation_b.json": VALIDATION_PATH,
                  "train_distribution.json": rl_env.DISTRIBUTION_PATH}

SEEDS = tuple(range(30000, 30016))
GREEDY_SEED = 30000
GREEDY_REPEAT_SEED = 30015
ARMS = {"G": None, "S1": 1.0, "S05": 0.5}
SAMPLED_ARMS = ("S1", "S05")
TABLES = ("tuning", "validation")
LABELS = {"tuning": "in-sample", "validation": "validation, previously read"}
OPPONENT = "versus-baseline"           # baseline-4 (evaluation.controllers.H7_OPPONENT); the only opponent
OPPONENT_LABEL = "baseline-4"
EVERY = 6
LIMIT_FRAMES = 3600
BUDGET_S = 600.0                       # decision #205: a projection above 10 minutes needs approval
PROTOCOL = "proposals/TR-X-greedy-vs-sampled.md@769e06c; reports/TR-X-review.md@d7061a5"
DECISION = "#205 Option 1: baseline-4 only, 1,584 games"
GATE_ITEMS = ("same_process", "fresh_processes", "greedy_path", "replay_without_policy",
              "liveness", "stream_independence")
PYTHON_FRESH = sys.executable


class RefusedError(ValueError):
    """The request is outside what decision #205 and the protocol allow."""


# ------------------------------------------------------------------ refusals
def check_opponent(name: str) -> str:
    """Option 1 is baseline-4 only. Specialists, H7, the model player and any other opponent are
    refused by name (#205; #202 D3)."""
    if name not in (OPPONENT_LABEL, OPPONENT):
        raise RefusedError(f"only baseline-4 is allowed (decision #205, Option 1); refused {name!r}")
    return OPPONENT


def refuse_h7_path(path) -> None:
    """Nothing under `heldout` (H6/H7, ledger) is ever opened, written or named here."""
    p = Path(path)
    if any(part.lower() == "heldout" for part in p.parts) or p.name in ("H6.json", "H7.json", "ledger.jsonl"):
        raise RefusedError(f"refused: {path} is an H7 (held-out) path; this runner never touches H7")


def load_checkpoint(path, sha256):
    """(net, sha256). The expected hash is mandatory and is checked at load. Run-1 weights are
    `INVALID_FOR_ENCODER` and refused (P1). The hash is the one recorded for every arm."""
    refuse_h7_path(path)
    if not sha256:
        raise RefusedError("an expected weights SHA-256 is required")
    sha = str(sha256).lower()
    if sha in INVALID_FOR_ENCODER:
        raise RefusedError("run-1 weights are INVALID_FOR_ENCODER; a scroll-line checkpoint is required (P1)")
    net = load_net(path, sha)
    if not getattr(net, "encoder_valid", True):
        raise RefusedError("weights are not valid for this encoder")
    return net, sha


# ------------------------------------------------------------------ conditions and games
@dataclass(frozen=True)
class Condition:
    table: str
    start_id: str
    subject: str            # the seat the policy plays; baseline-4 plays the other
    order: str              # "first" | "second" (tuning start order) or "-" (V7 has one order)
    pair: int | None = None  # index into TUNING_STARTS (tuning only)

    @property
    def cid(self) -> str:
        return f"{self.table}/{self.start_id}/{self.subject}/{self.order}"


@dataclass(frozen=True)
class Game:
    cond: Condition
    arm: str
    seed: int
    kind: str = "main"       # "main" | "repeat" (greedy seed-30015 duplicate execution)

    @property
    def gid(self) -> str:
        return f"{self.cond.cid}/{self.arm}/{self.seed}/{self.kind}"

    @property
    def temperature(self):
        return ARMS[self.arm]


def tuning_conditions() -> list[Condition]:
    """`tools/rl/env.COMBOS` over `TUNING_STARTS`: 8 pairs x 2 subject seats x 2 start orders."""
    return [Condition("tuning", f"T{p}", seat, "first" if first else "second", p)
            for p, seat, first in rl_env.COMBOS]


def validation_conditions(path: Path = VALIDATION_PATH) -> list[Condition]:
    """V7: 8 starts x 2 subject seats. Read through the scenario loader; never edited."""
    sc = load_scenario_file(path, "tuning")["V7"]
    return [Condition("validation", s.id, seat, "-") for s in sc.starts for seat in ("A", "B")]


def all_conditions() -> list[Condition]:
    return tuning_conditions() + validation_conditions()


def plan_games(conds, repeats: bool = True) -> list[Game]:
    """Per condition: greedy once (seed 30000) and each sampled arm once per seed. With `repeats`,
    each greedy condition also gets its seed-30015 duplicate execution (counted once, E1-1 item 4)."""
    out: list[Game] = []
    for c in conds:
        out.append(Game(c, "G", GREEDY_SEED))
        if repeats:
            out.append(Game(c, "G", GREEDY_REPEAT_SEED, "repeat"))
        for arm in SAMPLED_ARMS:
            out += [Game(c, arm, s) for s in SEEDS]
    return out


def gate_subset(conds) -> list[Condition]:
    """At most 16 conditions per table, by the string condition id; never looks at outcomes."""
    return sorted(conds, key=lambda c: c.cid)[:16]


def _episode_factory(cond: Condition):
    if cond.table == "validation":
        return episode_factory(load_scenario_file(VALIDATION_PATH, "tuning")["V7"], cond.start_id)
    a, b = rl_env.TUNING_STARTS[cond.pair]
    other = "B" if cond.subject == "A" else "A"
    mine, theirs = (a, b) if cond.order == "first" else (b, a)
    place = {cond.subject: mine, other: theirs}
    return lambda: VersusEpisode(arena.situation("A"), place, 0, LIMIT_FRAMES, arena.GUARD_POSTS)


# ------------------------------------------------------------------ one game
def policy_controller(net, sha: str, sampler=None) -> MacroController:
    """Same construction as `agents.rl.policy.make_rl_rival`, with the net already loaded once."""
    pm = PolicyMacro(net, sampler=sampler)
    ctrl = MacroController(pm, name=f"ppo-{sha[:8]}", kind="policy", decision_every=EVERY, macro_every=1)
    ctrl.policy_macro = pm
    ctrl.policy_errors = lambda: pm.errors
    return ctrl


def _trace_sha(res: dict) -> str:
    """Hash of every decision in both seats (everything but wall-clock latency)."""
    keys = ("frame", "input", "source", "fallback_reason", "obs_sha256", "legal_sha256", "answer")
    return digest({seat: [[r[k] for k in keys] for r in res["traces"][seat]] for seat in sorted(res["traces"])})


def _latency(res: dict, seat: str) -> dict:
    v = sorted(r["latency_ms"] for r in res["traces"][seat])
    if not v:
        return {"n": 0, "median": None, "p95": None, "max": None, "sum": 0.0}
    return {"n": len(v), "median": statistics.median(v), "p95": v[min(len(v) - 1, math.ceil(0.95 * len(v)) - 1)],
            "max": v[-1], "sum": round(sum(v), 3)}


def result_of(reason, seat: str) -> str:
    if reason is None:
        return "aborted"
    if reason.startswith("won:"):
        return "win" if reason.endswith(seat) else "loss"
    return "draw"


def play_game(game: Game, net, *, sha: str = "0" * 64, max_frames: int | None = None,
              keep_result: bool = False, subject_factory=None) -> dict:
    """Play one game on the evaluation harness's `VersusRunner` and return one result row.
    `max_frames` is a smoke-test safety cap (a capped game is an aborted row, never a draw).
    `subject_factory(net, sha)` replaces the subject controller (replay gate, greedy path only)."""
    c, seat = game.cond, game.cond.subject
    other = "B" if seat == "A" else "A"
    t0 = time.perf_counter()
    row = {"game_id": game.gid, "table": c.table, "start": c.start_id, "subject_seat": seat,
           "start_order": c.order, "arm": game.arm, "temperature": game.temperature, "seed": game.seed,
           "kind": game.kind, "opponent": OPPONENT_LABEL, "stochastic": game.arm != "G",
           "weights_sha256": sha}
    sampler = None if game.temperature is None else SeededSampler(game.temperature, seat)
    ctrl = (subject_factory or (lambda n, s: policy_controller(n, s, sampler)))(net, sha)
    try:
        runner = VersusRunner(_episode_factory(c), {seat: ctrl, other: make_baseline(OPPONENT)},
                              decision_every=EVERY, limits=VersusLimits(max_frames=max_frames))
        res = runner.run(game.seed)
    except Exception as exc:                       # a failed game is reported, never dropped
        row.update(result="aborted", reason=None, status="aborted:exception", frames=0,
                   state_hash=None, trace_sha=None, error=f"{type(exc).__name__}: {exc}",
                   fallbacks={"A": 0, "B": 0}, sampler_fallbacks=0, policy_errors=0,
                   fallback_reasons={}, latency_ms=None, wall_s=round(time.perf_counter() - t0, 4))
        return row
    busy = [s for s, st in res["seats"].items() if st["busy"] > 0]
    aborted = res["runner_terminal"] is not None or bool(busy)
    reason = res["outcome"]["reason"]
    pm = getattr(ctrl, "policy_macro", None)
    reasons: Counter = Counter()
    for s in ("A", "B"):
        for r in res["traces"][s]:
            if r["source"] == "fallback":
                reasons[f"runner:{s}:{r['fallback_reason']}"] += 1
    if pm is not None and pm.sampler is not None:
        for ev in pm.sampler.fallback_events:
            reasons[f"sampler:{ev['reason']}"] += 1
    row.update(result="aborted" if aborted else result_of(reason, seat),
               reason=None if aborted else reason, status=res["status"], frames=res["frames"],
               state_hash=res["final_snapshot_sha256"], trace_sha=_trace_sha(res),
               fallbacks={s: res["seats"][s]["fallbacks"] for s in ("A", "B")},
               sampler_fallbacks=pm.sampler.fallbacks if pm is not None and pm.sampler is not None else 0,
               policy_errors=pm.errors if pm is not None else 0, fallback_reasons=dict(reasons),
               latency_ms=_latency(res, seat), wall_s=round(time.perf_counter() - t0, 4))
    if busy:
        row["error"] = f"controller busy in seat(s) {','.join(busy)}"
    if keep_result:
        row["_result"], row["_controller_sampler"] = res, pm.sampler if pm is not None else None
    return row


def _public(row: dict) -> dict:
    return {k: v for k, v in row.items() if not k.startswith("_")}


def run_games(games, net, out_path, *, sha: str = "0" * 64, max_frames: int | None = None,
              progress=None) -> list[dict]:
    """Play `games`, appending one JSON line each; games already in `out_path` are not replayed
    (resumable). Returns the rows of `games` in order."""
    out_path = Path(out_path)
    refuse_h7_path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    have = {}
    if out_path.exists():
        for line in out_path.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if r.get("weights_sha256") != sha:       # F1: never mix checkpoints in one table
                    raise RefusedError(f"{out_path.name}: row {r.get('game_id')} was produced with weights "
                                       f"{r.get('weights_sha256')!r}, not {sha!r}; refusing to resume")
                have[r["game_id"]] = r
    with out_path.open("a") as f:
        for i, g in enumerate(games):
            if g.gid not in have:
                have[g.gid] = _public(play_game(g, net, sha=sha, max_frames=max_frames))
                f.write(json.dumps(have[g.gid]) + "\n")
                f.flush()
                if progress:
                    progress(i + 1, len(games), have[g.gid])
    return [have[g.gid] for g in games]


def load_rows(path) -> list[dict]:
    p = Path(path)
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


# ------------------------------------------------------------------ runtime budget
def project_runtime(per_game_s: float, per_arm: dict | None = None) -> dict:
    """Projected wall time of the whole experiment from a *measured* per-game cost (P6).
    Central estimate = main games + greedy repeats + replay re-plays (the fixed replay set of
    section 5 played three more times: same process, two fresh processes; plus the gate-item
    subsets). It excludes outcome-driven additions (every sampled loss, draw and abort is also
    replayed), so `upper_bound_games` (every game replayed three times) is printed beside it."""
    conds = len(all_conditions())
    main = len(plan_games(all_conditions(), repeats=False))
    repeats = conds                                         # one greedy repeat per condition
    replay_set = 2 * 2 * conds + 2 * conds                  # sampled seeds 30000/30001, greedy main + repeat
    subset = 2 * len(gate_subset(tuning_conditions())) * 3 * 2 * 2   # <=16 conds/table, 3 arms, 2 seeds, items 3-5
    replays = 3 * replay_set + subset
    total = main + repeats + replays
    if per_arm:
        n = {a: sum(1 for g in plan_games(all_conditions(), repeats=True) if g.arm == a) for a in ARMS}
        weighted = sum(n[a] * per_arm.get(a, per_game_s) for a in ARMS) / sum(n.values())
    else:
        weighted = per_game_s
    projected = total * weighted
    return {"per_game_s": per_game_s, "weighted_per_game_s": weighted, "main_games": main,
            "greedy_repeats": repeats, "replay_replays": replays, "total_games_equivalent": total,
            "upper_bound_games": 4 * (main + repeats), "projected_s": projected,
            "upper_bound_s": 4 * (main + repeats) * weighted, "budget_s": BUDGET_S,
            "needs_approval": projected > BUDGET_S,
            "note": "central estimate excludes outcome-driven replays; smoke games may be cheaper or "
                    "dearer than the full set"}


def require_runtime_approval(projection: dict, approval) -> None:
    if projection["needs_approval"] and not (approval and str(approval).strip()):
        raise RefusedError(
            f"projected runtime {projection['projected_s'] / 60:.1f} min exceeds the 10 minute budget; "
            "decision #205 requires Saad's explicit approval, quoted with --approval")


def check_validation_allowed(out_dir, tuning_commit) -> None:
    """V7 runs only after the tuning table is written and committed (section 2)."""
    f = Path(out_dir) / "rows-tuning.jsonl"
    need = len(plan_games(tuning_conditions()))
    if not tuning_commit:
        raise RefusedError("the validation table needs --tuning-commit: the commit holding the tuning table")
    if not f.exists() or len(load_rows(f)) < need:
        raise RefusedError(f"the tuning table is not complete ({f}, need {need} rows); run it first")
    ok = subprocess.run(["git", "rev-parse", "--verify", f"{tuning_commit}^{{commit}}"], cwd=ROOT,
                        capture_output=True).returncode == 0
    if not ok:
        raise RefusedError(f"--tuning-commit {tuning_commit!r} is not a commit in this repository")


# ------------------------------------------------------------------ reporting (section 6, 8)
def _shares(n, d) -> Fraction:
    return Fraction(n, d) if d else Fraction(0)


def classify_cell(greedy_draw, sampled_draw, greedy_loss, sampled_loss) -> str:
    """Section 8, pre-registered descriptions. Shares are table-level (greedy: per condition;
    sampled: per game). Direction is strict inequality, equality is "equal"."""
    gd, sd, gl, sl = (Fraction(x).limit_denominator(10 ** 9) for x in (greedy_draw, sampled_draw,
                                                                       greedy_loss, sampled_loss))
    if gd == 0:
        return "No stalemate to remove on this checkpoint in this table; loss and length reported."
    if sd < gd:
        if sl > gl:
            return "Trade of draws for losses on this table."
        return ("Fewer draws without more losses on this table (descriptive, one checkpoint, "
                "in-sample if tuning).")
    return "No reduction of stalemates observed on this table."


def _e1_rows(rows) -> list[dict]:
    """Adapter to `evaluation.e1_reporting`. The condition there is (start, seat, opponent), so the
    seat string carries the start order too; the start (cluster) is the start id."""
    return [{"start": r["start"], "seat": f"{r['subject_seat']}/{r['start_order']}",
             "opponent": r["opponent"], "result": r["result"], "state_hash": r.get("state_hash"),
             "reason": r.get("reason"), "stochastic": r["arm"] != "G"} for r in rows]


def _is_time_up(r) -> bool:
    return r["result"] == "draw" and r.get("reason") in e1.TIME_UP


def _cond_key(r) -> tuple:
    return (r["start"], r["subject_seat"], r["start_order"])


def _frames(rows) -> dict | None:
    f = [r["frames"] for r in rows if r.get("frames") is not None]
    return {"n": len(f), "mean": sum(f) / len(f), "min": min(f), "max": max(f)} if f else None


def _latency_summary(rows) -> dict:
    ls = [r["latency_ms"] for r in rows if r.get("latency_ms") and r["latency_ms"]["n"]]
    if not ls:
        return {"n": 0, "basis": "measured on this machine; none recorded"}
    return {"basis": "measured on this machine (runner clock), per decision of the subject seat",
            "n": sum(l["n"] for l in ls), "mean_ms": sum(l["sum"] for l in ls) / sum(l["n"] for l in ls),
            "median_of_game_medians_ms": statistics.median(l["median"] for l in ls),
            "max_of_game_p95_ms": max(l["p95"] for l in ls), "max_ms": max(l["max"] for l in ls)}


def fallback_table(rows) -> dict:
    """Fallbacks per arm, table and seat role (T7). Any non-zero count is shown; the game stays in."""
    out: dict = {}
    for arm in {r["arm"] for r in rows}:
        for table in {r["table"] for r in rows if r["arm"] == arm}:
            rs = [r for r in rows if r["arm"] == arm and r["table"] == table]
            by_seat = {"A": 0, "B": 0}
            sub = opp = 0
            reasons: Counter = Counter()
            for r in rs:
                fb = r.get("fallbacks") or {"A": 0, "B": 0}
                other = "B" if r["subject_seat"] == "A" else "A"
                sub += fb[r["subject_seat"]]
                opp += fb[other]
                for s in by_seat:
                    by_seat[s] += fb[s]
                reasons.update(r.get("fallback_reasons") or {})
            out.setdefault(arm, {})[table] = {
                "n_games": len(rs),
                "subject": {"runner_fallbacks": sub, "sampler_fallbacks": sum(r.get("sampler_fallbacks", 0) for r in rs),
                            "policy_errors": sum(r.get("policy_errors", 0) for r in rs)},
                "opponent": {"runner_fallbacks": opp}, "runner_fallbacks_by_seat": by_seat,
                "games_with_fallback": sum(1 for r in rs if sum((r.get("fallbacks") or {}).values())
                                           or r.get("sampler_fallbacks") or r.get("policy_errors")),
                "reasons": dict(reasons)}
    return out


def _cell(rows) -> dict:
    er = _e1_rows(rows)
    st = e1.stalemate_table(er)
    kinds = e1.execution_kinds(er)
    n = st["conditions"]
    games = [r for r in rows if r.get("kind", "main") == "main"] if rows and rows[0]["arm"] == "G" else rows
    return {"n_games": n, "rows_read": len(rows), "execution_kinds": kinds,
            "counts": {"win": st["wins"], "draw": st["draw_time_up"] + st["draw_other"],
                       "loss": st["losses"], "aborted": st["aborted"], "draw_time_up": st["draw_time_up"]},
            "draw_time_up_share": st["time_up_share"], "other_draws": st["draw_other"],
            "loss_share": st["losses"] / n if n else None, "aborted_share": st["aborted"] / n if n else None,
            "frames": _frames(games), "start_level": e1.start_level_summary(er),
            "conditions": e1.condition_table(er), "latency": _latency_summary(rows),
            "points_not_used_to_rank": {"points": st["wins"] + (st["draw_time_up"] + st["draw_other"]) / 2,
                                        "of": n},
            "failed_games": [r.get("game_id") or f"{r['start']}/{r['arm']}/{r['seed']}"
                              for r in rows if r["result"] == "aborted"]}


def _headline(g_rows, s_rows) -> dict:
    """Section 6 item 1 to 5 for one sampled arm against greedy on one table. Greedy is one game per
    condition (its seed-30000 game); a sampled arm is up to 16 replicates. Counts of different units
    are never subtracted."""
    gm = {_cond_key(r): r for r in g_rows if r.get("kind", "main") == "main"}
    sm: dict = defaultdict(list)
    for r in s_rows:
        sm[_cond_key(r)].append(r)
    ng, ns = len(gm), len(s_rows)
    g_draw = [k for k, r in gm.items() if _is_time_up(r)]
    nondraw = [k for k in g_draw if any(not _is_time_up(r) for r in sm.get(k, []))]
    loss_cond = [k for k, rs in sm.items() if any(r["result"] == "loss" for r in rs)
                 and gm.get(k, {}).get("result") != "loss"]
    s_td = sum(1 for r in s_rows if _is_time_up(r))
    g_loss = sum(1 for r in gm.values() if r["result"] == "loss")
    s_loss = sum(1 for r in s_rows if r["result"] == "loss")
    return {"unit_note": "greedy: one game per condition; sampled: replicates per condition; never subtracted",
            "greedy_conditions": ng, "sampled_games": ns,
            "greedy_draw_time_up_share": float(_shares(len(g_draw), ng)),
            "sampled_draw_time_up_share": float(_shares(s_td, ns)),
            "greedy_draw_conditions": len(g_draw),
            "greedy_draw_conditions_with_a_sampled_nondraw": len(nondraw),
            "conditions_with_sampled_loss_greedy_not": len(loss_cond),
            "greedy_loss_share": float(_shares(g_loss, ng)), "sampled_loss_share": float(_shares(s_loss, ns)),
            "sampled_frames": _frames(s_rows), "greedy_frames": _frames(list(gm.values())),
            "effect_conditions": sorted("/".join(k) for k in nondraw),
            "effect_starts": sorted({k[0] for k in nondraw}),
            "_fractions": (Fraction(len(g_draw), ng) if ng else Fraction(0), Fraction(s_td, ns) if ns else Fraction(0),
                           Fraction(g_loss, ng) if ng else Fraction(0), Fraction(s_loss, ns) if ns else Fraction(0))}


def _table_conditions(table: str) -> list[Condition]:
    return tuning_conditions() if table == "tuning" else validation_conditions()


def completeness(rows, tables=None) -> dict:
    """F4: per table that has any rows, compare the recorded `game_id`s with `plan_games` for that
    table. `{table: {"planned": N, "have": n, "missing": [...], "per_arm": {arm: (n, N)}}}`. A table
    with no rows is "not run" and is not listed. Rows outside the plan do not count towards `have`."""
    out: dict = {}
    for table in tables or TABLES:
        trs = [r for r in rows if r.get("table") == table]
        if not trs:
            continue
        planned = plan_games(_table_conditions(table))
        want = {g.gid: g.arm for g in planned}
        got = {r["game_id"] for r in trs}
        per_arm = {a: (sum(1 for k, v in want.items() if v == a and k in got),
                       sum(1 for v in want.values() if v == a)) for a in ARMS}
        out[table] = {"planned": len(want), "have": sum(1 for k in want if k in got),
                      "missing": sorted(k for k in want if k not in got), "per_arm": per_arm}
    return out


def _incomplete(comp: dict, table: str, arm: str | None = None) -> str | None:
    c = comp.get(table)
    if not c or not c["missing"]:
        return None
    if arm is not None:
        n, N = c["per_arm"][arm]
        return f"Unreadable: incomplete ({n} of {N} planned {arm} games; table {c['have']} of {c['planned']})"
    return f"Unreadable: incomplete ({c['have']} of {c['planned']} planned games)"


def full_replay_ok(rows, gate, full) -> tuple[bool, str]:
    """F2: is `full` (replay-full.json) a passing verification of every member of `replay_set(rows)`
    for the same weights SHA as the gate and the rows?"""
    if not full:
        return False, "replay not verified: no replay-full.json (run `verify`)"
    if not full.get("passed"):
        return False, "replay not verified: replay-full.json did not pass"
    shas = {r.get("weights_sha256") for r in rows}
    if shas != {full.get("weights_sha256")} or (gate and gate.get("weights_sha256") != full.get("weights_sha256")):
        return False, "replay not verified: replay-full.json is for different weights than the rows or the gate"
    need = {r["game_id"] for r in replay_set(rows)}
    if not need <= set(full.get("verified_game_ids") or ()):
        return False, "replay not verified: replay-full.json does not cover the replay set of these rows"
    return True, ""


def build_report(rows, gate, full=None, require_full: bool = False) -> dict:
    """Separate tables per arm and development table; nothing is pooled. Sampled arms are
    unreadable unless `gate["passed"]` (section 5). With `require_full` they are also unreadable
    unless a passing full replay (`verify`) covers the replay set for the same weights SHA."""
    gate_ok = bool(gate and gate.get("passed"))
    why = "replay gate not passed"
    row_shas = {r.get("weights_sha256") for r in rows}
    if gate_ok and gate.get("weights_sha256") is not None and (row_shas - {None}) - {gate["weights_sha256"]}:
        gate_ok, why = False, "rows were produced with different weights than the gate"
    if gate_ok and require_full:
        gate_ok, why = full_replay_ok(rows, gate, full)
    by: dict = defaultdict(list)
    for r in rows:
        by[(r["arm"], r["table"])].append(r)
    comp = completeness(rows) if require_full else {}
    cells: dict = {}
    for arm in ARMS:
        cells[arm] = {}
        for table in TABLES:
            rs = by.get((arm, table), [])
            inc = _incomplete(comp, table, arm)
            if inc and (arm == "G" or gate_ok):
                cells[arm][table] = {"readable": False, "reason": inc, "incomplete": True}
            elif arm in SAMPLED_ARMS and not gate_ok:
                cells[arm][table] = {"readable": False, "reason": why}
            else:
                cells[arm][table] = _cell(rs) if rs else {"n_games": 0, "note": "no rows"}
    headline: dict = {}
    outcome_rows: dict = {}
    for arm in SAMPLED_ARMS:
        headline[arm], outcome_rows[arm] = {}, {}
        for table in TABLES:
            inc = _incomplete(comp, table)
            if not gate_ok:
                outcome_rows[arm][table] = {"recorded_as": f"Unreadable: {why}; sampled rows not read."}
                continue
            if inc:
                outcome_rows[arm][table] = {"recorded_as": f"{inc}; rows not read, no outcome row."}
                continue
            g_rows, s_rows = by.get(("G", table), []), by.get((arm, table), [])
            if not g_rows or not s_rows:
                outcome_rows[arm][table] = {"recorded_as": "Not run."}
                continue
            h = _headline(g_rows, s_rows)
            fr = h.pop("_fractions")
            headline[arm][table] = h
            nd = cells["G"][table]["execution_kinds"]["nondeterministic_conditions"]
            if nd:
                outcome_rows[arm][table] = {"recorded_as": "Unreadable: greedy repeat mismatch in "
                                            f"{len(nd)} condition(s); flagged, not averaged."}
            else:
                outcome_rows[arm][table] = {"recorded_as": classify_cell(*fr)}
    return {"cells": cells, "headline": headline, "outcome_rows": outcome_rows,
            "fallbacks": fallback_table(rows), "labels": dict(LABELS),
            "gate": None if gate is None else {"passed": gate_ok, "failed": gate.get("failed", []),
                                               "full_replay_required": require_full},
            "completeness": {t: {k: v for k, v in c.items() if k != "missing"} | {"n_missing": len(c["missing"])}
                             for t, c in comp.items()},
            "cross_cell_note": "Reported as observed, per cell. No recommendation, and no summary across cells.",
            "wording": "Greedy stays the default and the only deployed and H7 mode. Exploratory and descriptive."}


def format_report(rep: dict) -> str:
    L = ["Greedy versus sampled inference: exploratory, descriptive. Greedy stays the shipped default.",
         "Opponent: baseline-4 only. Tables are never pooled. Tuning figures are in-sample.", ""]
    for table in TABLES:
        L.append(f"== {table} table ({rep['labels'][table]}) ==")
        for arm in ARMS:
            c = rep["cells"][arm][table]
            if c.get("incomplete"):
                L.append(f"  {arm}: {c['reason']}; rows not read")
                continue
            if c.get("readable") is False:
                L.append(f"  {arm}: replay not verified ({c['reason']}); rows not read")
                continue
            if not c.get("n_games"):
                L.append(f"  {arm}: no rows")
                continue
            k = c["counts"]
            L.append(f"  {arm}: n={c['n_games']} W={k['win']} D={k['draw']} (draw:time_up={k['draw_time_up']}) "
                     f"L={k['loss']} aborted={k['aborted']}  time_up share={c['draw_time_up_share']:.3f}")
            ek = c["execution_kinds"]
            L.append(f"      starts={ek['independent_starts']} conditions={ek['conditions']} "
                     f"stochastic replicates={ek['stochastic_replicates']} "
                     f"duplicate deterministic={ek['duplicate_deterministic_executions']}")
        for arm in SAMPLED_ARMS:
            h = rep["headline"].get(arm, {}).get(table)
            if h:
                L.append(f"  {arm} vs G: greedy draw:time_up {h['greedy_draw_conditions']} of {h['greedy_conditions']} "
                         f"conditions ({h['greedy_draw_time_up_share']:.3f}); sampled {h['sampled_draw_time_up_share']:.3f} "
                         f"of {h['sampled_games']} games; greedy-draw conditions with a sampled non-draw: "
                         f"{h['greedy_draw_conditions_with_a_sampled_nondraw']}; conditions with a sampled loss where "
                         f"greedy did not lose: {h['conditions_with_sampled_loss_greedy_not']}")
            L.append(f"  {arm} recorded as: {rep['outcome_rows'][arm][table]['recorded_as']}")
        L.append("")
    L.append(rep["cross_cell_note"])
    return "\n".join(L)


# ------------------------------------------------------------------ replay set (section 5)
def replay_set(rows) -> list[dict]:
    """The fixed set: every greedy game (main and repeat); sampled games with seed 30000 or 30001;
    plus every sampled game that ended draw:time_up, lost, aborted or used a fallback."""
    out = []
    for r in rows:
        if r["arm"] == "G":
            out.append(r)
        elif (r["seed"] in (30000, 30001) or _is_time_up(r) or r["result"] in ("loss", "aborted")
              or sum((r.get("fallbacks") or {}).values()) or r.get("sampler_fallbacks")
              or r.get("policy_errors")):
            out.append(r)
    return out


# ------------------------------------------------------------------ replay gate (section 5)
def _fresh_digest(weights, sha, conds, seeds, max_frames, hashseed) -> dict:
    cmd = [PYTHON_FRESH, "-m", "evaluation.greedy_vs_sampled", "digest", "--weights", str(weights),
           "--sha256", sha, "--cids", ",".join(c.cid for c in conds),
           "--seeds", ",".join(str(s) for s in seeds)]
    if max_frames:
        cmd += ["--max-frames", str(max_frames)]
    p = subprocess.run(cmd, cwd=ROOT, env={**os.environ, "PYTHONHASHSEED": str(hashseed)},
                       capture_output=True, text=True, timeout=1200)
    if p.returncode != 0:
        raise RuntimeError(f"fresh process failed: {p.stderr[-400:]}")
    return json.loads(p.stdout.strip().splitlines()[-1])


def _stub_logits(i: int) -> list[float]:
    r = [math.sin(7.3 * i + j) * 3 for j in range(9)]
    return r


def replay_gate(weights, sha: str, conditions, seeds=(GREEDY_SEED, 30001), max_frames: int | None = None,
                fresh_process: bool = True) -> dict:
    """Run the section 5 items on a small slice (conditions x seeds x 3 arms). The gate passes only
    if every item passes; a skipped item (no fresh process) is not a pass. A failed or skipped item
    leaves the sampled arms unreadable. Items 3, 5 and 6 are structural checks on the slice; the
    greedy golden hash is a unit test (`tests/test_M4FA_sampler.py`, P2) and is not repeated here."""
    net, sha = load_checkpoint(weights, sha)
    conditions, seeds = list(conditions), tuple(seeds)
    games = [Game(c, arm, s) for c in conditions for arm in ARMS for s in seeds]
    t0 = time.perf_counter()
    first = {g.gid: play_game(g, net, sha=sha, max_frames=max_frames, keep_result=True) for g in games}
    wall = time.perf_counter() - t0
    items: dict = {}

    again = {g.gid: play_game(g, net, sha=sha, max_frames=max_frames) for g in games}
    bad = [k for k in first if (first[k]["state_hash"], first[k]["trace_sha"]) != (again[k]["state_hash"], again[k]["trace_sha"])]
    items["same_process"] = {"passed": not bad, "mismatches": bad}

    if fresh_process:
        try:
            d = [_fresh_digest(weights, sha, conditions, seeds, max_frames, hs) for hs in (1, 2)]
            want = {k: [v["state_hash"], v["trace_sha"]] for k, v in first.items()}
            ok = d[0] == d[1] == want
            items["fresh_processes"] = {"passed": ok, "pythonhashseeds": [1, 2],
                                        "mismatches": [] if ok else sorted(
                                            k for k in want if d[0].get(k) != want[k] or d[1].get(k) != want[k])}
        except Exception as exc:
            items["fresh_processes"] = {"passed": False, "error": f"{type(exc).__name__}: {exc}"}
    else:
        items["fresh_processes"] = {"passed": None, "skipped": "fresh_process=False"}

    gpath = [g for g in games if g.arm == "G"]
    diffs = []
    for g in gpath:      # the shipped constructor, `make_rl_rival(sampling=None)`, against our greedy controller
        alt = play_game(g, net, sha=sha, max_frames=max_frames,
                        subject_factory=lambda n, s: make_rl_rival(weights, s, name=f"ppo-{s[:8]}", sampling=None))
        if (alt["state_hash"], alt["trace_sha"]) != (first[g.gid]["state_hash"], first[g.gid]["trace_sha"]):
            diffs.append(g.gid)
    sampler_none = all(first[g.gid]["_controller_sampler"] is None for g in gpath)
    items["greedy_path"] = {"passed": not diffs and sampler_none, "mismatches": diffs,
                            "note": "greedy arm uses sampler=None; GREEDY_GOLDEN is checked by tests/test_M4FA_sampler.py"}

    nodiff = []
    for g in games:
        r = first[g.gid]
        if r["result"] == "aborted" and r["status"] != "aborted:max_frames":
            nodiff.append(g.gid)
            continue
        got = runner_replay(_episode_factory(g.cond), r["_result"])
        if digest(got) != r["state_hash"]:
            nodiff.append(g.gid)
    items["replay_without_policy"] = {"passed": not nodiff, "mismatches": nodiff}

    changed = False
    for c in conditions:
        for arm in SAMPLED_ARMS:
            hs = {first[Game(c, arm, s).gid]["trace_sha"] for s in seeds}
            changed = changed or len(hs) > 1
    lg = [-1.0, 2.0, 0.5, 3.0, 1.0, 0.0, 0.2, -2.0, 0.1]
    mask = [True, True, True, False, True, True, True, False, True]
    masked_ok = all(sample_index(lg, mask, 1.0, s) == sample_index([*lg[:3], 99.0, *lg[4:7], -99.0, lg[8]], mask, 1.0, s)
                    for s in range(50))
    items["liveness"] = {"passed": (changed or len(seeds) < 2) and masked_ok,
                         "different_seeds_differ": changed, "masked_slot_change_changes_nothing": masked_ok}

    solo = SeededSampler(1.0, "A")
    both, other = SeededSampler(1.0, "A"), SeededSampler(1.0, "B")
    solo.reset(30000), both.reset(30000), other.reset(30000)
    msk = [True] * 9
    a_solo, a_both = [], []
    for i in range(60):
        a_solo.append(solo.act(_StubNet_at(i), None, msk))
        other.act(_StubNet_at(i + 1000), None, msk)          # the other seat draws between A's draws
        a_both.append(both.act(_StubNet_at(i), None, msk))
    items["stream_independence"] = {"passed": a_solo == a_both and
                                    derive_seed(30000, "A", 3) != derive_seed(30000, "B", 3)}

    failed = [k for k in GATE_ITEMS if items[k]["passed"] is False]
    skipped = [k for k in GATE_ITEMS if items[k]["passed"] is None]
    return {"passed": not failed and not skipped, "failed": failed, "skipped": skipped, "items": items,
            "slice": {"games": len(games), "conditions": [c.cid for c in conditions], "seeds": list(seeds),
                      "arms": list(ARMS), "max_frames": max_frames},
            "per_game_s": wall / len(games) if games else None,
            "per_arm_s": {a: statistics.mean(r["wall_s"] for g, r in ((g, first[g.gid]) for g in games) if g.arm == a)
                          for a in ARMS if any(g.arm == a for g in games)},
            "weights_sha256": sha,
            "python": platform.python_version(), "platform": platform.platform(), "machine": platform.machine(),
            "scope": "reproducibility verified on this platform and Python build only (M4-FA note 3)"}


# ------------------------------------------------------------------ full replay (section 5, F2)
def _fresh_digest_gids(weights, sha, gids, max_frames, hashseed) -> dict:
    cmd = [PYTHON_FRESH, "-m", "evaluation.greedy_vs_sampled", "digest", "--weights", str(weights),
           "--sha256", sha, "--gids", ",".join(gids)]
    if max_frames:
        cmd += ["--max-frames", str(max_frames)]
    p = subprocess.run(cmd, cwd=ROOT, env={**os.environ, "PYTHONHASHSEED": str(hashseed)},
                       capture_output=True, text=True, timeout=7200)
    if p.returncode != 0:
        raise RuntimeError(f"fresh process failed: {p.stderr[-400:]}")
    return json.loads(p.stdout.strip().splitlines()[-1])


_RECORDED = ("result", "reason", "status", "fallbacks", "sampler_fallbacks", "policy_errors")


def verify_replay_set(weights, sha: str, rows, max_frames: int | None = None, fresh_process: bool = True,
                      games_lookup=None, require_complete: bool = False) -> dict:
    """Replay `replay_set(rows)` in this process, in two fresh processes (PYTHONHASHSEED 1 and 2),
    and without the policy (`runner_replay`), comparing each against the recorded `state_hash` and
    `trace_sha`, and (F3) the recorded result, reason, status and fallback counts against the replay.
    With `require_complete` (the `verify` CLI) every table that has rows must hold exactly its planned
    set (F4). Passes only if every member passes; a skipped item is not a pass. Outcomes of rows
    outside the replay set are as recorded and are not re-derived."""
    net, sha = load_checkpoint(weights, sha)
    lookup = games_lookup or {g.gid: g for g in plan_games(all_conditions())}
    members = replay_set(rows)
    items: dict = {}
    wrong = sorted(r["game_id"] for r in members if r.get("weights_sha256") != sha)
    unknown = sorted(r["game_id"] for r in members if r["game_id"] not in lookup)
    items["rows_checkpoint"] = {"passed": not wrong and not unknown, "mismatches": wrong, "unknown": unknown}
    if require_complete:
        comp = completeness(rows)
        items["rows_complete"] = {"passed": bool(comp) and all(not c["missing"] for c in comp.values()),
                                  "tables": {t: {"have": c["have"], "planned": c["planned"],
                                                 "missing_sample": c["missing"][:10]} for t, c in comp.items()}}
    members = [r for r in members if r["game_id"] in lookup]
    want = {r["game_id"]: [r["state_hash"], r["trace_sha"]] for r in members}
    bad_same, bad_nopol, bad_rec = [], [], []
    for r in members:
        g = lookup[r["game_id"]]
        again = play_game(g, net, sha=sha, max_frames=max_frames, keep_result=True)
        if [again["state_hash"], again["trace_sha"]] != want[g.gid]:
            bad_same.append(g.gid)
        if any(again.get(k) != r.get(k) for k in _RECORDED):
            bad_rec.append(g.gid)
        if again["result"] == "aborted" and again["status"] != "aborted:max_frames":
            bad_nopol.append(g.gid)
            continue
        got = runner_replay(_episode_factory(g.cond), again["_result"])
        if digest(got) != r["state_hash"]:
            bad_nopol.append(g.gid)
    items["same_process"] = {"passed": not bad_same, "mismatches": bad_same}
    items["recorded_outcome"] = {"passed": not bad_rec, "mismatches": bad_rec, "fields": list(_RECORDED)}
    items["replay_without_policy"] = {"passed": not bad_nopol, "mismatches": bad_nopol}
    if fresh_process and want:
        try:
            d = [_fresh_digest_gids(weights, sha, list(want), max_frames, hs) for hs in (1, 2)]
            miss = sorted(k for k in want if d[0].get(k) != want[k] or d[1].get(k) != want[k])
            items["fresh_processes"] = {"passed": not miss, "pythonhashseeds": [1, 2], "mismatches": miss}
        except Exception as exc:
            items["fresh_processes"] = {"passed": False, "error": f"{type(exc).__name__}: {exc}"}
    else:
        items["fresh_processes"] = {"passed": None, "skipped": "fresh_process=False or empty set"}
    failed = [k for k, v in items.items() if v["passed"] is False]
    skipped = [k for k, v in items.items() if v["passed"] is None]
    return {"passed": not failed and not skipped and bool(members), "failed": failed, "skipped": skipped,
            "items": items, "weights_sha256": sha, "n_rows": len(rows), "n_replayed": len(members),
            "verified_game_ids": sorted(want), "max_frames": max_frames,
            "python": platform.python_version(), "platform": platform.platform(), "machine": platform.machine(),
            "scope": "reproducibility verified on this platform and Python build only (M4-FA note 3)"}


class _StubNet_at:
    """A net whose logits depend only on a fixed index, so two samplers can be compared."""

    def __init__(self, i: int) -> None:
        self.i = i

    def logits(self, x):
        return _stub_logits(self.i)


# ------------------------------------------------------------------ header, smoke
def _git(*args) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def make_header(weights, sha: str) -> dict:
    refuse_h7_path(weights)
    try:
        import numpy
        np_v = numpy.__version__
    except Exception:
        np_v = None
    return {"decision": DECISION, "protocol": PROTOCOL, "python": sys.version.replace("\n", " "),
            "platform": platform.platform(), "machine": platform.machine(), "numpy": np_v,
            "forward_path": "pure-python Net.logits", "pythonhashseed": os.environ.get("PYTHONHASHSEED"),
            "git_commit": _git("rev-parse", "HEAD"), "git_dirty": bool(_git("status", "--porcelain")),
            "weights_sha256": sha, "weights_file_sha256": file_sha256(weights),
            "scenario_sha256": {n: file_sha256(p) for n, p in SCENARIO_FILES.items()},
            "seeds": list(SEEDS), "opponent": OPPONENT_LABEL,
            "started": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "load_average": list(os.getloadavg())}


def smoke(weights, sha: str, out_dir, n_conditions: int = 1, seeds=(GREEDY_SEED, 30001),
          max_frames: int | None = None, fresh_process: bool = True) -> dict:
    """Bounded smoke test: the replay gate and a few real games on one slice (the first
    `n_conditions` of the tuning subset and of V7), with measured per-game cost and a projection."""
    out_dir = Path(out_dir)
    refuse_h7_path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    net, sha = load_checkpoint(weights, sha)
    conds = gate_subset(tuning_conditions())[:n_conditions] + gate_subset(validation_conditions())[:n_conditions]
    gate = replay_gate(weights, sha, conds, seeds, max_frames, fresh_process)
    (out_dir / "gate.json").write_text(json.dumps(gate, indent=1))
    rows_path = out_dir / "rows-smoke.jsonl"
    rows_path.unlink(missing_ok=True)
    games = [Game(c, arm, s) for c in conds for arm in ARMS for s in seeds]
    rows = run_games(games, net, rows_path, sha=sha, max_frames=max_frames)
    per_arm = {a: [r["wall_s"] for r in rows if r["arm"] == a] for a in ARMS}
    per_arm_mean = {a: sum(v) / len(v) for a, v in per_arm.items() if v}
    mean = sum(r["wall_s"] for r in rows) / len(rows)
    rep = build_report(rows, gate)
    res = {"header": make_header(weights, sha), "gate": gate, "games_played": len(rows),
           "per_game_s": {"mean": mean, "by_arm": per_arm_mean, "max": max(r["wall_s"] for r in rows)},
           "projection": project_runtime(mean, per_arm_mean), "report": rep,
           "fallbacks": fallback_table(rows), "max_frames": max_frames,
           "note": "smoke only: a random-init or untrained policy; nothing here is an experiment result"}
    (out_dir / "smoke.json").write_text(json.dumps(res, indent=1, default=str))
    (out_dir / "report.txt").write_text(format_report(rep) + "\n")
    return res


# ------------------------------------------------------------------ command line
def _common(p: argparse.ArgumentParser, weights: bool = True) -> None:
    p.add_argument("--opponent", default=OPPONENT_LABEL)
    if weights:
        p.add_argument("--weights", required=True)
        p.add_argument("--sha256", required=True)
    p.add_argument("--out", default=str(ROOT / "evaluation" / "runs" / "greedy-vs-sampled"))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="TR-XR greedy-versus-sampled runner (Option 1, baseline-4 only)")
    sub = p.add_subparsers(dest="cmd", required=True)
    pl = sub.add_parser("plan")
    pl.add_argument("--opponent", default=OPPONENT_LABEL)
    pl.add_argument("--per-game-s", type=float, default=None)
    g = sub.add_parser("gate")
    _common(g)
    g.add_argument("--conditions", type=int, default=2)
    g.add_argument("--max-frames", type=int, default=None)
    s = sub.add_parser("smoke")
    _common(s)
    s.add_argument("--conditions", type=int, default=1)
    s.add_argument("--seeds", default="30000,30001")
    s.add_argument("--max-frames", type=int, default=None)
    s.add_argument("--no-fresh-process", action="store_true")
    r = sub.add_parser("run")
    _common(r)
    r.add_argument("--table", choices=TABLES, required=True)
    r.add_argument("--approval", default=None, help="Saad's quoted approval if the projection exceeds 10 minutes")
    r.add_argument("--tuning-commit", default=None)
    rp = sub.add_parser("report")
    rp.add_argument("--out", default=str(ROOT / "evaluation" / "runs" / "greedy-vs-sampled"))
    rp.add_argument("--opponent", default=OPPONENT_LABEL)
    v = sub.add_parser("verify")
    _common(v)
    v.add_argument("--max-frames", type=int, default=None)
    v.add_argument("--no-fresh-process", action="store_true")
    d = sub.add_parser("digest")
    d.add_argument("--weights", required=True)
    d.add_argument("--sha256", required=True)
    d.add_argument("--cids", default=None)
    d.add_argument("--seeds", default=None)
    d.add_argument("--gids", default=None, help="explicit game ids (used by `verify`)")
    d.add_argument("--max-frames", type=int, default=None)
    return p


def main(argv=None) -> int:
    a = build_parser().parse_args(argv)
    try:
        return _main(a)
    except RefusedError as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2


def _main(a) -> int:
    if a.cmd != "digest":
        check_opponent(a.opponent)
    if hasattr(a, "out"):
        refuse_h7_path(a.out)
    if a.cmd == "plan":
        n = len(plan_games(all_conditions()))
        print(f"games: tuning {len(plan_games(tuning_conditions(), repeats=False))} + validation "
              f"{len(plan_games(validation_conditions(), repeats=False))} = "
              f"{len(plan_games(all_conditions(), repeats=False))}; with greedy repeats {n}")
        if a.per_game_s:
            print(json.dumps(project_runtime(a.per_game_s), indent=1))
        return 0
    if a.cmd == "digest":
        net, sha = load_checkpoint(a.weights, a.sha256)
        out = {}
        if a.gids:
            glk = {g.gid: g for g in plan_games(all_conditions())}
            for gid in a.gids.split(","):
                r = play_game(glk[gid], net, sha=sha, max_frames=a.max_frames)
                out[gid] = {"state_hash": r["state_hash"], "trace_sha": r["trace_sha"]}
            print(json.dumps({k: [v["state_hash"], v["trace_sha"]] for k, v in out.items()}))
            return 0
        lookup = {c.cid: c for c in all_conditions()}
        for cid in a.cids.split(","):
            for arm in ARMS:
                for s in (int(x) for x in a.seeds.split(",")):
                    g = Game(lookup[cid], arm, s)
                    r = play_game(g, net, sha=sha, max_frames=a.max_frames)
                    out[g.gid] = {"state_hash": r["state_hash"], "trace_sha": r["trace_sha"]}
        print(json.dumps({k: [v["state_hash"], v["trace_sha"]] for k, v in out.items()}))
        return 0
    out = Path(a.out)
    if a.cmd == "gate":
        conds = gate_subset(tuning_conditions())[:a.conditions] + gate_subset(validation_conditions())[:a.conditions]
        gate = replay_gate(a.weights, a.sha256, conds, max_frames=a.max_frames)
        out.mkdir(parents=True, exist_ok=True)
        (out / "gate.json").write_text(json.dumps(gate, indent=1))
        print(json.dumps({k: gate[k] for k in ("passed", "failed", "skipped", "per_game_s")}))
        return 0 if gate["passed"] else 1
    if a.cmd == "smoke":
        res = smoke(a.weights, a.sha256, out, a.conditions, tuple(int(x) for x in a.seeds.split(",")),
                    a.max_frames, not a.no_fresh_process)
        print(format_report(res["report"]))
        print(json.dumps({"gate_passed": res["gate"]["passed"], "games": res["games_played"],
                          "per_game_s": res["per_game_s"], "projection": res["projection"]}, indent=1))
        return 0
    if a.cmd == "verify":
        rows = load_rows(out / "rows-tuning.jsonl") + load_rows(out / "rows-validation.jsonl")
        if not rows:
            raise RefusedError("no result rows to verify")
        full = verify_replay_set(a.weights, a.sha256, rows, a.max_frames, not a.no_fresh_process,
                                 require_complete=True)
        (out / "replay-full.json").write_text(json.dumps(full, indent=1))
        print(json.dumps({k: full[k] for k in ("passed", "failed", "skipped", "n_replayed")}))
        return 0 if full["passed"] else 1
    if a.cmd == "run":
        net, sha = load_checkpoint(a.weights, a.sha256)
        gf = out / "gate.json"
        gate = json.loads(gf.read_text()) if gf.exists() else None
        if not gate or not gate.get("passed") or gate.get("weights_sha256") != sha:
            raise RefusedError("run the replay gate first (a passed gate.json for these weights); "
                               "sampled rows are not read without it")
        # Conservative: the dearest arm's measured cost for every game (a full-length greedy game).
        mf = (gate.get("slice") or {}).get("max_frames")
        if mf is not None and mf < LIMIT_FRAMES:      # N2: a capped gate understates per-arm cost
            raise RefusedError(f"the gate was produced with --max-frames {mf} (< {LIMIT_FRAMES}); its per-arm "
                               "cost understates the projection. Re-run the gate without --max-frames")
        proj = project_runtime(max(gate["per_arm_s"].values()))
        print(f"projected {proj['projected_s'] / 60:.1f} min (upper bound {proj['upper_bound_s'] / 60:.1f} min)")
        require_runtime_approval(proj, a.approval)
        if a.table == "validation":
            check_validation_allowed(out, a.tuning_commit)
        conds = tuning_conditions() if a.table == "tuning" else validation_conditions()
        hdr = out / f"header-{a.table}.json"
        out.mkdir(parents=True, exist_ok=True)
        if not hdr.exists():
            hdr.write_text(json.dumps({**make_header(a.weights, sha), "approval": a.approval}, indent=1))
        t0 = time.perf_counter()
        rows = run_games(plan_games(conds), net, out / f"rows-{a.table}.jsonl", sha=sha)
        wall = time.perf_counter() - t0
        (out / f"cost-{a.table}.json").write_text(json.dumps(
            {"games": len(rows), "wall_s": wall, "per_game_s": wall / len(rows)}))
        print(f"{a.table}: {len(rows)} games in {wall:.1f} s ({wall / len(rows):.3f} s/game)")
        return 0
    if a.cmd == "report":
        gf = out / "gate.json"
        gate = json.loads(gf.read_text()) if gf.exists() else None
        rows = load_rows(out / "rows-tuning.jsonl") + load_rows(out / "rows-validation.jsonl")
        ff = out / "replay-full.json"
        full = json.loads(ff.read_text()) if ff.exists() else None
        rep = build_report(rows, gate, full, require_full=True)
        (out / "report.json").write_text(json.dumps(rep, indent=1, default=str))
        (out / "report.txt").write_text(format_report(rep) + "\n")
        print(format_report(rep))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
