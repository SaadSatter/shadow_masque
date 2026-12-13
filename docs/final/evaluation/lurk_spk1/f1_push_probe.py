import sys
import traceback

from pop import engine
from evaluation import controllers as C
from evaluation.spec import episode_factory, load_scenario_file
from pop.versus_runner import VersusLimits, VersusRunner
from tests.test_t44c1_qa import _all_starts

cls = engine.Kid
orig = cls.__setattr__
watch = {"on": False}


def sa(self, n, v):
    if n == "col" and watch["on"] and getattr(self, "col", None) is not None and getattr(self, "col") != v:
        print("COL CHANGE", self.col, "->", v)
        print("".join(traceback.format_stack(limit=6)[:-1]))
    orig(self, n, v)


cls.__setattr__ = sa
fn, sid, seat, lo, hi = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
bot = sys.argv[6] if len(sys.argv) > 6 else "baseline-lurk-spk1"
scn = next(k for f, k, i in _all_starts() if (f, i) == (fn, sid))
sc = load_scenario_file(f"evaluation/scenarios/{fn}.json")[scn]
other = "B" if seat == "A" else "A"
base = episode_factory(sc, sid)
box = {}


def factory():
    box["ep"] = base()
    return box["ep"]


def hook(frame, view):
    watch["on"] = frame >= lo - 1
    d = box["ep"]._duel
    if lo <= frame <= hi:
        r = d.rivals[seat]
        o = d.rivals[other]
        print(frame, "me", r.kid.cell, r.kid.facing, "action", getattr(r, "action", None), "attack", getattr(r, "attack", None),
              "| opp", o.kid.cell, "action", getattr(o, "action", None), "attack", getattr(o, "attack", None), "sword", o.sword, o.stance)


VersusRunner(factory, {seat: C.make_scripted(bot), other: C.make_scripted("baseline-4-spk1")},
             limits=VersusLimits(), threaded=False, on_frame=hook).run(0)
