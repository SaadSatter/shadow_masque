"""PT-6-eval measurement script (Evaluation Specialist, decisions #262, #264.7, #268, #271, #272).

Development starts only (the 80 TR-2 development conditions of `evaluation.tr2_eval`: 64 training combos and
16 V7 duels). It never opens any held-out file, never trains, never calls a paid model. Every row is
labelled with the engine commit, the bot name and the bot version. All results are PROVISIONAL (pre-PT-7).

It reuses `tr2_eval.play_game` unchanged and only (a) adds the spike-aware opponents to its opponent table
and (b) records the final snapshot's per-rival death reason (`rivals[seat]["terminal"]`), which `tr2_eval`
does not keep. The script is run once per engine checkout (historical 254aab7 and the candidate).

    python -m evaluation.pt6_eval tr2  --engine LABEL --bots hist|spk1 --reps K --out FILE
    python -m evaluation.pt6_eval bots --engine LABEL --out FILE
    python -m evaluation.pt6_eval report FILE [FILE ...]
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

from agents.disguise_baseline import make_disguise_baseline
from agents.versus_baseline import make_baseline
from agents.weapon_baseline import make_weapon_baseline
from evaluation import tr2_eval as T
from evaluation.stats import wilson
from pop.versus_runner import VersusLimits, VersusRunner

WEIGHTS = "agents/rl/weights/ppo-scroll-run-3.json"
SHA = "254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab"
HIST = {"b4": ("baseline-4 (versus-baseline)", lambda: make_baseline("opp")),
        "dis": ("baseline-disguise", make_disguise_baseline),
        "wpn": ("baseline-weapon", make_weapon_baseline)}


def spk_table():
    from agents import spike_aware as S
    return {"b4": (S.BASELINE_4, S.make_spike_aware_baseline), "dis": (S.DISGUISE, S.make_spike_aware_disguise),
            "wpn": (S.WEAPON, S.make_spike_aware_weapon)}


def table(bots: str):
    return HIST if bots == "hist" else spk_table()


# --- capture the final snapshot of the last game (tr2_eval keeps only its hash) ------------------------
_LAST = {}


# Stack on whatever T.VersusRunner is now (tr3_criteria wraps the same way), so import order does not matter;
# the marker stops a reload from wrapping twice.
if not any(getattr(c, "_pt6_capture", False) for c in T.VersusRunner.__mro__):
    class _CapturingRunner(T.VersusRunner):
        _pt6_capture = True

        def run(self, seed):
            res = super().run(seed)
            _LAST["snap"] = res["final_snapshot"]
            return res

    T.VersusRunner = _CapturingRunner


def cause(snap, seat):
    t = snap["rivals"][seat]["terminal"]
    return t if t else ("alive" if snap["rivals"][seat]["kid"]["posture"] != "dead" else "dead:unknown")


def ablate_spike_rules():
    """DIAGNOSTIC ONLY (never a result on the candidate): turn off the two PT-6 engine hunks in memory
    (the all-spikes kill and guards springing spikes) to attribute a change to spikes or to something else.
    The files are not edited; the label of every row says `ablated`."""
    from pop.versus import Duel
    Duel._spike_check = lambda self: None
    Duel._guard_near_cells = lambda self: set()


def ablate_downed_push():
    """DIAGNOSTIC ONLY: restore the pre-PT-6 `_hit` (a hit pushes a knocked-down body too)."""
    from pop.versus import INVULNERABLE_FRAMES, Duel

    def _hit(self, r, d, reason):
        if r.invulnerable:
            return
        self.cancel(r.seat)
        r._hurt(1, reason)
        r.invulnerable = INVULNERABLE_FRAMES
        if r.alive:
            self._push(r, d)
    Duel._hit = _hit


def run_tr2(engine, bots, reps, out, ablate=False, ablate_push=False):
    if ablate:
        ablate_spike_rules()
    if ablate_push:
        ablate_downed_push()
    net, sha = T.load_checkpoint(WEIGHTS, SHA)
    tab = table(bots)
    for k, (label, fac) in tab.items():
        T.OPPONENTS[k] = fac
    rows, seen = [], set()
    out = Path(out)
    if out.exists():
        rows = [json.loads(l) for l in out.read_text().splitlines() if l.strip()]
        seen = {r["gid"] for r in rows}
    games = []
    for opp in ("b4", "dis", "wpn"):
        for c in T.conditions():
            games.append(T.Game("pt6", c, opp, "G", T.GREEDY_SEED))
            for s in T.SAMPLED_SEEDS[:reps]:
                games.append(T.Game("pt6", c, opp, "S1", s))
    t0 = time.perf_counter()
    with out.open("a") as fh:
        for g in games:
            if g.gid in seen:
                continue
            r = T.play_game(g, net, sha)
            snap = _LAST["snap"]
            r.update(engine=engine, bot_set=bots, bot_name=tab[g.opp][0],
                     bot_version=("spk1" if bots == "spk1" else "historical"), weights_sha256=SHA,
                     tr2_cause=cause(snap, g.cond.seat), bot_cause=cause(snap, "B" if g.cond.seat == "A" else "A"),
                     fallback_total=sum(r["fallbacks"].values()))
            fh.write(json.dumps(r, sort_keys=True) + "\n")
            fh.flush()
            if time.perf_counter() - t0 > 590:
                print("stopping at the 10-minute cap; rerun to resume", file=sys.stderr)
                return 2
    return 0


def run_bots(engine, out):
    """Bot against bot, one pair per row, on the 80 development conditions (the bot named X sits at cond.seat)."""
    pairs = [("hist", "hist"), ("spk1", "spk1"), ("hist", "spk1"), ("spk1", "hist")]
    mk = {"hist": table("hist")["b4"]}
    try:
        mk["spk1"] = table("spk1")["b4"]
    except ImportError:                      # the historical checkout has no agents/spike_aware.py
        pairs = [("hist", "hist")]
    out = Path(out)
    t0 = time.perf_counter()
    with out.open("a") as fh:
        for x, y in pairs:
            for c in T.conditions():
                seat, other = c.seat, ("B" if c.seat == "A" else "A")
                factory = T._factory(c)
                runner = VersusRunner(factory, {seat: mk[x][1](), other: mk[y][1]()}, decision_every=T.EVERY,
                                      limits=VersusLimits(), copy_mode="json", threaded=False, clock=lambda: 0.0)
                res = runner.run(T.GREEDY_SEED)
                snap = res["final_snapshot"]
                reason = res["outcome"]["reason"]
                fh.write(json.dumps({"engine": engine, "x": x, "y": y, "x_name": mk[x][0], "y_name": mk[y][0],
                                     "cond": c.cid, "start": c.start, "x_seat": seat,
                                     "result": T.result_of(reason, seat), "reason": reason, "frames": res["frames"],
                                     "x_cause": cause(snap, seat), "y_cause": cause(snap, other),
                                     "aborted": res["runner_terminal"] is not None}, sort_keys=True) + "\n")
    print(f"{time.perf_counter() - t0:.1f}s")
    return 0


# --- report -------------------------------------------------------------------------------------------
def wl(rows):
    c = Counter(r["result"] for r in rows)
    n = len(rows)
    lo, hi = wilson(c["win"], n) if n else (0, 0)
    return f"{c['win']}W {c['loss']}L {c['draw']}D {c['aborted']}A of {n}; win {c['win'] / n:.3f} [{lo:.3f},{hi:.3f}]" if n else "n=0"


def deaths(rows):
    me, bot = Counter(r["tr2_cause"] for r in rows), Counter(r["bot_cause"] for r in rows)
    return me, bot


def report(files):
    rows = [json.loads(l) for f in files for l in Path(f).read_text().splitlines() if l.strip()]
    tr2 = [r for r in rows if "tr2_cause" in r]
    cells = defaultdict(list)
    for r in tr2:
        cells[(r["engine"], r["bot_set"])].append(r)
    for (eng, bs), rs in sorted(cells.items()):
        print(f"\n## TR-2 vs {bs} bots on {eng}  (n={len(rs)}, fallbacks {sum(r['fallback_total'] for r in rs)},"
              f" policy_errors {sum(r['policy_errors'] for r in rs)})")
        for arm in ("G", "S1"):
            a = [r for r in rs if r["arm"] == arm]
            print(f"arm {arm}: {wl(a)}")
            for opp in ("b4", "dis", "wpn"):
                o = [r for r in a if r["opp"] == opp]
                me, bot = deaths(o)
                print(f"  {opp:3} {wl(o)} | TR-2 died: {dict(me)} | bot died: {dict(bot)}")
            for seat in ("A", "B"):
                print(f"  seat {seat}: {wl([r for r in a if r['seat'] == seat])}")
            for st in ("train", "V7"):
                print(f"  set {st}: {wl([r for r in a if r['set'] == st])}")
    bots = [r for r in rows if "x_cause" in r]
    cells = defaultdict(list)
    for r in bots:
        cells[(r["engine"], r["x"], r["y"])].append(r)
    for (eng, x, y), rs in sorted(cells.items()):
        c = Counter(r["result"] for r in rs)
        print(f"\n## bots {x} (seat X) vs {y} on {eng}: X {c['win']}W {c['loss']}L {c['draw']}D of {len(rs)};"
              f" X causes {dict(Counter(r['x_cause'] for r in rs))}; Y causes {dict(Counter(r['y_cause'] for r in rs))}")


def _cells(files):
    rows = [json.loads(l) for f in files for l in Path(f).read_text().splitlines() if l.strip()]
    cells = defaultdict(list)
    for r in rows:
        if "tr2_cause" in r:
            cells[(r["engine"], r["bot_set"])].append(r)
    return cells


def detail(files, top=8):
    """Per-start, seat-asymmetry and paired detail. The greedy arm (one deterministic game per condition) is
    the primary table; the sampled arm repeats a condition with seeds and is not independent evidence."""
    cells = _cells(files)
    for key, rs in sorted(cells.items()):
        g = [r for r in rs if r["arm"] == "G"]
        per = defaultdict(list)
        for r in g:
            per[r["start"]].append(r)
        print(f"\n### {key}: greedy arm {len(g)} rows, {len({r['state_hash'] for r in g})} distinct final states, "
              f"{len(per)} (start, order) groups")
        cls = Counter("positive" if sum(x["result"] == "win" for x in v) > sum(x["result"] == "loss" for x in v)
                      else "negative" if sum(x["result"] == "win" for x in v) < sum(x["result"] == "loss" for x in v)
                      else "neutral" for v in per.values())
        print(f"  group classes (wins vs losses over each group's rows): {dict(cls)}")
        worst = sorted(per.items(), key=lambda kv: -sum(x["result"] != "win" for x in kv[1]))[:top]
        for st, v in worst:
            print(f"  {st:6} not-win rows: " + " ".join(f"{x['seat']}/{x['opp']}={x['result'][0]}:{x['tr2_cause'][5:]}"
                                                       for x in v if x["result"] != "win"))
        sp = Counter(r["start"] for r in rs if r["tr2_cause"] == "died:spikes")
        gd = Counter(r["start"] for r in rs if r["tr2_cause"] == "died:guard")
        print("  TR-2 spike deaths, all arms, top groups:", sp.most_common(top), "total", sum(sp.values()))
        print("  TR-2 guard deaths, all arms:", gd.most_common(4), "total", sum(gd.values()))
        seat = Counter()
        for r in rs:
            if r["tr2_cause"] == "died:spikes":
                seat[r["seat"]] += 1
        print("  TR-2 spike deaths by seat (all arms):", dict(seat))
    by = {k: {r["gid"]: r for r in rs} for k, rs in cells.items()}
    for a in sorted(by):
        for b in sorted(by):
            if a >= b:
                continue
            common = [g for g in by[a] if g in by[b] and by[a][g]["arm"] == "G"]
            tr = Counter((by[a][g]["result"], by[b][g]["result"]) for g in common)
            print(f"\npaired greedy rows {a} -> {b}: n={len(common)}: {dict(tr)}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("tr2")
    a.add_argument("--engine", required=True)
    a.add_argument("--bots", choices=("hist", "spk1"), required=True)
    a.add_argument("--reps", type=int, default=3)
    a.add_argument("--ablate-spikes", action="store_true", help="diagnostic: PT-6 spike hunks off in memory")
    a.add_argument("--ablate-downed-push", action="store_true", help="diagnostic: pre-PT-6 _hit in memory")
    a.add_argument("--out", required=True)
    b = sub.add_parser("bots")
    b.add_argument("--engine", required=True)
    b.add_argument("--out", required=True)
    r = sub.add_parser("report")
    r.add_argument("files", nargs="+")
    d = sub.add_parser("detail")
    d.add_argument("files", nargs="+")
    ns = ap.parse_args(argv)
    if ns.cmd == "tr2":
        return run_tr2(ns.engine, ns.bots, ns.reps, ns.out, ns.ablate_spikes, ns.ablate_downed_push)
    if ns.cmd == "bots":
        return run_bots(ns.engine, ns.out)
    (detail if ns.cmd == "detail" else report)(ns.files)
    return 0


if __name__ == "__main__":
    sys.exit(main())
