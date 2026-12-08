"""PT-7-p1-eval measurement script (Evaluation Specialist, decisions #264.7, #270 to #277).

Development starts only (the 80 TR-2 development conditions of `evaluation.tr2_eval`). It never opens any
held-out file, never trains, never calls a paid model. Every row carries the engine label, the bot name and
the bot version. All results are PROVISIONAL (pre guard-combat, PT-7 part 2).

Everything here is observation by a trusted harness: it wraps `Duel.tick`, `Duel._hit` and the duel's rng in
memory to COUNT events. It changes no rule and edits no file. `--variant` builds `pop.versus` from its own
source text with PT-7 part-1 hunks text-reverted in memory (diagnostic only; the label says so).

    python -m evaluation.pt7_p1_eval tr2 --engine LABEL --variant V --bots a,b --reps K --out FILE
    python -m evaluation.pt7_p1_eval report|rolls|combat|perstart|paired FILE [FILE ...]

Variants: none | no-protection | no-roll | no-gate | all-reverted
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

# ---- variant install: must precede every other import of pop.versus ---------------------------------
_P = {}
_P["thrown_rival"] = ("""            if not r.knocked_down and not (
                    r.armed and r.stance == sword["height"] and r.kid.facing == -sword["dir"]):""",
                      """            if not (r.armed and r.stance == sword["height"] and r.kid.facing == -sword["dir"]):""")
_P["thrown_guard"] = ("""            if not g.knocked_down and not (
                    g.armed and g.stance == sword["height"] and g.facing == -sword["dir"]):""",
                      """            if not (g.armed and g.stance == sword["height"] and g.facing == -sword["dir"]):""")
_P["lunge"] = ("""                if other.knocked_down:
                    effects.append(("spent", att, other))            # R-V12 (PT-7 p1): protected
                elif other.armed and facing_me and other.stance == a["height"]:""",
               """                if other.knocked_down:
                    effects.append(("hit", att, other))              # R-V12
                elif other.armed and facing_me and other.stance == a["height"]:""")
_P["kick"] = ("""                if other.knocked_down:
                    effects.append(("spent", att, other))            # R-V12: no re-knockdown
                elif other.armed and facing_me and other.stance == "high":""",
              """                if other.armed and facing_me and other.stance == "high":""")
_P["sweep"] = ("""                if other.knocked_down:
                    effects.append(("spent", att, other))            # R-V12: no re-knockdown
                elif (other.armed and other.stance == "low") or other._airborne:""",
               """                if (other.armed and other.stance == "low") or other._airborne:""")
_P["samefr"] = ("""                if other.knocked_down:
                    continue                    # a same-frame second knockdown is refused (#273 order)
""", "")
_P["roll"] = ("""                    if other.sword == "drawn" and self.rng.randrange(4) == 0:""",
              """                    if kind == "kicked" and other.sword == "drawn":""")
_P["gate"] = ("""                if (isinstance(att, Rival) and other.armed and facing_me and not other.knocked_down
                        and other.stance == a["height"]""",
              """                if (isinstance(att, Rival) and other.armed and facing_me
                        and other.stance == a["height"]""")
VARIANTS = {"none": (), "no-protection": ("thrown_rival", "thrown_guard", "lunge", "kick", "sweep", "samefr"),
            "no-roll": ("roll",), "no-gate": ("gate",),
            "all-reverted": tuple(_P)}


def install_variant(name: str) -> None:
    if name == "none":
        return
    spec = importlib.util.find_spec("pop.versus")
    src = Path(spec.origin).read_text()
    for key in VARIANTS[name]:
        old, new = _P[key]
        if src.count(old) != 1:
            raise SystemExit(f"variant {name}: hunk {key!r} not found exactly once (engine has no such hunk)")
        src = src.replace(old, new)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["pop.versus"] = mod
    exec(compile(src, spec.origin + f"#variant={name}", "exec"), mod.__dict__)


def _early_variant():
    if len(sys.argv) > 1 and sys.argv[1] == "tr2":
        for i, a in enumerate(sys.argv):
            if a == "--variant":
                install_variant(sys.argv[i + 1])


_early_variant()

from evaluation import pt6_eval as P               # noqa: E402
from evaluation import tr2_eval as T               # noqa: E402
from evaluation.stats import wilson                # noqa: E402
import pop.versus as V                             # noqa: E402

WEIGHTS, SHA = P.WEIGHTS, P.SHA


def bot_table():
    from agents import spike_aware as S
    t = {"b4s1": ("baseline-4-spk1", "spk1", S.make_spike_aware_baseline),
         "diss1": ("baseline-disguise-spk1", "spk1", S.make_spike_aware_disguise),
         "wpns1": ("baseline-weapon-spk1", "spk1", S.make_spike_aware_weapon)}
    try:
        from agents.protected_aware import make_protected_aware_weapon as m2
        t["wpns2"] = ("baseline-weapon-spk2", "spk2", m2)
    except ImportError:
        pass
    try:
        from agents.hold_aware import make_hold_aware_weapon as m3
        t["wpns3"] = ("baseline-weapon-spk3", "spk3", m3)
    except ImportError:
        pass
    return t


# ---- in-memory event counters (observation only) ------------------------------------------------------
STATS = {}


def fresh():
    STATS.clear()
    STATS.update(rolls=0, roll_zero=0, roll_seq=[], hits={"A": 0, "B": 0}, attempts={"A": Counter(), "B": Counter()},
                 kd={}, kd_frames={}, hit_reasons=Counter())


_orig_init, _orig_tick, _orig_hit = V.Duel.__init__, V.Duel.tick, V.Duel._hit


def _init(self, *a, **k):
    _orig_init(self, *a, **k)
    inner = self.rng.randrange

    def counting(*args, **kw):
        out = inner(*args, **kw)
        if args == (4,):
            STATS["rolls"] += 1
            STATS["roll_zero"] += out == 0
            STATS["roll_seq"].append(int(out == 0))
        return out
    self.rng.randrange = counting


def _tick(self):
    before = {s: (r.attack is not None, r.knocked_down) for s, r in self.rivals.items()}
    gb = {k: g.knocked_down for k, g in self.guards.items()}
    _orig_tick(self)
    for s, r in self.rivals.items():
        a0, k0 = before[s]
        if r.attack is not None and not a0:
            STATS["attempts"][s][r.attack["kind"]] += 1
        if r.knocked_down > k0 and k0 == 0:
            STATS["kd"][s] = STATS["kd"].get(s, 0) + 1
            STATS["kd_frames"].setdefault(s, []).append(self.frames)
    for k, g in self.guards.items():
        if g.knocked_down > gb[k] and gb[k] == 0:
            key = f"g:{k}"
            STATS["kd"][key] = STATS["kd"].get(key, 0) + 1
            STATS["kd_frames"].setdefault(key, []).append(self.frames)


def _hit(self, r, d, reason):
    if not r.invulnerable:
        STATS["hits"][r.seat] += 1
        STATS["hit_reasons"][reason] += 1
    return _orig_hit(self, r, d, reason)


def install_counters():
    """Wrap the duel with the counting observers (idempotent). Called by the runners, never on import."""
    if V.Duel.__init__ is not _init:
        V.Duel.__init__, V.Duel.tick, V.Duel._hit = _init, _tick, _hit
    fresh()


def kd_summary():
    """Most knockdowns of one body and the shortest gap between two knockdowns of the same body."""
    mx = max(STATS["kd"].values(), default=0)
    gap = None
    for fr in STATS["kd_frames"].values():
        for a, b in zip(fr, fr[1:]):
            gap = b - a if gap is None else min(gap, b - a)
    return mx, gap


def run_tr2(engine, variant, bots, reps, out):
    install_counters()
    net, sha = T.load_checkpoint(WEIGHTS, SHA)
    tab = bot_table()
    for k in bots:
        T.OPPONENTS[k] = tab[k][2]
    out = Path(out)
    seen = set()
    if out.exists():
        seen = {json.loads(l)["gid"] for l in out.read_text().splitlines() if l.strip()}
    games = [T.Game("pt7p1", c, k, "G", T.GREEDY_SEED) for k in bots for c in T.conditions()]
    for k in bots:
        for c in T.conditions():
            games += [T.Game("pt7p1", c, k, "S1", s) for s in T.SAMPLED_SEEDS[:reps]]
    t0 = time.perf_counter()
    with out.open("a") as fh:
        for g in games:
            if g.gid in seen:
                continue
            fresh()
            r = T.play_game(g, net, sha)
            snap = P._LAST["snap"]
            me, ot = g.cond.seat, ("B" if g.cond.seat == "A" else "A")
            mx, gap = kd_summary()
            r.update(engine=engine, variant=variant, bot_key=g.opp, bot_name=tab[g.opp][0],
                     bot_version=tab[g.opp][1], weights_sha256=SHA,
                     tr2_cause=P.cause(snap, me), bot_cause=P.cause(snap, ot),
                     fallback_total=sum(r["fallbacks"].values()),
                     rolls=STATS["rolls"], disarms=STATS["roll_zero"], roll_seq="".join(map(str, STATS["roll_seq"])),
                     hits_on_tr2=STATS["hits"][me], hits_on_bot=STATS["hits"][ot],
                     att_tr2=dict(STATS["attempts"][me]), att_bot=dict(STATS["attempts"][ot]),
                     kd_tr2=STATS["kd"].get(me, 0), kd_bot=STATS["kd"].get(ot, 0),
                     kd_guard=sum(v for k2, v in STATS["kd"].items() if k2.startswith("g:")),
                     kd_max_one_body=mx, kd_min_gap=gap,
                     kd_max_rival=max((v for k2, v in STATS["kd"].items() if not k2.startswith("g:")), default=0),
                     kd_max_guard=max((v for k2, v in STATS["kd"].items() if k2.startswith("g:")), default=0))
            fh.write(json.dumps(r, sort_keys=True) + "\n")
            fh.flush()
            if time.perf_counter() - t0 > 560:
                print("stopping at the cap; rerun to resume", file=sys.stderr)
                return 2
    return 0


def _rows(files):
    return [json.loads(l) for f in files for l in Path(f).read_text().splitlines() if l.strip()]


def wl(rows):
    c = Counter(r["result"] for r in rows)
    n = len(rows)
    if not n:
        return "n=0"
    lo, hi = wilson(c["win"], n)
    return f"{c['win']}W {c['loss']}L {c['draw']}D {c['aborted']}A /{n} {c['win'] / n:.3f} [{lo:.3f},{hi:.3f}]"


def _cells(rows, arm=None):
    cells = defaultdict(list)
    for r in rows:
        if arm is None or r["arm"] == arm:
            cells[(r["engine"], r["variant"], r["bot_name"], r["bot_version"])].append(r)
    return cells


def report(files):
    for key, rs in sorted(_cells(_rows(files)).items()):
        g = [r for r in rs if r["arm"] == "G"]
        s = [r for r in rs if r["arm"] == "S1"]
        sp = sum(r["tr2_cause"] == "died:spikes" for r in g)
        gd = sum(r["tr2_cause"] == "died:guard" for r in g)
        st = sum(r["tr2_cause"] == "died:stabbed" for r in g)
        tu = sum(r["reason"] == "draw:time_up" for r in g)
        bs = sum(r["bot_cause"] == "died:spikes" for r in g)
        print(f"\n{key}\n  G {wl(g)} | TR-2 died spikes {sp} guard {gd} stabbed {st} | time-up draws {tu} |"
              f" bot died spikes {bs}\n  seat A {wl([r for r in g if r['seat'] == 'A'])}"
              f"\n  seat B {wl([r for r in g if r['seat'] == 'B'])}"
              f"\n  fallbacks {sum(r['fallback_total'] for r in rs)} policy_errors {sum(r['policy_errors'] for r in rs)}"
              f" aborted {sum(r['result'] == 'aborted' for r in rs)}")
        if s:
            sg = sum(r["tr2_cause"] == "died:spikes" for r in s)
            print(f"  S1 {wl(s)} | TR-2 died spikes {sg}")


def rolls(files):
    cells = defaultdict(list)
    for r in _rows(files):
        cells[(r["engine"], r["variant"], r["bot_name"], r["bot_version"], r["arm"])].append(r)
    for key, rs in sorted(cells.items()):
        n, ro, di = len(rs), sum(r["rolls"] for r in rs), sum(r["disarms"] for r in rs)
        lo, hi = wilson(di, ro) if ro else (0, 0)
        print(f"{key}: games {n} rolls {ro} ({ro / n:.2f}/game) disarms {di} ({di / n:.2f}/game) "
              f"rate {di / ro if ro else 0:.3f} [{lo:.3f},{hi:.3f}]")


def rolls_unique(files):
    """Rate over DISTINCT (engine seed, roll index) pairs: games that share a seed share the same random
    stream, so repeated games must not count as independent rolls. Games with the same seed AND diverging
    play may still draw the same index at a different moment; the stream value is what is counted."""
    seen = {}
    for r in _rows(files):
        for i, ch in enumerate(r.get("roll_seq", "")):
            seen[(r["engine"], r["variant"], r["seed"], i)] = int(ch)
    by = defaultdict(list)
    for (e, v, sd, i), z in seen.items():
        by[(e, v)].append(z)
    for k, zs in sorted(by.items()):
        lo, hi = wilson(sum(zs), len(zs))
        print(f"{k}: distinct (seed, index) draws {len(zs)} zeros {sum(zs)} rate {sum(zs) / len(zs):.3f} [{lo:.3f},{hi:.3f}]")


def combat(files):
    for key, rs in sorted(_cells(_rows(files)).items()):
        n = len(rs)

        def per(f, kind):
            return round(sum(r[f].get(kind, 0) for r in rs) / n, 2)
        print(f"{key}: n={n} bot att/game lunge {per('att_bot', 'lunge')} sweep {per('att_bot', 'sweep')} "
              f"kick {per('att_bot', 'kick')} | TR-2 att/game lunge {per('att_tr2', 'lunge')} "
              f"sweep {per('att_tr2', 'sweep')} kick {per('att_tr2', 'kick')} | hits on bot "
              f"{sum(r['hits_on_bot'] for r in rs) / n:.2f} on TR-2 {sum(r['hits_on_tr2'] for r in rs) / n:.2f} | "
              f"kd of bot {sum(r['kd_bot'] for r in rs) / n:.2f} of TR-2 {sum(r['kd_tr2'] for r in rs) / n:.2f} "
              f"guards {sum(r['kd_guard'] for r in rs) / n:.2f} | games with >=4 kd of one body "
              f"{sum(r['kd_max_one_body'] >= 4 for r in rs)}, >=8 {sum(r['kd_max_one_body'] >= 8 for r in rs)}, "
              f"max {max(r['kd_max_one_body'] for r in rs)}, min gap "
              f"{min((r['kd_min_gap'] for r in rs if r['kd_min_gap'] is not None), default=None)}")


def perstart(files):
    for key, rs in sorted(_cells(_rows(files), "G").items()):
        notwon = [r for r in rs if r["result"] != "win"]
        print(f"\n{key}: not won {len(notwon)} of {len(rs)}: " + ", ".join(
            f"{r['start']}/{r['seat']}={r['result'][0]}:{r['tr2_cause'][5:] or r['reason']}"
            for r in sorted(notwon, key=lambda r: (r["start"], r["seat"]))))


def paired(files):
    by = defaultdict(dict)
    for r in _rows(files):
        if r["arm"] == "G":
            by[(r["engine"], r["variant"], r["bot_key"])][r["gid"]] = r["result"]
    for a in sorted(by):
        for b in sorted(by):
            if a < b and a[2] == b[2]:
                common = [g for g in by[a] if g in by[b]]
                print(f"{a} -> {b}: n={len(common)} {dict(Counter((by[a][g], by[b][g]) for g in common))}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("tr2")
    a.add_argument("--engine", required=True)
    a.add_argument("--variant", choices=tuple(VARIANTS), default="none")
    a.add_argument("--bots", required=True)
    a.add_argument("--reps", type=int, default=0)
    a.add_argument("--out", required=True)
    for n in ("report", "rolls", "uniq", "combat", "perstart", "paired"):
        sub.add_parser(n).add_argument("files", nargs="+")
    ns = ap.parse_args(argv)
    if ns.cmd == "tr2":
        return run_tr2(ns.engine, ns.variant, ns.bots.split(","), ns.reps, ns.out)
    {"report": report, "rolls": rolls, "uniq": rolls_unique, "combat": combat, "perstart": perstart, "paired": paired}[ns.cmd](ns.files)
    return 0


if __name__ == "__main__":
    sys.exit(main())
