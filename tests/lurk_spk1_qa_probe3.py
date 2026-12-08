"""Probe 3: what does the lurk seat's observation show on the cell it dies on? Read-only."""
from __future__ import annotations

import sys

from evaluation import controllers as C
from evaluation.spec import episode_factory, load_scenario_file
from pop.versus_runner import VersusLimits, VersusRunner
from tests.test_t44c1_qa import _all_starts


def run(fn, sid, seat, frames):
    scn = next(k for f, k, i in _all_starts() if (f, i) == (fn, sid))
    sc = load_scenario_file(f"evaluation/scenarios/{fn}.json")[scn]
    other = "B" if seat == "A" else "A"
    base = episode_factory(sc, sid)
    box = {}

    def factory():
        box["ep"] = base()
        return box["ep"]

    def hook(frame, view):
        if frame in frames:
            o = view.observe(seat)
            d = box["ep"]._duel
            print(frame, d.rivals[seat].kid.cell, d.rivals[seat].kid.facing, o["kid"], o["tiles"][d.rivals[seat].kid.row],
                  [d.geom.tile((d.rivals[seat].kid.room, d.rivals[seat].kid.row, c)) for c in range(10)])
    VersusRunner(factory, {seat: C.make_scripted("baseline-lurk-spk1"), other: C.make_scripted("baseline-4-spk1")},
                 limits=VersusLimits(), threaded=False, on_frame=hook).run(0)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], sys.argv[3], {int(x) for x in sys.argv[4:]})
