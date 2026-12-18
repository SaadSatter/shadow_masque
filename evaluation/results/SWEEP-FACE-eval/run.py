"""SWEEP-FACE Gate 2: scripted baselines and shipped TR-3 on the working engine, with a sweep-from-behind counter.
Read-only, no training, no held-out set, no network. Usage: python run.py OUT.json [SEEDS]
The same file is run on 6df17609 (new rule) and on origin/main 4d6b6ac6 (old rule); the counter classifies
the contact frame the same way on both, so on the old engine 'behind_low' sweeps are the ones that WERE blocked."""
import hashlib, json, sys, time
sys.path.insert(0, ".")
from collections import Counter
from pop import arena, versus
from pop.versus import VersusEpisode, Rival
from pop.versus_runner import VersusRunner, VersusLimits, replay, digest
from tools.rl import env
from agents.versus_baseline import make_baseline
from server import baseline_trio
import sm_playtest

COUNT = Counter()
_orig = versus.Duel._contacts

def _wrapped(self):
    for r in self.rivals.values():
        if r.alive:
            COUNT["rival_frames"] += 1
            if r.armed and r.stance == "low":
                COUNT["armed_low_stance_frames"] += 1
    for att in [r for r in self.rivals.values() if r.alive and r.attack]:
        a = att.attack
        if a["resolved"] or a["kind"] != "sweep" or a["phase"] != "active":
            continue
        target = self.geom.offset(a.get("land", att.kid.cell), 0, self._facing(att))
        other = self._body_at(target, att)
        if other is None or other.knocked_down:
            continue
        facing_me = self._facing(other) == -self._facing(att)
        kind = "rival" if isinstance(other, Rival) else "guard"
        COUNT["sweep_contacts"] += 1
        COUNT["contact_def=%s armed=%s stance=%s facing_sweeper=%s air=%s" % (kind, bool(other.armed), other.stance, facing_me, bool(other._airborne))] += 1
        if other.armed and other.stance == "low" and not other._airborne:
            COUNT["low_armed_" + ("facing" if facing_me else "behind")] += 1
            COUNT["low_armed_%s_%s" % ("facing" if facing_me else "behind", kind)] += 1
    return _orig(self)
versus.Duel._contacts = _wrapped

def tr3():
    from agents.rl import tr3
    return tr3.make_tr3_rival(sm_playtest.TR3_WEIGHTS, sm_playtest.TR3_SHA256)

MAKERS = {"default": make_baseline, "hunter": baseline_trio.make_hunter, "disarmer": baseline_trio.make_disarmer,
          "skirmisher": baseline_trio.make_skirmisher, "tr3": tr3}
STARTS = env.TUNING_STARTS

def play(foc, opp, p, seat, first, seed, keep=False):
    a, b = STARTS[p]
    mine, theirs = (a, b) if first else (b, a)
    other = "B" if seat == "A" else "A"
    starts = {seat: mine, other: theirs}
    base = lambda: VersusEpisode(arena.situation("A"), starts, 0, 3600, arena.GUARD_POSTS)
    c0 = Counter(COUNT); sweeps = {"A": 0, "B": 0}
    res = VersusRunner(base, {seat: MAKERS[foc](), other: MAKERS[opp]()}, decision_every=6,
                       limits=VersusLimits(max_frames=3600), copy_mode="json", threaded=False,
                       clock=lambda: 0.0).run(seed)
    o = res["outcome"]; reason = str(o.get("reason"))
    w = reason.split(":")[1] if reason.startswith("won:") else None
    row = {"foc": foc, "opp": opp, "p": p, "seat": seat, "first": first, "seed": seed, "frames": res["frames"],
           "reason": reason, "result": "draw" if w is None else ("win" if w == seat else "loss"),
           "status": str(res["status"]), "aborted": bool(res.get("aborted") or res["status"] in ("aborted",)), "fb": sum(res["seats"][s]["fallbacks"] for s in "AB"),
           "final": res["final_snapshot_sha256"],
           "sweep": {k: COUNT[k] - c0[k] for k in COUNT}}
    inputs = Counter(r["input"] for r in res["traces"][seat])
    row["sweeps_pressed"] = inputs.get("sweep", 0) + sum(v for k, v in inputs.items() if "sweep" in str(k))
    return (row, res, base) if keep else row

def main():
    out = sys.argv[1]; seeds = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    names = list(MAKERS); rows = []; t = time.time(); rep = []
    for foc in names:
        for opp in names:
            for p in range(len(STARTS)):
                for seat in "AB":
                    for first in (True, False):
                        for s in range(seeds):
                            seed = 20_000 + s
                            keep = (s == 0 and p == 0 and first)
                            r = play(foc, opp, p, seat, first, seed, keep)
                            if keep:
                                r, res, base = r
                                snap = replay(base, res)
                                rep.append({"id": f"{foc}-v-{opp}/{seat}", "match": digest(snap) == res["final_snapshot_sha256"],
                                            "frames": res["frames"]})
                            rows.append(r)
    json.dump({"rows": rows, "replay": rep, "wall_s": time.time() - t}, open(out, "w"))
    print(len(rows), "games", round(time.time() - t), "s")
main()
