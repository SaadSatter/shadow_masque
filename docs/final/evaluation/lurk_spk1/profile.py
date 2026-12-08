"""Behaviour profile: historical baseline-lurk vs baseline-lurk-spk1, dev starts only (QA's start list)."""
import json
import sys
from collections import Counter

from agents.lurk_baseline import make_lurk_baseline
from evaluation import controllers as C
from evaluation.spec import episode_factory, load_scenario_file
from pop.versus_runner import VersusLimits, VersusRunner
from tests.test_t44c1_qa import _all_starts, _opp

BOTS = {"hist": make_lurk_baseline, "spk1": lambda: C.make_scripted("baseline-lurk-spk1")}


def run(fn, scn, sid, seat, kind, bot):
    sc = load_scenario_file(f"evaluation/scenarios/{fn}.json")[scn]
    st = next(s for s in sc.starts if s.id == sid)
    other = "B" if seat == "A" else "A"
    base = episode_factory(sc, sid)
    box = {}

    def factory():
        box["ep"] = base()
        return box["ep"]
    opp = C.make_scripted("baseline-4-spk1") if kind == "b4s1" else _opp(st, "standin")
    stat = {"adj": 0, "first_adj": None, "armed_frames": 0, "first_armed": None, "far": 0, "n": 0}

    def hook(frame, view):
        d = box["ep"]._duel
        me, ot = d.rivals[seat], d.rivals[other]
        stat["n"] = frame
        k, o = me.kid, ot.kid
        if k.room == o.room and k.row == o.row and abs(k.col - o.col) <= 1:
            stat["adj"] += 1
            if stat["first_adj"] is None:
                stat["first_adj"] = frame
        elif k.room == o.room and abs(k.col - o.col) > 3:
            stat["far"] += 1
        if me.sword != "none":
            stat["armed_frames"] += 1
            if stat["first_armed"] is None:
                stat["first_armed"] = frame
    r = VersusRunner(factory, {seat: BOTS[bot](), other: opp}, limits=VersusLimits(), threaded=False, on_frame=hook).run(0)
    ep = box["ep"]._duel
    acts = Counter(x["input"] for x in r["traces"][seat] if "input" in x)
    out = r["outcome"]
    res = out["reason"]
    mine = "win" if res == f"won:{seat}" else ("loss" if res.startswith("won:") else res)
    return {"res": mine, "frames": out["frames"], "me_term": ep.rivals[seat].terminal, "opp_term": ep.rivals[other].terminal,
            "hearts_me": ep.rivals[seat].kid.hp, "hearts_opp": ep.rivals[other].kid.hp, "inputs": sum(acts.values()),
            "wait": acts.get("WAIT", 0), **stat}


if __name__ == "__main__":
    rows = []
    for fn, scn, sid in _all_starts():
        for seat in "AB":
            for kind in ("b4s1", "standin"):
                rows.append({"fn": fn, "sid": sid, "seat": seat, "kind": kind, **{b: run(fn, scn, sid, seat, kind, b) for b in BOTS}})
    json.dump(rows, open(sys.argv[1], "w"))
    print("done", len(rows))
