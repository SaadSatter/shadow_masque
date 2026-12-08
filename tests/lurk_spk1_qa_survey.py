"""LURK-SPK1 QA: game-level survey. historical baseline-lurk vs baseline-lurk-spk1 over every dev start
(tuning, tuning_ledge, validation_b via tests.test_t44c1_qa._all_starts), both seats, against baseline-4-spk1
and the stand-in. Dev starts only; no training, no paid call. `uv run python -m tests.lurk_spk1_qa_survey`."""
from __future__ import annotations

from agents.lurk_baseline import make_lurk_baseline
from evaluation import controllers as C
from evaluation.spec import episode_factory, load_scenario_file
from pop.versus_runner import VersusLimits, VersusRunner
from tests.test_t44c1_qa import _all_starts, _opp

BOTS = {"hist": make_lurk_baseline, "spk1": lambda: C.make_scripted("baseline-lurk-spk1")}


def run_one(fn, scn, sid, seat, kind, bot):
    sc = load_scenario_file(f"evaluation/scenarios/{fn}.json")[scn]
    st = next(s for s in sc.starts if s.id == sid)
    other = "B" if seat == "A" else "A"
    base = episode_factory(sc, sid)
    box = {}

    def factory():
        box["ep"] = base()
        return box["ep"]
    opp = C.make_scripted("baseline-4-spk1") if kind == "b4s1" else _opp(st, "standin")
    r = VersusRunner(factory, {seat: BOTS[bot](), other: opp}, limits=VersusLimits(), threaded=False).run(0)
    ep = box["ep"]._duel
    inputs = [(x["frame"], x["input"]) for x in r["traces"][seat] if "input" in x]
    return {"me_spike": ep.rivals[seat].terminal == "died:spikes",
            "opp_spike": ep.rivals[other].terminal == "died:spikes",
            "me_term": ep.rivals[seat].terminal, "inputs": inputs,
            "result": (r["outcome"]["reason"], r["outcome"]["frames"]),
            "last_inputs": [i for _, i in inputs[-4:]]}


def survey():
    rows = []
    for fn, scn, sid in _all_starts():
        for seat in "AB":
            for kind in ("b4s1", "standin"):
                rows.append((fn, sid, seat, kind, {b: run_one(fn, scn, sid, seat, kind, b) for b in BOTS}))
    return rows


if __name__ == "__main__":
    rows = survey()
    print("runs", len(rows))
    for b in BOTS:
        print(b, "own spike deaths", sum(r[4][b]["me_spike"] for r in rows),
              "opp spike deaths", sum(r[4][b]["opp_spike"] for r in rows))
    same = sum(r[4]["hist"]["inputs"] == r[4]["spk1"]["inputs"] for r in rows)
    print("identical input traces", same, "of", len(rows))
    for r in rows:
        h, s = r[4]["hist"], r[4]["spk1"]
        if h["me_spike"] or s["me_spike"] or h["inputs"] != s["inputs"]:
            print(r[:4], "hist", h["me_term"], h["result"], h["last_inputs"], "| spk1", s["me_term"], s["result"],
                  s["last_inputs"], "SAMEINPUTS" if h["inputs"] == s["inputs"] else "")
