"""PT-6R-STARTS scratch harness (NOT a fix). Run from the extracted engine at 4568dbf (pt6r/src).
usage: trace.py OUT SUBJECT CONDS OPPS NSEEDS MODE FLAGS
  SUBJECT tr2|tr1|b4|dis|wpn   CONDS e.g. p11l/A,V7-5/B   OPPS e.g. b4,dis,wpn   MODE r1g|none
  FLAGS comma list of: step (planners know a careful step onto spikes kills), clear (stand-clear probe on the subject),
        gx (mirrored start: rooms 1<->3, 4<->5, column c -> 9-c, facing flipped; train-style conditions only)
"""
import json, os, sys, time
sys.path.insert(0, os.getcwd())
sys.path.insert(0, "/private/tmp/claude-501/s/244113509349/scratchpad/pt6r")
import model as M
from pop.versus import Duel, VersusEpisode
from pop import arena, tiles as T
from evaluation import tr2_eval as E
from pop.versus_runner import VersusLimits, VersusRunner
import agents.macros as AM
from agents import baseline as B

out, subject, conds, opps, nseeds, mode, flags = sys.argv[1:8]
flags = set(flags.split(",")) if flags != "-" else set()
M.install(mode)

# ---- scratch baseline fix (same as the PT-6R-eval scratch patch): a careful step or climb onto spikes is death
if "step" in flags:
    _oe = B.RoomView._enter
    def _enter(self, r, c, facing, how):
        if self.tile(r, c) == B.SPIKES and how in ("step", "climb"):
            return B.DEAD, 0
        return _oe(self, r, c, facing, how)
    B.RoomView._enter = _enter

# ---- stand-clear probe: the probed seat's planner refuses to stand on, or land on, a cell next to a spike cell
_fe, _ff, _ctx = AM.FieldView._enter, AM.FieldView._fall_from, AM.MacroExecutor._context
def _near_spike(view, r, c):
    return view.tile(r, c - 1) == B.SPIKES or view.tile(r, c + 1) == B.SPIKES
def fe(self, r, c, facing, how):
    res, cost = _fe(self, r, c, facing, how)
    if getattr(self, "clear", False) and isinstance(res, B.Pose) and _near_spike(self, res.row, res.col):
        return B.DEAD, 0
    return res, cost
def ff(self, r, c, facing, hang):
    res, cost = _ff(self, r, c, facing, hang)
    if getattr(self, "clear", False) and isinstance(res, B.Pose) and _near_spike(self, res.row, res.col):
        return "dead", 0
    return res, cost
def ctx(self, obs, legal):
    c = _ctx(self, obs, legal)
    c.view.clear = getattr(self, "clear", False)
    return c
AM.FieldView._enter, AM.FieldView._fall_from, AM.MacroExecutor._context = fe, ff, ctx
class ClearMC(AM.MacroController):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.executor.clear = "clear" in flags
E.MacroController = ClearMC

# ---- per-frame trajectory and hit/recoil events
LOG = {"traj": [], "ev": []}
def rv(r):
    k = r.kid
    a = r.attack
    return (k.room, k.row, k.col, k.facing, k.posture[:4], k.hp, (a["kind"][:3] + a["phase"][:3]) if a else "",
            (r.stance or "")[:1], r.knocked_down)
_tick = Duel.tick
def tick(self):
    _tick(self)
    gs = [(g.room, g.row, g.col) for g in self.guards.values()]
    LOG["traj"].append((self.frames, rv(self.rivals["A"]), rv(self.rivals["B"]), gs))
Duel.tick = tick
_hit, _pb = Duel._hit, Duel._push_back
def hit(self, r, d, reason):
    b4 = (r.kid.room, r.kid.row, r.kid.col); inv = r.invulnerable
    o = [x for x in self.rivals.values() if x is not r][0]
    ocell = (o.kid.room, o.kid.row, o.kid.col)
    _hit(self, r, d, reason)
    if not inv:
        LOG["ev"].append({"f": self.frames, "kind": "hit", "victim": r.seat, "cell": b4, "dir": d, "att_cell": ocell,
                          "dead": r.kid.posture == "dead", "hp": r.kid.hp, "reason": reason})
def pb(self, body):
    if isinstance(body, type(next(iter(self.rivals.values())))):
        b4 = (body.kid.room, body.kid.row, body.kid.col)
        o = [x for x in self.rivals.values() if x is not body][0]
        _pb(self, body)
        LOG["ev"].append({"f": self.frames, "kind": "recoil", "victim": body.seat, "cell": b4, "dir": -body.kid.facing,
                          "att_cell": (o.kid.room, o.kid.row, o.kid.col), "dead": body.kid.posture == "dead",
                          "hp": body.kid.hp})
    else:
        _pb(self, body)
Duel._hit, Duel._push_back = hit, pb

MIR = {1: 3, 3: 1, 4: 5, 5: 4, 2: 2, 6: 6}
def mir(p):
    return (MIR[p[0]], p[1], 9 - p[2], -p[3])

def cond_by(key):
    st, seat = key.split("/")
    if st in ("V7-5a", "V7-5am"):      # V7-5 cells with the arena's default guards (control), and mirrored
        a, b = (4, 0, 6, 1), (6, 1, 8, -1)
        if st.endswith("m"):
            a, b = mir(a), mir(b)
        return E.Cond("train", st, seat, 99, seat == "A", (a, b))
    return [c for c in E.conditions() if c.start == st and c.seat == seat][0]

TR1 = ("/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json",
       "a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45")
TR2 = ("agents/rl/weights/ppo-scroll-run-3.json", "254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab")
res, t0 = [], time.time()
seeds = E.SAMPLED_SEEDS[:int(nseeds)] if nseeds != "greedy" else (E.GREEDY_SEED,)
arm = "S1" if nseeds != "greedy" else "G"
if subject in ("tr1", "tr2"):
    net, sha = E.load_checkpoint(*(TR1 if subject == "tr1" else TR2))
for key in conds.split(","):
    c = cond_by(key)
    if "gx" in flags:
        a, b = c.starts
        c = E.Cond(c.set, c.start + "m", c.seat, c.pair, c.first, (mir(a), mir(b)))
    seat, other = c.seat, ("B" if c.seat == "A" else "A")
    for o in opps.split(","):
        for sd in seeds:
            LOG["traj"], LOG["ev"] = [], []
            M.S["role"] = {seat: "subj", other: "opp"}
            M.S["deaths"] = []
            if subject in ("tr1", "tr2"):
                g = E.Game("sampled-problem", c, o, arm, sd)
                row = E.play_game(g, net, sha)
                r = {"result": row["result"], "reason": row["reason"], "frames": row["frames"], "first_sight": row["first_sight"],
                     "init": row["init"]}
            else:
                s = E.OPPONENTS[subject]()
                s.executor.clear = "clear" in flags
                rr = VersusRunner(E._factory(c), {seat: s, other: E.OPPONENTS[o]()}, decision_every=E.EVERY,
                                  limits=VersusLimits(max_frames=None), copy_mode="json", threaded=False,
                                  clock=lambda: 0.0).run(sd)
                reason = rr["outcome"]["reason"]
                r = {"result": E.result_of(reason, seat), "reason": reason, "frames": rr["frames"], "first_sight": None, "init": None}
            r.update({"cond": f"{c.start}/{c.seat}", "opp": o, "seed": sd, "deaths": list(M.S["deaths"]), "ev": list(LOG["ev"]),
                      "traj": list(LOG["traj"]), "seat": seat})
            res.append(r)
json.dump(res, open(out, "w"))
print(out, len(res), "games", round(time.time() - t0), "s", flush=True)
