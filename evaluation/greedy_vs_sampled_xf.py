"""TR-XF: focused greedy-versus-sampled follow-up harness (decision #210). Evaluation code only.

Builds on `evaluation.greedy_vs_sampled` (TR-XR, imported, not edited). It plans, runs, verifies and
reports ONE focused follow-up. It does not train, does not change the policy, the executor, the
observation or gameplay (the instrumentation only reads what `PolicyMacro.choose` is already given
and what it returns; a test shows the instrumented trace hash equals the plain one), never reads
anything under `evaluation/heldout/**` (no H7), and refuses every opponent but baseline-4.

Frozen before any game (post-hoc criteria informed by Option 1, TR-XP-results section 7 to 9, #210):
  checkpoint a6fac3c8...89eb45, baseline-4, arms G, S1 (T=1.0, primary), S05 (T=0.5).
  Unit = start configuration (pair + order, or a V7 start). Seats are conditions. Seeds are replicates.
  Draw starts p04f, p11l, V7-1, V7-5, both seats, 32 fresh-seed replicates per seat per sampled arm.
  Collateral: every other development start (TRAIN_STARTS pair x order, V7), both seats, 16 replicates.
  Fresh seeds 40000 to 40031 (disjoint from 30000-30015, the public seeds and the training logs).

Sub-commands (`python -m evaluation.greedy_vs_sampled_xf <cmd> --help`):
    plan    game counts and, with --per-game-s, a runtime projection (no game is played)
    slice   a TIMED SLICE: a few real games per class, measured cost, projection (no experiment)
    gate    replay gate on a small slice (writes gate.json)
    run     the full experiment (needs a passed gate; refuses a projection over 600 s)
    verify  replay set verification (same process, two fresh processes, replay without the policy)
    report  per start and per seat tables and the frozen criteria
    digest  internal (fresh-process replay)
"""

from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
from multiprocessing.pool import ThreadPool
import os
import platform
import statistics
import subprocess
import sys
import tempfile
import time
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from agents.macros import MacroController
from agents.rl.policy import make_rl_rival
from agents.rl.sampling import SeededSampler
from agents.versus_baseline import make_baseline
from evaluation import greedy_vs_sampled as gvs
from evaluation.greedy_vs_sampled import Condition, Game, RefusedError
from evaluation.spec import episode_factory, load_scenario_file
from pop import arena
from pop.seats import WAIT
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner, digest, replay as runner_replay
from tools.rl import env as rl_env

ROOT = gvs.ROOT
TABLE_DRAW, TABLE_COLL = "xf-draw", "xf-coll"
TABLES = (TABLE_DRAW, TABLE_COLL)
FRESH_SEEDS = tuple(range(40000, 40032))           # 32
COLL_SEEDS = FRESH_SEEDS[:16]                      # 16
GREEDY_SEEDS_DRAW = FRESH_SEEDS[:4]                # greedy reference on a draw start: 4 seeds per seat
GREEDY_SEED_COLL = FRESH_SEEDS[0]
GREEDY_REPEAT_SEED = FRESH_SEEDS[-1]               # the duplicate deterministic execution
REPLAY_SEEDS = FRESH_SEEDS[:2]
SAMPLED_ARMS = gvs.SAMPLED_ARMS
ARMS = gvs.ARMS
BUDGET_S = 600.0                                    # #210: total incl. replay verify
EVERY = gvs.EVERY
CHECKPOINT_SHA = "a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45"
DECISION = "#210 focused follow-up TR-XF (post-hoc criteria informed by Option 1)"
LAST_DECISIONS = 600 // EVERY                       # the WAIT-lock window: last 600 frames
F3_TEXT = ("Outcomes of non-replayed rows were not independently re-derived; only replay-set rows had "
           "result, reason, status and fallback counts checked.")
POSTHOC = ("These criteria are post-hoc: they were written after Option 1 (TR-XP) was read, frozen "
           "before this follow-up, and apply to development conditions and one checkpoint only.")
# known seed ranges the fresh seeds must stay clear of (TR-XP 30000-30015; training episode seeds
# cfg.seed * 100003 + i for i < 5184 and the eval seeds 900000/901000+ in tools/rl/train.py)
KNOWN_SEED_RANGES = {"TR-X 30000-30015": range(30000, 30016), "training episodes (run 2, seed 0)": range(0, 5184),
                     "training eval seeds": range(900_000, 902_000)}

DRAW_STARTS = (("p04f", 4, "first"), ("p11l", 11, "second"), ("V7-1", None, "-"), ("V7-5", None, "-"))
DRAW_IDS = tuple(s[0] for s in DRAW_STARTS)
PRIMARY = "S1"


def check_fresh_seeds(seeds=FRESH_SEEDS) -> dict:
    """Disjoint from every known earlier seed range. Raises if not."""
    s = set(seeds)
    clash = {k: sorted(s & set(r)) for k, r in KNOWN_SEED_RANGES.items() if s & set(r)}
    if clash:
        raise RefusedError(f"fresh seeds overlap earlier seeds: {clash}")
    return {"fresh": [min(seeds), max(seeds)], "checked_against": sorted(KNOWN_SEED_RANGES)}


# ------------------------------------------------------------------ the plan
def start_id(pair: int, order: str) -> str:
    return f"p{pair:02d}{'f' if order == 'first' else 'l'}"


@lru_cache(maxsize=None)
def _v7():
    return load_scenario_file(gvs.VALIDATION_PATH, "tuning")["V7"]


def _v7_ids() -> list[str]:
    return [s.id for s in _v7().starts]


def all_starts() -> list[tuple[str, int | None, str]]:
    """Every development start configuration: 16 TRAIN_STARTS pairs x 2 orders, plus the 8 V7 starts."""
    out = [(start_id(p, o), p, o) for p in range(len(rl_env.TRAIN_STARTS)) for o in ("first", "second")]
    return out + [(v, None, "-") for v in _v7_ids()]


def conditions() -> list[Condition]:
    """Every (start, seat) condition: 32 pair-order starts x 2 seats + 8 V7 x 2 = 80."""
    out = []
    for sid, pair, order in all_starts():
        table = TABLE_DRAW if sid in DRAW_IDS else TABLE_COLL
        for seat in ("A", "B"):
            out.append(Condition(table, sid, seat, order, pair))
    return out


def draw_conditions() -> list[Condition]:
    return [c for c in conditions() if c.table == TABLE_DRAW]


def collateral_conditions() -> list[Condition]:
    return [c for c in conditions() if c.table == TABLE_COLL]


def plan_games(conds=None, repeats: bool = True) -> list[Game]:
    """Draw conditions: greedy on 4 seeds, S1 and S05 on 32. Collateral: greedy once, S1 and S05 on 16.
    With `repeats` each greedy condition also gets its duplicate execution (seed 40031)."""
    out: list[Game] = []
    for c in conds if conds is not None else conditions():
        draw = c.table == TABLE_DRAW
        for s in (GREEDY_SEEDS_DRAW if draw else (GREEDY_SEED_COLL,)):
            out.append(Game(c, "G", s))
        if repeats:
            out.append(Game(c, "G", GREEDY_REPEAT_SEED, "repeat"))
        for arm in SAMPLED_ARMS:
            out += [Game(c, arm, s) for s in (FRESH_SEEDS if draw else COLL_SEEDS)]
    return out


def game_counts() -> dict:
    g = plan_games()
    main = [x for x in g if x.kind == "main"]
    by = Counter((x.cond.table, x.arm) for x in main)
    return {"conditions": len(conditions()), "draw_starts": len(DRAW_STARTS),
            "draw_conditions": len(draw_conditions()), "collateral_starts": len(collateral_conditions()) // 2,
            "collateral_conditions": len(collateral_conditions()),
            "main_games": len(main), "greedy_repeats": len(g) - len(main), "total_games": len(g),
            "by_table_arm": {f"{t}/{a}": n for (t, a), n in sorted(by.items())}}


def games_lookup() -> dict:
    """Plan games plus the timing-slice games (shifted seeds), so a slice can be verified for timing."""
    return {g.gid: g for g in plan_games() + slice_plan()}


def episode_factory_for(cond: Condition):
    if cond.start_id.startswith("V7-"):
        return episode_factory(_v7(), cond.start_id)
    a, b = rl_env.TRAIN_STARTS[cond.pair]
    other = "B" if cond.subject == "A" else "A"
    mine, theirs = (a, b) if cond.order == "first" else (b, a)
    place = {cond.subject: mine, other: theirs}
    return lambda: VersusEpisode(arena.situation("A"), place, 0, gvs.LIMIT_FRAMES, arena.GUARD_POSTS)


# ------------------------------------------------------------------ instrumented game
def _live_figures(obs: dict) -> bool:
    """Any figure in the seat's own observation (the policy already receives it)."""
    return bool(obs.get("figures"))


class Probe:
    """Read-only recorder wrapped around `PolicyMacro.choose`. It forwards the call and its answer
    unchanged and stores what it saw; it never alters what the policy sees or returns."""

    def __init__(self, pm) -> None:
        self.pm, self.calls = pm, []        # per decision: (figures_seen, new_pick, macro)
        orig = pm.choose

        def choose(obs, legal, status, _o=orig, _s=self):
            n = len(pm.picks)
            out = _o(obs, legal, status)
            macro = out if isinstance(out, str) else out[0]
            _s.calls.append((_live_figures(obs), len(pm.picks) > n, macro))
            return out
        pm.choose = choose

    def summary(self, frames: list[int], inputs: list) -> dict:
        calls = self.calls
        nofig = [c for c in calls if c[1] and not c[0]]
        sight = next((i for i, c in enumerate(calls) if c[0]), None)
        tail = calls[-LAST_DECISIONS:]
        tail_in = inputs[-LAST_DECISIONS:]
        return {"picks": sum(1 for c in calls if c[1]),
                "nofig_picks": len(nofig), "search_nofig_picks": sum(1 for c in nofig if c[2] == "SEARCH"),
                "search_picks": sum(1 for c in calls if c[1] and c[2] == "SEARCH"),
                "decisions": len(calls),
                "first_sight_frame": frames[sight] if sight is not None and sight < len(frames) else None,
                "wait_lock_macro": len(tail) >= LAST_DECISIONS and all(c[2] == "WAIT" for c in tail),
                "wait_lock_input": len(tail_in) >= LAST_DECISIONS and all(i == WAIT for i in tail_in)}


def play_game(game: Game, net, *, sha: str = "0" * 64, max_frames: int | None = None,
              instrument: bool = True, keep_result: bool = False) -> dict:
    """One game on the same VersusRunner as TR-XR. With `instrument` a `Probe` adds the F-metrics to
    the row; the trace hash is identical with or without it (tested)."""
    c, seat = game.cond, game.cond.subject
    other = "B" if seat == "A" else "A"
    t0, c0 = time.perf_counter(), time.process_time()
    row = {"game_id": game.gid, "table": c.table, "start": c.start_id, "subject_seat": seat,
           "start_order": c.order, "arm": game.arm, "temperature": game.temperature, "seed": game.seed,
           "kind": game.kind, "opponent": gvs.OPPONENT_LABEL, "stochastic": game.arm != "G",
           "weights_sha256": sha}
    sampler = None if game.temperature is None else SeededSampler(game.temperature, seat)
    ctrl = gvs.policy_controller(net, sha, sampler)
    probe = Probe(ctrl.policy_macro) if instrument else None
    try:
        runner = VersusRunner(episode_factory_for(c), {seat: ctrl, other: make_baseline(gvs.OPPONENT)},
                              decision_every=EVERY, limits=VersusLimits(max_frames=max_frames))
        res = runner.run(game.seed)
    except Exception as exc:
        row.update(result="aborted", reason=None, status="aborted:exception", frames=0, state_hash=None,
                   trace_sha=None, error=f"{type(exc).__name__}: {exc}", fallbacks={"A": 0, "B": 0},
                   sampler_fallbacks=0, policy_errors=0, fallback_reasons={}, latency_ms=None,
                   wall_s=round(time.perf_counter() - t0, 4), cpu_s=round(time.process_time() - c0, 4))
        return row
    busy = [s for s, st in res["seats"].items() if st["busy"] > 0]
    aborted = res["runner_terminal"] is not None or bool(busy)
    reason = res["outcome"]["reason"]
    pm = ctrl.policy_macro
    reasons: Counter = Counter()
    for s in ("A", "B"):
        for r in res["traces"][s]:
            if r["source"] == "fallback":
                reasons[f"runner:{s}:{r['fallback_reason']}"] += 1
    if pm.sampler is not None:
        for ev in pm.sampler.fallback_events:
            reasons[f"sampler:{ev['reason']}"] += 1
    row.update(result="aborted" if aborted else gvs.result_of(reason, seat),
               reason=None if aborted else reason, status=res["status"], frames=res["frames"],
               state_hash=res["final_snapshot_sha256"], trace_sha=gvs._trace_sha(res),
               fallbacks={s: res["seats"][s]["fallbacks"] for s in ("A", "B")},
               sampler_fallbacks=pm.sampler.fallbacks if pm.sampler is not None else 0,
               policy_errors=pm.errors, fallback_reasons=dict(reasons),
               latency_ms=gvs._latency(res, seat), wall_s=round(time.perf_counter() - t0, 4),
               cpu_s=round(time.process_time() - c0, 4))
    if busy:
        row["error"] = f"controller busy in seat(s) {','.join(busy)}"
    if probe is not None:
        tr = res["traces"][seat]
        row["metrics"] = probe.summary([r["frame"] for r in tr], [r["input"] for r in tr])
    if keep_result:
        row["_result"] = res
    return row


# ------------------------------------------------------------------ run, in parallel and resumable
_W: dict = {}


def _init_worker(weights, sha, max_frames):
    _W["net"], _W["sha"] = gvs.load_checkpoint(weights, sha)
    _W["mf"], _W["lookup"] = max_frames, games_lookup()


def _work(game):
    return gvs._public(play_game(game, _W["net"], sha=_W["sha"], max_frames=_W["mf"]))


def run_games(games, weights, sha, out_path, workers: int = 1, max_frames=None, progress=None) -> list[dict]:
    """Play `games`, append one JSON line each (resumable; mixing checkpoints is refused, F1)."""
    out_path = Path(out_path)
    gvs.refuse_h7_path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    have = {}
    for r in gvs.load_rows(out_path):
        if r.get("weights_sha256") != sha:
            raise RefusedError(f"{out_path.name}: row {r.get('game_id')} has other weights; refusing to resume")
        have[r["game_id"]] = r
    todo = [g for g in games if g.gid not in have]
    with out_path.open("a") as f:
        if workers <= 1:
            net, _ = gvs.load_checkpoint(weights, sha)
            for r in (gvs._public(play_game(g, net, sha=sha, max_frames=max_frames)) for g in todo):
                have[r["game_id"]] = r
                f.write(json.dumps(r) + "\n")
                f.flush()
        else:
            with mp.get_context("spawn").Pool(workers, _init_worker, (str(weights), sha, max_frames)) as pool:
                for r in pool.imap_unordered(_work, todo, chunksize=8):
                    have[r["game_id"]] = r
                    f.write(json.dumps(r) + "\n")
                    f.flush()
    return [have[g.gid] for g in games]


# ------------------------------------------------------------------ runtime projection
def replay_set(rows) -> list[dict]:
    """Every greedy game (main and repeat); sampled games on the first two fresh seeds; every sampled
    draw:time_up, loss, abort or fallback (the TR-X rule on the fresh seeds)."""
    out = []
    for r in rows:
        if r["arm"] == "G":
            out.append(r)
        elif (r["seed"] in REPLAY_SEEDS or gvs._is_time_up(r) or r["result"] in ("loss", "aborted")
              or sum((r.get("fallbacks") or {}).values()) or r.get("sampler_fallbacks") or r.get("policy_errors")):
            out.append(r)
    return out


def class_costs(rows, field: str = "wall_s") -> dict:
    """Measured mean wall seconds per class from rows of a slice: (table, greedy|sampled), plus the
    mean of sampled draw/loss/abort rows (the dear ones, 3,600 frames). Never assumed."""
    def mean(rs):
        return statistics.mean(r[field] for r in rs) if rs else None
    out = {}
    for t in TABLES:
        out[f"{t}/G"] = mean([r for r in rows if r["table"] == t and r["arm"] == "G"])
        out[f"{t}/sampled"] = mean([r for r in rows if r["table"] == t and r["arm"] != "G"])
    bad = [r for r in rows if r["arm"] != "G" and r["result"] != "win"]
    out["sampled_nonwin"] = mean(bad)
    out["n_nonwin_seen"] = len(bad)
    return out


def expected_replay_set(rates: dict) -> dict:
    """Expected replay-set composition from the measured rates: all greedy rows, sampled rows on the
    first two seeds, and the sampled non-wins on the other seeds (draw starts and collateral)."""
    g = plan_games()
    sampled = [x for x in g if x.arm != "G"]
    n = {"greedy": sum(1 for x in g if x.arm == "G"),
         "first2": sum(1 for x in sampled if x.seed in REPLAY_SEEDS)}
    rest_d = sum(1 for x in sampled if x.seed not in REPLAY_SEEDS and x.cond.table == TABLE_DRAW)
    rest_c = sum(1 for x in sampled if x.seed not in REPLAY_SEEDS and x.cond.table == TABLE_COLL)
    n["rest_nonwin"] = int(math.ceil(rest_d * rates["nonwin_share_draw_starts"]
                                     + rest_c * rates["nonwin_share_collateral"]))
    n["total"] = n["greedy"] + n["first2"] + n["rest_nonwin"]
    return n


def project_runtime(costs: dict, rates: dict, workers: int = 1, speedup: float | None = None) -> dict:
    """Projection from MEASURED per-class costs and rates. Play = sum over classes of games x cost.
    Verify = 3 executions of the replay set (same process, two fresh processes); the replay set is
    priced at the greedy/first-two-seed class costs plus the dear sampled non-win cost. `speedup` is
    the measured wall-time gain of `workers` processes over one (never assumed from the core count)."""
    g = plan_games()
    n = Counter((x.cond.table, "G" if x.arm == "G" else "sampled") for x in g)
    play_cpu = sum(n[(t, k)] * costs[f"{t}/{k}"] for t in TABLES for k in ("G", "sampled"))
    es = expected_replay_set(rates)
    greedy_cost = sum(n[(t, "G")] * costs[f"{t}/G"] for t in TABLES)
    first2 = [x for x in g if x.arm != "G" and x.seed in REPLAY_SEEDS]
    first2_cost = sum(costs[f"{x.cond.table}/sampled"] for x in first2)
    rest_cost = es["rest_nonwin"] * (costs["sampled_nonwin"] or costs[f"{TABLE_DRAW}/sampled"])
    replay_cpu = 3 * (greedy_cost + first2_cost + rest_cost)
    sp = speedup if speedup else 1.0
    play_s, verify_s = play_cpu / sp, replay_cpu / sp
    return {"workers": workers, "speedup_used": sp, "main_games": game_counts()["main_games"],
            "total_games": len(g), "play_cpu_s": play_cpu, "replay_cpu_s": replay_cpu,
            "replay_set": es, "play_s": play_s, "verify_s": verify_s, "projected_s": play_s + verify_s,
            "budget_s": BUDGET_S, "within_budget": play_s + verify_s <= BUDGET_S,
            "costs": costs, "rates": rates}


# ------------------------------------------------------------------ report
def _seat_equal(rows, pred) -> Fraction | None:
    """Mean over the seats of the seat's rate (equal weight per seat)."""
    rates = []
    for seat in ("A", "B"):
        rs = [r for r in rows if r["subject_seat"] == seat]
        if rs:
            rates.append(Fraction(sum(1 for r in rs if pred(r)), len(rs)))
    return sum(rates) / len(rates) if rates else None


def _wdl(rows) -> dict:
    c = Counter(r["result"] for r in rows)
    return {"W": c["win"], "D": c["draw"], "L": c["loss"], "A": c["aborted"], "n": len(rows)}


def _is_draw(r) -> bool:
    return r["result"] == "draw"


def _is_loss(r) -> bool:
    return r["result"] == "loss"


def _is_bad(r) -> bool:
    return r["result"] in ("draw", "loss")


def _metrics(rows) -> dict:
    ms = [r["metrics"] for r in rows if r.get("metrics")]
    if not ms:
        return {"n": 0}
    ng = sum(m["nofig_picks"] for m in ms)
    fs = [m["first_sight_frame"] for m in ms if m["first_sight_frame"] is not None]
    return {"n": len(ms), "nofig_picks": ng,
            "search_share_of_nofig_picks": sum(m["search_nofig_picks"] for m in ms) / ng if ng else None,
            "first_sight_freq": len(fs) / len(ms), "mean_frames_to_first_sight": statistics.mean(fs) if fs else None,
            "wait_lock_macro_freq": sum(m["wait_lock_macro"] for m in ms) / len(ms),
            "wait_lock_input_freq": sum(m["wait_lock_input"] for m in ms) / len(ms),
            "mean_frames": statistics.mean(r["frames"] for r in rows)}


def build_report(rows) -> dict:
    """Per start and per seat W/D/L and metrics, then the frozen criteria. Seats are never pooled in the
    cell tables; criterion rates are seat-equal-weighted, the unit being the start."""
    mains = [r for r in rows if r.get("kind", "main") == "main"]
    by = defaultdict(list)
    for r in mains:
        by[(r["start"], r["subject_seat"], r["arm"])].append(r)
    starts = sorted({r["start"] for r in mains})
    cells = {s: {seat: {arm: {"wdl": _wdl(by[(s, seat, arm)]), "metrics": _metrics(by[(s, seat, arm)])}
                        for arm in ARMS if by.get((s, seat, arm))}
                 for seat in ("A", "B")} for s in starts}

    def sel(s, arm):
        return [r for r in mains if r["start"] == s and r["arm"] == arm]

    crit_a: dict = {}
    for s in DRAW_IDS:
        g = _seat_equal(sel(s, "G"), _is_draw)
        entry = {"greedy_draw_rate": float(g) if g is not None else None}
        for arm in SAMPLED_ARMS:
            x = _seat_equal(sel(s, arm), _is_draw)
            ok = g is not None and g > 0 and x is not None and x < g / 2
            entry[arm] = {"draw_rate": float(x) if x is not None else None,
                          "loss_rate": float(_seat_equal(sel(s, arm), _is_loss) or 0),
                          "pass": bool(ok),
                          "note": "greedy draw rate is 0: not evaluable, counted as not passed"
                          if g is not None and g == 0 else ""}
        crit_a[s] = entry
    passes = {arm: sum(1 for s in DRAW_IDS if crit_a[s][arm]["pass"]) for arm in SAMPLED_ARMS}
    crit_b: dict = {}
    for arm in SAMPLED_ARMS:
        newly, rise, prior = [], {}, []
        for s in starts:
            if s in DRAW_IDS:
                continue
            g = _seat_equal(sel(s, "G"), _is_bad)
            x = _seat_equal(sel(s, arm), _is_bad)
            if g is None or x is None:
                continue
            prev_ok = g == 0
            prior.append(s) if prev_ok else None
            d = x - g
            rise[s] = {"greedy_bad": float(g), "sampled_bad": float(x), "rise_pp": float(d * 100),
                       "sampled_draw": float(_seat_equal(sel(s, arm), _is_draw)),
                       "sampled_loss": float(_seat_equal(sel(s, arm), _is_loss)),
                       "greedy_draw": float(_seat_equal(sel(s, "G"), _is_draw)),
                       "greedy_loss": float(_seat_equal(sel(s, "G"), _is_loss))}
            if prev_ok and d >= Fraction(1, 10):
                newly.append(s)
        crit_b[arm] = {"previously_successful_starts": len(prior), "newly_failing": newly, "per_start": rise}
    cost = {}
    for arm in SAMPLED_ARMS:
        coll = [s for s in starts if s not in DRAW_IDS]
        gw = [float(_seat_equal(sel(s, "G"), lambda r: r["result"] == "win")) for s in coll if sel(s, "G")]
        sw = [float(_seat_equal(sel(s, arm), lambda r: r["result"] == "win")) for s in coll if sel(s, arm)]
        gf = [r["frames"] for s in coll for r in sel(s, "G")]
        sf = [r["frames"] for s in coll for r in sel(s, arm)]
        cost[arm] = {"mean_win_rate_collateral_greedy": statistics.mean(gw) if gw else None,
                     "mean_win_rate_collateral_sampled": statistics.mean(sw) if sw else None,
                     "mean_frames_greedy": statistics.mean(gf) if gf else None,
                     "mean_frames_sampled": statistics.mean(sf) if sf else None,
                     "sampled_losses": sum(1 for r in mains if r["arm"] == arm and _is_loss(r)),
                     "sampled_aborted": sum(1 for r in mains if r["arm"] == arm and r["result"] == "aborted")}
    return {"label": POSTHOC, "decision": DECISION, "cells": cells,
            "criterion_a": {"per_start": crit_a, "starts_passing": passes,
                            "met": {arm: passes[arm] >= 3 for arm in SAMPLED_ARMS},
                            "primary_arm": PRIMARY},
            "criterion_b": crit_b, "competitive_cost": cost, "f3": F3_TEXT,
            "wording": "Reported as observed, per start and per seat. No recommendation; greedy stays the "
                       "shipped default; not evidence of strength; not evidence for H7."}


def format_report(rep: dict) -> str:
    L = [rep["label"], rep["wording"], ""]
    for s, seats in rep["cells"].items():
        for seat, arms in seats.items():
            L.append(f"{s} seat {seat}: " + "  ".join(
                f"{a} W{c['wdl']['W']}/D{c['wdl']['D']}/L{c['wdl']['L']}(n{c['wdl']['n']})" for a, c in arms.items()))
    L.append("")
    a = rep["criterion_a"]
    for s, e in a["per_start"].items():
        L.append(f"(a) {s}: greedy draw {e['greedy_draw_rate']}; " + "; ".join(
            f"{arm} draw {e[arm]['draw_rate'] if e[arm]['draw_rate'] is None else round(e[arm]['draw_rate'], 3)} "
        f"pass={e[arm]['pass']}" for arm in SAMPLED_ARMS))
    L.append(f"(a) starts passing: {a['starts_passing']} (need 3 of 4); met: {a['met']} (primary {a['primary_arm']})")
    for arm, b in rep["criterion_b"].items():
        L.append(f"(b) {arm}: newly failing starts {b['newly_failing']} of {b['previously_successful_starts']} previously successful")
    L.append(f"cost: {json.dumps(rep['competitive_cost'])}")
    L.append(rep["f3"])
    return "\n".join(L)


# ------------------------------------------------------------------ verify
def _fresh_digest(weights, sha, gids, max_frames, hashseed, workers: int = 1) -> dict:
    """Digest `gids` in fresh interpreter processes (PYTHONHASHSEED set), `workers` chunks concurrently."""
    chunks = [gids[i::workers] for i in range(workers) if gids[i::workers]]
    procs = []
    for ch in chunks:
        f = tempfile.NamedTemporaryFile("w", suffix=".gids", delete=False)
        f.write("\n".join(ch))
        f.close()
        cmd = [gvs.PYTHON_FRESH, "-m", "evaluation.greedy_vs_sampled_xf", "digest", "--weights", str(weights),
               "--sha256", sha, "--gids-file", f.name]
        if max_frames:
            cmd += ["--max-frames", str(max_frames)]
        procs.append((f.name, subprocess.Popen(cmd, cwd=ROOT, env={**os.environ, "PYTHONHASHSEED": str(hashseed)},
                                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)))
    out: dict = {}
    for name, p in procs:
        so, se = p.communicate()
        os.unlink(name)
        if p.returncode != 0:
            raise RuntimeError(f"fresh process failed: {se[-400:]}")
        out.update(json.loads(so.strip().splitlines()[-1]))
    return out


_RECORDED = ("result", "reason", "status", "fallbacks", "sampler_fallbacks", "policy_errors")


def _verify_one(gid):
    """In a pool worker: rerun the game (plain, no probe), return what is compared, and replay the
    recorded decisions without the policy (`runner_replay`)."""
    g = _W["lookup"][gid]
    again = play_game(g, _W["net"], sha=_W["sha"], max_frames=_W["mf"], instrument=False, keep_result=True)
    nopol_ok = not (again["result"] == "aborted" and again["status"] != "aborted:max_frames")
    replayed = None
    if nopol_ok:
        replayed = digest(runner_replay(episode_factory_for(g.cond), again["_result"]))
    return gid, {"state_hash": again["state_hash"], "trace_sha": again["trace_sha"],
                 "recorded": {k: again.get(k) for k in _RECORDED}, "replayed": replayed, "nopol_ok": nopol_ok}


def verify_replay_set(weights, sha: str, rows, max_frames=None, fresh_process: bool = True, workers: int = 1,
                      require_complete: bool = True) -> dict:
    """Rerun (in pool workers of this code; `workers=1` runs in this process) with the F3 recorded-outcome
    check and replay without the policy, plus two fresh-process digests (PYTHONHASHSEED 1 and 2). The
    three passes run concurrently. Departure from TR-X, disclosed: the rerun pass is a pool of worker
    processes, not the run's own process. A skipped item is not a pass."""
    net, sha = gvs.load_checkpoint(weights, sha)
    lookup = games_lookup()
    members = replay_set(rows)
    wrong = sorted(r["game_id"] for r in members if r.get("weights_sha256") != sha)
    unknown = sorted(r["game_id"] for r in members if r["game_id"] not in lookup)
    items = {"rows_checkpoint": {"passed": not wrong and not unknown, "mismatches": wrong, "unknown": unknown}}
    planned = {g.gid for g in plan_games()}
    have = {r["game_id"] for r in rows}
    items["rows_complete"] = {"passed": planned <= have or not require_complete, "required": require_complete, "planned": len(planned), "have": len(have & planned),
                              "missing_sample": sorted(planned - have)[:10]}
    members = [r for r in members if r["game_id"] in lookup]
    by_gid = {r["game_id"]: r for r in members}
    want = {gid: [r["state_hash"], r["trace_sha"]] for gid, r in by_gid.items()}
    gids = sorted(want)
    pending = []
    if fresh_process and want:
        tp = ThreadPool(2)
        pending = [tp.apply_async(_fresh_digest, (weights, sha, gids, max_frames, hs, max(1, workers // 3)))
                   for hs in (1, 2)]
    if workers <= 1:
        _W.update(net=net, sha=sha, mf=max_frames, lookup=lookup)
        got = dict(_verify_one(g) for g in gids)
    else:
        with mp.get_context("spawn").Pool(max(1, workers // 3), _init_worker,
                                          (str(weights), sha, max_frames)) as pool:
            got = dict(pool.imap_unordered(_verify_one, gids, chunksize=4))
    bad_same = [g for g in gids if [got[g]["state_hash"], got[g]["trace_sha"]] != want[g]]
    bad_rec = [g for g in gids if any(got[g]["recorded"][k] != by_gid[g].get(k) for k in _RECORDED)]
    bad_nopol = [g for g in gids if not got[g]["nopol_ok"] or got[g]["replayed"] != by_gid[g]["state_hash"]]
    items["rerun"] = {"passed": not bad_same, "mismatches": bad_same}
    items["recorded_outcome"] = {"passed": not bad_rec, "mismatches": bad_rec, "fields": list(_RECORDED)}
    items["replay_without_policy"] = {"passed": not bad_nopol, "mismatches": bad_nopol}
    if pending:
        try:
            d = [p.get() for p in pending]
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
            "verified_game_ids": gids, "max_frames": max_frames, "python": platform.python_version(),
            "platform": platform.platform(), "machine": platform.machine(),
            "scope": "reproducibility verified on this platform and Python build only (M4-FA note 3)",
            "f3": F3_TEXT}


# ------------------------------------------------------------------ gate
def replay_gate(weights, sha: str, conds, seeds=REPLAY_SEEDS, max_frames=None, fresh_process=True) -> dict:
    """The TR-X section 5 items on a small slice of XF conditions (3 arms x seeds): same process,
    two fresh processes, greedy path equals `make_rl_rival(sampling=None)`, replay without the policy,
    sampler liveness, stream independence, and (new) instrumentation changes no trace."""
    net, sha = gvs.load_checkpoint(weights, sha)
    games = [Game(c, arm, s) for c in conds for arm in ARMS for s in seeds]
    lookup_ok = {g.gid for g in plan_games()}
    games = [g for g in games if g.gid in lookup_ok] or games
    t0 = time.perf_counter()
    first = {g.gid: play_game(g, net, sha=sha, max_frames=max_frames, keep_result=True) for g in games}
    wall = time.perf_counter() - t0
    items: dict = {}
    again = {g.gid: play_game(g, net, sha=sha, max_frames=max_frames, instrument=False) for g in games}
    bad = [k for k in first if (first[k]["state_hash"], first[k]["trace_sha"]) != (again[k]["state_hash"], again[k]["trace_sha"])]
    items["same_process"] = {"passed": not bad, "mismatches": bad,
                             "note": "instrumented first run versus plain rerun: equal hashes, so the "
                                     "instrumentation also changes no trace"}
    if fresh_process:
        try:
            want = {k: [v["state_hash"], v["trace_sha"]] for k, v in first.items()}
            d = [_fresh_digest(weights, sha, sorted(want), max_frames, hs) for hs in (1, 2)]
            ok = d[0] == d[1] == want
            items["fresh_processes"] = {"passed": ok, "pythonhashseeds": [1, 2]}
        except Exception as exc:
            items["fresh_processes"] = {"passed": False, "error": f"{type(exc).__name__}: {exc}"}
    else:
        items["fresh_processes"] = {"passed": None, "skipped": "fresh_process=False"}
    gpath = [g for g in games if g.arm == "G"]
    diffs = []
    for g in gpath:
        ctrl_alt = play_game_with(g, net, sha, max_frames,
                                  lambda n, s: make_rl_rival(weights, s, name=f"ppo-{s[:8]}", sampling=None))
        if (ctrl_alt["state_hash"], ctrl_alt["trace_sha"]) != (first[g.gid]["state_hash"], first[g.gid]["trace_sha"]):
            diffs.append(g.gid)
    items["greedy_path"] = {"passed": not diffs, "mismatches": diffs}
    nodiff = []
    for g in games:
        r = first[g.gid]
        if r["result"] == "aborted" and r["status"] != "aborted:max_frames":
            nodiff.append(g.gid)
        elif digest(runner_replay(episode_factory_for(g.cond), r["_result"])) != r["state_hash"]:
            nodiff.append(g.gid)
    items["replay_without_policy"] = {"passed": not nodiff, "mismatches": nodiff}
    changed = any(len({first[Game(c, arm, s).gid]["trace_sha"] for s in seeds}) > 1
                  for c in conds for arm in SAMPLED_ARMS if Game(c, arm, seeds[0]).gid in first and len(seeds) > 1)
    items["liveness"] = {"passed": changed or len(seeds) < 2, "different_seeds_differ": changed}
    solo, both, other = SeededSampler(1.0, "A"), SeededSampler(1.0, "A"), SeededSampler(1.0, "B")
    for x in (solo, both, other):
        x.reset(FRESH_SEEDS[0])
    msk = [True] * 9
    a_solo, a_both = [], []
    for i in range(60):
        a_solo.append(solo.act(gvs._StubNet_at(i), None, msk))
        other.act(gvs._StubNet_at(i + 1000), None, msk)
        a_both.append(both.act(gvs._StubNet_at(i), None, msk))
    items["stream_independence"] = {"passed": a_solo == a_both}
    failed = [k for k, v in items.items() if v["passed"] is False]
    skipped = [k for k, v in items.items() if v["passed"] is None]
    return {"passed": not failed and not skipped, "failed": failed, "skipped": skipped, "items": items,
            "slice": {"games": len(games), "conditions": [c.cid for c in conds], "seeds": list(seeds),
                      "arms": list(ARMS), "max_frames": max_frames},
            "per_game_s": wall / len(games) if games else None, "weights_sha256": sha,
            "python": platform.python_version(), "platform": platform.platform(), "machine": platform.machine(),
            "scope": "reproducibility verified on this platform and Python build only (M4-FA note 3)"}


def play_game_with(game: Game, net, sha, max_frames, subject_factory) -> dict:
    """The greedy-path check: the subject is built by the shipped constructor."""
    c, seat = game.cond, game.cond.subject
    other = "B" if seat == "A" else "A"
    ctrl = subject_factory(net, sha)
    res = VersusRunner(episode_factory_for(c), {seat: ctrl, other: make_baseline(gvs.OPPONENT)},
                       decision_every=EVERY, limits=VersusLimits(max_frames=max_frames)).run(game.seed)
    return {"state_hash": res["final_snapshot_sha256"], "trace_sha": gvs._trace_sha(res)}


# ------------------------------------------------------------------ timed slice
SLICE_STRIDE = 5
SLICE_SEED_OFFSET = 1000        # slice seeds 41000+: the experiment's fresh seeds are never played here


def slice_plan() -> list[Game]:
    """Every 5th game of the real plan, outcome-blind, so the slice has the real class mix; seeds are
    shifted by 1,000 so no game of the experiment itself is played or looked at. The results are
    timing material only and are discarded (never reported as data)."""
    out = [Game(g.cond, g.arm, g.seed + SLICE_SEED_OFFSET, g.kind) for i, g in enumerate(plan_games())
           if i % SLICE_STRIDE == 0]
    clash = {g.seed for g in out} & set(FRESH_SEEDS)
    if clash:
        raise RefusedError("slice seeds overlap the experiment's fresh seeds")
    check_fresh_seeds(sorted({g.seed for g in out}) + [])  # also clear of every earlier range
    return out


def timed_slice(weights, sha: str, out_dir, workers: int = 8) -> dict:
    """Play the slice with `workers` processes and scale by SLICE_STRIDE. The wall time is measured
    under whatever load the machine has (recorded); per-class CPU seconds (process time) are recorded
    too. Nothing here reads outcomes except the non-win shares needed to size the replay set."""
    out_dir = Path(out_dir)
    gvs.refuse_h7_path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    games = slice_plan()
    path = out_dir / "rows-slice.jsonl"
    path.unlink(missing_ok=True)
    t0, load0 = time.perf_counter(), os.getloadavg()
    rows = run_games(games, weights, sha, path, workers=workers)
    wall = time.perf_counter() - t0
    cpu_sum = sum(r["cpu_s"] for r in rows)
    costs, cpu_costs = class_costs(rows), class_costs(rows, "cpu_s")
    sampled = [r for r in rows if r["arm"] != "G"]
    dr = [r for r in sampled if r["table"] == TABLE_DRAW]
    co = [r for r in sampled if r["table"] == TABLE_COLL]
    nonwin = lambda rs: sum(1 for r in rs if r["result"] != "win") / len(rs)
    rates = {"nonwin_share_draw_starts": nonwin(dr), "nonwin_share_collateral": nonwin(co),
             "source": f"slice (shifted seeds): {len(dr)} sampled draw-start and {len(co)} collateral games"}
    eff = cpu_sum / wall
    proj = project_runtime(cpu_costs, rates, workers, eff)
    proj["play_s_from_slice_wall"] = wall * SLICE_STRIDE      # direct, includes one pool start-up x stride
    proj["projected_s_from_slice_wall"] = wall * SLICE_STRIDE + proj["verify_s"]
    return {"slice_games": len(rows), "stride": SLICE_STRIDE, "workers": workers, "slice_wall_s": wall,
            "slice_cpu_s": cpu_sum, "effective_parallelism": eff, "load_average_before": list(load0),
            "load_average_after": list(os.getloadavg()),
            "wall_cost_by_class": costs, "cpu_cost_by_class": cpu_costs, "rates": rates,
            "projection": proj, "projection_ideal_parallelism": project_runtime(cpu_costs, rates, workers, float(workers))}


# ------------------------------------------------------------------ command line
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="TR-XF focused greedy-versus-sampled follow-up (#210)")
    sub = p.add_subparsers(dest="cmd", required=True)
    default_out = str(ROOT / "evaluation" / "runs" / "greedy-vs-sampled-xf")

    def common(q, weights=True):
        q.add_argument("--opponent", default=gvs.OPPONENT_LABEL)
        if weights:
            q.add_argument("--weights", required=True)
            q.add_argument("--sha256", required=True)
        q.add_argument("--out", default=default_out)
    sub.add_parser("plan").add_argument("--opponent", default=gvs.OPPONENT_LABEL)
    s = sub.add_parser("slice")
    common(s)
    s.add_argument("--workers", type=int, default=1)
    g = sub.add_parser("gate")
    common(g)
    g.add_argument("--conditions", type=int, default=2)
    g.add_argument("--max-frames", type=int, default=None)
    r = sub.add_parser("run")
    common(r)
    r.add_argument("--workers", type=int, default=1)
    v = sub.add_parser("verify")
    common(v)
    v.add_argument("--workers", type=int, default=1)
    v.add_argument("--no-fresh-process", action="store_true")
    v.add_argument("--slice-rows", default=None, help="verify a timing slice's rows (timing only)")
    rp = sub.add_parser("report")
    rp.add_argument("--out", default=default_out)
    rp.add_argument("--opponent", default=gvs.OPPONENT_LABEL)
    d = sub.add_parser("digest")
    d.add_argument("--weights", required=True)
    d.add_argument("--sha256", required=True)
    d.add_argument("--gids-file", required=True)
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
        gvs.check_opponent(getattr(a, "opponent", gvs.OPPONENT_LABEL))
    if hasattr(a, "out"):
        gvs.refuse_h7_path(a.out)
    check_fresh_seeds()
    if a.cmd == "plan":
        print(json.dumps({"counts": game_counts(), "seeds": check_fresh_seeds()}, indent=1))
        return 0
    if a.cmd == "digest":
        net, sha = gvs.load_checkpoint(a.weights, a.sha256)
        lk = games_lookup()
        out = {}
        for gid in Path(a.gids_file).read_text().split():
            r = play_game(lk[gid], net, sha=sha, max_frames=a.max_frames, instrument=False)
            out[gid] = [r["state_hash"], r["trace_sha"]]
        print(json.dumps(out))
        return 0
    out = Path(a.out)
    if a.cmd == "slice":
        res = timed_slice(a.weights, a.sha256, out, a.workers)
        (out / "slice.json").write_text(json.dumps(res, indent=1))
        print(json.dumps(res, indent=1))
        return 0
    if a.cmd == "gate":
        conds = sorted(conditions(), key=lambda c: c.cid)
        pick = [c for c in conds if c.table == TABLE_DRAW][:a.conditions] + \
               [c for c in conds if c.table == TABLE_COLL][:a.conditions]
        gate = replay_gate(a.weights, a.sha256, pick, max_frames=a.max_frames)
        out.mkdir(parents=True, exist_ok=True)
        (out / "gate.json").write_text(json.dumps(gate, indent=1))
        print(json.dumps({k: gate[k] for k in ("passed", "failed", "skipped", "per_game_s")}))
        return 0 if gate["passed"] else 1
    if a.cmd == "run":
        net, sha = gvs.load_checkpoint(a.weights, a.sha256)
        gf = out / "gate.json"
        gate = json.loads(gf.read_text()) if gf.exists() else None
        if not gate or not gate.get("passed") or gate.get("weights_sha256") != sha:
            raise RefusedError("run the replay gate first (a passed gate.json for these weights)")
        sf = out / "slice.json"
        if not sf.exists():
            raise RefusedError("run `slice` first: the projection must come from a timed slice")
        proj = json.loads(sf.read_text())["projection"]
        print(f"projected {proj['projected_s']:.0f} s (budget {BUDGET_S:.0f} s)")
        if proj["projected_s"] > BUDGET_S:
            raise RefusedError("projected runtime exceeds the 600 s cap (#210); stop and report")
        out.mkdir(parents=True, exist_ok=True)
        (out / "header.json").write_text(json.dumps({**gvs.make_header(a.weights, sha), "decision": DECISION,
                                                     "seeds": [FRESH_SEEDS[0], FRESH_SEEDS[-1]],
                                                     "game_counts": game_counts(),
                                                     "seed_check": check_fresh_seeds()}, indent=1))
        t0 = time.perf_counter()
        rows = run_games(plan_games(), a.weights, sha, out / "rows.jsonl", workers=a.workers)
        wall = time.perf_counter() - t0
        (out / "cost.json").write_text(json.dumps({"games": len(rows), "wall_s": wall, "workers": a.workers}))
        print(f"{len(rows)} games in {wall:.1f} s")
        return 0
    if a.cmd == "verify":
        rows = gvs.load_rows(Path(a.slice_rows) if a.slice_rows else out / "rows.jsonl")
        if not rows:
            raise RefusedError("no result rows to verify")
        t0 = time.perf_counter()
        full = verify_replay_set(a.weights, a.sha256, rows, None, not a.no_fresh_process, a.workers,
                                 require_complete=not a.slice_rows)
        if a.slice_rows:
            print(json.dumps({"timing_only": True, "wall_s": time.perf_counter() - t0, "n_replayed": full["n_replayed"],
                              "passed": full["passed"], "failed": full["failed"]}))
            return 0 if full["passed"] else 1
        full["wall_s"] = time.perf_counter() - t0
        (out / "replay-full.json").write_text(json.dumps(full, indent=1))
        print(json.dumps({k: full[k] for k in ("passed", "failed", "skipped", "n_replayed", "wall_s")}))
        return 0 if full["passed"] else 1
    if a.cmd == "report":
        rows = gvs.load_rows(out / "rows.jsonl")
        ff = out / "replay-full.json"
        full = json.loads(ff.read_text()) if ff.exists() else None
        if not full or not full.get("passed"):
            raise RefusedError("replay not verified: sampled rows are not read without a passing replay-full.json")
        rep = build_report(rows)
        (out / "report.json").write_text(json.dumps(rep, indent=1, default=str))
        (out / "report.txt").write_text(format_report(rep) + "\n")
        print(format_report(rep))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
