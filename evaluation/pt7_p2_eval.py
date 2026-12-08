"""PT-7-p2-eval measurement script (Evaluation Specialist, decisions #264.7, #278, #281, #282).

Development starts only (the 80 TR-2 development conditions of `evaluation.tr2_eval`). It never opens any
held-out file, never trains, never calls a paid model. Every row carries the engine label, the variant, the bot
name and the bot version. All results are PROVISIONAL (final re-measurement on the integrated commit later).

It observes by wrapping `Duel.tick`, `Duel._hit`, `Duel._hit_guard` and `Duel._take` in memory to COUNT events;
it changes no rule and edits no file. Engine variants build `pop.guards` and `pop.versus` from source text in
memory (diagnostic only; the row label says so):

    base          pop/guards.py and pop/versus.py exactly as at 8babd41 (before guard combat), via `git show`
    no-hearts     candidate with the two `_hit_guard` call sites turned back into `knock_out()`
    no-turn       candidate without the #278 "a knockdown turns a guard" line
    no-push       candidate without the one-cell push of a guard that stays up
    no-stagger    candidate with a zero-frame stagger (the 12 invulnerable frames stay)
    no-walkback   candidate without the #278 walk-back to post
    all-reverted  no-hearts + no-turn (the rest only acts after a surviving hit)

    python -m evaluation.pt7_p2_eval run --engine LABEL --variant V --bots a,b --reps K --out FILE
    python -m evaluation.pt7_p2_eval report|loops|combat|perstart|paired FILE [FILE ...]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_SHA = "8babd41"

_H = {
    "no-hearts": [("pop/versus.py", 'self._hit_guard(g, sword["dir"])', "g.knock_out()"),
                  ("pop/versus.py", "self._hit_guard(other, self._facing(att))", "other.knock_out()")],
    "no-turn": [("pop/versus.py",
                 "                    other.facing = -self._facing(att)              # #278: a knockdown turns it too\n", "")],
    "no-push": [("pop/versus.py", "                g.col = dest[2]\n", "                pass\n")],
    "no-stagger": [("pop/versus.py", "g.take_hit(d, INVULNERABLE_FRAMES)", "g.take_hit(d, 0)")],
    "no-walkback": [("pop/guards.py", "        self._displaced = True\n", "        self._displaced = False\n")],
}
VARIANTS = tuple(["none", "base", *_H, "all-reverted"])


def _install(modname: str, src: str, label: str) -> None:
    spec = importlib.util.find_spec(modname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[modname] = mod
    exec(compile(src, spec.origin + f"#{label}", "exec"), mod.__dict__)
    parent, _, leaf = modname.rpartition(".")
    setattr(sys.modules[parent], leaf, mod)


def install_variant(name: str) -> None:
    if name == "none":
        return
    srcs = {f: (ROOT / f).read_text() for f in ("pop/guards.py", "pop/versus.py")}
    if name == "base":
        for f in srcs:
            srcs[f] = subprocess.check_output(["git", "show", f"{BASE_SHA}:{f}"], cwd=ROOT, text=True)
    else:
        keys = ["no-hearts", "no-turn"] if name == "all-reverted" else [name]
        for k in keys:
            for f, old, new in _H[k]:
                if srcs[f].count(old) != 1:
                    raise SystemExit(f"variant {name}: hunk {k!r} not found exactly once in {f}")
                srcs[f] = srcs[f].replace(old, new)
    import pop  # noqa: F401
    _install("pop.guards", srcs["pop/guards.py"], f"variant={name}")
    _install("pop.versus", srcs["pop/versus.py"], f"variant={name}")


def _early():
    if len(sys.argv) > 1 and sys.argv[1] == "run":
        for i, a in enumerate(sys.argv):
            if a == "--variant":
                install_variant(sys.argv[i + 1])


_early()

from evaluation import pt6_eval as P                          # noqa: E402
from evaluation import pt7_p1_eval as E1                      # noqa: E402  (its early hook only fires on argv[1]=='tr2')
from evaluation import tr2_eval as T                          # noqa: E402
from evaluation.stats import wilson                           # noqa: E402
import pop.versus as V                                        # noqa: E402

WEIGHTS, SHA = P.WEIGHTS, P.SHA
S = {}


def bot_table():
    t = E1.bot_table()
    from agents.lunge_aware import VERSION, make_lunge_aware_weapon
    t["wpns4"] = ("baseline-weapon-spk4", VERSION, make_lunge_aware_weapon)
    return t


def fresh():
    S.update(gkd_by={}, g_att=0, g_att_by={}, ghit=0, g_hits_on_rival=Counter(), takes=Counter(), take_frames=[],
             n2_lunge=0, n2_on_guard=0, n2_on_rival_disg=0, n2_on_rival_plain=0)


def install_counters():
    E1.install_counters()                      # PT-7-p1 counters (rolls, knockdowns, attempts); wraps init/tick/_hit
    cur = V.Duel
    if getattr(cur, "_p2_wrapped", False):
        fresh()
        return
    cur._p2_wrapped = True
    cur_init, cur_tick, cur_hit = cur.__init__, cur.tick, cur._hit
    cur_take = V.Rival._take

    def init(self, *a, **k):
        cur_init(self, *a, **k)
        S["duel"] = self

    def tick(self):
        before = {k: g.attack is not None for k, g in self.guards.items()}
        gkd = {k: g.knocked_down for k, g in self.guards.items()}
        pend = {s: (r.attack["kind"] if r.attack is not None and not r.attack["resolved"] else None)
                for s, r in self.rivals.items()}
        cur_tick(self)
        downed_now = [k for k, g in self.guards.items() if g.knocked_down > gkd[k] and gkd[k] == 0]
        if downed_now:
            who = [s for s, r in self.rivals.items()
                   if pend[s] in ("sweep", "kick") and r.attack is not None and r.attack["resolved"]]
            for k in downed_now:
                key = (who[0] if len(who) == 1 else ("both" if who else "other"), k)
                S["gkd_by"][key] = S["gkd_by"].get(key, 0) + 1
        for k, g in self.guards.items():
            if g.attack is not None and not before[k]:
                S["g_att"] += 1
                S["g_att_by"][k] = S["g_att_by"].get(k, 0) + 1

    def hit(self, r, d, reason):
        if not r.invulnerable:
            S["g_hits_on_rival"][(r.seat, reason)] += 1
        return cur_hit(self, r, d, reason)

    def take(self):
        if self.uniform_ahead() is not None:
            S["takes"][self.seat] += 1
            S["take_frames"].append(self.duel.frames)
        return cur_take(self)
    cur.__init__, cur.tick, cur._hit, V.Rival._take = init, tick, hit, take
    if hasattr(cur, "_hit_guard"):
        raw = cur._hit_guard

        def hit_guard(self, g, d):
            if not g.invulnerable and not g.downed:
                S["ghit"] += 1
            return raw(self, g, d)
        cur._hit_guard = hit_guard
    fresh()
    _install_n2()


def _install_n2():
    """Count, for spk4, each decision where it turns the spk3 SWEEP into a lunge or stance change, and what the
    target REALLY is (ground truth from the duel, which the bot never sees)."""
    from agents import lunge_aware as L
    cls = L.LungeAwareWeaponExecutor
    if getattr(cls, "_p2_wrapped", False):
        return
    cls._p2_wrapped = True
    orig, parent = cls._attack, cls.__mro__[1]._attack

    def attack(self, ctx, t):
        a = orig(self, ctx, t)
        if a != "SWEEP" and parent(self, ctx, t) == "SWEEP":
            cell = (ctx.obs["room"], t["row"], t["col"])
            kind = "guard"
            d = S.get("duel")
            if d is not None:
                for r in d.rivals.values():
                    if r.alive and r.kid.cell == cell:
                        kind = "rival_disg" if getattr(r, "disguised", False) else "rival_plain"
            S["n2_lunge"] += 1
            S["n2_on_" + kind] += 1
        return a
    cls._attack = attack


def run(engine, variant, bots, reps, out):
    install_counters()
    net, sha = T.load_checkpoint(WEIGHTS, SHA)
    tab = bot_table()
    for k in bots:
        T.OPPONENTS[k] = tab[k][2]
    out = Path(out)
    seen = set()
    if out.exists():
        seen = {json.loads(l)["gid"] for l in out.read_text().splitlines() if l.strip()}
    games = [T.Game("pt7p2", c, k, "G", T.GREEDY_SEED) for k in bots for c in T.conditions()]
    for k in bots:
        for c in T.conditions():
            games += [T.Game("pt7p2", c, k, "S1", s) for s in T.SAMPLED_SEEDS[:reps]]
    t0 = time.perf_counter()
    with out.open("a") as fh:
        for g in games:
            if g.gid in seen:
                continue
            fresh()
            E1.fresh()
            r = T.play_game(g, net, sha)
            snap = P._LAST["snap"]
            me, ot = g.cond.seat, ("B" if g.cond.seat == "A" else "A")
            st = E1.STATS
            on = S["g_hits_on_rival"]
            r.update(engine=engine, variant=variant, bot_key=g.opp, bot_name=tab[g.opp][0], bot_version=tab[g.opp][1],
                     weights_sha256=SHA, tr2_cause=P.cause(snap, me), bot_cause=P.cause(snap, ot),
                     fallback_total=sum(r["fallbacks"].values()),
                     g_attacks=S["g_att"], g_attacks_max_one=max(S["g_att_by"].values(), default=0),
                     guard_hits_taken=S["ghit"],
                     guard_hits_on_tr2=on[(me, "died:guard")], guard_hits_on_bot=on[(ot, "died:guard")],
                     takes_tr2=S["takes"][me], takes_bot=S["takes"][ot],
                     first_take=min(S["take_frames"]) if S["take_frames"] else None,
                     kd_guard=sum(v for k2, v in st["kd"].items() if k2.startswith("g:")),
                     kd_max_guard=max((v for k2, v in st["kd"].items() if k2.startswith("g:")), default=0),
                     att_tr2=dict(st["attempts"][me]), att_bot=dict(st["attempts"][ot]),
                     gkd_by_tr2_max=max([v for (w, _), v in S["gkd_by"].items() if w == me], default=0),
                     gkd_by_bot_max=max([v for (w, _), v in S["gkd_by"].items() if w == ot], default=0),
                     gkd_by_tr2=sum(v for (w, _), v in S["gkd_by"].items() if w == me),
                     gkd_by_bot=sum(v for (w, _), v in S["gkd_by"].items() if w == ot),
                     gkd_unattributed=sum(v for (w, _), v in S["gkd_by"].items() if w in ("both", "other")),
                     n2_lunge=S["n2_lunge"], n2_on_guard=S["n2_on_guard"], n2_on_rival_disg=S["n2_on_rival_disg"],
                     n2_on_rival_plain=S["n2_on_rival_plain"])
            fh.write(json.dumps(r, sort_keys=True) + "\n")
            fh.flush()
            if time.perf_counter() - t0 > 540:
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


def cells(rows, arm=None):
    d = defaultdict(list)
    for r in rows:
        if arm is None or r["arm"] == arm:
            d[(r["engine"], r["variant"], r["bot_name"], r["bot_version"])].append(r)
    return d


def _med(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else None


def report(files):
    for key, rs in sorted(cells(_rows(files)).items()):
        g = [r for r in rs if r["arm"] == "G"]
        s = [r for r in rs if r["arm"] == "S1"]
        n = max(len(g), 1)
        print(f"\n{key}\n  G {wl(g)} | TR-2 died spikes {sum(r['tr2_cause'] == 'died:spikes' for r in g)}"
              f" guard {sum(r['tr2_cause'] == 'died:guard' for r in g)} stabbed {sum(r['tr2_cause'] == 'died:stabbed' for r in g)}"
              f" | time-up draws {sum(r['reason'] == 'draw:time_up' for r in g)}"
              f" | bot died spikes {sum(r['bot_cause'] == 'died:spikes' for r in g)} guard {sum(r['bot_cause'] == 'died:guard' for r in g)}"
              f"\n  seat A {wl([r for r in g if r['seat'] == 'A'])}\n  seat B {wl([r for r in g if r['seat'] == 'B'])}"
              f"\n  guard hits taken/game {sum(r['guard_hits_taken'] for r in g) / n:.2f}; guard attacks/game"
              f" {sum(r['g_attacks'] for r in g) / n:.2f} (max one game {max((r['g_attacks'] for r in g), default=0)});"
              f" rival hit by a guard: TR-2 {sum(r['guard_hits_on_tr2'] for r in g)} bot {sum(r['guard_hits_on_bot'] for r in g)}"
              f"\n  uniform takes TR-2 {sum(r['takes_tr2'] for r in g)} bot {sum(r['takes_bot'] for r in g)};"
              f" games with a take {sum(bool(r['takes_tr2'] or r['takes_bot']) for r in g)}; median first take frame"
              f" {_med([r['first_take'] for r in g if r['first_take'] is not None])}"
              f"\n  fallbacks {sum(r['fallback_total'] for r in rs)} policy_errors {sum(r['policy_errors'] for r in rs)}"
              f" aborted {sum(r['result'] == 'aborted' for r in rs)}")
        if s:
            print(f"  S1 {wl(s)}")


def loops(files):
    for key, rs in sorted(cells(_rows(files)).items()):
        n = len(rs)
        print(f"{key}: n={n} >30 guard attacks {sum(r['g_attacks'] > 30 for r in rs)} (max {max(r['g_attacks'] for r in rs)});"
              f" one guard downed >=4 times {sum(r['kd_max_guard'] >= 4 for r in rs)} >=8 {sum(r['kd_max_guard'] >= 8 for r in rs)}"
              f" (max {max(r['kd_max_guard'] for r in rs)}); time-up draws {sum(r['reason'] == 'draw:time_up' for r in rs)}"
              f" of which >30 guard attacks {sum(r['reason'] == 'draw:time_up' and r['g_attacks'] > 30 for r in rs)}")


def combat(files):
    for key, rs in sorted(cells(_rows(files)).items()):
        n = len(rs)

        def per(f, kind):
            return round(sum(r[f].get(kind, 0) for r in rs) / n, 2)
        print(f"{key}: n={n} TR-2 att/game lunge {per('att_tr2', 'lunge')} sweep {per('att_tr2', 'sweep')} kick {per('att_tr2', 'kick')}"
              f" | bot lunge {per('att_bot', 'lunge')} sweep {per('att_bot', 'sweep')} kick {per('att_bot', 'kick')}"
              f" | guard kd/game {sum(r['kd_guard'] for r in rs) / n:.2f} guard hits/game {sum(r['guard_hits_taken'] for r in rs) / n:.2f}"
              f" | N2 sweep->lunge decisions {sum(r['n2_lunge'] for r in rs)}: guard {sum(r['n2_on_guard'] for r in rs)}"
              f" disguised rival {sum(r['n2_on_rival_disg'] for r in rs)} plain rival {sum(r['n2_on_rival_plain'] for r in rs)}")


def perstart(files):
    for key, rs in sorted(cells(_rows(files), "G").items()):
        nw = [r for r in rs if r["result"] != "win"]
        print(f"\n{key}: not won {len(nw)} of {len(rs)}: " + ", ".join(
            f"{r['start']}/{r['seat']}={r['result'][0]}:{r['tr2_cause'][5:] or r['reason']}"
            for r in sorted(nw, key=lambda r: (r["start"], r["seat"]))))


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
    a = sub.add_parser("run")
    a.add_argument("--engine", required=True)
    a.add_argument("--variant", choices=VARIANTS, default="none")
    a.add_argument("--bots", required=True)
    a.add_argument("--reps", type=int, default=0)
    a.add_argument("--out", required=True)
    for n in ("report", "loops", "combat", "perstart", "paired"):
        sub.add_parser(n).add_argument("files", nargs="+")
    ns = ap.parse_args(argv)
    if ns.cmd == "run":
        return run(ns.engine, ns.variant, ns.bots.split(","), ns.reps, ns.out)
    {"report": report, "loops": loops, "combat": combat, "perstart": perstart, "paired": paired}[ns.cmd](ns.files)
    return 0


if __name__ == "__main__":
    sys.exit(main())
