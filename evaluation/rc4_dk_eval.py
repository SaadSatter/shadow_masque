"""RC4-DK-eval: targeted dive-kick scenarios and standard-set parity (Gate 2, decision #290.5).

Evaluation only: never trains, never touches H6/H7, never writes weights. Run it from any checkout with
PYTHONPATH set to that checkout; it prints which `pop` it imported, so the same file is run against the
base (25f7f06) and the branch (e1c061e) and the outputs are compared by `compare`.

    PYTHONPATH=<checkout> uv run python evaluation/rc4_dk_eval.py kick   --out OUT.json [--quick]
    PYTHONPATH=<checkout> uv run python evaluation/rc4_dk_eval.py parity --out OUT.json [--limit N]
    uv run python evaluation/rc4_dk_eval.py compare BASE.json BRANCH.json

`kick`: a per-frame harness (not the 6-frame runner) so a scripted attacker can press KICK at an exact
motion frame. The defender is a real controller asked every 6 frames through its own observation and
legal list, as in play. Attacker inputs are raw engine inputs (what a human's keyboard produces); no
macro can emit KICK (see the report), so the scripted attacker is the only way to produce a KICK.
`parity`: the standard tuning starts through the real VersusRunner; every decision's observation and
legal-list digest, the inputs and the final state are recorded.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pop
from pop import arena
from pop.versus import VersusEpisode
from pop.versus_runner import VersusLimits, VersusRunner, digest

ROOT = Path(__file__).resolve().parent.parent
TR2_PATH = ROOT / "agents" / "rl" / "weights" / "ppo-scroll-run-3.json"
TR2_SHA = "254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab"
EVERY = 6
POP_FILE = pop.__file__


# ------------------------------------------------------------------ controllers
def make_ctrl(name: str, seed: int = 0):
    from agents.macros import MacroController
    from agents.rl.policy import PolicyMacro, load_net
    from agents.rl.sampling import SeededSampler
    if name in ("tr2g", "tr2s"):
        net = load_net(TR2_PATH, TR2_SHA)
        sampler = None if name == "tr2g" else SeededSampler(1.0, "X")
        return MacroController(PolicyMacro(net, sampler=sampler), name=name, kind="policy",
                               decision_every=EVERY, macro_every=1)
    from evaluation.controllers import make_scripted
    if name == "b4":
        return make_scripted("versus-baseline")
    if name == "dis":
        return make_scripted("baseline-disguise")
    if name == "spk4":
        return make_scripted("baseline-weapon-spk4")
    if name == "wpn":
        return make_scripted("baseline-weapon")
    if name == "wait":
        from agents.lurk_baseline import make_wait_only
        return make_wait_only()
    raise ValueError(name)


# ------------------------------------------------------------------ the per-frame harness
def me_cell(ep, seat):
    k = ep._duel.snapshot()["rivals"][seat]["kid"]
    return (k["room"], k["row"], k["col"])


def _state(ep, seat):
    return ep._duel.snapshot()["rivals"][seat]


def play_kick(spec: dict) -> dict:
    """One scripted-attacker game. spec keys: starts{A,B}, att (seat), dir ('RIGHT'/'LEFT'), jump
    ('stand'|'run'), press (motion frame to press KICK at, or None = never), off (start frame),
    defender (controller name), seed, force (list of harness-side state edits), total (frames)."""
    att = spec["att"]
    dfn = "B" if att == "A" else "A"
    d = spec["dir"]
    ep = VersusEpisode(arena.situation("A"), spec["starts"], 0, 3600, arena.GUARD_POSTS)
    ep.reset(spec["seed"])
    duel = ep._duel
    for f in spec.get("force", ()):
        if f[0] == "downed":                   # defender lies knocked down for f[1] more frames
            duel.rivals[dfn].knocked_down = f[1]
        elif f[0] == "bar_gate":               # a barred gate (harness-side state edit)
            g = duel.mech.gates[tuple(f[1])]
            g.pos, g.state, g.hold = 0, "idle", 0
    ctrl = make_ctrl(spec["defender"], spec["seed"])
    ctrl.reset(spec["seed"] * 7 + 1)
    fb = 0
    rec = {"kicked": False, "kick_motion_frame": None, "jump_frames": None, "hit": False,
           "def_hp_lost": 0, "def_disarmed": False, "att_died": None, "terminal": None,
           "run_ok": None, "guard_hit": False, "land_cell": None, "kick_start_cell": None}
    hp0 = _state(ep, dfn)["kid"]["hp"]
    sword0 = _state(ep, dfn)["sword"]
    jumped = False
    first_legal, target, kicked_at = None, 0, None
    for f in range(spec["total"]):
        if ep.outcome()["status"] != "ongoing":
            break
        if f % EVERY == 0:
            obs, legal = ep.observe(dfn), tuple(ep.legal_actions(dfn))
            if legal:
                a = ctrl.decide(json.loads(json.dumps(obs)), legal)
                if a not in legal:
                    a, fb = "WAIT", fb + 1
                ep.step(dfn, a)
        # attacker script
        legal_a = ep.legal_actions(att)
        me = ep.observe(att)["me"]
        mo = me["motion"]
        if spec["jump"] == "stand" and f == spec["off"]:
            ep.step(att, "JUMP_" + d)
        elif spec["jump"] == "run":
            if f == spec["off"]:
                ep.step(att, d)
            elif f == spec["off"] + spec.get("run_up", 4):
                ep.step(att, "RUN_JUMP_" + d)
        if mo and mo.get("effect") == "flipped":
            jumped = True
            if rec["jump_frames"] is None:
                rec["jump_frames"] = mo["frames"]
            if spec["press"] is not None and "KICK" in legal_a and first_legal is None:
                first_legal = mo["frame"]
                n = mo["frames"]
                target = {"early": first_legal, "mid": (first_legal + n) // 2, "late": n}[spec["press"]]
            if (spec["press"] is not None and not rec["kicked"] and first_legal is not None
                    and mo["frame"] >= target and "KICK" in legal_a):
                ep.step(att, "KICK")
                rec["kicked"], rec["kick_motion_frame"], kicked_at = True, mo["frame"], f
                rec["kick_start_cell"] = [me_cell(ep, att)]
        ep.tick()
        s = ep._duel.snapshot()["rivals"]
        k = s[att]["kid"]
        in_window = kicked_at is not None and f - kicked_at <= 7
        if in_window:
            if s[dfn]["knocked_down"]:
                rec["hit"] = True
            rec["def_hp_lost"] = max(rec["def_hp_lost"], hp0 - s[dfn]["kid"]["hp"])
            if sword0 == "drawn" and s[dfn]["sword"] != "drawn":
                rec["def_disarmed"] = True
            if any(g["knocked_down"] for g in ep._duel.snapshot()["guards"].values()):
                rec["guard_hit"] = True
            if s[att]["terminal"]:
                rec["att_died"] = str(s[att]["terminal"])
        if in_window:
            rec.setdefault("def_kd_series", []).append(s[dfn]["knocked_down"])
        if kicked_at is not None and f - kicked_at == 6:
            rec["land_cell"] = [k["room"], k["row"], k["col"]]
        rec["att_final"] = [k["room"], k["row"], k["col"]]
    out = ep.outcome()
    rec["terminal"] = out["reason"] if out["status"] == "terminal" else None
    rec["def_fallbacks"] = fb
    rec["frames"] = out["frames"]
    rec["state_hash"] = hashlib.sha256(json.dumps(ep._duel.snapshot(), sort_keys=True,
                                                  default=repr).encode()).hexdigest()[:16]
    rec["jumped"] = jumped
    return rec


# ------------------------------------------------------------------ scenario families
def start_pair(att, att_cell, def_cell, d):
    """att_cell/def_cell = (room,row,col). The attacker faces d, the defender faces it."""
    fa = 1 if d == "RIGHT" else -1
    a = (att_cell[0], att_cell[1], att_cell[2], fa)
    b = (def_cell[0], def_cell[1], def_cell[2], -fa)
    return {att: a, ("B" if att == "A" else "A"): b}


PRESSES = ("early", "mid", "late")       # first legal motion frame, midpoint of the legal window, last frame


def family_a(defenders, seeds, quick):
    """(a) a scripted attacker flip-kicks at early/mid/late presses against each defender, standing and
    running, both seats, both directions, defender 2..5 cells away on clean floor."""
    specs = []
    for dfn in defenders:
        for jump in ("stand", "run"):
            for att in ("A", "B"):
                for d in ("RIGHT", "LEFT"):
                    for dist in (2, 3, 4, 5):
                        for press in (PRESSES):
                            for off in ((0,) if quick else (0, 3)):
                                for seed in (seeds if dfn == "tr2s" else seeds[:1]):
                                    if d == "RIGHT":
                                        ac, dc = (1, 2, 1), (1, 2, 1 + dist)
                                    else:
                                        ac, dc = (3, 2, 8), (3, 2, 8 - dist)
                                    specs.append({"fam": "a", "defender": dfn, "jump": jump, "att": att,
                                                  "dir": d, "dist": dist, "press": press, "off": off,
                                                  "seed": seed, "starts": start_pair(att, ac, dc, d),
                                                  "total": 90})
    return specs


def family_reach():
    """Reach table on a long clean floor (room 2 row 0, an upper bridge): a passive defender 2..7 cells
    away, every press, standing and running, both seats and directions. Isolates the geometry."""
    specs = []
    for jump in ("stand", "run"):
        for att in ("A", "B"):
            for d in ("RIGHT", "LEFT"):
                for dist in range(2, 8):
                    for press in PRESSES:
                        ac, dc = ((2, 0, 1), (2, 0, 1 + dist)) if d == "RIGHT" else ((2, 0, 8), (2, 0, 8 - dist))
                        specs.append({"fam": "reach", "defender": "wait", "jump": jump, "att": att, "dir": d,
                                      "dist": dist, "press": press, "off": 0, "seed": 1,
                                      "starts": start_pair(att, ac, dc, d), "total": 60})
    return specs


def family_c(quick):
    """(c) kicks near spikes, a barred gate, walls, guards, a downed opponent, a room edge.
    Passive WAIT defender except guards, which are the room's own."""
    specs = []
    presses = PRESSES
    for jump in ("stand", "run"):
        for press in presses:
            for att in ("A", "B"):
                # spikes: room 5 row 2 has one spike at col 3 (clean floor either side), room 4 row 2 one at
                # col 6; room 2 row 2 has spikes at cols 2 and 7 but holes at cols 4-5 (labelled "holes").
                for t in (0, 1, 2):
                    specs.append({"fam": "c-spikes", "jump": jump, "press": press, "att": att, "dir": "RIGHT",
                                  "tag": f"room5_takeoff_col{t}", "defender": "wait", "off": 0, "seed": 1, "total": 90,
                                  "starts": start_pair(att, (5, 2, t), (5, 2, 8), "RIGHT")})
                for t in (9, 8, 7):
                    specs.append({"fam": "c-spikes", "jump": jump, "press": press, "att": att, "dir": "LEFT",
                                  "tag": f"room4_takeoff_col{t}", "defender": "wait", "off": 0, "seed": 1, "total": 90,
                                  "starts": start_pair(att, (4, 2, t), (4, 2, 1), "LEFT")})
                for t in (0, 1, 3, 4):
                    specs.append({"fam": "c-spikes-holes", "jump": jump, "press": press, "att": att, "dir": "RIGHT",
                                  "tag": f"room2_takeoff_col{t}", "defender": "wait", "off": 0, "seed": 1, "total": 90,
                                  "starts": start_pair(att, (2, 2, t), (2, 2, 9), "RIGHT")})
                # a barred gate at room 2 row 1 col 5; attacker on row 1 from col 2 / col 4 / col 6 / col 8
                for t, dr in ((2, "RIGHT"), (3, "RIGHT"), (4, "RIGHT"), (8, "LEFT"), (7, "LEFT"), (6, "LEFT")):
                    specs.append({"fam": "c-gate", "jump": jump, "press": press, "att": att, "dir": dr,
                                  "tag": f"{dr}_takeoff_col{t}", "defender": "wait", "off": 0, "seed": 1, "total": 90,
                                  "force": [("bar_gate", (2, 1, 5))],
                                  "starts": start_pair(att, (2, 1, t), (2, 1, 0 if dr == "LEFT" else 9), dr)})
                # walls: room 1 col 0 (left), room 3 col 9 (right)
                for t in (1, 2, 3, 4):
                    specs.append({"fam": "c-wall", "jump": jump, "press": press, "att": att, "dir": "LEFT",
                                  "tag": f"takeoff_col{t}", "defender": "wait", "off": 0, "seed": 1, "total": 90,
                                  "starts": start_pair(att, (1, 2, t), (1, 2, 6), "LEFT")})
                for t in (8, 7, 6, 5):
                    specs.append({"fam": "c-wall", "jump": jump, "press": press, "att": att, "dir": "RIGHT",
                                  "tag": f"takeoff_col{t}", "defender": "wait", "off": 0, "seed": 1, "total": 90,
                                  "starts": start_pair(att, (3, 2, t), (3, 2, 4), "RIGHT")})
                # guards: room 4 (wall at col 0, spike at col 6, guard starts col 1 facing right, patrols cols 1-8).
                # The attacker flips left toward it from cols 5, 4, 3, starting 0, 18 or 36 frames in, so the guard
                # has come to different distances. Guard knock-downs are read from the engine snapshot.
                for t in (5, 4, 3):
                    for off in (0, 18, 36):
                        specs.append({"fam": "c-guard", "jump": jump, "press": press, "att": att, "dir": "LEFT",
                                      "tag": f"room4_takeoff_col{t}_off{off}", "defender": "wait", "off": off, "seed": 1,
                                      "total": 140, "starts": start_pair(att, (4, 2, t), (1, 0, 3), "LEFT")})
                # a downed opponent on the floor (knocked down by the harness for 40 frames)
                for dist in (2, 3, 4, 5):
                    specs.append({"fam": "c-downed", "jump": jump, "press": press, "att": att, "dir": "RIGHT",
                                  "tag": f"dist{dist}", "defender": "wait", "off": 0, "seed": 1, "total": 90,
                                  "force": [("downed", 40)],
                                  "starts": start_pair(att, (1, 2, 1), (1, 2, 1 + dist), "RIGHT")})
                # room edge: kick launched near the right edge of room 1/2 row 2 floor (next room)
                for t in (6, 7, 8, 9):
                    specs.append({"fam": "c-edge", "jump": jump, "press": press, "att": att, "dir": "RIGHT",
                                  "tag": f"room6_takeoff_col{t}", "defender": "wait", "off": 0, "seed": 1, "total": 90,
                                  "starts": start_pair(att, (6, 1, t), (6, 1, 0), "RIGHT")})
    return specs


def run_kick(args) -> dict:
    seeds = (1, 2, 3)
    specs = family_a(("tr2g", "tr2s", "spk4", "dis", "b4"), seeds, args.quick) + family_reach() + family_c(args.quick)
    if args.limit:
        specs = specs[: args.limit]
    rows = []
    for i, sp in enumerate(specs):
        try:
            r = play_kick(sp)
        except Exception as e:                                   # a crash is a finding, never dropped
            r = {"error": f"{type(e).__name__}: {e}"}
        key = {k: v for k, v in sp.items() if k not in ("starts", "force", "total")}
        key["starts"] = {k: list(v) for k, v in sp["starts"].items()}
        rows.append({**key, **r})
        if i % 200 == 0:
            print(i, len(specs), file=sys.stderr, flush=True)
    return {"pop": POP_FILE, "n": len(rows), "rows": rows}


# ------------------------------------------------------------------ parity on the standard set
def parity_games(limit_per):
    from tools.rl import env
    combos = list(dict.fromkeys(env.COMBOS))                  # 8 pairs x seats x orders = 32 (tuning split)
    games = []
    for p, seat, first in combos:
        a, b = env.TUNING_STARTS[p]
        mine, theirs = (a, b) if first else (b, a)
        other = "B" if seat == "A" else "A"
        starts = {seat: mine, other: theirs}
        for focal, opp in (("tr2g", "b4"), ("tr2g", "dis"), ("tr2g", "spk4"), ("tr2s", "b4"),
                           ("spk4", "b4"), ("dis", "b4"), ("wpn", "b4")):
            games.append({"p": p, "seat": seat, "first": first, "focal": focal, "opp": opp, "starts": starts})
    return games[:limit_per] if limit_per else games


class Counting:
    """Delegates to a controller and counts the decisions at which KICK was in the seat's own legal list."""

    def __init__(self, inner):
        self._inner, self.kick_legal = inner, 0

    def __getattr__(self, name):
        return getattr(self._inner, name)

    def decide(self, obs, legal):
        if "KICK" in legal:
            self.kick_legal += 1
        return self._inner.decide(obs, legal)


def play_parity(g, seed=10_000):
    seat = g["seat"]
    other = "B" if seat == "A" else "A"
    focal, opp = Counting(make_ctrl(g["focal"])), Counting(make_ctrl(g["opp"]))
    if g["focal"] == "tr2s":
        seed = 60_000 + g["p"]
    runner = VersusRunner(lambda: VersusEpisode(arena.situation("A"), g["starts"], 0, 3600, arena.GUARD_POSTS),
                          {seat: focal, other: opp}, decision_every=EVERY,
                          limits=VersusLimits(), copy_mode="json", threaded=False, clock=lambda: 0.0)
    res = runner.run(seed)
    tr = res["traces"]
    inputs = Counter(r["input"] for s in tr.values() for r in s)
    legal_kick = 0
    chain = hashlib.sha256()
    for s in ("A", "B"):
        for r in tr[s]:
            chain.update((r["obs_sha256"] + r["legal_sha256"] + str(r["input"])).encode())
    keys = set()
    return {"id": f"p{g['p']}{'f' if g['first'] else 'l'}/{seat}/{g['focal']}-v-{g['opp']}", "seed": seed,
            "frames": res["frames"], "reason": res["outcome"]["reason"], "runner_terminal": res["runner_terminal"],
            "decisions": {s: res["seats"][s]["decisions"] for s in ("A", "B")},
            "fallbacks": {s: res["seats"][s]["fallbacks"] for s in ("A", "B")},
            "kick_legal_decisions": {seat: focal.kick_legal, other: opp.kick_legal}, "inputs": dict(inputs), "kick_inputs": inputs.get("KICK", 0),
            "jump_inputs": sum(v for k, v in inputs.items() if k and "JUMP" in k),
            "decision_chain": chain.hexdigest()[:16], "final_state": res["final_snapshot_sha256"][:16]}


def legal_kick_count(g, seed=10_000):
    """Decisions at which KICK was in a seat's own legal list (opportunities), counted from a probe
    controller wrapper; cheap second pass only when asked."""
    return None


def run_parity(args) -> dict:
    games = parity_games(args.limit)
    rows = []
    for i, g in enumerate(games):
        rows.append(play_parity(g))
        if i % 20 == 0:
            print(i, len(games), file=sys.stderr, flush=True)
    return {"pop": POP_FILE, "n": len(rows), "rows": rows}


# ------------------------------------------------------------------ opportunity probe: what does the policy do with KICK legal?
def run_opportunity(args) -> dict:
    """The attacker seat is handed to a real controller from the first frame at which KICK is legal
    (the scripted jump supplies the flip). Counts the decisions where KICK is legal, what the
    controller returned, and whether KICK ever appears. Also the policy's macro distribution there."""
    from agents.rl.encoder import MACRO_SLOTS
    out = []
    for name in ("tr2g", "tr2s", "b4", "dis", "spk4", "wpn"):
        for jump in ("stand", "run"):
            for att in ("A", "B"):
                for d in ("RIGHT", "LEFT"):
                    for dist in (2, 3, 4, 5):
                        for seed in ((1, 2, 3, 4, 5) if name == "tr2s" else (1,)):
                            ac, dc = ((1, 2, 1), (1, 2, 1 + dist)) if d == "RIGHT" else ((3, 2, 8), (3, 2, 8 - dist))
                            starts = start_pair(att, ac, dc, d)
                            dfn = "B" if att == "A" else "A"
                            ep = VersusEpisode(arena.situation("A"), starts, 0, 3600, arena.GUARD_POSTS)
                            ep.reset(seed)
                            ctrl = make_ctrl(name, seed)
                            ctrl.reset(seed * 7 + 1)
                            wait = make_ctrl("wait")
                            wait.reset(1)
                            asked, kick_legal, answers = 0, 0, Counter()
                            for f in range(60):
                                if f == 0:
                                    ep.step(att, ("JUMP_" + d) if jump == "stand" else d)
                                if jump == "run" and f == 4:
                                    ep.step(att, "RUN_JUMP_" + d)
                                if f % EVERY == 0 and f > 0:
                                    obs, legal = ep.observe(att), tuple(ep.legal_actions(att))
                                    if legal:
                                        a = ctrl.decide(json.loads(json.dumps(obs)), legal)
                                        asked += 1
                                        if "KICK" in legal:
                                            kick_legal += 1
                                            answers[a if a in legal else "WAIT*"] += 1
                                        if a in legal:
                                            ep.step(att, a)
                                ep.tick()
                            out.append({"ctrl": name, "jump": jump, "att": att, "dir": d, "dist": dist, "seed": seed,
                                        "asked": asked, "kick_legal_decisions": kick_legal,
                                        "answers_when_kick_legal": dict(answers)})
    return {"pop": POP_FILE, "rows": out, "macro_slots": list(MACRO_SLOTS)}


# ------------------------------------------------------------------ comparison
def summarize_kick(rows):
    by = defaultdict(lambda: Counter())
    for r in rows:
        if "error" in r:
            by[("ERROR",)]["n"] += 1
            continue
        k = (r["fam"], r.get("defender") if r["fam"] == "a" else "wait", r["jump"])
        c = by[k]
        c["n"] += 1
        c["kicked"] += r["kicked"]
        c["hit"] += r["hit"]
        c["disarmed"] += r["def_disarmed"]
        c["att_died"] += bool(r["terminal"] and "died" in (r["terminal"] or "") and r["att_final"] is not None)
        c["fallbacks"] += r["def_fallbacks"]
    return by


def compare(base_path, branch_path):
    base, br = (json.load(open(p)) for p in (base_path, branch_path))
    print("base pop:", base["pop"], "\nbranch pop:", br["pop"])
    bk = {json.dumps({k: v for k, v in r.items() if k in ("fam", "defender", "jump", "att", "dir", "dist", "press",
                                                            "off", "seed", "tag", "starts")}, sort_keys=True): r
          for r in base["rows"]}
    changed = Counter()
    total = Counter()
    for r in br["rows"]:
        key = json.dumps({k: v for k, v in r.items() if k in ("fam", "defender", "jump", "att", "dir", "dist", "press",
                                                                "off", "seed", "tag", "starts")}, sort_keys=True)
        b = bk[key]
        fam = (r["fam"], r.get("defender") if r["fam"] == "a" else "")
        total[fam] += 1
        if b.get("state_hash") != r.get("state_hash"):
            changed[fam] += 1
    print(dict(total), dict(changed))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("kick", "parity", "opportunity", "compare"))
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    if a.mode == "compare":
        compare(*a.paths)
        return
    res = {"kick": run_kick, "parity": run_parity, "opportunity": run_opportunity}[a.mode](a)
    Path(a.out).write_text(json.dumps(res, indent=0, default=repr))
    print("wrote", a.out, "pop", POP_FILE)


if __name__ == "__main__":
    main()
