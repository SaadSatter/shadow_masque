"""T43 helpers: play one tuning/validation start through the real `VersusRunner` and measure it.

Only `evaluation/scenarios/tuning*.json` and `validation_b.json` are read (never
`evaluation/heldout/**`). No network, no training. The measured seat is the scenario's subject.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from evaluation.controllers import DecoyController
from evaluation.spec import Scenario, episode_factory, load_scenario_file
from pop.seats import WaitController
from pop.versus_runner import VersusLimits, VersusRunner

ROOT = Path(__file__).resolve().parent.parent
SCEN = ROOT / "evaluation" / "scenarios"


def scenarios(name: str) -> dict[str, Scenario]:
    assert "heldout" not in name
    return load_scenario_file(SCEN / name)


def other_for(kind: str | None):
    return {"wait": WaitController, "decoy": DecoyController, None: WaitController}[kind]()


def play(factory, sc: Scenario, start_id: str, *, frames: int | None = None, seed: int = 0,
         opponent=None, subject_seat: str | None = None, ep_factory=None) -> dict:
    """Run the subject seat with `factory()` against the start's forced stand-in (or `opponent`)
    and return its metrics plus the input trace hash."""
    start = sc.start(start_id) if sc is not None else None
    seat = subject_seat or (start.subject if start else "A")
    other_seat = "B" if seat == "A" else "A"
    other = opponent if opponent is not None else other_for(start.other_controller if start else None)
    ctrls = {seat: factory(), other_seat: other}
    m = {"frames": 0, "disguised": 0, "susp_sum": 0, "susp_max": 0, "visible": 0,
         "first_disguised": None, "disguised_end": False, "break_frame": None,
         "break_dist": None, "_prev": None}

    def hook(frame, view):
        o = view.observe(seat)
        prev = m["_prev"]
        if prev is not None and prev["me"]["disguised"] and not o["me"]["disguised"] \
                and m["break_frame"] is None:
            m["break_frame"] = frame               # the disguise broke (a draw, a strike, or full suspicion)
            rivals = [f for f in prev["figures"] if f["kind"] == "rival"]
            if rivals:
                m["break_dist"] = min(abs(f["col"] - prev["me"]["col"]) for f in rivals)
        m["_prev"] = o
        m["frames"] = frame
        if o["me"]["disguised"]:
            m["disguised"] += 1
            if m["first_disguised"] is None:
                m["first_disguised"] = frame
            lvl = max([s["level"] for s in o["suspicion"]] or [0])
            m["susp_sum"] += lvl
            m["susp_max"] = max(m["susp_max"], lvl)
        m["disguised_end"] = bool(o["me"]["disguised"])

    ep_factory = ep_factory or episode_factory(sc, start_id)
    runner = VersusRunner(ep_factory, ctrls, limits=VersusLimits(max_frames=frames or (sc.duration_frames if sc else 900)),
                          threaded=False, on_frame=hook)
    res = runner.run(seed)
    trace = res["traces"][seat]
    inputs = [(r["frame"], r["input"]) for r in trace if "input" in r]
    take = next((f for f, a in inputs if a == "TAKE"), None)
    m.update(take_frame=take, outcome=res["outcome"]["reason"], inputs=inputs,
             trace_sha=hashlib.sha256(json.dumps(inputs).encode()).hexdigest(),
             final_sha=res["final_snapshot_sha256"], result=res)
    m.pop("_prev")
    m["share_disguised"] = m["disguised"] / max(1, m["frames"])
    m["mean_susp"] = m["susp_sum"] / max(1, m["disguised"])
    return m


def disguised_vs_visible_rival(frames: int = 900):
    """A synthetic start (no guards, not a held-out file): the subject A is disguised, the other
    rival stands in plain view five cells away on the same floor of room 1."""
    from evaluation.spec import ScenarioEpisode, Start, validate_start
    st = Start(id="T43-strike", rivals={"A": (1, 2, 1, 1), "B": (1, 2, 6, -1)},
               hearts={"A": 3, "B": 3}, disguised={"A": True, "B": False}, guards={},
               other_controller="wait")
    validate_start(st)
    return st, (lambda: ScenarioEpisode(st, frames))
