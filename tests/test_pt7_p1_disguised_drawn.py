"""PT-7 part 1 r2 (#276): can a disguised rival hold a drawn sword, and what does the disarm roll do then?

Finding (engine, not changed here): it is reachable. A rival that was disarmed (R-V07 or the PT-7 roll) can
take a downed guard's uniform (R-V17; TAKE only sheathes a sword it holds), walk onto its dropped sword and
pick it up with DOWN (R-V09). `_pickup` sets `sword = "drawn"` and does not clear `disguised`
(`BREAKS_DISGUISE` lists DRAW, LUNGE, THROW, KICK and SWEEP, not the pickup). A kick or sweep on that rival
then makes the PT-7 disarm roll, as on any drawn rival. The brief asked for a test that no roll occurs if the
state is reachable; that would be a rule change (no new disguise mechanics, #276), so it is recorded as a
strict xfail for Saad's decision, not built.
"""

from __future__ import annotations

import pytest

from pop import versus as V
from tests.test_pt7_p1_protected_body import ScriptedRng, duel, rival, run, sweep


def _disarmed_disguised_on_a_sword(seat="B"):
    ep = duel(armed=False)
    d = ep._duel
    r = d.rivals[seat]
    r.disguised, r.sword = True, "none"
    d.swords.append(r.kid.cell)
    return ep, r


def test_a_disguised_rival_can_pick_up_a_sword_and_stay_disguised():
    ep, r = _disarmed_disguised_on_a_sword("A")
    assert "DOWN" in ep.legal_actions("A")
    ep.step("A", "DOWN")
    run(ep, V.PICKUP_FRAMES + 2)
    assert (r.sword, r.disguised) == ("drawn", True)             # reachable: a disguised rival with a drawn sword


def test_taking_a_uniform_only_sheathes_a_sword_already_held():
    src = open(V.__file__).read()
    assert 'if self.sword == "drawn":\n                self.sword = "sheathed"' in src


def test_a_sweep_on_that_rival_makes_the_disarm_roll_today():
    """Characterisation of the engine as it is: the roll happens, the rival drops its sword, stays disguised."""
    ep = duel()
    d = ep._duel
    b = rival(ep, "B")
    b.disguised = True
    d.rng = ScriptedRng([0])
    sweep(ep)
    assert ("randrange", 4) in d.rng.log and b.sword == "none" and b.disguised


@pytest.mark.xfail(strict=True, reason="FINDING (PT-7-p1-r2, #276): the engine rolls the disarm on a disguised "
                   "rival with a drawn sword. Suppressing it is a rule change; Saad to decide.")
def test_no_disarm_roll_on_a_disguised_rival():
    ep = duel()
    d = ep._duel
    rival(ep, "B").disguised = True
    d.rng = ScriptedRng([0])
    sweep(ep)
    assert ("randrange", 4) not in d.rng.log
