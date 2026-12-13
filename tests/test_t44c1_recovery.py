"""T44-c1 (M1): baseline-weapon must get its sword back after a throw, or not throw.

Before the fix, five dev runs left the seat unarmed for the rest of the match after its own throw
(the sword lay under a standing figure that could not be pushed off it, fell to an unseen row, or an
armed rival 2 cells away deferred the kneel for ever). Each case below plays the first 900 frames
and requires that the seat is either never disarmed by its own throw or is armed again afterwards.
Dev starts only; scripted opponents; no network, no original level files.
"""

from __future__ import annotations

import pytest

from agents.versus_baseline import make_baseline
from agents.weapon_baseline import make_weapon_baseline
from evaluation.controllers import DecoyController
from evaluation.spec import episode_factory, load_scenario_file
from pop.seats import WaitController
from pop.versus_runner import VersusLimits, VersusRunner

FRAMES = 900

# (file, scenario, start, subject seat, opponent)
STUCK = [
    ("tuning", "F5", "F5-c", "A", "standin"),
    ("tuning_ledge", "F5L", "F5La", "A", "standin"),
    ("tuning_ledge", "F5L", "F5La", "A", "b4"),
    ("validation_b", "V7", "V7-5", "A", "b4"),
    ("validation_b", "V7", "V7-7", "B", "b4"),
]


def _play(fn: str, scn: str, start: str, seat: str, opp: str) -> dict:
    sc = load_scenario_file(f"evaluation/scenarios/{fn}.json")[scn]
    st = next(s for s in sc.starts if s.id == start)
    other = "B" if seat == "A" else "A"
    if opp == "b4":
        rival = make_baseline()
    else:
        rival = {"decoy": DecoyController}.get(st.other_controller, WaitController)()
    seen = {"armed": False, "lost": False, "rearmed": False, "armed_frames": 0}

    def hook(_f, view):
        armed = bool(view.observe(seat)["me"]["armed"])
        seen["armed_frames"] += armed
        if armed and seen["lost"]:
            seen["rearmed"] = True
        if armed:
            seen["armed"] = True
        elif seen["armed"]:
            seen["lost"] = True

    VersusRunner(episode_factory(sc, start), {seat: make_weapon_baseline(), other: rival},
                 limits=VersusLimits(max_frames=FRAMES), threaded=False, on_frame=hook).run(0)
    return seen


@pytest.mark.parametrize("fn,scn,start,seat,opp", STUCK, ids=[f"{c[2]}-{c[3]}-{c[4]}" for c in STUCK])
def test_seat_regains_its_sword_after_a_throw(fn, scn, start, seat, opp):
    seen = _play(fn, scn, start, seat, opp)
    assert seen["armed"], "the seat never drew"
    # Either it never threw (the throw gate refuses a throw it cannot recover from) or it got the
    # sword back; it must not stay unarmed for the rest of the match (M1).
    assert not seen["lost"] or seen["rearmed"], f"unarmed for the rest of {FRAMES} frames ({seen})"
    assert seen["armed_frames"] >= 30, f"almost never armed ({seen})"
