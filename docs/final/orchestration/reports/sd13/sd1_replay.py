"""SD-1: deterministic replay diagnosis of the scroll-run-2 checkpoint (greedy, as shipped).

Development scenarios only: the 64 distinct training/tuning combos against baseline-4,
baseline-disguise and baseline-weapon, the V7 validation duels (tuning split) against baseline-4, and a
self-play PROXY (the checkpoint against itself; the run's lagged snapshot opponents were not saved, so the
logged self-play games cannot be re-created). No training, no sampling, no H7, no held-out file. The
checkpoint is read-only; its SHA-256 is checked before use.

    # all games, derived data
    python docs/final/orchestration/reports/sd1/sd1_replay.py all OUT_DIR
    # one game, per-decision trace, optional frame range
    python docs/final/orchestration/reports/sd1/sd1_replay.py one CONDITION_ID [FROM_FRAME TO_FRAME]

Run from the repository root of a checkout of experiment/scroll (03ead03). Analysis-side wrappers only
record what the policy computes; they never change an answer (the final-state hashes of the 80
baseline-4 games are compared with TR-1A's `dev_compare_results.json` by `check_vs_tr1a.py`).
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import time
import warnings
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))

from agents.disguise_baseline import make_disguise_baseline  # noqa: E402
from agents.macros import MacroController  # noqa: E402
from agents.rl.encoder import MACRO_SLOTS  # noqa: E402
from agents.rl.policy import MACRO_EVERY, Net, PolicyMacro, file_sha256, load_net  # noqa: E402
from agents.versus_baseline import make_baseline  # noqa: E402
from agents.weapon_baseline import make_weapon_baseline  # noqa: E402
from evaluation.spec import episode_factory, load_scenario_file  # noqa: E402
from pop import arena  # noqa: E402
from pop.versus import VersusEpisode  # noqa: E402
from pop.versus_runner import VersusRunner, digest  # noqa: E402
from pop.window import build_world  # noqa: E402
from tools.rl import env  # noqa: E402

RUN2 = Path("/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json")
RUN2_SHA = "a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45"
SEED = 10_000                     # the seed TR-1A's dev_compare used (same trace hashes)
EVERY = 6
TAIL = 600                        # frames: the "end of game" window used for stalemate classification
WORLD = build_world(arena.situation("A").links)
OPPS = {"b4": make_baseline, "dis": make_disguise_baseline, "wpn": make_weapon_baseline}


# ----------------------------------------------------------------------------- recording wrappers
class RecNet(Net):
    """Same greedy argmax as Net.act; also remembers the logits, mask and choice."""

    def __init__(self, net: Net):
        super().__init__(net.sizes, net.layers)
        self.last = None

    def act(self, x, mask) -> int:
        z = self.logits(x)
        best, best_v = -1, None
        for i, ok in enumerate(mask):
            if ok and (best_v is None or z[i] > best_v):
                best, best_v = i, z[i]
        a = best if best >= 0 else MACRO_SLOTS.index("WAIT")
        self.last = (z, list(mask), a)
        return a


class RecPolicy(PolicyMacro):
    """PolicyMacro that records one row per runner decision (the seat's own observation only)."""

    def __init__(self, net: Net, clock: dict):
        super().__init__(RecNet(net), MACRO_EVERY, EVERY)
        self.clock, self.rows = clock, []

    def choose(self, obs, legal, status):
        n0 = len(self.picks)
        out = super().choose(obs, legal, status)
        me = obs["me"]
        live = [f for f in obs["figures"] if f["posture"] not in ("downed", "dead")]
        row = {"f": self.clock["f"], "rv": int(any(f["kind"] == "rival" for f in obs["figures"])),
               "live": len(live), "downed": sum(f["posture"] == "downed" for f in obs["figures"]),
               "nleg": len(legal), "sm": status["macro"], "ss": status["state"], "sr": status["reason"],
               "dis": int(bool(me["disguised"])), "armed": int(bool(me["armed"])), "hp": me["hp"],
               "swords_seen": len(obs.get("swords", [])), "out": out if isinstance(out, str) else out[0]}
        if len(self.picks) > n0:
            z, mask, a = self.net.last
            m = max(v for v, ok in zip(z, mask) if ok)
            ex = [math.exp(v - m) if ok else 0.0 for v, ok in zip(z, mask)]
            s = sum(ex)
            p = [e / s for e in ex]
            srt = sorted(p, reverse=True)
            row["pick"] = {"a": MACRO_SLOTS[a], "mask": [int(b) for b in mask], "p": [round(v, 4) for v in p],
                           "ent": -sum(v * math.log(v) for v in p if v > 0), "ptop": srt[0],
                           "margin": srt[0] - srt[1], "nallowed": sum(mask)}
        self.rows.append(row)
        return out


# ----------------------------------------------------------------------------- conditions
def plan():
    conds = []
    train = [(env.TUNING_STARTS[p], seat, first, p) for (p, seat, first) in dict.fromkeys(env.COMBOS)]
    train += [(env.TRAIN_STARTS[p], seat, first, p) for (p, seat, first) in
              dict.fromkeys(env.TRAIN_COMBOS) if p >= len(env.TUNING_STARTS)]
    for starts, seat, first, p in train:
        sid = f"p{p:02d}{'f' if first else 'l'}"
        for opp in ("b4", "dis", "wpn"):
            conds.append({"id": f"T:{sid}:{seat}:{opp}", "set": "train", "opp": opp, "seat": seat,
                          "start_label": f"{starts[0]}|{starts[1]}|first={first}", "pair": p,
                          "pair_id": env.TRAIN_IDS[p], "kind": env.TRAIN_KINDS[p], "starts": starts, "first": first})
    sc = load_scenario_file(ROOT / "evaluation/scenarios/validation_b.json")["V7"]
    for st in sc.starts:
        for seat in ("A", "B"):
            conds.append({"id": f"V:{st.id}:{seat}:b4", "set": "V7", "opp": "b4", "seat": seat,
                          "start_label": st.id, "start": st.id})
    done = set()
    for starts, seat, first, p in train:
        if (p, first) in done:
            continue
        done.add((p, first))
        conds.append({"id": f"S:p{p:02d}{'f' if first else 'l'}:A:self", "set": "selfplay", "opp": "self",
                      "seat": "A", "start_label": f"{starts[0]}|{starts[1]}|first={first}", "pair": p,
                      "pair_id": env.TRAIN_IDS[p], "kind": env.TRAIN_KINDS[p], "starts": starts, "first": first})
    for st in sc.starts:
        conds.append({"id": f"S:{st.id}:A:self", "set": "V7", "opp": "self", "seat": "A",
                      "start_label": st.id, "start": st.id})
    return conds, sc


def factory_for(c, sc):
    if c["set"] == "V7":
        return episode_factory(sc, c["start"])
    a, b = c["starts"]
    mine, theirs = (a, b) if c["first"] else (b, a)
    other = "B" if c["seat"] == "A" else "A"
    place = {c["seat"]: mine, other: theirs}
    return lambda: VersusEpisode(arena.situation("A"), place, 0, 3600, arena.GUARD_POSTS)


# ----------------------------------------------------------------------------- one game
def world_xy(kid):
    w = WORLD.to_world((kid["room"], kid["row"], kid["col"]))
    return (None, None) if w is None else w        # (world x = column, world y = row)


def play(c, sc, base_net):
    clock = {"f": 0}
    samples = []                                   # one per runner decision (every EVERY frames), true state

    def on_frame(frame, view):
        clock["f"] = frame
        if frame % EVERY:
            return
        s = view.snapshot()
        rec = {"f": frame}
        for seat in ("A", "B"):
            r = s["rivals"][seat]
            k = r["kid"]
            wr, wc = world_xy(k)
            # (world x (column), world y (row), room, hp, sword, disguised, knocked_down, posture, facing)
            rec[seat] = (wr, wc, k["room"], k["hp"], r["sword"], int(bool(s["disguised"][seat])),
                         int(r["knocked_down"] > 0), k["posture"], k["facing"])
        rec["floor_swords"] = len(s["swords"])
        rec["flying"] = len(s["flying"])
        samples.append(rec)

    seat = c["seat"]
    other = "B" if seat == "A" else "A"
    pols, ctrls = {}, {}
    for s_ in [seat] + ([other] if c["opp"] == "self" else []):
        pol = RecPolicy(base_net, clock)
        pols[s_] = pol
        ctrls[s_] = MacroController(pol, name="ppo-" + RUN2_SHA[:8], kind="policy", decision_every=EVERY, macro_every=1)
    if c["opp"] != "self":
        ctrls[other] = OPPS[c["opp"]]()
    runner = VersusRunner(factory_for(c, sc), ctrls, decision_every=EVERY, copy_mode="json", threaded=False,
                          on_frame=on_frame, clock=lambda: 0.0)
    res = runner.run(SEED)
    return res, pols, ctrls, samples


def result_of(reason, seat):
    if reason and reason.startswith("won:"):
        return "win" if reason.endswith(seat) else "loss"
    return "draw"


def trace_hash(res):
    return digest({s: [(r["frame"], r["input"]) for r in res["traces"][s]] for s in ("A", "B")})


# ----------------------------------------------------------------------------- metrics
def periodicity(seq, window, pmax):
    """Best period p (2..pmax) and the share of the last `window` items equal to the item p earlier."""
    seq = list(seq)[-(window + pmax):]
    n = len(seq)
    if n < 12:
        return None, 0.0
    best = (None, 0.0)
    for p in range(2, min(pmax, n // 2) + 1):
        lo = max(p, n - window)
        pairs = [(seq[i], seq[i - p]) for i in range(lo, n)]
        share = sum(a == b for a, b in pairs) / len(pairs)
        if share > best[1] + 1e-9:
            best = (p, share)
    return best


def analyse_seat(seat, rows, samples, res, ppo: bool):
    frames = res["frames"]
    tail_from = max(0, frames - TAIL)
    inputs = [(r["frame"], r["input"]) for r in res["traces"][seat]]
    cnt = Counter(i for _, i in inputs)
    tin = Counter(i for f, i in inputs if f >= tail_from)
    out = {"inputs": dict(cnt), "inputs_tail": dict(tin), "decisions": len(inputs),
           "wait_share": cnt["WAIT"] / max(1, len(inputs)),
           "wait_share_tail": tin["WAIT"] / max(1, sum(tin.values()))}
    pos = [(s[seat][0], s[seat][1]) for s in samples]
    tail_pos = [(s[seat][0], s[seat][1]) for s in samples if s["f"] >= tail_from]
    out["distinct_cells"] = len(set(pos))
    out["distinct_cells_tail"] = len(set(tail_pos))
    run = best = 0
    for a, b in zip(pos, pos[1:]):
        run = run + 1 if a == b else 0
        best = max(best, run)
    out["max_same_cell_run_decisions"] = best
    per, share = periodicity(pos, 100, 40)
    out["cell_period"], out["cell_period_match"] = per, round(share, 3)
    sw = [s[seat][4] for s in samples]
    out["unarmed_share"] = sum(x == "none" for x in sw) / max(1, len(sw))
    out["sword_events"] = {"drawn": sum(1 for a, b in zip(sw, sw[1:]) if a != "drawn" and b == "drawn"),
                           "sheathed": sum(1 for a, b in zip(sw, sw[1:]) if a == "drawn" and b == "sheathed"),
                           "lost": sum(1 for a, b in zip(sw, sw[1:]) if a != "none" and b == "none"),
                           "recovered": sum(1 for a, b in zip(sw, sw[1:]) if a == "none" and b != "none")}
    out["ended_unarmed"] = bool(sw and sw[-1] == "none")
    dis = [s[seat][5] for s in samples]
    out["disguise"] = {"share": sum(dis) / max(1, len(dis)),
                       "gained": sum(1 for a, b in zip(dis, dis[1:]) if not a and b),
                       "lost": sum(1 for a, b in zip(dis, dis[1:]) if a and not b)}
    out["knocked_down_share"] = sum(s[seat][6] for s in samples) / max(1, len(samples))
    hp = [s[seat][3] for s in samples]
    out["hearts_lost"] = sum(max(0, a - b) for a, b in zip(hp, hp[1:]))
    hpt = [s[seat][3] for s in samples if s["f"] >= tail_from]
    out["hearts_lost_tail"] = sum(max(0, a - b) for a, b in zip(hpt, hpt[1:]))
    out["inputs_thrown"] = cnt["THROW"]
    out["inputs_take"] = cnt["TAKE"]
    if ppo:
        sees = [r["rv"] for r in rows]
        fr = [r["f"] for r in rows]
        first = next((f for f, v in zip(fr, sees) if v), None)
        gap = run = 0
        for v in sees:
            run = 0 if v else run + 1
            gap = max(gap, run)
        out["first_sight_frame"] = first
        out["never_sighted"] = first is None
        out["sight_share"] = sum(sees) / max(1, len(sees))
        nt = sum(1 for f in fr if f >= tail_from)
        out["sight_share_tail"] = sum(v for f, v in zip(fr, sees) if f >= tail_from) / max(1, nt)
        out["max_unseen_gap_frames"] = gap * EVERY
        out["legal_zero_share"] = sum(r["nleg"] == 0 for r in rows) / max(1, len(rows))
        out["nolive_share"] = sum(r["live"] == 0 for r in rows) / max(1, len(rows))
        picks = [(r["f"], r["pick"]) for r in rows if "pick" in r]
        out["picks"] = len(picks)
        mc = Counter(p["a"] for _, p in picks)
        out["macro_counts"] = dict(mc)
        out["macro_counts_tail"] = dict(Counter(p["a"] for f, p in picks if f >= tail_from))
        seqs = [p["a"] for _, p in picks]
        per, shr = periodicity(seqs, 40, 8)
        out["pick_period"], out["pick_period_match"] = per, round(shr, 3)
        run = best = 0
        for a, b in zip(seqs, seqs[1:]):
            run = run + 1 if a == b else 0
            best = max(best, run)
        out["max_same_pick_run"] = best + 1 if seqs else 0
        out["mean_entropy"] = sum(p["ent"] for _, p in picks) / max(1, len(picks))
        out["mean_ptop"] = sum(p["ptop"] for _, p in picks) / max(1, len(picks))
        out["picks_ptop_lt_0_9_share"] = sum(p["ptop"] < 0.9 for _, p in picks) / max(1, len(picks))
        tp = [p for f, p in picks if f >= tail_from]
        out["tail_picks"] = len(tp)
        out["tail_ptop_lt_0_9_share"] = (sum(p["ptop"] < 0.9 for p in tp) / len(tp)) if tp else None
        out["tail_mean_ptop"] = (sum(p["ptop"] for p in tp) / len(tp)) if tp else None
        out["macro_failures"] = dict(Counter(f'{r["sm"]}:{r["sr"]}' for r in rows if r["ss"] == "failed"))
        dm = MACRO_SLOTS.index("DISGUISE")
        out["disguise_mask_available_picks"] = sum(1 for _, p in picks if p["mask"][dm])
        out["disguise_picked"] = mc["DISGUISE"]
        out["legal_input_hist"] = dict(Counter(r["nleg"] for r in rows))
        out["only_basic_macros_share"] = sum(1 for _, p in picks if p["nallowed"] <= 4) / max(1, len(picks))
        out["swords_seen_decisions"] = sum(1 for r in rows if r["swords_seen"])
    return out


def tail_geometry(samples, seat, other, frames):
    tail_from = max(0, frames - TAIL)
    ds, same_row, close, n = [], 0, 0, 0
    for s in samples:
        if s["f"] < tail_from:
            continue
        a, b = s[seat], s[other]
        if a[0] is None or b[0] is None:
            continue
        n += 1
        dc, dr = abs(a[0] - b[0]), abs(a[1] - b[1])   # [0]=world x (column), [1]=world y (row)
        ds.append(dc + 4 * dr)
        same_row += dr == 0
        close += dr == 0 and dc <= 3
    return {"n": n, "mean_dist": (sum(ds) / n) if n else None, "min_dist": min(ds) if ds else None,
            "same_row_share": (same_row / n) if n else None, "close_share": (close / n) if n else None}


def classify_nonwin(m, geo, hearts_tail_total):
    """Analysis convention (not a game rule): a coarse label from the last TAIL frames."""
    if m["never_sighted"]:
        return "never_sighted"
    if m["sight_share_tail"] == 0:
        return "unsighted_last_600"
    if hearts_tail_total > 0:
        return "active_exchange_at_timeout"
    if geo["close_share"] and geo["close_share"] >= 0.5:
        return "close_standoff_no_damage"
    if m["sight_share_tail"] >= 0.5:
        return "visible_not_engaged"
    return "intermittent_contact"


def analyse_game(c, res, pols, samples, ctrls=None):
    ctrls = ctrls or {}
    seat = c["seat"]
    other = "B" if seat == "A" else "A"
    reason = res["outcome"]["reason"]
    m = analyse_seat(seat, pols[seat].rows, samples, res, True)
    mo = analyse_seat(other, pols[other].rows if other in pols else [], samples, res, other in pols)
    geo = tail_geometry(samples, seat, other, res["frames"])
    fs = m["first_sight_frame"]

    def path_before(sd, limit):
        cells = [(s[sd][0], s[sd][1]) for s in samples if limit is None or s["f"] <= limit]
        return sum(1 for a, b in zip(cells, cells[1:]) if a != b)

    first = {"first_sight_frame": fs, "my_cell_changes_before": path_before(seat, fs),
             "their_cell_changes_before": path_before(other, fs)}
    if fs is not None:
        s0 = next((s for s in samples if s["f"] == fs), None)
        if s0 and s0[seat][0] is not None and s0[other][0] is not None:
            first["dist_at_sight_cols"] = abs(s0[seat][0] - s0[other][0])
            first["dist_at_sight_rows"] = abs(s0[seat][1] - s0[other][1])
    first["my_rooms_visited"] = len({s[seat][2] for s in samples})
    first["their_rooms_visited"] = len({s[other][2] for s in samples})
    oc = ctrls.get(other)
    olog = getattr(oc, "log", None) if oc is not None and other not in pols else None
    if olog is not None:
        key = lambda e: f'{e["macro"]}:{e["state"]}:{e["reason"]}'
        first["opp_macro_all"] = dict(Counter(key(e) for e in olog).most_common(8))
        first["opp_macro_tail100"] = dict(Counter(key(e) for e in olog[-100:]).most_common(8))
    out = {"id": c["id"], "set": c["set"], "opp": c["opp"], "seat": seat, "start": c["start_label"],
           "pair_id": c.get("pair_id"), "kind": c.get("kind"), "seed": SEED, "result": result_of(reason, seat),
           "reason": reason, "frames": res["frames"], "state_hash": res["final_snapshot_sha256"],
           "trace_hash": trace_hash(res), "policy_errors": pols[seat].errors,
           "fallbacks": res["seats"][seat]["fallbacks"], "first_sight": first, "me": m, "other": mo, "tail_geometry": geo}
    if out["result"] == "draw":
        out["pattern"] = classify_nonwin(m, geo, m["hearts_lost_tail"] + mo["hearts_lost_tail"])
    # consistency of the learner's sight flag with the rule's 4-column same-row range, on true positions
    agree = tot = 0
    byf = {r["f"]: r for r in pols[seat].rows}
    for s in samples:
        a, b, r = s[seat], s[other], byf.get(s["f"])
        if a[0] is None or b[0] is None or r is None:
            continue
        if a[1] == b[1] and abs(a[0] - b[0]) <= 4:
            tot += 1
            agree += r["rv"] == 1
    out["sight_in_range_rows"], out["sight_in_range_visible"] = tot, agree
    if out["result"] != "win":
        ins = {s_: {r["frame"]: r["input"] for r in res["traces"][s_]} for s_ in ("A", "B")}
        rowmap = {r["f"]: r for r in pols[seat].rows}
        tr = []
        for s in samples:
            if s["f"] < max(0, res["frames"] - TAIL):
                continue
            rr = rowmap.get(s["f"], {})
            tr.append([s["f"], s[seat][2], s[seat][0], s[seat][1], s[other][2], s[other][0], s[other][1],
                       s[seat][3], s[other][3], s[seat][4][0], s[other][4][0], ins[seat].get(s["f"]),
                       ins[other].get(s["f"]), rr.get("out"), rr.get("ss"), rr.get("rv"), rr.get("live")])
        out["tail_trace_cols"] = ["frame", "my_room", "my_wx", "my_wy", "their_room", "their_wx", "their_wy",
                                  "my_hp", "their_hp", "my_sword", "their_sword", "my_input", "their_input",
                                  "my_macro", "macro_state", "rival_visible", "live_figures"]
        out["tail_trace"] = tr
    return out


def run_all(out_dir):
    warnings.simplefilter("ignore")
    t0 = time.perf_counter()
    assert file_sha256(RUN2) == RUN2_SHA, "checkpoint hash mismatch"
    base = load_net(RUN2, RUN2_SHA)
    conds, sc = plan()
    games, pool = [], []
    for i, c in enumerate(conds):
        res, pols, ctrls, samples = play(c, sc, base)
        g = analyse_game(c, res, pols, samples, ctrls)
        games.append(g)
        tail_from = max(0, res["frames"] - TAIL)
        for r in pols[c["seat"]].rows:
            if "pick" in r:
                p = r["pick"]
                pool.append((g["result"], c["opp"], int(r["f"] >= tail_from), p["nallowed"], round(p["ptop"], 4),
                             round(p["ent"], 4), round(p["margin"], 4), p["a"], r["live"], r["rv"],
                             p["p"][MACRO_SLOTS.index("SEARCH")], p["p"][MACRO_SLOTS.index("BLEND")],
                             p["p"][MACRO_SLOTS.index("WAIT")], p["p"], r["hp"]))
        if (i + 1) % 40 == 0:
            print(i + 1, "/", len(conds), round(time.perf_counter() - t0, 1), "s", flush=True)
    total = round(time.perf_counter() - t0, 1)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    (out / "sd1_games.json").write_text(json.dumps(
        {"checkpoint_sha256": RUN2_SHA, "seed": SEED, "code_head": head, "total_seconds": total, "games": games},
        separators=(",", ":")))
    (out / "sd1_picks.json").write_text(json.dumps(
        {"cols": ["result", "opp", "in_tail", "nallowed", "ptop", "entropy", "margin", "macro", "live_figures",
                  "rival_visible", "p_search", "p_blend", "p_wait", "p_all", "my_hp"], "macro_slots": list(MACRO_SLOTS), "rows": pool}, separators=(",", ":")))
    print("games", len(games), "seconds", total)


def one(cid, lo=None, hi=None):
    warnings.simplefilter("ignore")
    assert file_sha256(RUN2) == RUN2_SHA
    base = load_net(RUN2, RUN2_SHA)
    conds, sc = plan()
    c = next(x for x in conds if x["id"] == cid)
    res, pols, ctrls, samples = play(c, sc, base)
    g = analyse_game(c, res, pols, samples, ctrls)
    print(json.dumps({k: g[k] for k in ("id", "result", "reason", "frames", "state_hash", "trace_hash", "pattern")
                      if k in g}))
    seat = c["seat"]
    other = "B" if seat == "A" else "A"
    ins = {s_: {r["frame"]: r["input"] for r in res["traces"][s_]} for s_ in ("A", "B")}
    rows = {r["f"]: r for r in pols[seat].rows}
    print("frame mine(room,wx,wy,hp,sword) theirs(room,wx,wy,hp,sword) my_in their_in macro state vis live [pick p_top ent]")
    for s in samples:
        if lo is not None and not (lo <= s["f"] <= hi):
            continue
        r = rows.get(s["f"], {})
        pk = r.get("pick")
        a, b = s[seat], s[other]
        print(s["f"], (a[2], a[0], a[1], a[3], a[4][0]), (b[2], b[0], b[1], b[3], b[4][0]), ins[seat].get(s["f"]),
              ins[other].get(s["f"]), r.get("out"), r.get("ss"), r.get("rv"), r.get("live"),
              (pk["a"], round(pk["ptop"], 3), round(pk["ent"], 3)) if pk else "")


if __name__ == "__main__":
    if sys.argv[1] == "all":
        run_all(sys.argv[2])
    elif len(sys.argv) > 3:
        one(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
    else:
        one(sys.argv[2])
