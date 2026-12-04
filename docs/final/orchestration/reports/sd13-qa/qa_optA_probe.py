"""QA probe (NOT a proposal, no production edit): monkeypatch MacroExecutor._do_blend inside this script so the turn
phase also ends on obs last_result.effect == 'turned' (ML report Option A). Greedy replays, seed 10,000, learner
timeouts per game before/after, for a handful of games. Tests the causal claim: the timeout is the turn-phase exit test.
  uv run --frozen --extra play --extra train python .../qa_optA_probe.py ID [ID ...]   (or ALL)
"""
import sys, json, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sd13"))
import sd1_replay as R
from agents import macros as M
from agents.rl.policy import file_sha256, load_net

warnings.simplefilter("ignore")
LOG = []
CLOCK = {"f": 0}
_ri = R.RecPolicy.__init__


def ri(s, net, clock):
    global CLOCK
    CLOCK = clock
    _ri(s, net, clock)


R.RecPolicy.__init__ = ri
_step, _blend = M.MacroExecutor.step, M.MacroExecutor._do_blend
OPTA = {"on": False}
CUR = {}


def blend(self, ctx):
    if OPTA["on"] and self._phase == "turn":
        lr = ctx.obs.get("last_result")
        if isinstance(lr, dict) and lr.get("effect") == "turned":
            return self._done(M.WAIT, "leg_done")
    return _blend(self, ctx)


def step(self, obs, legal):
    out = _step(self, obs, legal)
    LOG.append((id(self), self.macro, self.state, self.reason))
    return out


M.MacroExecutor.step, M.MacroExecutor._do_blend = step, blend
base = load_net(R.RUN2, R.RUN2_SHA)
conds, sc = R.plan()
ids = sys.argv[1:]
for c in conds:
    if ids != ["ALL"] and c["id"] not in ids:
        continue
    row = {"id": c["id"]}
    for on in (False, True):
        OPTA["on"] = on
        LOG.clear()
        res, pols, ctrls, samples = R.play(c, sc, base)
        ex = id(ctrls[c["seat"]].executor)
        to = sum(1 for (e, m, s, r) in LOG if e == ex and m == "BLEND" and s == "failed" and r == "timeout")
        row["optA" if on else "base"] = {"result": R.result_of(res["outcome"]["reason"], c["seat"]), "frames": res["frames"],
                                          "state_hash": res["final_snapshot_sha256"][:12], "trace_hash": R.trace_hash(res)[:12],
                                          "timeout_rows": to}
    print(json.dumps(row))
