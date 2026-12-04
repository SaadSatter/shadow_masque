"""QA ML-SD1-3: frame-by-frame replay of one game window from the TRUE engine state (not the observation).
  uv run --frozen --extra play --extra train python .../qa_frames.py GAME_ID LO HI
Prints every frame in [LO, HI]: kid posture/facing/col from view.snapshot(), plus, at decision frames, the executor
phase, the seat's own me.motion (effect, frame), last_result and the input returned."""
import sys, warnings
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sd13"))
import sd1_replay as R
from agents import macros as M
from agents.rl.policy import file_sha256, load_net
from pop.versus_runner import VersusRunner

warnings.simplefilter("ignore")
cid, LO, HI = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
CLOCK = {"f": 0}
DEC, FR = {}, {}
CTX = {}
_orig = M.MacroExecutor.step


def step(self, obs, legal):
    ph0 = getattr(self, "_phase", None)
    out = _orig(self, obs, legal)
    if id(self) == CTX.get("ex") or "ex" not in CTX and False:
        pass
    m = obs["me"].get("motion"); lr = obs.get("last_result")
    DEC.setdefault(CLOCK["f"], []).append((id(self), self.macro, self.n, ph0, getattr(self, "_phase", None),
        (m or {}).get("effect"), (m or {}).get("frame"), lr.get("effect") if isinstance(lr, dict) else None,
        obs["me"]["facing"], obs["me"]["col"], out, self.state, self.reason))
    return out


M.MacroExecutor.step = step
_ri = R.RecPolicy.__init__


def ri(s, net, clock):
    global CLOCK
    CLOCK = clock
    _ri(s, net, clock)


R.RecPolicy.__init__ = ri
_VR = VersusRunner


class VR(_VR):
    def __init__(self, *a, on_frame=None, **k):
        def of(frame, view):
            kid = view.snapshot()["rivals"][CTX["seat"]]["kid"]
            FR[frame] = (kid["room"], kid["row"], kid["col"], kid["posture"], kid["facing"])
            on_frame(frame, view)
        super().__init__(*a, on_frame=of, **k)


R.VersusRunner = VR
assert file_sha256(R.RUN2) == R.RUN2_SHA
conds, sc = R.plan()
c = next(x for x in conds if x["id"] == cid)
CTX["seat"] = c["seat"]
res, pols, ctrls, samples = R.play(c, sc, load_net(R.RUN2, R.RUN2_SHA))
ex = id(ctrls[c["seat"]].executor)
print(cid, res["outcome"]["reason"], res["frames"], "kid=(room,row,col,posture,facing)")
for f in range(LO, HI + 1):
    line = f"{f:5d} kid={FR.get(f)}"
    for d in DEC.get(f, []):
        if d[0] == ex:
            line += f"   | DECISION {d[1]} n={d[2]} phase {d[3]}>{d[4]} me.motion=({d[5]},{d[6]}) last_result={d[7]} facing={d[8]} -> {d[10]} [{d[11]} {d[12]}]"
    print(line)
