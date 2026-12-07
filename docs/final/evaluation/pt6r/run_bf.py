"""usage: run.py OUT MODE SUBJECT BLOCKS   (SUBJECT tr1|tr2|base ; BLOCKS comma list, or controller names for base)"""
import json, os, sys, time
sys.path.insert(0, os.getcwd())
sys.path.insert(0, "/private/tmp/claude-501/s/244113509349/scratchpad/pt6r")
import model as M
from evaluation import tr2_eval as E
from pop.versus_runner import VersusLimits, VersusRunner

out, mode, subject, blocks = sys.argv[1:5]
M.install(mode)
from agents import baseline as _B
_oe = _B.RoomView._enter
def _enter(self, r, c, facing, how):
    if self.tile(r, c) == _B.SPIKES and how in ("step", "climb"):
        return _B.DEAD, 0       # SCRATCH baseline fix: a careful step or climb onto spikes is death
    return _oe(self, r, c, facing, how)
_B.RoomView._enter = _enter
TR1 = ("/Users/saadsatter/Classes/AI_Pract_Building_Games/sm-run-03ead03/tools/rl/logs/scroll-run-2/weights.json",
       "a6fac3c8596ffc8031bcb8a313953685cbcd9d5bba3fe4b438e8f2ee4b89eb45")
TR2 = ("agents/rl/weights/ppo-scroll-run-3.json", "254690a8e5ab4025a13e8ccb73994adebad12593a525765c10af3aca9ee6ebab")
res, t0 = [], time.time()
if subject in ("tr1", "tr2"):
    net, sha = E.load_checkpoint(*(TR1 if subject == "tr1" else TR2))
    games = []
    for b in blocks.split(","):
        n, _, reps = b.partition(":")
        games += E.plan_block(n, int(reps) if reps else None)
    for g in games:
        seat = g.cond.seat
        M.S["role"] = {seat: "learner", ("B" if seat == "A" else "A"): "opp"}
        M.S["deaths"] = []
        row = E.play_game(g, net, sha)
        res.append({"gid": row["gid"], "block": row["block"], "start": row["start"], "seat": seat, "opp": row["opp"],
                    "result": row["result"], "reason": row["reason"], "frames": row["frames"],
                    "sighted": row["sighted"], "first_sight": row["first_sight"], "init": row["init"],
                    "hl": row["hearts_lost"], "ohl": row["opp_hearts_lost"],
                    "deaths": M.S["deaths"], "sprung": M.S["cnt"].pop("sprung_frames", 0)})
else:
    for ctl in blocks.split(","):
        for c in E.conditions():
            for cs in ("A", "B"):
                os_ = "B" if cs == "A" else "A"
                M.S["role"] = {cs: "ctl", os_: "opp"}
                M.S["deaths"] = []
                r = VersusRunner(E._factory(c), {cs: E.OPPONENTS[ctl](), os_: E.OPPONENTS["b4"]()},
                                 decision_every=E.EVERY, limits=VersusLimits(max_frames=None), copy_mode="json",
                                 threaded=False, clock=lambda: 0.0).run(10000)
                reason = r["outcome"]["reason"]
                res.append({"gid": f"{c.cid}/{ctl}-{cs}", "block": ctl, "start": c.start, "seat": cs, "opp": "b4",
                            "result": E.result_of(reason, cs), "reason": reason, "frames": r["frames"],
                            "deaths": M.S["deaths"], "sprung": M.S["cnt"].pop("sprung_frames", 0)})
json.dump(res, open(out, "w"))
print(out, len(res), "games", round(time.time() - t0), "s", flush=True)
